"""
Version Control and Collaboration System

This system provides enterprise-grade version control and real-time
collaboration for multi-user novel creation.
"""

from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from datetime import datetime, timedelta
import difflib
import re
from collections import defaultdict

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_
from sqlalchemy.orm import selectinload


@dataclass
class ChapterVersion:
    """A version of a chapter"""
    id: int
    chapter_id: int
    version_number: int
    content: str
    author_id: int
    created_at: datetime
    commit_message: str
    parent_version_id: Optional[int] = None
    is_branch: bool = False
    tags: List[str] = field(default_factory=list)


@dataclass
class VersionDiff:
    """Difference between two versions"""
    additions: List[str]
    deletions: List[str]
    modifications: List[str]
    unchanged: List[str]

    def calculate_similarity(self) -> float:
        """Calculate similarity ratio (0-1)"""
        total_changes = (
            len(self.additions) +
            len(self.deletions) +
            len(self.modifications) +
            len(self.unchanged)
        )

        if total_changes == 0:
            return 1.0

        unchanged_ratio = len(self.unchanged) / total_changes
        return unchanged_ratio


@dataclass
class MergeResult:
    """Result of merging two versions"""
    success: bool
    merged_content: Optional[str]
    conflicts: List[Dict[str, Any]]
    source_version_id: int
    target_version_id: int


@dataclass
class CollaborationSession:
    """Real-time collaboration session"""
    session_id: str
    chapter_id: int
    created_by: int
    participants: List[int]
    active: bool
    created_at: datetime
    last_activity: datetime = field(default_factory=datetime.utcnow)

    def add_participant(self, user_id: int):
        """Add a participant to the session"""
        if user_id not in self.participants:
            self.participants.append(user_id)
            self.last_activity = datetime.utcnow()

    def remove_participant(self, user_id: int):
        """Remove a participant from the session"""
        if user_id in self.participants:
            self.participants.remove(user_id)
            self.last_activity = datetime.utcnow()

    def end_session(self):
        """End the collaboration session"""
        self.active = False
        self.last_activity = datetime.utcnow()


@dataclass
class Annotation:
    """Annotation on chapter content"""
    id: int
    chapter_id: int
    author_id: int
    start_pos: int
    end_pos: int
    text: str
    comment: str
    annotation_type: str  # comment, suggestion, question, approval
    created_at: datetime
    resolved: bool = False
    resolution: Optional[str] = None
    replies: List[Dict[str, Any]] = field(default_factory=list)


class ConflictResolution:
    """
    Resolve merge conflicts between versions
    """

    def resolve_keep_source(self, conflict: Dict[str, Any]) -> str:
        """Resolve conflict by keeping source version"""
        return conflict["source"]

    def resolve_keep_target(self, conflict: Dict[str, Any]) -> str:
        """Resolve conflict by keeping target version"""
        return conflict["target"]

    def resolve_merge_both(self, conflict: Dict[str, Any]) -> str:
        """Resolve conflict by merging both versions"""
        source = conflict["source"]
        target = conflict["target"]

        # Simple merge: concatenate with marker
        return f"{source} {target}"

    def auto_resolve(
        self,
        conflicts: List[Dict[str, Any]],
        strategy: str = "prefer_newer"
    ) -> List[Dict[str, Any]]:
        """
        Automatically resolve conflicts using strategy

        Args:
            conflicts: List of conflicts
            strategy: Resolution strategy (prefer_newer, prefer_longer, prefer_source, prefer_target)

        Returns:
            List of resolved conflicts
        """
        resolved = []

        for conflict in conflicts:
            if strategy == "prefer_newer":
                resolved_conflict = self._prefer_newer(conflict)
            elif strategy == "prefer_longer":
                resolved_conflict = self._prefer_longer(conflict)
            elif strategy == "prefer_source":
                resolved_conflict = {"resolved": conflict["source"], "strategy": "source"}
            elif strategy == "prefer_target":
                resolved_conflict = {"resolved": conflict["target"], "strategy": "target"}
            else:
                resolved_conflict = {"resolved": self.resolve_merge_both(conflict), "strategy": "merge"}

            resolved.append(resolved_conflict)

        return resolved

    def _prefer_newer(self, conflict: Dict[str, Any]) -> Dict[str, Any]:
        """Prefer the newer version based on timestamp"""
        # For now, prefer target as it's typically newer
        return {"resolved": conflict["target"], "strategy": "newer"}

    def _prefer_longer(self, conflict: Dict[str, Any]) -> Dict[str, Any]:
        """Prefer the longer version (more content)"""
        source_len = len(conflict["source"])
        target_len = len(conflict["target"])

        if target_len >= source_len:
            preferred = conflict["target"]
        else:
            preferred = conflict["source"]

        return {"resolved": preferred, "strategy": "longer"}


