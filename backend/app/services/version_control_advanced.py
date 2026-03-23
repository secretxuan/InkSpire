"""
Advanced Version Control System

This system provides comprehensive version control for novels with
branching, merging, diff visualization, and rollback capabilities.
"""

from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import json
import difflib

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, func, desc


class ChangeType(str, Enum):
    """Types of changes"""
    CONTENT = "content"
    TITLE = "title"
    METADATA = "metadata"
    STRUCTURE = "structure"
    OUTLINE = "outline"


class VersionStatus(str, Enum):
    """Status of a version"""
    DRAFT = "draft"
    ACTIVE = "active"
    ARCHIVED = "archived"
    MERGED = "merged"
    DISCARDED = "discarded"


class DiffType(str, Enum):
    """Types of differences"""
    ADDED = "added"
    REMOVED = "removed"
    MODIFIED = "modified"
    UNCHANGED = "unchanged"


@dataclass
class VersionSnapshot:
    """Snapshot of content at a point in time"""
    id: int
    user_id: int
    novel_id: int
    chapter_number: Optional[int] = None
    version_number: int = 1
    title: str = ""
    content: str = ""
    metadata: Dict[str, Any] = field(default_factory=dict)
    parent_version_id: Optional[int] = None
    branch_name: Optional[str] = None
    status: VersionStatus = VersionStatus.DRAFT
    tags: List[str] = field(default_factory=list)
    change_reason: str = ""
    word_count: int = 0
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class VersionDiff:
    """Difference between two versions"""
    version_a_id: int
    version_b_id: int
    version_a_number: int
    version_b_number: int
    diffs: List[Dict[str, Any]] = field(default_factory=list)
    summary: Dict[str, Any] = field(default_factory=dict)
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class VersionBranch:
    """Branch for parallel development"""
    branch_id: str
    novel_id: int
    branch_name: str
    parent_version_id: int
    root_version_id: int
    created_by: int
    created_at: datetime = field(default_factory=datetime.utcnow)
    merged_into: Optional[str] = None
    is_active: bool = True


@dataclass
class MergeConflict:
    """Merge conflict between versions"""
    conflict_id: str
    branch_a_id: str
    branch_b_id: str
    chapter_number: Optional[int]
    conflict_type: str  # "content", "title", "metadata", "structure"
    conflict_description: str
    content_a: str
    content_b: str
    resolution: Optional[str] = None  # "use_a", "use_b", "merge", "manual"
    resolved_at: Optional[datetime] = None
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class VersionTag:
    """Tag for version identification"""
    id: int
    version_id: int
    tag_name: str
    tag_type: str  # "milestone", "release", "checkpoint", "custom"
    description: str = ""
    color: str = "#007bff"  # Hex color
    created_at: datetime = field(default_factory=datetime.utcnow)


