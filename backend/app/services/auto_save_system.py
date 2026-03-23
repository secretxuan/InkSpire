"""
Intelligent Auto-Save and Draft Protection System

This system provides real-time auto-save, draft protection, and
conflict resolution to prevent data loss during writing.
"""

from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
import json
import random
from collections import defaultdict

from sqlalchemy.ext.asyncio import AsyncSession


class SaveStatus(str, Enum):
    """Status of saves"""
    SAVING = "saving"  # Currently saving
    SAVED = "saved"  # Successfully saved
    UNSAVED = "unsaved"  # Unsaved changes
    ERROR = "error"  # Save failed
    CONFLICT = "conflict"  # Conflict detected


class ConflictSeverity(str, Enum):
    """Severity of conflicts"""
    LOW = "low"  # Minor differences
    MEDIUM = "medium"  # Moderate conflicts
    HIGH = "high"  # Major conflicts


class ConflictStrategy(str, Enum):
    """Conflict resolution strategies"""
    USE_NEWEST = "use_newest"  # Use newest version
    USE_LOCAL = "use_local"  # Use local version
    USE_REMOTE = "use_remote"  # Use remote version
    MERGE = "merge"  # Attempt merge
    MANUAL = "manual"  # Require manual resolution


class TriggerType(str, Enum):
    """Auto-save trigger types"""
    TIMER = "timer"  # Time-based trigger
    CHANGE_COUNT = "change_count"  # Change count trigger
    MANUAL = "manual"  # Manual save trigger
    FOCUS_LOST = "focus_lost"  # Browser/tab focus lost
    NETWORK_ONLINE = "network_online"  # Network back online


@dataclass
class AutoSaveConfig:
    """Configuration for auto-save"""
    config_id: str
    user_id: str

    # Timing
    auto_save_enabled: bool = True
    auto_save_interval_seconds: int = 30  # Save every 30 seconds
    auto_save_after_changes: int = 10  # Save after 10 changes

    # Storage
    save_local_draft: bool = True
    save_cloud_draft: bool = False
    draft_retention_days: int = 7

    # Conflict resolution
    conflict_strategy: ConflictStrategy = ConflictStrategy.USE_NEWEST

    # Notifications
    show_save_status: bool = True
    notify_on_conflict: bool = True

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class DraftState:
    """Current draft state"""
    draft_id: str
    content_id: str
    user_id: str
    chapter_number: Optional[int] = None

    # Content
    content: str = ""
    title: str = ""

    # State
    save_status: SaveStatus = SaveStatus.UNSAVED
    last_saved_at: Optional[datetime] = None
    has_unsaved_changes: bool = True

    # Changes tracking
    change_count: int = 0
    last_change_at: Optional[datetime] = None

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class SaveConflict:
    """A save conflict"""
    conflict_id: str
    draft_id: str

    # Conflict details
    local_content: str = ""
    remote_content: str = ""
    conflict_type: str = ""

    # Severity
    severity: ConflictSeverity = ConflictSeverity.LOW

    # Resolution
    resolution_strategy: ConflictStrategy = ConflictStrategy.USE_NEWEST
    resolved: bool = False

    # Metadata
    detected_at: datetime = field(default_factory=datetime.utcnow)
    resolved_at: Optional[datetime] = None


@dataclass
class SaveOperation:
    """A save operation"""
    operation_id: str
    draft_id: str

    # Operation details
    trigger_type: TriggerType
    status: SaveStatus = SaveStatus.SAVING

    # Timing
    started_at: datetime = field(default_factory=datetime.utcnow)
    completed_at: Optional[datetime] = None
    duration_seconds: float = 0.0

    # Results
    success: bool = False
    error_message: Optional[str] = None

    # Size
    content_size_bytes: int = 0


@dataclass
class SaveStatusHistory:
    """History of save statuses"""
    history_id: str
    draft_id: str

    # Statistics
    total_saves: int = 0
    successful_saves: int = 0
    failed_saves: int = 0
    conflicts_detected: int = 0

    # Timing
    first_save_at: Optional[datetime] = None
    last_save_at: Optional[datetime] = None
    average_save_interval_seconds: float = 0.0

    # Metadata
    generated_at: datetime = field(default_factory=datetime.utcnow)


