"""
NovelGenerator - Core generation orchestration

This module orchestrates the novel generation process, including:
- Outline generation from user ideas
- Chapter generation with context management
- Streaming support for real-time user feedback
"""

import json
import os
import logging
import asyncio
import re
from typing import AsyncGenerator, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from datetime import datetime
import redis.asyncio as redis

from app.models.novel import Novel, NovelStatus
from app.models.outline import Outline
from app.models.chapter import Chapter, ChapterStatus
from app.models.chapter_dependency import ChapterDependency, Foreshadowing, ForeshadowingStatus
from app.models.generation_task import GenerationTask, TaskType, TaskStatus
from app.core.context_manager import ContextManager
from app.core.prompt_engine import PromptEngine
from app.services.llm.base import BaseLLM, GenerationConfig
from app.services.llm.factory import get_llm
from app.services.story_manager_agent import StoryManagerAgent
from app.utils.text_utils import calculate_mixed_word_count


logger = logging.getLogger(__name__)


class GenerationConflictError(ValueError):
    """Raised when a chapter generation request conflicts with current state."""


class NovelGenerator:
    """
    Orchestrates novel generation using LLMs and context management

    This class coordinates the entire generation process:
    1. Generate outline from user idea
    2. Generate chapters one by one with proper context
    3. Generate and save summaries for each chapter
    4. Support streaming for real-time feedback
    """

    def __init__(
        self,
        db: AsyncSession,
        redis_client: Optional[redis.Redis] = None
    ):
        self.db = db
        self.redis = redis_client
        self.context_manager = ContextManager(db, redis_client)
        self.prompt_engine = PromptEngine()

    def _llm_timeout_seconds(self) -> int:
        return int(os.getenv("LLM_REQUEST_TIMEOUT_SECONDS", "120"))

    def _stream_chunk_timeout_seconds(self) -> int:
        return int(os.getenv("LLM_STREAM_CHUNK_TIMEOUT_SECONDS", "90"))

    def _allow_mock_fallback(self) -> bool:
        # Deprecated in strict mode; kept for backward compatibility.
        return False

    def _extract_text_keywords(self, text: Optional[str]) -> list[str]:
        if not text:
            return []
        tokens = re.findall(r"[A-Za-z]{4,}|[\u4e00-\u9fff]{2,}", text.lower())
        stop_words = {
            "this", "that", "with", "from", "have", "will", "into", "then", "when", "where",
            "which", "what", "their", "there", "about", "should", "could", "would", "after",
        }
        unique_tokens: list[str] = []
        for token in tokens:
            if token in stop_words:
                continue
            if token not in unique_tokens:
                unique_tokens.append(token)
        return unique_tokens[:8]

    def _content_matches_story_signal(self, chapter_content: str, *signals: Optional[str]) -> bool:
        content = (chapter_content or "").lower()
        keywords: list[str] = []
        for signal in signals:
            keywords.extend(self._extract_text_keywords(signal))

        if not keywords:
            return False

        hits = 0
        for keyword in keywords:
            if keyword in content:
                hits += 1

        if len(keywords) <= 2:
            return hits >= 1
        return hits >= 2

    async def _auto_update_story_state(
        self,
        novel_id: int,
        chapter_number: int,
        chapter_content: str,
    ) -> None:
        """Auto-resolve due foreshadowings and chapter dependencies after generation."""
        updated = False

        foreshadow_result = await self.db.execute(
            select(Foreshadowing)
            .where(Foreshadowing.novel_id == novel_id)
            .where(Foreshadowing.status == ForeshadowingStatus.UNPAID)
            .where(Foreshadowing.planted_chapter < chapter_number)
            .where(Foreshadowing.expected_payoff_chapter.is_not(None))
            .where(Foreshadowing.expected_payoff_chapter <= chapter_number)
            .order_by(Foreshadowing.expected_payoff_chapter.asc())
        )
        unpaid_due = foreshadow_result.scalars().all()

        for item in unpaid_due:
            if self._content_matches_story_signal(chapter_content, item.description, item.payoff_hint):
                item.status = ForeshadowingStatus.PAID
                item.payoff_chapter = chapter_number
                if not item.payoff_description:
                    item.payoff_description = "Auto-marked as paid by generation content match"
                updated = True

        dep_result = await self.db.execute(
            select(ChapterDependency)
            .where(ChapterDependency.novel_id == novel_id)
            .where(ChapterDependency.is_resolved.is_(False))
            .where(ChapterDependency.to_chapter <= chapter_number)
            .order_by(ChapterDependency.to_chapter.asc())
        )
        pending_dependencies = dep_result.scalars().all()

        for dep in pending_dependencies:
            joined_keywords = " ".join(dep.keywords or [])
            if self._content_matches_story_signal(chapter_content, dep.description, joined_keywords):
                dep.is_resolved = True
                dep.resolved_at_chapter = chapter_number
                updated = True

        if updated:
            await self.db.commit()

    def _resolve_provider(self, llm_provider: Optional[str]) -> str:
        provider = llm_provider or os.getenv("DEFAULT_LLM_PROVIDER", "nvidia")
        if provider.lower() == "mock":
            raise ValueError("llm_provider=mock is disabled")
        return provider

    def _stale_generation_seconds(self) -> int:
        return int(os.getenv("CHAPTER_GENERATION_STALE_SECONDS", "900"))

    def _resolve_target_chapters(self, target_chapters: Optional[int], user_responses: Optional[dict]) -> int:
        if isinstance(target_chapters, int) and target_chapters > 0:
            return min(target_chapters, 500)

        if user_responses and isinstance(user_responses, dict):
            candidate = user_responses.get("__target_chapters")
            try:
                parsed = int(candidate)
                if parsed > 0:
                    return min(parsed, 500)
            except (TypeError, ValueError):
                pass

        return int(os.getenv("DEFAULT_OUTLINE_TARGET_CHAPTERS", "20"))

    async def _recover_stale_generating_chapter(self, chapter: Chapter) -> bool:
        """Recover a chapter stuck in generating state when the last task is stale."""
        if chapter.status != ChapterStatus.generating:
            return False

        gt = GenerationTask.__table__
        task_result = await self.db.execute(
            select(gt.c.id, gt.c.started_at, gt.c.created_at)
            .where(gt.c.chapter_id == chapter.id)
            .where(gt.c.task_type == TaskType.chapter)
            .where(gt.c.status == TaskStatus.processing)
            .order_by(gt.c.started_at.desc(), gt.c.id.desc())
            .limit(1)
        )
        latest_processing_task = task_result.first()

        # No active processing task means chapter is orphaned in generating state.
        if latest_processing_task is None:
            chapter.status = ChapterStatus.completed if chapter.content else ChapterStatus.failed
            await self.db.commit()
            await self.db.refresh(chapter)
            return True

        now = datetime.utcnow()
        started_at = latest_processing_task.started_at or latest_processing_task.created_at
        if started_at and started_at.tzinfo is not None:
            now = datetime.now(started_at.tzinfo)
        if started_at and (now - started_at).total_seconds() < self._stale_generation_seconds():
            return False

        await self.db.execute(
            gt.update()
            .where(gt.c.id == latest_processing_task.id)
            .values(
                status=TaskStatus.failed,
                error_message="Generation task recovered from stale processing state",
                completed_at=now,
            )
        )
        chapter.status = ChapterStatus.completed if chapter.content else ChapterStatus.failed
        await self.db.commit()
        await self.db.refresh(chapter)
        return True

    async def _get_or_create_generation_chapter(self, novel_id: int, chapter_number: int) -> Chapter:
        """Get or create a chapter row with race-safe conflict handling."""
        result = await self.db.execute(
            select(Chapter)
            .where(Chapter.novel_id == novel_id)
            .where(Chapter.chapter_number == chapter_number)
        )
        chapter = result.scalar_one_or_none()

        if chapter:
            await self._recover_stale_generating_chapter(chapter)
            if chapter.status == ChapterStatus.generating:
                raise GenerationConflictError(f"Chapter {chapter_number} is already generating")

            chapter.status = ChapterStatus.generating
            await self.db.commit()
            await self.db.refresh(chapter)
            return chapter

        chapter = Chapter(
            novel_id=novel_id,
            chapter_number=chapter_number,
            status=ChapterStatus.generating,
        )
        self.db.add(chapter)

        try:
            await self.db.commit()
            await self.db.refresh(chapter)
            return chapter
        except IntegrityError:
            # A concurrent request created the row first.
            await self.db.rollback()
            result = await self.db.execute(
                select(Chapter)
                .where(Chapter.novel_id == novel_id)
                .where(Chapter.chapter_number == chapter_number)
            )
            chapter = result.scalar_one_or_none()
            if not chapter:
                raise

            await self._recover_stale_generating_chapter(chapter)
            if chapter.status == ChapterStatus.generating:
                raise GenerationConflictError(f"Chapter {chapter_number} is already generating")

            chapter.status = ChapterStatus.generating
            await self.db.commit()
            await self.db.refresh(chapter)
            return chapter

    async def generate_outline(
        self,
        novel_id: int,
        llm_provider: Optional[str] = None,
        user_responses: Optional[dict] = None,
        target_chapters: Optional[int] = None,
    ) -> str:
        """
        Generate a novel outline from the original idea

        Args:
            novel_id: The novel ID
            llm_provider: The LLM provider to use
            user_responses: Optional additional responses from dialogue

        Returns:
            The generated outline content

        Raises:
            ValueError: If novel not found
        """
        # Get novel
        result = await self.db.execute(select(Novel).where(Novel.id == novel_id))
        novel = result.scalar_one_or_none()

        if not novel:
            raise ValueError(f"Novel {novel_id} not found")

        # Create generation task
        task = GenerationTask(
            novel_id=novel_id,
            task_type=TaskType.outline,
            status=TaskStatus.processing,
            llm_provider=llm_provider,
            started_at=datetime.utcnow(),
        )
        self.db.add(task)
        await self.db.commit()
        task_id = task.id

        try:
            # Get LLM instance in strict mode (no mock fallback)
            llm_provider = self._resolve_provider(llm_provider)
            llm = get_llm(llm_provider)

            # Build prompt
            user_responses_str = json.dumps(user_responses) if user_responses else None
            resolved_target_chapters = self._resolve_target_chapters(target_chapters, user_responses)
            system_prompt, user_prompt = self.prompt_engine.build_outline_prompt(
                idea=novel.original_idea,
                genre=novel.genre or "general_fiction",
                user_responses=user_responses_str,
                target_chapters=resolved_target_chapters,
                language=novel.language or "en",
            )

            # Generate outline
            config = GenerationConfig(
                model=llm.DEFAULT_MODEL if hasattr(llm, 'DEFAULT_MODEL') else "claude-3-5-sonnet-20241022",
                temperature=0.7,
                max_tokens=4096,
            )

            response = await asyncio.wait_for(
                llm.generate(
                    prompt=user_prompt,
                    config=config,
                    system_prompt=system_prompt,
                ),
                timeout=self._llm_timeout_seconds(),
            )

            outline_content = response.content.strip()

            # Parse outline to extract total chapters
            total_chapters = self._parse_chapter_count(outline_content)

            # Save outline (idempotent): update existing outline for this novel if present.
            existing_outline_result = await self.db.execute(
                select(Outline).where(Outline.novel_id == novel_id)
            )
            existing_outline = existing_outline_result.scalar_one_or_none()
            if existing_outline:
                existing_outline.content = outline_content
                existing_outline.total_chapters = total_chapters
            else:
                outline = Outline(
                    novel_id=novel_id,
                    content=outline_content,
                    total_chapters=total_chapters,
                )
                self.db.add(outline)

            # Update novel status
            novel.status = NovelStatus.outlining
            novel.title = self._extract_title(outline_content) or novel.title

            # Update task
            task.status = TaskStatus.completed
            task.tokens_used = response.tokens_used
            task.completed_at = datetime.utcnow()

            try:
                await self.db.commit()
            except IntegrityError as ie:
                # Final consistency guard for concurrent outline generation.
                # If another request inserted the same novel outline first,
                # switch to updating that existing row and complete successfully.
                await self.db.rollback()

                msg = str(ie)
                if "outlines_novel_id_key" not in msg and "UNIQUE constraint failed: outlines.novel_id" not in msg:
                    raise

                existing_outline_result = await self.db.execute(
                    select(Outline).where(Outline.novel_id == novel_id)
                )
                existing_outline = existing_outline_result.scalar_one_or_none()
                if existing_outline:
                    existing_outline.content = outline_content
                    existing_outline.total_chapters = total_chapters

                refreshed_novel_result = await self.db.execute(
                    select(Novel).where(Novel.id == novel_id)
                )
                refreshed_novel = refreshed_novel_result.scalar_one_or_none()
                if refreshed_novel:
                    refreshed_novel.status = NovelStatus.outlining
                    refreshed_novel.title = self._extract_title(outline_content) or refreshed_novel.title

                refreshed_task_result = await self.db.execute(
                    select(GenerationTask).where(GenerationTask.id == task_id)
                )
                refreshed_task = refreshed_task_result.scalar_one_or_none()
                if refreshed_task:
                    refreshed_task.status = TaskStatus.completed
                    refreshed_task.tokens_used = response.tokens_used
                    refreshed_task.completed_at = datetime.utcnow()

                await self.db.commit()

            return outline_content

        except Exception as e:
            if isinstance(e, asyncio.TimeoutError):
                err_msg = f"LLM request timed out after {self._llm_timeout_seconds()}s"
            else:
                err_msg = str(e) or e.__class__.__name__

            logger.exception(
                "Outline generation failed for novel=%s provider=%s: %s",
                novel_id,
                llm_provider,
                err_msg,
            )

            # Any previous flush/commit error leaves session in failed state.
            # Rollback first, then record task failure in a new transaction.
            await self.db.rollback()
            try:
                failed_task_result = await self.db.execute(
                    select(GenerationTask).where(GenerationTask.id == task_id)
                )
                failed_task = failed_task_result.scalar_one_or_none()
                if failed_task:
                    failed_task.status = TaskStatus.failed
                    failed_task.error_message = err_msg
                    failed_task.completed_at = datetime.utcnow()
                    await self.db.commit()
            except Exception:
                await self.db.rollback()
            raise Exception(f"Failed to generate outline: {err_msg}")

    async def generate_chapter(
        self,
        novel_id: int,
        chapter_number: int,
        llm_provider: Optional[str] = None,
        target_word_count: int = 3000,
        additional_instructions: Optional[str] = None,
    ) -> str:
        """
        Generate a single chapter (non-streaming)

        Args:
            novel_id: The novel ID
            chapter_number: The chapter number to generate
            llm_provider: The LLM provider to use
            target_word_count: Target word count
            additional_instructions: Optional additional instructions

        Returns:
            The generated chapter content

        Raises:
            ValueError: If novel or outline not found
        """
        # Get novel
        result = await self.db.execute(
            select(Novel)
            .options(selectinload(Novel.outline))
            .where(Novel.id == novel_id)
        )
        novel = result.scalar_one_or_none()

        if not novel or not novel.outline:
            raise ValueError(f"Novel {novel_id} or its outline not found")

        chapter = await self._get_or_create_generation_chapter(novel_id, chapter_number)
        had_existing_content = bool(chapter.content)

        # Create generation task
        task = GenerationTask(
            novel_id=novel_id,
            chapter_id=chapter.id,
            task_type=TaskType.chapter,
            status=TaskStatus.processing,
            llm_provider=llm_provider,
            started_at=datetime.utcnow(),
        )
        self.db.add(task)
        await self.db.commit()

        try:
            # Get LLM instance in strict mode (no mock fallback)
            llm_provider = self._resolve_provider(llm_provider)
            llm = get_llm(llm_provider)

            # Build context
            context = await self.context_manager.build_context_for_chapter(
                novel_id=novel_id,
                chapter_number=chapter_number,
                llm=llm,
                genre=novel.genre,
            )

            # Build prompt
            system_prompt, user_prompt = self.prompt_engine.build_chapter_prompt(
                context=context.to_prompt_context(),
                chapter_number=chapter_number,
                genre=novel.genre or "general_fiction",
                target_word_count=target_word_count,
                additional_instructions=additional_instructions,
                language=novel.language or "en",
            )

            # Generate chapter
            config = GenerationConfig(
                model=llm.DEFAULT_MODEL if hasattr(llm, 'DEFAULT_MODEL') else "claude-3-5-sonnet-20241022",
                temperature=0.8,
                max_tokens=4096,
            )

            response = await asyncio.wait_for(
                llm.generate(
                    prompt=user_prompt,
                    config=config,
                    system_prompt=system_prompt,
                ),
                timeout=self._llm_timeout_seconds(),
            )

            chapter_content = response.content.strip()

            # Save chapter
            chapter.content = chapter_content
            chapter.word_count = self._calculate_word_count(chapter_content)
            chapter.status = ChapterStatus.completed
            chapter.title = self._extract_chapter_title(chapter_content, chapter_number)

            # Update novel status
            novel.status = NovelStatus.writing

            # Update task
            task.status = TaskStatus.completed
            task.tokens_used = response.tokens_used
            task.completed_at = datetime.utcnow()

            await self.db.commit()

            try:
                await self._auto_update_story_state(novel_id, chapter_number, chapter_content)
            except Exception as state_error:
                logger.warning(
                    "Story state auto-update failed for novel=%s chapter=%s: %s",
                    novel_id,
                    chapter_number,
                    str(state_error),
                )

            try:
                story_agent = StoryManagerAgent(self.db)
                await story_agent.apply_model_decisions(
                    novel=novel,
                    chapter_number=chapter_number,
                    chapter_content=chapter_content,
                    llm=llm,
                )
            except Exception as story_manager_error:
                logger.warning(
                    "Story manager model decisions failed for novel=%s chapter=%s: %s",
                    novel_id,
                    chapter_number,
                    str(story_manager_error),
                )

            try:
                summary = await self.context_manager.generate_summary(
                    chapter_content,
                    novel.genre or "general_fiction",
                    llm
                )
                await self.context_manager.save_summary(chapter.id, summary)
            except Exception as summary_error:
                logger.warning(
                    "Summary generation failed for novel=%s chapter=%s: %s",
                    novel_id,
                    chapter_number,
                    str(summary_error),
                )

            return chapter_content

        except Exception as e:
            if isinstance(e, asyncio.TimeoutError):
                err_msg = f"LLM request timed out after {self._llm_timeout_seconds()}s"
            else:
                err_msg = str(e) or e.__class__.__name__

            logger.exception(
                "Chapter generation failed for novel=%s chapter=%s provider=%s: %s",
                novel_id,
                chapter_number,
                llm_provider,
                err_msg,
            )

            # Update task with error
            task.status = TaskStatus.failed
            task.error_message = err_msg
            task.completed_at = datetime.utcnow()
            chapter.status = ChapterStatus.completed if had_existing_content else ChapterStatus.failed
            await self.db.commit()
            raise Exception(f"Failed to generate chapter {chapter_number}: {err_msg}")

    async def generate_outline_stream(
        self,
        novel_id: int,
        llm_provider: Optional[str] = None,
        user_responses: Optional[dict] = None,
        target_chapters: Optional[int] = None,
    ) -> AsyncGenerator[str, None]:
        """Generate outline with streaming output and persist final result."""
        result = await self.db.execute(select(Novel).where(Novel.id == novel_id))
        novel = result.scalar_one_or_none()

        if not novel:
            raise ValueError(f"Novel {novel_id} not found")

        task = GenerationTask(
            novel_id=novel_id,
            task_type=TaskType.outline,
            status=TaskStatus.processing,
            llm_provider=llm_provider,
            started_at=datetime.utcnow(),
        )
        self.db.add(task)
        await self.db.commit()

        full_content: list[str] = []

        try:
            llm_provider = self._resolve_provider(llm_provider)
            llm = get_llm(llm_provider)

            user_responses_str = json.dumps(user_responses) if user_responses else None
            resolved_target_chapters = self._resolve_target_chapters(target_chapters, user_responses)
            system_prompt, user_prompt = self.prompt_engine.build_outline_prompt(
                idea=novel.original_idea,
                genre=novel.genre or "general_fiction",
                user_responses=user_responses_str,
                target_chapters=resolved_target_chapters,
                language=novel.language or "en",
            )

            config = GenerationConfig(
                model=llm.DEFAULT_MODEL if hasattr(llm, 'DEFAULT_MODEL') else "claude-3-5-sonnet-20241022",
                temperature=0.7,
                max_tokens=4096,
            )

            async def _consume_stream(stream_llm: BaseLLM) -> AsyncGenerator[str, None]:
                stream_iter = stream_llm.stream_generate(
                    prompt=user_prompt,
                    config=config,
                    system_prompt=system_prompt,
                )

                while True:
                    try:
                        chunk = await asyncio.wait_for(
                            stream_iter.__anext__(),
                            timeout=self._stream_chunk_timeout_seconds(),
                        )
                    except StopAsyncIteration:
                        break

                    full_content.append(chunk)
                    yield chunk

            async for chunk in _consume_stream(llm):
                yield chunk

            outline_content = "".join(full_content).strip()
            if not outline_content:
                raise Exception("Outline generation returned empty content")

            total_chapters = self._parse_chapter_count(outline_content)

            existing_outline_result = await self.db.execute(
                select(Outline).where(Outline.novel_id == novel_id)
            )
            existing_outline = existing_outline_result.scalar_one_or_none()

            if existing_outline:
                existing_outline.content = outline_content
                existing_outline.total_chapters = total_chapters
            else:
                outline = Outline(
                    novel_id=novel_id,
                    content=outline_content,
                    total_chapters=total_chapters,
                )
                self.db.add(outline)

            novel.status = NovelStatus.outlining
            novel.title = self._extract_title(outline_content) or novel.title

            task.status = TaskStatus.completed
            task.completed_at = datetime.utcnow()

            await self.db.commit()

        except (asyncio.CancelledError, GeneratorExit):
            task.status = TaskStatus.failed
            task.error_message = "Streaming outline generation interrupted"
            task.completed_at = datetime.utcnow()
            await self.db.commit()
            raise

        except Exception as e:
            err_msg = str(e) or e.__class__.__name__
            logger.exception(
                "Streaming outline generation failed for novel=%s provider=%s: %s",
                novel_id,
                llm_provider,
                err_msg,
            )
            task.status = TaskStatus.failed
            task.error_message = err_msg
            task.completed_at = datetime.utcnow()
            await self.db.commit()
            raise

    async def generate_chapter_stream(
        self,
        novel_id: int,
        chapter_number: int,
        llm_provider: Optional[str] = None,
        target_word_count: int = 3000,
        additional_instructions: Optional[str] = None,
    ) -> AsyncGenerator[str, None]:
        """
        Generate a chapter with streaming output

        Args:
            novel_id: The novel ID
            chapter_number: The chapter number to generate
            llm_provider: The LLM provider to use
            target_word_count: Target word count
            additional_instructions: Optional additional instructions

        Yields:
            Text chunks as they are generated

        Raises:
            ValueError: If novel or outline not found
        """
        # Get novel
        result = await self.db.execute(
            select(Novel)
            .options(selectinload(Novel.outline))
            .where(Novel.id == novel_id)
        )
        novel = result.scalar_one_or_none()

        if not novel or not novel.outline:
            raise ValueError(f"Novel {novel_id} or its outline not found")

        chapter = await self._get_or_create_generation_chapter(novel_id, chapter_number)
        had_existing_content = bool(chapter.content)

        # Create generation task
        task = GenerationTask(
            novel_id=novel_id,
            chapter_id=chapter.id,
            task_type=TaskType.chapter,
            status=TaskStatus.processing,
            llm_provider=llm_provider,
            started_at=datetime.utcnow(),
        )
        self.db.add(task)
        await self.db.commit()

        try:
            # Get LLM instance in strict mode (no mock fallback)
            llm_provider = self._resolve_provider(llm_provider)
            llm = get_llm(llm_provider)

            # Build context
            context = await self.context_manager.build_context_for_chapter(
                novel_id=novel_id,
                chapter_number=chapter_number,
                llm=llm,
                genre=novel.genre,
            )

            # Build prompt
            system_prompt, user_prompt = self.prompt_engine.build_chapter_prompt(
                context=context.to_prompt_context(),
                chapter_number=chapter_number,
                genre=novel.genre or "general_fiction",
                target_word_count=target_word_count,
                additional_instructions=additional_instructions,
                language=novel.language or "en",
            )

            # Stream generation
            config = GenerationConfig(
                model=llm.DEFAULT_MODEL if hasattr(llm, 'DEFAULT_MODEL') else "claude-3-5-sonnet-20241022",
                temperature=0.8,
                max_tokens=4096,
            )

            # Collect full content
            full_content = []
            emitted_any_chunk = False

            async def _consume_stream(stream_llm: BaseLLM) -> None:
                nonlocal emitted_any_chunk
                stream_iter = stream_llm.stream_generate(
                    prompt=user_prompt,
                    config=config,
                    system_prompt=system_prompt,
                )

                while True:
                    try:
                        chunk = await asyncio.wait_for(
                            stream_iter.__anext__(),
                            timeout=self._stream_chunk_timeout_seconds(),
                        )
                    except StopAsyncIteration:
                        break

                    emitted_any_chunk = True
                    full_content.append(chunk)
                    yield chunk

            async for chunk in _consume_stream(llm):
                yield chunk

            # Save chapter after streaming completes
            chapter_content = "".join(full_content)

            chapter.content = chapter_content
            chapter.word_count = self._calculate_word_count(chapter_content)
            chapter.status = ChapterStatus.completed
            chapter.title = self._extract_chapter_title(chapter_content, chapter_number)

            # Update novel status
            novel.status = NovelStatus.writing

            # Update task
            task.status = TaskStatus.completed
            task.completed_at = datetime.utcnow()

            await self.db.commit()

            try:
                await self._auto_update_story_state(novel_id, chapter_number, chapter_content)
            except Exception as state_error:
                logger.warning(
                    "Story state auto-update failed for novel=%s chapter=%s: %s",
                    novel_id,
                    chapter_number,
                    str(state_error),
                )

            try:
                story_agent = StoryManagerAgent(self.db)
                await story_agent.apply_model_decisions(
                    novel=novel,
                    chapter_number=chapter_number,
                    chapter_content=chapter_content,
                    llm=llm,
                )
            except Exception as story_manager_error:
                logger.warning(
                    "Story manager model decisions failed for novel=%s chapter=%s: %s",
                    novel_id,
                    chapter_number,
                    str(story_manager_error),
                )

            try:
                summary = await self.context_manager.generate_summary(
                    chapter_content,
                    novel.genre or "general_fiction",
                    llm
                )
                await self.context_manager.save_summary(chapter.id, summary)
            except Exception as summary_error:
                logger.warning(
                    "Summary generation failed for novel=%s chapter=%s: %s",
                    novel_id,
                    chapter_number,
                    str(summary_error),
                )

        except (asyncio.CancelledError, GeneratorExit):
            logger.warning(
                "Streaming chapter generation cancelled for novel=%s chapter=%s provider=%s",
                novel_id,
                chapter_number,
                llm_provider,
            )

            partial_content = "".join(full_content).strip() if "full_content" in locals() else ""
            if partial_content and not had_existing_content:
                chapter.content = partial_content
                chapter.word_count = self._calculate_word_count(partial_content)
                chapter.title = self._extract_chapter_title(partial_content, chapter_number)

            task.status = TaskStatus.failed
            task.error_message = "Streaming generation interrupted"
            task.completed_at = datetime.utcnow()
            chapter.status = ChapterStatus.completed if had_existing_content else ChapterStatus.failed
            await self.db.commit()
            raise

        except Exception as e:
            if isinstance(e, asyncio.TimeoutError):
                err_msg = f"LLM request timed out after {self._llm_timeout_seconds()}s"
            else:
                err_msg = str(e) or e.__class__.__name__

            logger.exception(
                "Streaming chapter generation failed for novel=%s chapter=%s provider=%s: %s",
                novel_id,
                chapter_number,
                llm_provider,
                err_msg,
            )

            # Update task with error
            task.status = TaskStatus.failed
            task.error_message = err_msg
            task.completed_at = datetime.utcnow()
            chapter.status = ChapterStatus.completed if had_existing_content else ChapterStatus.failed
            await self.db.commit()
            # Re-raise the exception so the streaming layer can handle it properly
            raise

    def _parse_chapter_count(self, outline: str) -> int:
        """Extract chapter count from outline"""
        # Look for patterns like "Chapter X" or "20 chapters"
        import re

        # Try to find the highest chapter number mentioned
        chapters = re.findall(r'[Cc]hapter\s+(\d+)', outline)
        if chapters:
            return max(int(c) for c in chapters)

        # Try to find explicit chapter count
        counts = re.findall(r'(\d+)\s+[Cc]hapters?', outline)
        if counts:
            return int(counts[0])

        # Default
        return 20

    def _extract_title(self, outline: str) -> Optional[str]:
        """Extract novel title from outline"""
        import re

        # Look for title patterns
        patterns = [
            r'[Tt]itle:\s*(.+?)(?:\n|$)',
            r'[Nn]ovel:\s*(.+?)(?:\n|$)',
            r'^#\s+(.+?)(?:\n|$)',  # Markdown heading
        ]

        for pattern in patterns:
            match = re.search(pattern, outline)
            if match:
                return match.group(1).strip()

        return None

    def _extract_chapter_title(self, content: str, chapter_number: int) -> Optional[str]:
        """Extract chapter title from content"""
        import re

        # Look for chapter title patterns
        patterns = [
            rf'[Cc]hapter\s+{chapter_number}:\s*(.+?)(?:\n|$)',
            rf'^#\s+[Cc]hapter\s+{chapter_number}:\s*(.+?)(?:\n|$)',
        ]

        for pattern in patterns:
            match = re.search(pattern, content, re.MULTILINE)
            if match:
                return match.group(1).strip()

        return f"Chapter {chapter_number}"

    def _calculate_word_count(self, content: str) -> int:
        """
        Calculate word count for mixed English and Chinese content

        Args:
            content: The chapter content

        Returns:
            Word count (Chinese characters + English words)
        """
        return calculate_mixed_word_count(content)


# Need to import selectinload
from sqlalchemy.orm import selectinload