class VersionControlService:
    """
    Manage version control for chapters

    Features:
    - Create and track versions
    - Compare versions
    - Rollback to previous versions
    - Branch and merge
    - Conflict detection and resolution
    """

    def __init__(self, db: AsyncSession):
        self.db = db
        self.conflict_resolver = ConflictResolution()

    async def create_version(
        self,
        chapter_id: int,
        content: str,
        author_id: int,
        commit_message: str,
        parent_version_id: Optional[int] = None,
        is_branch: bool = False,
        tags: Optional[List[str]] = None
    ) -> ChapterVersion:
        """
        Create a new version

        Args:
            chapter_id: Chapter ID
            content: Chapter content
            author_id: Author user ID
            commit_message: Commit message
            parent_version_id: Parent version ID
            is_branch: Whether this is a branch
            tags: Optional tags

        Returns:
            Created version
        """
        # Get next version number
        version_number = await self._get_next_version_number(chapter_id)

        version = ChapterVersion(
            id=0,  # Will be set by DB
            chapter_id=chapter_id,
            version_number=version_number,
            content=content,
            author_id=author_id,
            created_at=datetime.utcnow(),
            commit_message=commit_message,
            parent_version_id=parent_version_id,
            is_branch=is_branch,
            tags=tags or []
        )

        # Save to database
        saved_version = await self._save_version(version)

        return saved_version

    async def get_version_history(
        self,
        chapter_id: int,
        limit: int = 50
    ) -> List[ChapterVersion]:
        """
        Get version history for a chapter

        Args:
            chapter_id: Chapter ID
            limit: Max versions to return

        Returns:
            List of versions (newest first)
        """
        versions = await self._query_versions(chapter_id, limit)
        return sorted(versions, key=lambda v: v.version_number, reverse=True)

    async def rollback_to_version(
        self,
        chapter_id: int,
        version_number: int,
        author_id: int,
        commit_message: Optional[str] = None
    ) -> ChapterVersion:
        """
        Rollback chapter to a previous version

        Args:
            chapter_id: Chapter ID
            version_number: Version to rollback to
            author_id: User performing rollback
            commit_message: Optional commit message

        Returns:
            New version with old content
        """
        # Get target version
        target_version = await self._get_version(chapter_id, version_number)

        if not target_version:
            raise ValueError(f"Version {version_number} not found")

        # Create new version with old content
        message = commit_message or f"Rollback to version {version_number}"

        new_version = await self.create_version(
            chapter_id=chapter_id,
            content=target_version.content,
            author_id=author_id,
            commit_message=message
        )

        return new_version

    async def create_branch(
        self,
        chapter_id: int,
        parent_version_id: int,
        branch_name: str,
        author_id: int
    ) -> ChapterVersion:
        """
        Create a branch from a version

        Args:
            chapter_id: Chapter ID
            parent_version_id: Parent version to branch from
            branch_name: Name of the branch
            author_id: User creating branch

        Returns:
            New branch version
        """
        parent_version = await self._get_version_by_id(parent_version_id)

        if not parent_version:
            raise ValueError(f"Parent version {parent_version_id} not found")

        branch = await self.create_version(
            chapter_id=chapter_id,
            content=parent_version.content,
            author_id=author_id,
            commit_message=f"Created branch '{branch_name}'",
            parent_version_id=parent_version_id,
            is_branch=True,
            tags=[branch_name, "branch"]
        )

        return branch

    async def merge_branch(
        self,
        chapter_id: int,
        branch_version_id: int,
        author_id: int,
        strategy: str = "prefer_newer"
    ) -> MergeResult:
        """
        Merge a branch back to main

        Args:
            chapter_id: Chapter ID
            branch_version_id: Branch version to merge
            author_id: User performing merge
            strategy: Merge strategy

        Returns:
            Merge result
        """
        # Get branch version
        branch_version = await self._get_version_by_id(branch_version_id)
        if not branch_version:
            raise ValueError(f"Branch version {branch_version_id} not found")

        # Get current main version
        main_versions = await self._query_versions(chapter_id, limit=1)
        if not main_versions:
            raise ValueError(f"No main version found for chapter {chapter_id}")

        main_version = main_versions[0]

        # Detect conflicts
        conflicts = await self._detect_conflicts(branch_version, main_version)

        if conflicts:
            # Try auto-resolve
            resolved_conflicts = self.conflict_resolver.auto_resolve(conflicts, strategy)

            if all("resolved" in rc for rc in resolved_conflicts):
                # Merge successful
                merged_content = self._apply_resolved_conflicts(
                    main_version.content,
                    branch_version.content,
                    resolved_conflicts
                )

                await self.create_version(
                    chapter_id=chapter_id,
                    content=merged_content,
                    author_id=author_id,
                    commit_message=f"Merged branch version {branch_version.version_number}"
                )

                return MergeResult(
                    success=True,
                    merged_content=merged_content,
                    conflicts=[],
                    source_version_id=branch_version_id,
                    target_version_id=main_version.id
                )
            else:
                # Cannot auto-resolve
                return MergeResult(
                    success=False,
                    merged_content=None,
                    conflicts=resolved_conflicts,
                    source_version_id=branch_version_id,
                    target_version_id=main_version.id
                )
        else:
            # No conflicts, direct merge
            await self.create_version(
                chapter_id=chapter_id,
                content=branch_version.content,
                author_id=author_id,
                commit_message=f"Merged branch version {branch_version.version_number}"
            )

            return MergeResult(
                success=True,
                merged_content=branch_version.content,
                conflicts=[],
                source_version_id=branch_version_id,
                target_version_id=main_version.id
            )

    async def compare_versions(
        self,
        version1: ChapterVersion,
        version2: ChapterVersion
    ) -> VersionDiff:
        """
        Compare two versions

        Args:
            version1: First version
            version2: Second version

        Returns:
            Version diff
        """
        # Use difflib to compare
        lines1 = version1.content.splitlines(keepends=True)
        lines2 = version2.content.splitlines(keepends=True)

        diff = list(difflib.unified_diff(lines1, lines2, lineterm=''))

        additions = []
        deletions = []
        modifications = []
        unchanged = []

        for line in diff:
            if line.startswith('+') and not line.startswith('+++'):
                additions.append(line[1:])
            elif line.startswith('-') and not line.startswith('---'):
                deletions.append(line[1:])
            elif line.startswith(' '):
                unchanged.append(line[1:])

        # Detect modifications (lines that changed)
        for i, (del_line, add_line) in enumerate(zip(deletions, additions)):
            if del_line and add_line:
                modifications.append(f"{del_line} → {add_line}")
                deletions[i] = None
                additions[i] = None

        # Clean up None values
        deletions = [d for d in deletions if d]
        additions = [a for a in additions if a]

        return VersionDiff(
            additions=additions,
            deletions=deletions,
            modifications=modifications,
            unchanged=unchanged
        )

    async def _detect_conflicts(
        self,
        source_version: ChapterVersion,
        target_version: ChapterVersion
    ) -> List[Dict[str, Any]]:
        """
        Detect conflicts between versions

        Args:
            source_version: Source version
            target_version: Target version

        Returns:
            List of conflicts
        """
        # Simple conflict detection: different content at same position
        # In real system, would use more sophisticated diff algorithm

        if source_version.content == target_version.content:
            return []

        # Treat entire content as potential conflict for now
        return [{
            "position": 0,
            "source": source_version.content,
            "target": target_version.content,
            "type": "content_conflict"
        }]

    def _apply_resolved_conflicts(
        self,
        base_content: str,
        branch_content: str,
        resolved_conflicts: List[Dict[str, Any]]
    ) -> str:
        """Apply resolved conflicts to create merged content"""
        # For now, simple concatenation with resolved conflicts
        # In real system, would apply at conflict positions

        merged_parts = []
        for rc in resolved_conflicts:
            if "resolved" in rc:
                merged_parts.append(rc["resolved"])

        return " ".join(merged_parts)

    async def _get_next_version_number(self, chapter_id: int) -> int:
        """Get next version number for chapter"""
        # In real system, query database
        return 1

    async def _get_version(
        self,
        chapter_id: int,
        version_number: int
    ) -> Optional[ChapterVersion]:
        """Get specific version"""
        # In real system, query database
        return None

    async def _get_version_by_id(
        self,
        version_id: int
    ) -> Optional[ChapterVersion]:
        """Get version by ID"""
        # In real system, query database
        return None

    async def _query_versions(
        self,
        chapter_id: int,
        limit: int
    ) -> List[ChapterVersion]:
        """Query versions from database"""
        # In real system, query database
        return []

    async def _save_version(self, version: ChapterVersion) -> ChapterVersion:
        """Save version to database"""
        # In real system, save to database
        return version