class AutoSaveEngine:
    """Core auto-save functionality"""

    def __init__(self, db: AsyncSession):
        self.db = db
        self._active_timers = {}

    async def enable_auto_save(
        self,
        content_id: str,
        user_id: str,
        config: AutoSaveConfig
    ) -> DraftState:
        """Enable auto-save for content"""

        draft = DraftState(
            draft_id=f"draft_{random.randint(1000, 9999)}",
            content_id=content_id,
            user_id=user_id,
            save_status=SaveStatus.SAVED,
            has_unsaved_changes=False
        )

        # Track auto-save timer (simplified - in production would use actual timer)
        if config.auto_save_enabled:
            self._active_timers[draft.draft_id] = config.auto_save_interval_seconds

        return draft

    async def disable_auto_save(
        self,
        draft_id: str
    ) -> bool:
        """Disable auto-save"""

        # Stop timer
        if draft_id in self._active_timers:
            del self._active_timers[draft_id]

        return True

    async def save_now(
        self,
        draft: DraftState,
        trigger_type: TriggerType = TriggerType.MANUAL
    ) -> SaveOperation:
        """Immediate save"""

        operation = SaveOperation(
            operation_id=f"save_op_{random.randint(1000, 9999)}",
            draft_id=draft.draft_id,
            trigger_type=trigger_type,
            status=SaveStatus.SAVING,
            started_at=datetime.utcnow()
        )

        # Simulate save
        # In real implementation, would:
        # 1. Save to database
        # 2. Save to local storage
        # 3. Handle conflicts

        operation.status = SaveStatus.SAVED
        operation.completed_at = datetime.utcnow()
        operation.duration_seconds = (operation.completed_at - operation.started_at).total_seconds()
        operation.success = True
        operation.content_size_bytes = len(draft.content.encode())

        # Update draft state
        draft.save_status = SaveStatus.SAVED
        draft.last_saved_at = operation.completed_at
        draft.has_unsaved_changes = False

        return operation

    async def has_unsaved_changes(
        self,
        draft: DraftState
    ) -> bool:
        """Check for unsaved changes"""

        return draft.has_unsaved_changes

    async def get_save_status(
        self,
        draft: DraftState
    ) -> SaveStatus:
        """Get current save status"""

        return draft.save_status