class VersionSnapshotManager:
    """
    Manage version snapshots

    Features:
    - Create snapshots
    - Retrieve snapshots
    - Version numbering
    - Metadata tracking
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_snapshot(
        self,
        user_id: int,
        novel_id: int,
        chapter_number: Optional[int],
        title: str,
        content: str,
        metadata: Dict[str, Any],
        parent_version_id: Optional[int] = None,
        branch_name: Optional[str] = None,
        change_reason: str = "",
        tags: List[str] = None
    ) -> VersionSnapshot:
        """
        Create a version snapshot

        Args:
            user_id: User ID
            novel_id: Novel ID
            chapter_number: Chapter number (None for novel-level)
            title: Title
            content: Content
            metadata: Additional metadata
            parent_version_id: Parent version ID
            branch_name: Branch name if on branch
            change_reason: Reason for change
            tags: Tags to apply

        Returns:
            Created snapshot
        """
        # Calculate version number
        version_number = await self._get_next_version_number(
            novel_id, chapter_number, branch_name
        )

        return VersionSnapshot(
            id=0,  # Set by database
            user_id=user_id,
            novel_id=novel_id,
            chapter_number=chapter_number,
            version_number=version_number,
            title=title,
            content=content,
            metadata=metadata,
            parent_version_id=parent_version_id,
            branch_name=branch_name,
            status=VersionStatus.DRAFT,
            tags=tags or [],
            change_reason=change_reason,
            word_count=len(content)
        )

    async def _get_next_version_number(
        self,
        novel_id: int,
        chapter_number: Optional[int],
        branch_name: Optional[str]
    ) -> int:
        """Get next version number"""
        # In production, query database
        # For now, return incrementing number
        return 1

    async def get_snapshot(
        self,
        snapshot_id: int
    ) -> Optional[VersionSnapshot]:
        """
        Get snapshot by ID

        Args:
            snapshot_id: Snapshot ID

        Returns:
            Snapshot or None
        """
        # In production, query database
        return None

    async def get_version_history(
        self,
        novel_id: int,
        chapter_number: Optional[int] = None,
        branch_name: Optional[str] = None,
        limit: int = 50
    ) -> List[VersionSnapshot]:
        """
        Get version history

        Args:
            novel_id: Novel ID
            chapter_number: Chapter number
            branch_name: Branch name
            limit: Max results

        Returns:
            List of snapshots
        """
        # In production, query database
        return []

    async def get_latest_version(
        self,
        novel_id: int,
        chapter_number: Optional[int],
        branch_name: Optional[str] = None
    ) -> Optional[VersionSnapshot]:
        """
        Get latest version

        Args:
            novel_id: Novel ID
            chapter_number: Chapter number
            branch_name: Branch name

        Returns:
            Latest snapshot or None
        """
        history = await self.get_version_history(
            novel_id, chapter_number, branch_name, limit=1
        )
        return history[0] if history else None


class DiffEngine:
    """
    Generate and visualize differences between versions

    Features:
    - Text diffing
    - HTML diff visualization
    - Change statistics
    - Line-by-line comparison
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    def generate_diff(
        self,
        content_a: str,
        content_b: str,
        context_lines: int = 3
    ) -> List[Dict[str, Any]]:
        """
        Generate diff between two contents

        Args:
            content_a: Original content
            content_b: New content
            context_lines: Lines of context to show

        Returns:
            List of diff hunks
        """
        lines_a = content_a.splitlines(keepends=True)
        lines_b = content_b.splitlines(keepends=True)

        diff = list(difflib.unified_diff(
            lines_a,
            lines_b,
            fromfile="version_a",
            tofile="version_b",
            lineterm="",
            n=context_lines
        ))

        hunks = []
        current_hunk = []

        for line in diff:
            if line.startswith('@@'):
                if current_hunk:
                    hunks.append({
                        "header": line,
                        "lines": current_hunk.copy()
                    })
                current_hunk = []
            else:
                current_hunk.append(line)

        if current_hunk:
            hunks.append({
                "header": diff[0] if diff else "@@ -0,0 +0,0 @@",
                "lines": current_hunk
            })

        return hunks

    def generate_html_diff(
        self,
        content_a: str,
        content_b: str
    ) -> str:
        """
        Generate HTML diff visualization

        Args:
            content_a: Original content
            content_b: New content

        Returns:
            HTML formatted diff
        """
        differ = difflib.HtmlDiff(wrapcolumn=80)
        html_diff = differ.make_table(
            content_a.splitlines(),
            content_b.splitlines(),
            fromdesc="Version A",
            todesc="Version B",
            context=True,
            numlines=3
        )

        return html_diff

    def calculate_diff_stats(
        self,
        content_a: str,
        content_b: str
    ) -> Dict[str, Any]:
        """
        Calculate diff statistics

        Args:
            content_a: Original content
            content_b: New content

        Returns:
            Statistics dictionary
        """
        lines_a = content_a.splitlines()
        lines_b = content_b.splitlines()

        matcher = difflib.SequenceMatcher(None, lines_a, lines_b)

        added = 0
        removed = 0
        modified = 0
        unchanged = 0

        for tag, i1, i2, j1, j2 in matcher.get_opcodes():
            if tag == 'replace':
                added += (j2 - j1)
                removed += (i2 - i1)
                modified += max(i2 - i1, j2 - j1)
            elif tag == 'delete':
                removed += (i2 - i1)
            elif tag == 'insert':
                added += (j2 - j1)
            elif tag == 'equal':
                unchanged += (i2 - i1)

        return {
            "lines_added": added,
            "lines_removed": removed,
            "lines_modified": modified,
            "lines_unchanged": unchanged,
            "total_changes": added + removed + modified,
            "change_percentage": (added + removed + modified) / max(len(lines_a), 1) * 100
        }

    def compare_versions(
        self,
        version_a: VersionSnapshot,
        version_b: VersionSnapshot
    ) -> VersionDiff:
        """
        Compare two versions

        Args:
            version_a: First version
            version_b: Second version

        Returns:
            Version diff
        """
        # Generate content diff
        content_diffs = self.generate_diff(
            version_a.content,
            version_b.content
        )

        # Generate title diff
        title_diffs = self.generate_diff(
            version_a.title,
            version_b.title
        )

        # Calculate stats
        stats = self.calculate_diff_stats(
            version_a.content,
            version_b.content
        )

        return VersionDiff(
            version_a_id=version_a.id,
            version_b_id=version_b.id,
            version_a_number=version_a.version_number,
            version_b_number=version_b.version_number,
            diffs=[
                {"type": "content", "hunks": content_diffs},
                {"type": "title", "hunks": title_diffs}
            ],
            summary=stats
        )


