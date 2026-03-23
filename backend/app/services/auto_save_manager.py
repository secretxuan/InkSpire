"""
Auto-save and Recovery System

This module provides automatic saving and recovery functionality
to prevent data loss from crashes, disconnections, or user errors.

Key features:
- Automatic periodic saving
- Manual save with version tracking
- Draft recovery after crashes
- Save conflict resolution
- Save status indicators
- Multiple device synchronization
- Undo/redo support
- Save point management

Round 180: 自动保存恢复系统
"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
import logging
import json

logger = logging.getLogger(__name__)


class SaveStatus(str, Enum):
    """Status of auto-save"""
    IDLE = "idle"  # No pending changes
    SAVING = "saving"  # Currently saving
    SAVED = "saved"  # Successfully saved
    ERROR = "error"  # Save failed
    CONFLICT = "conflict"  # Save conflict detected


class SaveType(str, Enum):
    """Type of save operation"""
    AUTO = "auto"  # Automatic periodic save
    MANUAL = "manual"  # User-initiated save
    RECOVERY = "recovery"  # Recovery save
    SYNC = "sync"  # Cross-device sync


@dataclass
class SavePoint:
    """A save point (snapshot of content)"""
    save_id: str
    content: str
    timestamp: datetime
    save_type: SaveType
    user_id: int
    novel_id: int
    chapter_number: Optional[int] = None

    # Metadata
    word_count: int = 0
    cursor_position: int = 0
    selection_start: int = 0
    selection_end: int = 0

    # Change tracking
    changes_since_last_save: int = 0
    is_automatic: bool = True


@dataclass
class SaveConflict:
    """Information about a save conflict"""
    conflict_id: str
    local_save: SavePoint
    remote_save: SavePoint
    detected_at: datetime
    resolved: bool = False
    resolution: Optional[str] = None  # "local", "remote", "merge"


@dataclass
class DraftRecovery:
    """Draft recovery information"""
    recovery_id: str
    user_id: int
    draft_type: str  # "novel", "chapter", "outline"
    draft_id: int
    content: str
    metadata: Dict[str, Any]
    created_at: datetime
    recovered: bool = False
    recovered_at: Optional[datetime] = None


class AutoSaveManager:
    """
    Auto-save and recovery manager

    Provides automatic saving, draft recovery, and conflict resolution.
    """

    def __init__(self, auto_save_interval: int = 30):
        """
        Initialize AutoSaveManager

        Args:
            auto_save_interval: Seconds between auto-saves (default: 30)
        """
        self.auto_save_interval = auto_save_interval
        self.save_points: Dict[str, SavePoint] = {}
        self.save_status: Dict[str, SaveStatus] = {}
        self.pending_saves: Dict[str, SavePoint] = {}
        self.conflicts: List[SaveConflict] = []
        self.recoverable_drafts: Dict[str, DraftRecovery] = {}

    def create_save_point(
        self,
        content: str,
        user_id: int,
        novel_id: int,
        chapter_number: Optional[int] = None,
        save_type: SaveType = SaveType.AUTO,
        cursor_position: int = 0,
        selection_start: int = 0,
        selection_end: int = 0,
        changes_since_last: int = 0
    ) -> SavePoint:
        """
        Create a new save point

        Args:
            content: Content to save
            user_id: User ID
            novel_id: Novel ID
            chapter_number: Chapter number (if applicable)
            save_type: Type of save
            cursor_position: Cursor position in content
            selection_start: Selection start position
            selection_end: Selection end position
            changes_since_last: Number of changes since last save

        Returns:
            Created SavePoint
        """
        import uuid
        save_id = str(uuid.uuid4())

        save_key = self._get_save_key(novel_id, chapter_number)

        save_point = SavePoint(
            save_id=save_id,
            content=content,
            timestamp=datetime.now(),
            save_type=save_type,
            user_id=user_id,
            novel_id=novel_id,
            chapter_number=chapter_number,
            word_count=len(content.split()),
            cursor_position=cursor_position,
            selection_start=selection_start,
            selection_end=selection_end,
            changes_since_last_save=changes_since_last,
            is_automatic=(save_type == SaveType.AUTO)
        )

        self.save_points[save_id] = save_point
        self.save_status[save_key] = SaveStatus.SAVED

        logger.info(f"Created save point {save_id} for novel {novel_id}")
        return save_point

    def get_latest_save(
        self,
        novel_id: int,
        chapter_number: Optional[int] = None
    ) -> Optional[SavePoint]:
        """
        Get the most recent save point

        Args:
            novel_id: Novel ID
            chapter_number: Chapter number (optional)

        Returns:
            Latest SavePoint or None
        """
        save_key = self._get_save_key(novel_id, chapter_number)

        # Filter save points by key
        matching_saves = [
            sp for sp in self.save_points.values()
            if sp.novel_id == novel_id
            and (chapter_number is None or sp.chapter_number == chapter_number)
        ]

        if not matching_saves:
            return None

        # Return most recent
        return max(matching_saves, key=lambda sp: sp.timestamp)

    def get_save_history(
        self,
        novel_id: int,
        chapter_number: Optional[int] = None,
        limit: int = 10
    ) -> List[SavePoint]:
        """
        Get save history

        Args:
            novel_id: Novel ID
            chapter_number: Chapter number (optional)
            limit: Maximum number of saves to return

        Returns:
            List of SavePoint, sorted by timestamp descending
        """
        matching_saves = [
            sp for sp in self.save_points.values()
            if sp.novel_id == novel_id
            and (chapter_number is None or sp.chapter_number == chapter_number)
        ]

        # Sort by timestamp descending
        matching_saves.sort(key=lambda sp: sp.timestamp, reverse=True)

        return matching_saves[:limit]

    def restore_save_point(self, save_id: str) -> Optional[SavePoint]:
        """
        Restore a save point

        Args:
            save_id: Save point ID

        Returns:
            Restored SavePoint or None
        """
        return self.save_points.get(save_id)

    def create_recovery_draft(
        self,
        user_id: int,
        draft_type: str,
        draft_id: int,
        content: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> DraftRecovery:
        """
        Create a recovery draft (for crash recovery)

        Args:
            user_id: User ID
            draft_type: Type of draft ("novel", "chapter", "outline")
            draft_id: Draft ID
            content: Draft content
            metadata: Additional metadata

        Returns:
            Created DraftRecovery
        """
        import uuid
        recovery_id = str(uuid.uuid4())

        recovery = DraftRecovery(
            recovery_id=recovery_id,
            user_id=user_id,
            draft_type=draft_type,
            draft_id=draft_id,
            content=content,
            metadata=metadata or {},
            created_at=datetime.now()
        )

        self.recoverable_drafts[recovery_id] = recovery

        logger.info(f"Created recovery draft {recovery_id} for user {user_id}")
        return recovery

    def get_recoverable_drafts(
        self,
        user_id: int,
        draft_type: Optional[str] = None
    ) -> List[DraftRecovery]:
        """
        Get recoverable drafts for a user

        Args:
            user_id: User ID
            draft_type: Filter by draft type (optional)

        Returns:
            List of DraftRecovery
        """
        drafts = [
            dr for dr in self.recoverable_drafts.values()
            if dr.user_id == user_id
            and (draft_type is None or dr.draft_type == draft_type)
            and not dr.recovered  # Only unrecovered drafts
        ]

        # Sort by created_at descending
        drafts.sort(key=lambda dr: dr.created_at, reverse=True)

        return drafts

    def recover_draft(self, recovery_id: str) -> Optional[DraftRecovery]:
        """
        Mark a draft as recovered

        Args:
            recovery_id: Recovery ID

        Returns:
            Updated DraftRecovery or None
        """
        recovery = self.recoverable_drafts.get(recovery_id)
        if not recovery:
            return None

        recovery.recovered = True
        recovery.recovered_at = datetime.now()

        logger.info(f"Recovered draft {recovery_id}")
        return recovery

    def detect_save_conflict(
        self,
        local_content: str,
        remote_content: str,
        user_id: int,
        novel_id: int,
        chapter_number: Optional[int] = None
    ) -> Optional[SaveConflict]:
        """
        Detect save conflict between local and remote versions

        Args:
            local_content: Local content
            remote_content: Remote content
            user_id: User ID
            novel_id: Novel ID
            chapter_number: Chapter number (optional)

        Returns:
            SaveConflict if conflict detected, None otherwise
        """
        # Simple conflict detection: different content
        if local_content == remote_content:
            return None

        # Get last save for comparison
        last_save = self.get_latest_save(novel_id, chapter_number)
        if not last_save:
            # No previous save, use remote as base
            base_content = remote_content
        else:
            base_content = last_save.content

        # Check if both local and remote differ from base
        local_differs = local_content != base_content
        remote_differs = remote_content != base_content

        if local_differs and remote_differs:
            # Conflict detected
            import uuid
            conflict_id = str(uuid.uuid4())

            # Create save points for both versions
            local_save = SavePoint(
                save_id=str(uuid.uuid4()),
                content=local_content,
                timestamp=datetime.now(),
                save_type=SaveType.MANUAL,
                user_id=user_id,
                novel_id=novel_id,
                chapter_number=chapter_number
            )

            remote_save = SavePoint(
                save_id=str(uuid.uuid4()),
                content=remote_content,
                timestamp=datetime.now(),
                save_type=SaveType.SYNC,
                user_id=user_id,  # Assume same user for now
                novel_id=novel_id,
                chapter_number=chapter_number
            )

            conflict = SaveConflict(
                conflict_id=conflict_id,
                local_save=local_save,
                remote_save=remote_save,
                detected_at=datetime.now()
            )

            self.conflicts.append(conflict)
            logger.warning(f"Save conflict detected: {conflict_id}")
            return conflict

        return None

    def resolve_conflict(
        self,
        conflict_id: str,
        resolution: str,
        merge_content: Optional[str] = None
    ) -> bool:
        """
        Resolve a save conflict

        Args:
            conflict_id: Conflict ID
            resolution: Resolution type ("local", "remote", "merge")
            merge_content: Merged content (if resolution is "merge")

        Returns:
            True if resolved, False otherwise
        """
        """
        Resolve a save conflict

        Args:
            conflict_id: Conflict ID
            resolution: Resolution type ("local", "remote", "merge")
            merge_content: Merged content (if resolution is "merge")

        Returns:
            True if resolved, False otherwise
        """
        conflict = next((c for c in self.conflicts if c.conflict_id == conflict_id), None)
        if not conflict:
            return False

        conflict.resolved = True
        conflict.resolution = resolution

        # Apply resolution
        if resolution == "local":
            # Use local save
            selected_content = conflict.local_save.content
        elif resolution == "remote":
            # Use remote save
            selected_content = conflict.remote_save.content
        elif resolution == "merge":
            # Use merged content
            selected_content = merge_content or conflict.local_save.content
        else:
            return False

        # Create new save point with resolved content
        self.create_save_point(
            content=selected_content,
            user_id=conflict.local_save.user_id,
            novel_id=conflict.local_save.novel_id,
            chapter_number=conflict.local_save.chapter_number,
            save_type=SaveType.MANUAL
        )

        logger.info(f"Resolved conflict {conflict_id} with resolution: {resolution}")
        return True

    def get_unresolved_conflicts(self, user_id: int) -> List[SaveConflict]:
        """
        Get unresolved conflicts for a user

        Args:
            user_id: User ID

        Returns:
            List of unresolved SaveConflict
        """
        return [
            c for c in self.conflicts
            if not c.resolved and c.local_save.user_id == user_id
        ]

    def get_save_status(
        self,
        novel_id: int,
        chapter_number: Optional[int] = None
    ) -> SaveStatus:
        """
        Get current save status

        Args:
            novel_id: Novel ID
            chapter_number: Chapter number (optional)

        Returns:
            Current SaveStatus
        """
        save_key = self._get_save_key(novel_id, chapter_number)
        return self.save_status.get(save_key, SaveStatus.IDLE)

    def trigger_auto_save(
        self,
        content: str,
        user_id: int,
        novel_id: int,
        chapter_number: Optional[int] = None,
        force: bool = False
    ) -> Optional[SavePoint]:
        """
        Trigger an auto-save

        Args:
            content: Content to save
            user_id: User ID
            novel_id: Novel ID
            chapter_number: Chapter number (optional)
            force: Force save even if interval hasn't passed

        Returns:
            Created SavePoint or None if not saved
        """
        save_key = self._get_save_key(novel_id, chapter_number)

        # Check if we should auto-save
        last_save = self.get_latest_save(novel_id, chapter_number)
        if last_save and not force:
            time_since_last = datetime.now() - last_save.timestamp
            if time_since_last.total_seconds() < self.auto_save_interval:
                return None  # Too soon since last save

        # Update status to saving
        self.save_status[save_key] = SaveStatus.SAVING

        try:
            # Create save point
            save_point = self.create_save_point(
                content=content,
                user_id=user_id,
                novel_id=novel_id,
                chapter_number=chapter_number,
                save_type=SaveType.AUTO
            )

            # Update status to saved
            self.save_status[save_key] = SaveStatus.SAVED

            return save_point

        except Exception as e:
            logger.error(f"Auto-save failed: {str(e)}")
            self.save_status[save_key] = SaveStatus.ERROR
            return None

    def should_auto_save(
        self,
        novel_id: int,
        chapter_number: Optional[int] = None
    ) -> bool:
        """
        Check if auto-save should be triggered

        Args:
            novel_id: Novel ID
            chapter_number: Chapter number (optional)

        Returns:
            True if should auto-save, False otherwise
        """
        last_save = self.get_latest_save(novel_id, chapter_number)

        if not last_save:
            return True  # Never saved, should save now

        time_since_last = datetime.now() - last_save.timestamp
        return time_since_last.total_seconds() >= self.auto_save_interval

    def cleanup_old_saves(
        self,
        user_id: int,
        keep_days: int = 30,
        keep_count: int = 10
    ) -> int:
        """
        Clean up old save points

        Args:
            user_id: User ID
            keep_days: Days to keep saves
            keep_count: Minimum number of saves to keep per draft

        Returns:
            Number of saves cleaned up
        """
        cutoff_date = datetime.now() - timedelta(days=keep_days)
        cleaned_count = 0

        # Group saves by draft
        saves_by_draft: Dict[str, List[SavePoint]] = {}
        for save in self.save_points.values():
            if save.user_id != user_id:
                continue

            key = self._get_save_key(save.novel_id, save.chapter_number)
            if key not in saves_by_draft:
                saves_by_draft[key] = []
            saves_by_draft[key].append(save)

        # Clean up old saves, keeping at least keep_count
        for draft_key, saves in saves_by_draft.items():
            # Sort by timestamp descending
            saves.sort(key=lambda s: s.timestamp, reverse=True)

            # Always keep the most recent keep_count saves
            saves_to_keep = saves[:keep_count]
            saves_to_check = saves[keep_count:]

            for save in saves_to_check:
                if save.timestamp < cutoff_date:
                    # Remove old save
                    del self.save_points[save.save_id]
                    cleaned_count += 1

        logger.info(f"Cleaned up {cleaned_count} old saves for user {user_id}")
        return cleaned_count

    def get_save_statistics(
        self,
        user_id: int
    ) -> Dict[str, Any]:
        """
        Get save statistics for a user

        Args:
            user_id: User ID

        Returns:
            Dictionary with save statistics
        """
        user_saves = [
            s for s in self.save_points.values()
            if s.user_id == user_id
        ]

        total_saves = len(user_saves)
        auto_saves = sum(1 for s in user_saves if s.save_type == SaveType.AUTO)
        manual_saves = sum(1 for s in user_saves if s.save_type == SaveType.MANUAL)

        # Calculate total content size
        total_size = sum(len(s.content) for s in user_saves)

        # Get unique drafts
        unique_drafts = set(
            self._get_save_key(s.novel_id, s.chapter_number)
            for s in user_saves
        )

        return {
            "total_saves": total_saves,
            "auto_saves": auto_saves,
            "manual_saves": manual_saves,
            "total_size_bytes": total_size,
            "unique_drafts": len(unique_drafts),
            "unresolved_conflicts": len(self.get_unresolved_conflicts(user_id)),
            "recoverable_drafts": len(self.get_recoverable_drafts(user_id))
        }

    def export_saves(
        self,
        novel_id: int,
        chapter_number: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        """
        Export saves for backup/transfer

        Args:
            novel_id: Novel ID
            chapter_number: Chapter number (optional)

        Returns:
            List of save data dictionaries
        """
        matching_saves = self.get_save_history(novel_id, chapter_number, limit=1000)

        export_data = []
        for save in matching_saves:
            export_data.append({
                "save_id": save.save_id,
                "content": save.content,
                "timestamp": save.timestamp.isoformat(),
                "save_type": save.save_type.value,
                "word_count": save.word_count,
                "cursor_position": save.cursor_position,
                "changes_since_last": save.changes_since_last_save
            })

        return export_data

    def import_saves(
        self,
        save_data: List[Dict[str, Any]],
        user_id: int
    ) -> int:
        """
        Import saves from backup/transfer

        Args:
            save_data: List of save data dictionaries
            user_id: User ID to assign saves to

        Returns:
            Number of saves imported
        """
        imported_count = 0

        for data in save_data:
            try:
                # Create save point from imported data
                save = self.create_save_point(
                    content=data["content"],
                    user_id=user_id,
                    novel_id=data.get("novel_id", 0),  # Use default if not provided
                    chapter_number=data.get("chapter_number"),
                    save_type=SaveType(data.get("save_type", SaveType.MANUAL.value)),
                    cursor_position=data.get("cursor_position", 0),
                    changes_since_last=data.get("changes_since_last", 0)
                )

                imported_count += 1

            except Exception as e:
                logger.error(f"Failed to import save: {str(e)}")
                continue

        logger.info(f"Imported {imported_count} saves for user {user_id}")
        return imported_count

    def _get_save_key(self, novel_id: int, chapter_number: Optional[int] = None) -> str:
        """Generate a unique key for a draft"""
        if chapter_number is not None:
            return f"{novel_id}_chapter_{chapter_number}"
        return f"{novel_id}_outline"

    def clear_all_saves(self, user_id: int) -> int:
        """
        Clear all saves for a user

        Args:
            user_id: User ID

        Returns:
            Number of saves cleared
        """
        to_delete = [
            save_id for save_id, save in self.save_points.items()
            if save.user_id == user_id
        ]

        for save_id in to_delete:
            del self.save_points[save_id]

        logger.info(f"Cleared {len(to_delete)} saves for user {user_id}")
        return len(to_delete)