class DraftManager:
    """Manage draft storage and retrieval"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def save_draft(
        self,
        draft: DraftState,
        storage_location: str = "local"
    ) -> bool:
        """Save draft to storage"""

        # In real implementation, would:
        # 1. Save to local storage or cloud
        # 2. Compress if large
        # 3. Encrypt if sensitive

        return True

    async def load_draft(
        self,
        draft_id: str
    ) -> Optional[DraftState]:
        """Load draft from storage"""

        # In real implementation, would:
        # 1. Retrieve from storage
        # 2. Decrypt if encrypted
        # 3. Decompress if compressed

        return None

    async def delete_draft(
        self,
        draft_id: str
    ) -> bool:
        """Delete draft from storage"""

        # In real implementation, would:
        # 1. Remove from storage
        # 2. Clean up metadata

        return True

    async def list_drafts(
        self,
        user_id: str,
        content_id: Optional[str] = None
    ) -> List[DraftState]:
        """List all drafts for user"""

        # In real implementation, would query database
        return []

    async def restore_draft(
        self,
        draft_id: str
    ) -> DraftState:
        """Restore content from draft"""

        draft = await self.load_draft(draft_id)

        if draft:
            draft.has_unsaved_changes = True
            draft.save_status = SaveStatus.UNSAVED

        return draft


class ConflictDetector:
    """Detect and categorize conflicts"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def detect_conflicts(
        self,
        local_content: str,
        remote_content: str
    ) -> Optional[SaveConflict]:
        """Detect conflicts between local and remote"""

        # Simple comparison
        if local_content == remote_content:
            return None

        # Calculate difference
        similarity = self._calculate_similarity(local_content, remote_content)

        # Create conflict
        conflict = SaveConflict(
            conflict_id=f"conflict_{random.randint(1000, 9999)}",
            draft_id=f"draft_{random.randint(1000, 9999)}",
            local_content=local_content,
            remote_content=remote_content
        )

        # Categorize severity
        if similarity > 0.9:
            conflict.severity = ConflictSeverity.LOW
        elif similarity > 0.5:
            conflict.severity = ConflictSeverity.MEDIUM
        else:
            conflict.severity = ConflictSeverity.HIGH

        return conflict

    def _calculate_similarity(
        self,
        text1: str,
        text2: str
    ) -> float:
        """Calculate similarity between two texts"""

        if not text1 or not text2:
            return 0.0

        # Simple word-based similarity
        words1 = set(text1.split())
        words2 = set(text2.split())

        intersection = words1.intersection(words2)
        union = words1.union(words2)

        if not union:
            return 0.0

        return len(intersection) / len(union)

    async def categorize_conflict(
        self,
        conflict: SaveConflict
    ) -> str:
        """Categorize conflict type"""

        # Simple categorization
        len_diff = abs(len(conflict.local_content) - len(conflict.remote_content))

        if len_diff < 100:
            return "minor_edit"
        elif len_diff < 500:
            return "moderate_edit"
        else:
            return "major_rewrite"

    async def suggest_resolution(
        self,
        conflict: SaveConflict
    ) -> ConflictStrategy:
        """Suggest resolution strategy"""

        if conflict.severity == ConflictSeverity.LOW:
            return ConflictStrategy.USE_NEWEST
        elif conflict.severity == ConflictSeverity.MEDIUM:
            return ConflictStrategy.MERGE
        else:
            return ConflictStrategy.MANUAL


