"""
NovelGenerator - Core generation orchestration

This module orchestrates the novel generation process, including:
- Outline generation from user ideas
- Chapter generation with context management
- Streaming support for real-time user feedback
"""

import json
import os
from typing import AsyncGenerator, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from datetime import datetime
import redis.asyncio as redis

from app.models.novel import Novel, NovelStatus
from app.models.outline import Outline
from app.models.chapter import Chapter, ChapterStatus
from app.models.generation_task import GenerationTask, TaskType, TaskStatus
from app.core.context_manager import ContextManager
from app.core.prompt_engine import PromptEngine
from app.services.llm.base import BaseLLM, GenerationConfig
from app.services.llm.factory import get_llm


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

    async def generate_outline(
        self,
        novel_id: int,
        llm_provider: Optional[str] = None,
        user_responses: Optional[dict] = None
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

        try:
            # Get LLM instance - use default provider if not specified
            if llm_provider is None:
                import os
                llm_provider = os.getenv("DEFAULT_LLM_PROVIDER", "nvidia")
            llm = get_llm(llm_provider)

            # Build prompt
            user_responses_str = json.dumps(user_responses) if user_responses else None
            system_prompt, user_prompt = self.prompt_engine.build_outline_prompt(
                idea=novel.original_idea,
                genre=novel.genre or "general_fiction",
                user_responses=user_responses_str,
                target_chapters=20,  # Default target
                language=novel.language or "en",
            )

            # Generate outline
            config = GenerationConfig(
                model=llm.DEFAULT_MODEL if hasattr(llm, 'DEFAULT_MODEL') else "claude-3-5-sonnet-20241022",
                temperature=0.7,
                max_tokens=4096,
            )

            response = await llm.generate(
                prompt=user_prompt,
                config=config,
                system_prompt=system_prompt
            )

            outline_content = response.content.strip()

            # Parse outline to extract total chapters
            total_chapters = self._parse_chapter_count(outline_content)

            # Save outline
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

            await self.db.commit()

            return outline_content

        except Exception as e:
            # Update task with error
            task.status = TaskStatus.failed
            task.error_message = str(e)
            task.completed_at = datetime.utcnow()
            await self.db.commit()
            raise Exception(f"Failed to generate outline: {str(e)}")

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

        # Create or get chapter
        result = await self.db.execute(
            select(Chapter)
            .where(Chapter.novel_id == novel_id)
            .where(Chapter.chapter_number == chapter_number)
        )
        chapter = result.scalar_one_or_none()

        if not chapter:
            chapter = Chapter(
                novel_id=novel_id,
                chapter_number=chapter_number,
                status=ChapterStatus.generating,
            )
            self.db.add(chapter)
            await self.db.commit()
            await self.db.refresh(chapter)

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
            # Get LLM instance - use default provider if not specified
            if llm_provider is None:
                import os
                llm_provider = os.getenv("DEFAULT_LLM_PROVIDER", "nvidia")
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

            response = await llm.generate(
                prompt=user_prompt,
                config=config,
                system_prompt=system_prompt
            )

            chapter_content = response.content.strip()

            # Save chapter
            chapter.content = chapter_content
            chapter.word_count = len(chapter_content.split())
            chapter.status = ChapterStatus.completed
            chapter.title = self._extract_chapter_title(chapter_content, chapter_number)

            # Generate and save summary
            summary = await self.context_manager.generate_summary(
                chapter_content,
                novel.genre or "general_fiction",
                llm
            )
            await self.context_manager.save_summary(chapter.id, summary)

            # Update novel status
            novel.status = NovelStatus.writing

            # Update task
            task.status = TaskStatus.completed
            task.tokens_used = response.tokens_used
            task.completed_at = datetime.utcnow()

            await self.db.commit()

            return chapter_content

        except Exception as e:
            # Update task with error
            task.status = TaskStatus.failed
            task.error_message = str(e)
            task.completed_at = datetime.utcnow()
            chapter.status = ChapterStatus.failed
            await self.db.commit()
            raise Exception(f"Failed to generate chapter {chapter_number}: {str(e)}")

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

        # Create or get chapter
        result = await self.db.execute(
            select(Chapter)
            .where(Chapter.novel_id == novel_id)
            .where(Chapter.chapter_number == chapter_number)
        )
        chapter = result.scalar_one_or_none()

        if not chapter:
            chapter = Chapter(
                novel_id=novel_id,
                chapter_number=chapter_number,
                status=ChapterStatus.generating,
            )
            self.db.add(chapter)
            await self.db.commit()
            await self.db.refresh(chapter)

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
            # Get LLM instance - use default provider if not specified
            if llm_provider is None:
                import os
                llm_provider = os.getenv("DEFAULT_LLM_PROVIDER", "nvidia")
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

            async for chunk in llm.stream_generate(
                prompt=user_prompt,
                config=config,
                system_prompt=system_prompt
            ):
                full_content.append(chunk)
                yield chunk

            # Save chapter after streaming completes
            chapter_content = "".join(full_content)

            chapter.content = chapter_content
            chapter.word_count = len(chapter_content.split())
            chapter.status = ChapterStatus.completed
            chapter.title = self._extract_chapter_title(chapter_content, chapter_number)

            # Generate and save summary
            summary = await self.context_manager.generate_summary(
                chapter_content,
                novel.genre or "general_fiction",
                llm
            )
            await self.context_manager.save_summary(chapter.id, summary)

            # Update novel status
            novel.status = NovelStatus.writing

            # Update task
            task.status = TaskStatus.completed
            task.completed_at = datetime.utcnow()

            await self.db.commit()

        except Exception as e:
            # Update task with error
            task.status = TaskStatus.failed
            task.error_message = str(e)
            task.completed_at = datetime.utcnow()
            chapter.status = ChapterStatus.failed
            await self.db.commit()
            yield f"\n\n[ERROR: {str(e)}]"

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


# Need to import selectinload
from sqlalchemy.orm import selectinload