class VersionBranchManager:
    """
    Manage version branches

    Features:
    - Create branches
    - List branches
    - Merge branches
    - Delete branches
    """

    def __init__(self, db: AsyncSession):
        self.db = db
        self.snapshot_manager = VersionSnapshotManager(db)

    async def create_branch(
        self,
        novel_id: int,
        branch_name: str,
        parent_version_id: int,
        created_by: int
    ) -> VersionBranch:
        """
        Create a new branch

        Args:
            novel_id: Novel ID
            branch_name: Branch name
            parent_version_id: Parent version to branch from
            created_by: User creating branch

        Returns:
            Created branch
        """
        import uuid

        # Get root version
        parent_snapshot = await self.snapshot_manager.get_snapshot(parent_version_id)

        return VersionBranch(
            branch_id=str(uuid.uuid4()),
            novel_id=novel_id,
            branch_name=branch_name,
            parent_version_id=parent_version_id,
            root_version_id=parent_snapshot.id if parent_snapshot else parent_version_id,
            created_by=created_by
        )

    async def get_branches(
        self,
        novel_id: int,
        active_only: bool = True
    ) -> List[VersionBranch]:
        """
        Get branches for novel

        Args:
            novel_id: Novel ID
            active_only: Only active branches

        Returns:
            List of branches
        """
        # In production, query database
        return []

    async def delete_branch(
        self,
        branch_id: str
    ) -> bool:
        """
        Delete a branch

        Args:
            branch_id: Branch ID

        Returns:
            True if deleted
        """
        # In production, update database
        return True


