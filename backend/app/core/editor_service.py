"""
EditorService - Chapter version control and editing

This module handles manual editing of chapters, version control,
and editing history tracking.
"""

from typing import Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from datetime import datetime
import json

from app.models.novel import Novel
from app.models.chapter import Chapter
from app.services.llm.base import BaseLLM, get_llm
from app.core.context_manager import ContextManager


class ChapterVersion:
    """Represents a version of a chapter"""

    def __init__(
        self,
        chapter_id: int,
        version: int,
        content: str,
        title: Optional[str],
        word_count: int,
        created_at: datetime,
        edited_by_user: bool = False,
    ):
        self.chapter_id = chapter_id
        self.version = version
        self.content = content
        self.title = title
        self.word_count = word_count
        self.created_at = created_at
        self.edited_by_user = edited_by_user


class EditorService:
    """
    Manages chapter editing and version control

    Features:
    - Manual editing with version tracking
    - Edit history
    - Rollback to previous versions
    - Auto-regeneration of summaries after edits
    """

    def __init__(self, db: AsyncSession, redis_client=None):
        self.db = db
        self.redis = redis_client
        self.context_manager = ContextManager(db, redis_client)

    async def edit_chapter(
        self,
        novel_id: int,
        chapter_number: int,
        content: str,
        title: Optional[str] = None,
        user_id: Optional[int] = None
    ) -> Chapter:
        """
        Edit a chapter (creates new version)

        Args:
            novel_id: The novel ID
            chapter_number: The chapter number
            content: New content
            title: Optional new title
            user_id: Optional user ID for tracking

        Returns:
            Updated chapter

        Raises:
            ValueError: If chapter not found
        """
        # Get chapter
        result = await self.db.execute(
            select(Chapter)
            .where(Chapter.novel_id == novel_id)
            .where(Chapter.chapter_number == chapter_number)
        )
        chapter = result.scalar_one_or_none()

        if not chapter:
            raise ValueError(f"Chapter {chapter_number} not found for novel {novel_id}")

        # Store version history in metadata (simple approach)
        # For production, consider a separate ChapterVersion table
        if not chapter.metadata:
            chapter.metadata = {}

        version_history = chapter.metadata.get("version_history", [])

        # Save current version to history
        version_history.append({
            "version": chapter.version,
            "content": chapter.content,
            "title": chapter.title,
            "word_count": chapter.word_count,
            "created_at": chapter.updated_at.isoformat(),
            "edited_by_user": False,  # Previous version
        })

        # Update chapter
        chapter.content = content
        chapter.word_count = len(content.split())
        if title is not None:
            chapter.title = title
        chapter.version += 1

        # Update metadata
        chapter.metadata["version_history"] = version_history
        chapter.metadata["last_edited_by"] = user_id
        chapter.metadata["last_edited_at"] = datetime.utcnow().isoformat()

        # Regenerate summary since content changed
        llm = get_llm("claude")
        novel_result = await self.db.execute(
            select(Novel).where(Novel.id == novel_id)
        )
        novel = novel_result.scalar_one_or_none()

        if novel:
            try:
                new_summary = await self.context_manager.generate_summary(
                    content,
                    novel.genre or "general_fiction",
                    llm
                )
                await self.context_manager.save_summary(chapter.id, new_summary)
            except Exception:
                # Don't fail edit if summary generation fails
                pass

        await self.db.commit()
        await self.db.refresh(chapter)

        return chapter

    async def get_version_history(
        self,
        novel_id: int,
        chapter_number: int
    ) -> List[ChapterVersion]:
        """
        Get version history for a chapter

        Args:
            novel_id: The novel ID
            chapter_number: The chapter number

        Returns:
            List of chapter versions

        Raises:
            ValueError: If chapter not found
        """
        # Get chapter
        result = await self.db.execute(
            select(Chapter)
            .where(Chapter.novel_id == novel_id)
            .where(Chapter.chapter_number == chapter_number)
        )
        chapter = result.scalar_one_or_none()

        if not chapter:
            raise ValueError(f"Chapter {chapter_number} not found for novel {novel_id}")

        # Build version list
        versions = []

        # Add current version
        versions.append(ChapterVersion(
            chapter_id=chapter.id,
            version=chapter.version,
            content=chapter.content,
            title=chapter.title,
            word_count=chapter.word_count,
            created_at=chapter.updated_at,
            edited_by_user=chapter.metadata.get("last_edited_by") is not None if chapter.metadata else False,
        ))

        # Add historical versions
        if chapter.metadata:
            version_history = chapter.metadata.get("version_history", [])
            for hist in reversed(version_history):  # Show oldest first
                versions.append(ChapterVersion(
                    chapter_id=chapter.id,
                    version=hist["version"],
                    content=hist["content"],
                    title=hist.get("title"),
                    word_count=hist["word_count"],
                    created_at=datetime.fromisoformat(hist["created_at"]),
                    edited_by_user=hist.get("edited_by_user", False),
                ))

        return versions

    async def rollback_to_version(
        self,
        novel_id: int,
        chapter_number: int,
        target_version: int
    ) -> Chapter:
        """
        Rollback chapter to a previous version

        Args:
            novel_id: The novel ID
            chapter_number: The chapter number
            target_version: The version to rollback to

        Returns:
            Updated chapter

        Raises:
            ValueError: If chapter or version not found
        """
        # Get chapter
        result = await self.db.execute(
            select(Chapter)
            .where(Chapter.novel_id == novel_id)
            .where(Chapter.chapter_number == chapter_number)
        )
        chapter = result.scalar_one_or_none()

        if not chapter:
            raise ValueError(f"Chapter {chapter_number} not found for novel {novel_id}")

        # Find target version
        target_content = None
        target_title = None
        target_word_count = None

        if chapter.version == target_version:
            # Already at this version
            return chapter

        # Search in history
        if chapter.metadata:
            version_history = chapter.metadata.get("version_history", [])
            for hist in version_history:
                if hist["version"] == target_version:
                    target_content = hist["content"]
                    target_title = hist.get("title")
                    target_word_count = hist["word_count"]
                    break

        if target_content is None:
            raise ValueError(f"Version {target_version} not found in history")

        # Save current version before rollback
        version_history = chapter.metadata.get("version_history", [])
        version_history.append({
            "version": chapter.version,
            "content": chapter.content,
            "title": chapter.title,
            "word_count": chapter.word_count,
            "created_at": chapter.updated_at.isoformat(),
            "edited_by_user": False,
        })

        # Rollback
        chapter.content = target_content
        chapter.title = target_title
        chapter.word_count = target_word_count
        chapter.version += 1  # Create new version for the rollback

        # Update metadata
        chapter.metadata["version_history"] = version_history
        chapter.metadata["rolled_back_from"] = chapter.version - 1
        chapter.metadata["rolled_back_to"] = target_version

        await self.db.commit()
        await self.db.refresh(chapter)

        return chapter

    async def compare_versions(
        self,
        novel_id: int,
        chapter_number: int,
        version1: int,
        version2: int
    ) -> dict:
        """
        Compare two versions of a chapter

        Args:
            novel_id: The novel ID
            chapter_number: The chapter number
            version1: First version number
            version2: Second version number

        Returns:
            Dictionary with comparison data
        """
        versions = await self.get_version_history(novel_id, chapter_number)

        v1_content = None
        v2_content = None

        for v in versions:
            if v.version == version1:
                v1_content = v.content
            if v.version == version2:
                v2_content = v.content

        if v1_content is None or v2_content is None:
            raise ValueError("One or both versions not found")

        # Simple comparison (word count diff)
        v1_words = len(v1_content.split())
        v2_words = len(v2_content.split())

        return {
            "version1": version1,
            "version2": version2,
            "version1_word_count": v1_words,
            "version2_word_count": v2_words,
            "word_count_diff": v2_words - v1_words,
            "version1_preview": v1_content[:500],
            "version2_preview": v2_content[:500],
        }
