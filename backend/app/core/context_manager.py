"""
ContextManager - CORE INNOVATION

This module implements the chapter summary mechanism that enables unlimited novel length
by compressing each chapter into a summary (1/20 to 1/100 of original length) and using
these summaries as context for generating subsequent chapters.

Key insight: We don't need to include ALL previous chapters in context - just:
1. The full outline
2. All previous chapter summaries (cumulative, but compressed)
3. The previous chapter in full (for immediate continuity)

This allows generating novels of 1M+ words while staying within LLM context limits.
"""

from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
import json
import redis.asyncio as redis

from app.models.novel import Novel
from app.models.outline import Outline
from app.models.chapter import Chapter
from app.services.llm.base import BaseLLM, GenerationConfig


class GenerationContext:
    """Context data for chapter generation"""

    def __init__(
        self,
        outline: str,
        previous_summaries: list[str],
        previous_chapter: Optional[str],
        current_chapter_number: int,
        total_chapters: int,
        genre: str,
    ):
        self.outline = outline
        self.previous_summaries = previous_summaries
        self.previous_chapter = previous_chapter
        self.current_chapter_number = current_chapter_number
        self.total_chapters = total_chapters
        self.genre = genre

    def to_prompt_context(self) -> str:
        """Convert context to a formatted prompt string"""
        parts = []

        # Add outline
        parts.append(f"=== NOVEL OUTLINE ===\n{self.outline}\n")

        # Add chapter number context
        parts.append(f"=== CURRENT CHAPTER ===\nChapter {self.current_chapter_number} of {self.total_chapters}\n")

        # Add previous summaries (cumulative context)
        if self.previous_summaries:
            parts.append("=== PREVIOUS CHAPTER SUMMARIES ===")
            for i, summary in enumerate(self.previous_summaries, 1):
                parts.append(f"\nChapter {i} Summary:\n{summary}\n")

        # Add previous chapter in full (for continuity)
        if self.previous_chapter:
            parts.append(f"=== PREVIOUS CHAPTER (FULL) ===\n{self.previous_chapter}\n")

        return "\n".join(parts)