class MergeEngine:
    """
    Merge branches and resolve conflicts

    Features:
    - Automatic merging
    - Conflict detection
    - Conflict resolution
    - Merge preview
    """

    def __init__(self, db: AsyncSession):
        self.db = db
        self.diff_engine = DiffEngine(db)

    async def detect_conflicts(
        self,
        version_a: VersionSnapshot,
        version_b: VersionSnapshot,
        base_version: Optional[VersionSnapshot] = None
    ) -> List[MergeConflict]:
        """
        Detect merge conflicts

        Args:
            version_a: First version
            version_b: Second version
            base_version: Common ancestor (optional)

        Returns:
            List of conflicts
        """
        conflicts = []
        import uuid

        # Check for title conflicts
        if version_a.title != version_b.title:
            conflicts.append(MergeConflict(
                conflict_id=str(uuid.uuid4()),
                branch_a_id=f"version_{version_a.id}",
                branch_b_id=f"version_{version_b.id}",
                chapter_number=version_a.chapter_number,
                conflict_type="title",
                conflict_description="Titles differ between versions",
                content_a=version_a.title,
                content_b=version_b.title
            ))

        # Check for content conflicts
        if version_a.content != version_b.content:
            # Check if changes overlap
            stats = self.diff_engine.calculate_diff_stats(
                version_a.content,
                version_b.content
            )

            # If both have significant changes, flag as conflict
            if stats["change_percentage"] > 10:
                conflicts.append(MergeConflict(
                    conflict_id=str(uuid.uuid4()),
                    branch_a_id=f"version_{version_a.id}",
                    branch_b_id=f"version_{version_b.id}",
                    chapter_number=version_a.chapter_number,
                    conflict_type="content",
                    conflict_description="Both versions have significant content changes",
                    content_a=version_a.content,
                    content_b=version_b.content
                ))

        return conflicts

    async def merge_versions(
        self,
        version_a: VersionSnapshot,
        version_b: VersionSnapshot,
        resolutions: Dict[str, str] = None
    ) -> VersionSnapshot:
        """
        Merge two versions

        Args:
            version_a: First version
            version_b: Second version
            resolutions: Conflict resolutions

        Returns:
            Merged version
        """
        # Detect conflicts
        conflicts = await self.detect_conflicts(version_a, version_b)

        # Resolve conflicts
        merged_title = version_a.title
        merged_content = version_a.content

        for conflict in conflicts:
            resolution = resolutions.get(conflict.conflict_id) if resolutions else None

            if resolution == "use_b":
                if conflict.conflict_type == "title":
                    merged_title = conflict.content_b
                elif conflict.conflict_type == "content":
                    merged_content = conflict.content_b
            elif resolution == "merge":
                # Simple merge: concatenate with marker
                if conflict.conflict_type == "content":
                    merged_content = conflict.content_a + "\n\n[MERGED]\n\n" + conflict.content_b

        return VersionSnapshot(
            id=0,
            user_id=version_a.user_id,
            novel_id=version_a.novel_id,
            chapter_number=version_a.chapter_number,
            version_number=max(version_a.version_number, version_b.version_number) + 1,
            title=merged_title,
            content=merged_content,
            metadata=version_a.metadata,
            parent_version_id=version_a.id,
            status=VersionStatus.MERGED,
            change_reason="Merged from multiple versions",
            word_count=len(merged_content)
        )

    async def preview_merge(
        self,
        version_a: VersionSnapshot,
        version_b: VersionSnapshot
    ) -> Dict[str, Any]:
        """
        Preview merge result

        Args:
            version_a: First version
            version_b: Second version

        Returns:
            Merge preview
        """
        conflicts = await self.detect_conflicts(version_a, version_b)

        return {
            "has_conflicts": len(conflicts) > 0,
            "conflict_count": len(conflicts),
            "conflicts": [
                {
                    "type": c.conflict_type,
                    "description": c.conflict_description
                }
                for c in conflicts
            ],
            "can_auto_merge": len(conflicts) == 0
        }