class MergeEngine:
    """Merge conflicting changes"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def merge_changes(
        self,
        local_content: str,
        remote_content: str,
        strategy: ConflictStrategy
    ) -> str:
        """Merge changes using strategy"""

        if strategy == ConflictStrategy.USE_LOCAL:
            return local_content
        elif strategy == ConflictStrategy.USE_REMOTE:
            return remote_content
        elif strategy == ConflictStrategy.USE_NEWEST:
            # Would compare timestamps in real implementation
            return remote_content
        elif strategy == ConflictStrategy.MERGE:
            return await self._intelligent_merge(local_content, remote_content)
        else:  # MANUAL
            # Return local, require manual resolution
            return local_content

    async def _intelligent_merge(
        self,
        local: str,
        remote: str
    ) -> str:
        """Intelligent merge of changes"""

        # Simplified merge - take longer version
        if len(local) > len(remote):
            return local
        else:
            return remote

    async def apply_resolution(
        self,
        conflict: SaveConflict,
        strategy: ConflictStrategy
    ) -> SaveConflict:
        """Apply resolution strategy"""

        merged = await self.merge_changes(
            conflict.local_content,
            conflict.remote_content,
            strategy
        )

        conflict.resolution_strategy = strategy
        conflict.resolved = True
        conflict.resolved_at = datetime.utcnow()

        # In real implementation, would update draft with merged content

        return conflict

    async def generate_merge_report(
        self,
        conflict: SaveConflict
    ) -> Dict[str, Any]:
        """Generate merge report"""

        return {
            "conflict_id": conflict.conflict_id,
            "severity": conflict.severity.value,
            "local_length": len(conflict.local_content),
            "remote_length": len(conflict.remote_content),
            "resolution_strategy": conflict.resolution_strategy.value,
            "resolved": conflict.resolved,
            "timestamp": conflict.detected_at.isoformat()
        }


class SaveStatusTracker:
    """Track save status history"""

    def __init__(self, db: AsyncSession):
        self.db = db
        self._save_history = defaultdict(list)

    async def update_status(
        self,
        draft_id: str,
        status: SaveStatus,
        timestamp: Optional[datetime] = None
    ):
        """Update save status"""

        if timestamp is None:
            timestamp = datetime.utcnow()

        self._save_history[draft_id].append({
            "status": status,
            "timestamp": timestamp
        })

    async def get_status_history(
        self,
        draft_id: str
    ) -> List[Dict[str, Any]]:
        """Get status history for draft"""

        return self._save_history.get(draft_id, [])

    async def calculate_save_rate(
        self,
        draft_id: str,
        window_minutes: int = 5
    ) -> float:
        """Calculate saves per minute"""

        history = await self.get_status_history(draft_id)

        if not history:
            return 0.0

        # Filter saves in window
        now = datetime.utcnow()
        window_start = now - timedelta(minutes=window_minutes)

        saves_in_window = [
            entry for entry in history
            if entry["status"] == SaveStatus.SAVED
            and entry["timestamp"] >= window_start
        ]

        if not saves_in_window:
            return 0.0

        return len(saves_in_window) / window_minutes


class AutoSaveSystem:
    """Main auto-save system orchestrator"""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.auto_save_engine = AutoSaveEngine(db)
        self.draft_manager = DraftManager(db)
        self.conflict_detector = ConflictDetector(db)
        self.merge_engine = MergeEngine(db)
        self.status_tracker = SaveStatusTracker(db)

    async def configure(
        self,
        user_id: str,
        auto_save_enabled: bool = True,
        interval_seconds: int = 30,
        save_local: bool = True,
        conflict_strategy: ConflictStrategy = ConflictStrategy.USE_NEWEST
    ) -> AutoSaveConfig:
        """Configure auto-save settings"""

        config = AutoSaveConfig(
            config_id=f"config_{random.randint(1000, 9999)}",
            user_id=user_id,
            auto_save_enabled=auto_save_enabled,
            auto_save_interval_seconds=interval_seconds,
            save_local_draft=save_local,
            conflict_strategy=conflict_strategy
        )

        return config

    async def start_auto_save(
        self,
        content_id: str,
        user_id: str,
        config: AutoSaveConfig
    ) -> DraftState:
        """Start auto-save for content"""

        draft = await self.auto_save_engine.enable_auto_save(
            content_id=content_id,
            user_id=user_id,
            config=config
        )

        # Save initial draft
        await self.draft_manager.save_draft(draft)

        return draft

    async def stop_auto_save(
        self,
        draft_id: str
    ) -> bool:
        """Stop auto-save"""

        return await self.auto_save_engine.disable_auto_save(draft_id)

    async def save(
        self,
        draft: DraftState,
        trigger_type: TriggerType = TriggerType.MANUAL
    ) -> SaveOperation:
        """Manual save trigger"""

        # Check for conflicts
        remote_content = await self._get_remote_content(draft.content_id)
        if remote_content and remote_content != draft.content:
            conflict = await self.conflict_detector.detect_conflicts(
                draft.content,
                remote_content
            )

            if conflict:
                # Resolve conflict
                strategy = await self.conflict_detector.suggest_resolution(conflict)
                resolved = await self.merge_engine.apply_resolution(conflict, strategy)

                if not resolved.resolved and strategy == ConflictStrategy.MANUAL:
                    # Return error for manual resolution
                    operation = SaveOperation(
                        operation_id=f"save_op_{random.randint(1000, 9999)}",
                        draft_id=draft.draft_id,
                        trigger_type=trigger_type,
                        status=SaveStatus.CONFLICT,
                        success=False
                    )
                    return operation

        # Perform save
        operation = await self.auto_save_engine.save_now(draft, trigger_type)

        # Update status tracker
        await self.status_tracker.update_status(draft.draft_id, operation.status)

        return operation

    async def recover_drafts(
        self,
        user_id: str
    ) -> List[DraftState]:
        """Recover lost drafts"""

        drafts = await self.draft_manager.list_drafts(user_id)

        # Filter drafts with unsaved changes
        unrecovered = [
            draft for draft in drafts
            if draft.has_unsaved_changes
        ]

        return unrecovered

    async def _get_remote_content(
        self,
        content_id: str
    ) -> Optional[str]:
        """Get remote content for conflict detection"""

        # In real implementation, would fetch from database
        return None