class ContextManager:
    """
    CORE INNOVATION: Manages chapter summaries and context building

    This class implements the key innovation that enables unlimited novel generation:
    - Each chapter is summarized to 1/20-1/100 of its original length
    - Summaries preserve: foreshadowing, suspense, character changes, key plot points
    - Context for chapter N = outline + all summaries + chapter N-1 (full)
    """

    def __init__(self, db: AsyncSession, redis_client: Optional[redis.Redis] = None):
        self.db = db
        self.redis = redis_client

    async def build_context_for_chapter(
        self,
        novel_id: int,
        chapter_number: int,
        llm: BaseLLM,
        genre: Optional[str] = None
    ) -> GenerationContext:
        """
        Build context for generating chapter N

        Context includes:
        1. Full novel outline
        2. All previous chapter summaries (chapters 1 to N-1)
        3. Previous chapter (N-1) full content
        4. Genre information

        Args:
            novel_id: The novel ID
            chapter_number: The chapter number to generate (1-indexed)
            llm: LLM instance for generating summaries if needed
            genre: Optional genre override

        Returns:
            GenerationContext with all necessary context

        Raises:
            ValueError: If novel or outline not found
        """
        # Fetch novel with outline
        result = await self.db.execute(
            select(Novel)
            .options(selectinload(Novel.outline))
            .where(Novel.id == novel_id)
        )
        novel = result.scalar_one_or_none()

        if not novel:
            raise ValueError(f"Novel with ID {novel_id} not found")

        if not novel.outline:
            raise ValueError(f"Novel {novel_id} has no outline")

        # Get genre from novel or parameter
        genre = genre or novel.genre or "general fiction"

        # Get outline content
        outline_content = novel.outline.content

        # Get all previous chapters (1 to chapter_number - 1)
        result = await self.db.execute(
            select(Chapter)
            .where(Chapter.novel_id == novel_id)
            .where(Chapter.chapter_number < chapter_number)
            .where(Chapter.status == "completed")
            .order_by(Chapter.chapter_number)
        )
        previous_chapters = result.scalars().all()

        # Extract summaries and previous chapter
        previous_summaries = []
        previous_chapter_content = None

        for chapter in previous_chapters:
            # If summary exists, use it; otherwise generate it
            if chapter.summary:
                summary = chapter.summary
            else:
                # Generate summary on-the-fly if missing
                summary = await self.generate_summary(
                    chapter.content,
                    genre,
                    llm
                )
                # Save the summary
                await self.save_summary(chapter.id, summary)

            previous_summaries.append(summary)

            # Keep track of the immediately previous chapter
            if chapter.chapter_number == chapter_number - 1:
                previous_chapter_content = chapter.content

        return GenerationContext(
            outline=outline_content,
            previous_summaries=previous_summaries,
            previous_chapter=previous_chapter_content,
            current_chapter_number=chapter_number,
            total_chapters=novel.outline.total_chapters,
            genre=genre,
        )

    async def generate_summary(
        self,
        chapter_content: str,
        genre: str,
        llm: BaseLLM
    ) -> str:
        """
        Generate a compressed summary of a chapter (1/20 to 1/100 of original length)

        Summary must preserve:
        - Foreshadowing and suspense elements
        - Character changes and development
        - Key plot points and revelations
        - Important relationships and conflicts
        - Clues and mysteries

        Args:
            chapter_content: The full chapter content
            genre: The genre of the novel
            llm: LLM instance to use for summarization

        Returns:
            Compressed chapter summary

        Raises:
            ValueError: If chapter content is empty
        """
        if not chapter_content:
            raise ValueError("Chapter content is empty")

        # Calculate target summary length (1/20 to 1/100 of original)
        content_length = len(chapter_content)
        min_target = max(content_length // 100, 100)  # At least 100 chars
        max_target = min(content_length // 20, 5000)  # At most 5000 chars
        target_length = (min_target + max_target) // 2

        # Build summarization prompt
        system_prompt = f"""You are an expert literary analyst specializing in {genre} fiction.
Your task is to create a comprehensive yet concise chapter summary that captures ALL essential elements."""

        user_prompt = f"""Create a detailed summary of the following chapter from a {genre} novel.

The summary should be approximately {target_length} characters long.

CRITICAL - You MUST preserve and include:
1. All foreshadowing and suspense elements
2. Character changes, emotional states, and development
3. Key plot points, revelations, and turning points
4. Important relationships, conflicts, and their evolution
5. Clues, mysteries, and any information vital to future chapters
6. Setting changes and atmospheric elements
7. Any dialogue or events that have future implications

The summary will be used as context for generating future chapters, so missing information will create plot holes.

Chapter to summarize:
{chapter_content}

Summary:"""

        # Generate summary
        config = GenerationConfig(
            model=llm.DEFAULT_MODEL if hasattr(llm, 'DEFAULT_MODEL') else "claude-3-5-sonnet-20241022",
            temperature=0.3,  # Lower temperature for consistent summaries
            max_tokens=max_target // 4 + 500,  # Rough token estimate
        )

        try:
            response = await llm.generate(
                prompt=user_prompt,
                config=config,
                system_prompt=system_prompt
            )
            return response.content.strip()
        except Exception as e:
            raise Exception(f"Failed to generate chapter summary: {str(e)}")

    async def save_summary(self, chapter_id: int, summary: str):
        """
        Save chapter summary to database and cache to Redis

        Args:
            chapter_id: The chapter ID
            summary: The summary text
        """
        # Update in database
        result = await self.db.execute(
            select(Chapter).where(Chapter.id == chapter_id)
        )
        chapter = result.scalar_one_or_none()

        if chapter:
            chapter.summary = summary
            await self.db.commit()

        # Cache to Redis (24h TTL)
        if self.redis:
            cache_key = f"chapter:summary:{chapter_id}"
            try:
                await self.redis.setex(cache_key, 86400, summary)
            except Exception as e:
                # Log Redis cache failure but don't break the flow
                import logging
                logging.getLogger(__name__).warning(f"Failed to cache summary to Redis: {e}")

    async def get_cached_summary(self, chapter_id: int) -> Optional[str]:
        """
        Get chapter summary from Redis cache

        Args:
            chapter_id: The chapter ID

        Returns:
            Summary text if cached, None otherwise
        """
        if not self.redis:
            return None

        cache_key = f"chapter:summary:{chapter_id}"
        try:
            cached = await self.redis.get(cache_key)
            if cached:
                return cached.decode("utf-8")
        except Exception as e:
            # Log Redis cache failure but don't break the flow
            import logging
            logging.getLogger(__name__).warning(f"Failed to get cached summary from Redis: {e}")

        return None

    async def validate_summary_quality(
        self,
        chapter_content: str,
        summary: str,
        genre: str
    ) -> dict[str, bool]:
        """
        Validate that a summary meets quality standards

        Args:
            chapter_content: Original chapter content
            summary: Generated summary
            genre: Novel genre

        Returns:
            Dictionary with validation results
        """
        content_length = len(chapter_content)
        summary_length = len(summary)

        # Check compression ratio (should be roughly 1/20 to 1/100)
        compression_ratio = summary_length / content_length if content_length > 0 else 0
        # Relaxed validation: accept 1/200 to 1/10 as reasonable range
        valid_compression = 1/200 <= compression_ratio <= 1/10

        # Check minimum and maximum lengths (more flexible)
        min_length = max(content_length // 200, 50)  # At least 50 chars
        max_length = min(content_length // 10, 5000)  # At most 1/10 or 5000 chars
        valid_length = min_length <= summary_length <= max_length

        # Check that summary is not too short
        not_too_short = summary_length >= 50

        # Check that summary captures key elements (basic heuristic)
        has_content = len(summary.strip()) > 20

        return {
            "valid_compression": valid_compression,
            "valid_length": valid_length,
            "not_too_short": not_too_short,
            "has_content": has_content,
            "compression_ratio": compression_ratio,
            "summary_length": summary_length,
            "content_length": content_length,
        }