class RollbackManager:
    """
    Handle rollback operations

    Features:
    - Rollback to version
    - Rollback validation
    - Rollback confirmation
    """

    def __init__(self, db: AsyncSession):
        self.db = db
        self.snapshot_manager = VersionSnapshotManager(db)

    async def rollback_to_version(
        self,
        novel_id: int,
        chapter_number: Optional[int],
        target_version_id: int,
        user_id: int,
        create_backup: bool = True
    ) -> VersionSnapshot:
        """
        Rollback to a specific version

        Args:
            novel_id: Novel ID
            chapter_number: Chapter number
            target_version_id: Target version to rollback to
            user_id: User performing rollback
            create_backup: Create backup before rollback

        Returns:
            New snapshot with rolled back content
        """
        # Get target version
        target_version = await self.snapshot_manager.get_snapshot(target_version_id)

        if not target_version:
            raise ValueError("Target version not found")

        # Create backup if requested
        if create_backup:
            current_version = await self.snapshot_manager.get_latest_version(
                novel_id, chapter_number
            )
            if current_version:
                await self.snapshot_manager.create_snapshot(
                    user_id=user_id,
                    novel_id=novel_id,
                    chapter_number=chapter_number,
                    title=current_version.title,
                    content=current_version.content,
                    metadata=current_version.metadata,
                    change_reason="Backup before rollback",
                    tags=["backup", "pre-rollback"]
                )

        # Create new snapshot with old content
        return await self.snapshot_manager.create_snapshot(
            user_id=user_id,
            novel_id=novel_id,
            chapter_number=chapter_number,
            title=target_version.title,
            content=target_version.content,
            metadata=target_version.metadata,
            parent_version_id=target_version.id,
            change_reason=f"Rollback to version {target_version.version_number}",
            tags=["rollback"]
        )

    async def validate_rollback(
        self,
        target_version_id: int
    ) -> Tuple[bool, List[str]]:
        """
        Validate rollback operation

        Args:
            target_version_id: Target version ID

        Returns:
            (is_valid, warnings)
        """
        warnings = []

        target_version = await self.snapshot_manager.get_snapshot(target_version_id)

        if not target_version:
            return False, ["Target version not found"]

        # Check if content is empty
        if not target_version.content:
            warnings.append("Target version has empty content")

        # Check age of version
        age_days = (datetime.utcnow() - target_version.created_at).days
        if age_days > 30:
            warnings.append(f"Version is {age_days} days old")

        return len(warnings) == 0, warnings