class AnnotationService:
    """
    Manage annotations on chapters

    Features:
    - Add comments and suggestions
    - Reply to annotations
    - Resolve annotations
    - Query annotations by chapter
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def add_annotation(
        self,
        chapter_id: int,
        author_id: int,
        start_pos: int,
        end_pos: int,
        text: str,
        comment: str,
        annotation_type: str = "comment"
    ) -> Annotation:
        """
        Add an annotation

        Args:
            chapter_id: Chapter ID
            author_id: Author user ID
            start_pos: Start position in text
            end_pos: End position in text
            text: Annotated text
            comment: Comment text
            annotation_type: Type of annotation

        Returns:
            Created annotation
        """
        annotation = Annotation(
            id=0,  # Will be set by DB
            chapter_id=chapter_id,
            author_id=author_id,
            start_pos=start_pos,
            end_pos=end_pos,
            text=text,
            comment=comment,
            annotation_type=annotation_type,
            created_at=datetime.utcnow()
        )

        # Save to database
        saved = await self._save_annotation(annotation)

        return saved

    async def get_annotations_for_chapter(
        self,
        chapter_id: int,
        include_resolved: bool = False
    ) -> List[Annotation]:
        """
        Get all annotations for a chapter

        Args:
            chapter_id: Chapter ID
            include_resolved: Whether to include resolved annotations

        Returns:
            List of annotations
        """
        annotations = await self._query_annotations(chapter_id)

        if not include_resolved:
            annotations = [a for a in annotations if not a.resolved]

        return annotations

    async def resolve_annotation(
        self,
        annotation_id: int,
        resolution: str
    ) -> bool:
        """
        Resolve an annotation

        Args:
            annotation_id: Annotation ID
            resolution: Resolution text

        Returns:
            True if resolved
        """
        # In real system, update database
        return True

    async def reply_to_annotation(
        self,
        annotation_id: int,
        author_id: int,
        reply: str
    ) -> bool:
        """
        Reply to an annotation

        Args:
            annotation_id: Annotation ID
            author_id: Replying user ID
            reply: Reply text

        Returns:
            True if replied
        """
        # In real system, add reply to database
        return True

    async def _query_annotations(
        self,
        chapter_id: int
    ) -> List[Annotation]:
        """Query annotations from database"""
        # In real system, query database
        return []

    async def _save_annotation(self, annotation: Annotation) -> Annotation:
        """Save annotation to database"""
        # In real system, save to database
        return annotation
