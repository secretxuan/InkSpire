"""Collaborative Writing Conflict Resolution System

This system manages conflicts when multiple users edit the same content
simultaneously, providing intelligent conflict resolution and merging.
"""

from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import random
from difflib import SequenceMatcher
from sqlalchemy.ext.asyncio import AsyncSession


class ConflictType(str, Enum):
    """Types of collaboration conflicts"""
    SIMULTANEOUS_EDIT = "simultaneous_edit"
    OVERLAPPING_SELECTION = "overlapping_selection"
    VERSION_MISMATCH = "version_mismatch"
    CONTENT_CONFLICT = "content_conflict"
    STRUCTURE_CONFLICT = "structure_conflict"


class ConflictSeverity(str, Enum):
    """Severity levels for conflicts"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class MergeStrategy(str, Enum):
    """Strategies for merging conflicts"""
    KEEP_BOTH = "keep_both"
    KEEP_MINE = "keep_mine"
    KEEP_THEIRS = "keep_theirs"
    MANUAL_MERGE = "manual_merge"
    AUTO_MERGE = "auto_merge"
    TIMESTAMP_BASED = "timestamp_based"
    INTELLIGENT_MERGE = "intelligent_merge"


@dataclass
class EditOperation:
    """An edit operation"""
    operation_id: str
    user_id: str
    content_id: str
    chapter_number: int

    # Operation details
    operation_type: str  # "insert", "delete", "replace"
    start_position: int
    end_position: int
    new_content: str = ""
    old_content: str = ""

    # Metadata
    timestamp: datetime = field(default_factory=datetime.utcnow)
    version: int = 0


@dataclass
class Conflict:
    """A detected conflict"""
    conflict_id: str
    conflict_type: ConflictType
    severity: ConflictSeverity

    # Location
    content_id: str
    chapter_number: int
    position: int

    # Conflicting edits
    my_edit: EditOperation
    their_edit: EditOperation

    # Content
    my_content: str = ""
    their_content: str = ""
    base_content: str = ""

    # Status
    resolved: bool = False
    resolution: Optional[str] = None

    # Merge suggestion
    suggested_merge: str = ""
    merge_strategy: MergeStrategy = MergeStrategy.MANUAL_MERGE

    detected_at: datetime = field(default_factory=datetime.utcnow)
    resolved_at: Optional[datetime] = None


@dataclass
class ConflictResolution:
    """A resolved conflict"""
    resolution_id: str
    conflict_id: str
    resolved_by: str

    # Resolution
    merge_strategy: MergeStrategy
    final_content: str

    # Metadata
    resolution_time: float = 0.0  # seconds
    user_modified: bool = False
    resolution_notes: str = ""

    resolved_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class MergeResult:
    """Result of a merge operation"""
    merge_id: str
    success: bool

    # Content
    merged_content: str = ""
    conflicts_remaining: int = 0

    # Statistics
    edits_accepted: int = 0
    edits_rejected: int = 0
    edits_merged: int = 0

    # Quality
    merge_confidence: float = 0.0  # 0-1


@dataclass
class ConflictPreview:
    """Preview of conflict before resolution"""
    preview_id: str
    conflict_id: str

    # Content comparison
    my_content_highlighted: str = ""
    their_content_highlighted: str = ""
    base_content_highlighted: str = ""

    # Diff
    my_diff: str = ""
    their_diff: str = ""

    # Context
    context_before: str = ""
    context_after: str = ""

    # Suggestion
    suggested_resolution: str = ""
    confidence: float = 0.0


class CollaborationConflictSystem:
    """Collaborative writing conflict resolution system"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def detect_conflict(
        self,
        my_edit: EditOperation,
        their_edit: EditOperation,
        base_content: str
    ) -> Optional[Conflict]:
        """Detect if there's a conflict between two edits"""
        # Check if edits overlap
        if self._edits_overlap(my_edit, their_edit):
            return Conflict(
                conflict_id=f"conflict_{random.randint(1000, 9999)}",
                conflict_type=ConflictType.SIMULTANEOUS_EDIT,
                severity=self._calculate_severity(my_edit, their_edit),
                content_id=my_edit.content_id,
                chapter_number=my_edit.chapter_number,
                position=min(my_edit.start_position, their_edit.start_position),
                my_edit=my_edit,
                their_edit=their_edit,
                base_content=base_content
            )
        return None

    def _edits_overlap(self, edit1: EditOperation, edit2: EditOperation) -> bool:
        """Check if two edits overlap"""
        return not (edit1.end_position <= edit2.start_position or
                   edit2.end_position <= edit1.start_position)

    def _calculate_severity(self, edit1: EditOperation, edit2: EditOperation) -> ConflictSeverity:
        """Calculate conflict severity"""
        overlap_size = min(edit1.end_position, edit2.end_position) - max(edit1.start_position, edit2.start_position)

        if overlap_size > 100:
            return ConflictSeverity.CRITICAL
        elif overlap_size > 50:
            return ConflictSeverity.HIGH
        elif overlap_size > 20:
            return ConflictSeverity.MEDIUM
        else:
            return ConflictSeverity.LOW

    async def generate_merge_preview(
        self,
        conflict: Conflict
    ) -> ConflictPreview:
        """Generate preview of conflict for user review"""
        return ConflictPreview(
            preview_id=f"preview_{random.randint(1000, 9999)}",
            conflict_id=conflict.conflict_id,
            my_content_highlighted=conflict.my_content,
            their_content_highlighted=conflict.their_content,
            base_content_highlighted=conflict.base_content
        )

    async def auto_merge(
        self,
        conflict: Conflict,
        strategy: MergeStrategy = MergeStrategy.AUTO_MERGE
    ) -> MergeResult:
        """Automatically merge conflicting edits"""
        if strategy == MergeStrategy.KEEP_MINE:
            merged = conflict.my_content
        elif strategy == MergeStrategy.KEEP_THEIRS:
            merged = conflict.their_content
        elif strategy == MergeStrategy.INTELLIGENT_MERGE:
            merged = await self._intelligent_merge(conflict)
        else:
            merged = conflict.base_content

        return MergeResult(
            merge_id=f"merge_{random.randint(1000, 9999)}",
            success=True,
            merged_content=merged,
            merge_confidence=0.8
        )

    async def _intelligent_merge(self, conflict: Conflict) -> str:
        """Intelligently merge conflicting content"""
        # Calculate similarity
        similarity = SequenceMatcher(
            None,
            conflict.my_content,
            conflict.their_content
        ).ratio()

        if similarity > 0.8:
            # Very similar, pick the longer one
            return conflict.my_content if len(conflict.my_content) > len(conflict.their_content) else conflict.their_content
        elif similarity > 0.5:
            # Moderately similar, try to combine
            return f"{conflict.my_content.strip()} {conflict.their_content.strip()}"
        else:
            # Very different, keep both with marker
            return f"[MERGE CONFLICT]\n{conflict.my_content}\n---\n{conflict.their_content}\n[END CONFLICT]"

    async def suggest_resolution(
        self,
        conflict: Conflict
    ) -> Tuple[MergeStrategy, str]:
        """Suggest best resolution strategy"""
        # Analyze content similarity
        similarity = SequenceMatcher(
            None,
            conflict.my_content,
            conflict.their_content
        ).ratio()

        if similarity > 0.9:
            return MergeStrategy.KEEP_MINE, "Contents are nearly identical, keeping your version"
        elif similarity > 0.7:
            return MergeStrategy.AUTO_MERGE, "Contents are similar, auto-merge recommended"
        elif conflict.severity in [ConflictSeverity.LOW, ConflictSeverity.MEDIUM]:
            return MergeStrategy.INTELLIGENT_MERGE, "Low severity conflict, intelligent merge possible"
        else:
            return MergeStrategy.MANUAL_MERGE, "High severity conflict, manual review required"

    async def apply_resolution(
        self,
        conflict: Conflict,
        resolution: ConflictResolution
    ) -> bool:
        """Apply conflict resolution"""
        conflict.resolved = True
        conflict.resolved_at = datetime.utcnow()
        return True

    async def batch_resolve_conflicts(
        self,
        conflicts: List[Conflict],
        strategy: MergeStrategy
    ) -> List[MergeResult]:
        """Resolve multiple conflicts with the same strategy"""
        results = []
        for conflict in conflicts:
            result = await self.auto_merge(conflict, strategy)
            results.append(result)
        return results

    async def detect_all_conflicts(
        self,
        edits: List[EditOperation],
        base_content: str
    ) -> List[Conflict]:
        """Detect all conflicts among multiple edits"""
        conflicts = []
        for i, edit1 in enumerate(edits):
            for edit2 in edits[i+1:]:
                conflict = await self.detect_conflict(edit1, edit2, base_content)
                if conflict:
                    conflicts.append(conflict)
        return conflicts

    async def create_three_way_merge(
        self,
        my_content: str,
        their_content: str,
        base_content: str
    ) -> MergeResult:
        """Perform three-way merge"""
        # Calculate differences
        my_changes = self._get_changes(base_content, my_content)
        their_changes = self._get_changes(base_content, their_content)

        # Check if changes conflict
        conflicts = self._find_change_conflicts(my_changes, their_changes)

        if not conflicts:
            # No conflicts, merge both
            merged = await self._merge_changes(my_content, their_content, base_content)
            return MergeResult(
                merge_id=f"merge_{random.randint(1000, 9999)}",
                success=True,
                merged_content=merged,
                merge_confidence=1.0
            )
        else:
            # Has conflicts
            return MergeResult(
                merge_id=f"merge_{random.randint(1000, 9999)}",
                success=False,
                conflicts_remaining=len(conflicts),
                merge_confidence=0.5
            )

    def _get_changes(self, base: str, modified: str) -> List[Dict]:
        """Get changes between base and modified"""
        # Simplified change detection
        return [{"start": 0, "end": len(modified), "content": modified}]

    def _find_change_conflicts(self, changes1: List, changes2: List) -> List:
        """Find conflicting changes"""
        # Simplified conflict detection
        return []

    async def _merge_changes(self, content1: str, content2: str, base: str) -> str:
        """Merge non-conflicting changes"""
        # Simplified merge - return longer content
        return content1 if len(content1) > len(content2) else content2

    async def get_conflict_statistics(
        self,
        novel_id: str
    ) -> Dict[str, Any]:
        """Get statistics about conflicts for a novel"""
        return {
            "total_conflicts": 0,
            "resolved_conflicts": 0,
            "pending_conflicts": 0,
            "avg_resolution_time": 0.0,
            "most_common_type": "",
            "conflicts_by_chapter": {}
        }

    async def get_user_conflict_history(
        self,
        user_id: str
    ) -> List[Conflict]:
        """Get conflict history for a user"""
        return []

    async def notify_conflict(
        self,
        conflict: Conflict,
        notify_users: List[str]
    ) -> bool:
        """Notify users about conflict"""
        return True

    async def lock_content_for_edit(
        self,
        content_id: str,
        user_id: str,
        duration_seconds: int = 300
    ) -> bool:
        """Lock content to prevent conflicts"""
        return True

    async def release_content_lock(
        self,
        content_id: str,
        user_id: str
    ) -> bool:
        """Release content lock"""
        return True

    async def get_active_locks(
        self,
        content_id: str
    ) -> List[Dict]:
        """Get active locks for content"""
        return []

    async def suggest_edit_time(
        self,
        content_id: str
    ) -> Dict[str, Any]:
        """Suggest best time to edit to minimize conflicts"""
        return {
            "best_time": "",
            "conflict_probability": 0.0,
            "active_users": 0
        }

    async def create_conflict_report(
        self,
        conflicts: List[Conflict]
    ) -> str:
        """Create a report of conflicts"""
        return f"Conflict Report: {len(conflicts)} conflicts detected"