class VersionControlSystem:
    """
    Main version control orchestrator

    Features:
    - Unified interface
    - Complete workflow
    - Integration with other systems
    """

    def __init__(self, db: AsyncSession):
        self.db = db
        self.snapshot_manager = VersionSnapshotManager(db)
        self.diff_engine = DiffEngine(db)
        self.branch_manager = VersionBranchManager(db)
        self.merge_engine = MergeEngine(db)
        self.rollback_manager = RollbackManager(db)

    async def save_version(
        self,
        user_id: int,
        novel_id: int,
        chapter_number: Optional[int],
        title: str,
        content: str,
        metadata: Dict[str, Any],
        change_reason: str = "",
        tags: List[str] = None
    ) -> VersionSnapshot:
        """
        Save a new version

        Args:
            user_id: User ID
            novel_id: Novel ID
            chapter_number: Chapter number
            title: Title
            content: Content
            metadata: Metadata
            change_reason: Reason for change
            tags: Tags to apply

        Returns:
            Created snapshot
        """
        # Get parent version
        parent = await self.snapshot_manager.get_latest_version(
            novel_id, chapter_number
        )

        return await self.snapshot_manager.create_snapshot(
            user_id=user_id,
            novel_id=novel_id,
            chapter_number=chapter_number,
            title=title,
            content=content,
            metadata=metadata,
            parent_version_id=parent.id if parent else None,
            change_reason=change_reason,
            tags=tags
        )

    async def compare_versions(
        self,
        version_id_a: int,
        version_id_b: int
    ) -> Dict[str, Any]:
        """
        Compare two versions

        Args:
            version_id_a: First version ID
            version_id_b: Second version ID

        Returns:
            Comparison result
        """
        version_a = await self.snapshot_manager.get_snapshot(version_id_a)
        version_b = await self.snapshot_manager.get_snapshot(version_id_b)

        if not version_a or not version_b:
            return {"error": "One or both versions not found"}

        diff = self.diff_engine.compare_versions(version_a, version_b)

        return {
            "version_a": {
                "id": version_a.id,
                "number": version_a.version_number,
                "title": version_a.title,
                "created_at": version_a.created_at.isoformat()
            },
            "version_b": {
                "id": version_b.id,
                "number": version_b.version_number,
                "title": version_b.title,
                "created_at": version_b.created_at.isoformat()
            },
            "diffs": diff.diffs,
            "summary": diff.summary,
            "html_diff": self.diff_engine.generate_html_diff(
                version_a.content,
                version_b.content
            )
        }

    async def get_version_timeline(
        self,
        novel_id: int,
        chapter_number: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        """
        Get version timeline

        Args:
            novel_id: Novel ID
            chapter_number: Chapter number

        Returns:
            Timeline of versions
        """
        snapshots = await self.snapshot_manager.get_version_history(
            novel_id, chapter_number, limit=50
        )

        return [
            {
                "id": s.id,
                "version": s.version_number,
                "title": s.title,
                "status": s.status,
                "branch": s.branch_name,
                "change_reason": s.change_reason,
                "word_count": s.word_count,
                "created_at": s.created_at.isoformat(),
                "tags": s.tags
            }
            for s in snapshots
        ]

    async def rollback(
        self,
        novel_id: int,
        chapter_number: Optional[int],
        target_version_id: int,
        user_id: int,
        create_backup: bool = True
    ) -> Dict[str, Any]:
        """
        Rollback to a version

        Args:
            novel_id: Novel ID
            chapter_number: Chapter number
            target_version_id: Target version ID
            user_id: User ID
            create_backup: Create backup before rollback

        Returns:
            Rollback result
        """
        # Validate rollback
        is_valid, warnings = await self.rollback_manager.validate_rollback(
            target_version_id
        )

        if not is_valid:
            return {
                "success": False,
                "errors": warnings
            }

        # Perform rollback
        new_version = await self.rollback_manager.rollback_to_version(
            novel_id=novel_id,
            chapter_number=chapter_number,
            target_version_id=target_version_id,
            user_id=user_id,
            create_backup=create_backup
        )

        return {
            "success": True,
            "new_version": {
                "id": new_version.id,
                "number": new_version.version_number,
                "title": new_version.title
            },
            "warnings": warnings
        }

    async def create_branch(
        self,
        novel_id: int,
        branch_name: str,
        from_version_id: int,
        user_id: int
    ) -> VersionBranch:
        """
        Create a new branch

        Args:
            novel_id: Novel ID
            branch_name: Branch name
            from_version_id: Version to branch from
            user_id: User creating branch

        Returns:
            Created branch
        """
        return await self.branch_manager.create_branch(
            novel_id=novel_id,
            branch_name=branch_name,
            parent_version_id=from_version_id,
            created_by=user_id
        )

    async def merge_branches(
        self,
        branch_a_id: str,
        branch_b_id: str,
        resolutions: Dict[str, str] = None
    ) -> Dict[str, Any]:
        """
        Merge two branches

        Args:
            branch_a_id: First branch ID
            branch_b_id: Second branch ID
            resolutions: Conflict resolutions

        Returns:
            Merge result
        """
        # Get latest versions from each branch
        version_a = await self.snapshot_manager.get_latest_version(
            novel_id=0,  # Will be determined from branch
            chapter_number=None
        )
        version_b = await self.snapshot_manager.get_latest_version(
            novel_id=0,
            chapter_number=None
        )

        # Preview merge
        preview = await self.merge_engine.preview_merge(
            version_a, version_b
        )

        if preview["has_conflicts"] and not resolutions:
            return {
                "success": False,
                "preview": preview,
                "message": "Merge conflicts detected, resolutions required"
            }

        # Perform merge
        merged = await self.merge_engine.merge_versions(
            version_a, version_b, resolutions
        )

        return {
            "success": True,
            "merged_version": {
                "id": merged.id,
                "number": merged.version_number,
                "title": merged.title
            }
        }
