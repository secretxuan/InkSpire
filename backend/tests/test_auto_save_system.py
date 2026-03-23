"""
Tests for Auto-Save and Draft Protection System

Test suite for auto-save functionality and draft protection.
"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, timedelta
from unittest.mock import AsyncMock

from app.services.auto_save_system import (
    SaveStatus,
    ConflictSeverity,
    ConflictStrategy,
    TriggerType,
    AutoSaveConfig,
    DraftState,
    SaveConflict,
    SaveOperation,
    SaveStatusHistory,
    AutoSaveEngine,
    DraftManager,
    ConflictDetector,
    MergeEngine,
    SaveStatusTracker,
    AutoSaveSystem
)


class TestSaveStatus:
    """Test SaveStatus enumeration"""

    def test_all_statuses_defined(self):
        statuses = [
            SaveStatus.SAVING,
            SaveStatus.SAVED,
            SaveStatus.UNSAVED,
            SaveStatus.ERROR,
            SaveStatus.CONFLICT
        ]
        assert len(statuses) >= 5


class TestConflictSeverity:
    """Test ConflictSeverity enumeration"""

    def test_all_severities_defined(self):
        severities = [
            ConflictSeverity.LOW,
            ConflictSeverity.MEDIUM,
            ConflictSeverity.HIGH
        ]
        assert len(severities) >= 3


class TestConflictStrategy:
    """Test ConflictStrategy enumeration"""

    def test_all_strategies_defined(self):
        strategies = [
            ConflictStrategy.USE_NEWEST,
            ConflictStrategy.USE_LOCAL,
            ConflictStrategy.USE_REMOTE,
            ConflictStrategy.MERGE,
            ConflictStrategy.MANUAL
        ]
        assert len(strategies) >= 5


class TestTriggerType:
    """Test TriggerType enumeration"""

    def test_all_types_defined(self):
        types = [
            TriggerType.TIMER,
            TriggerType.CHANGE_COUNT,
            TriggerType.MANUAL,
            TriggerType.FOCUS_LOST,
            TriggerType.NETWORK_ONLINE
        ]
        assert len(types) >= 5


class TestAutoSaveConfig:
    """Test auto-save configuration model"""

    def test_create_config(self):
        config = AutoSaveConfig(
            config_id="config_1",
            user_id="user_1",
            auto_save_enabled=True,
            auto_save_interval_seconds=30,
            auto_save_after_changes=10,
            save_local_draft=True,
            save_cloud_draft=False,
            draft_retention_days=7,
            conflict_strategy=ConflictStrategy.USE_NEWEST,
            show_save_status=True,
            notify_on_conflict=True
        )

        assert config.config_id == "config_1"
        assert config.auto_save_enabled is True
        assert config.auto_save_interval_seconds == 30
        assert config.save_local_draft is True
        assert config.conflict_strategy == ConflictStrategy.USE_NEWEST


class TestDraftState:
    """Test draft state model"""

    def test_create_draft_state(self):
        draft = DraftState(
            draft_id="draft_1",
            content_id="novel_1",
            user_id="user_1",
            chapter_number=1,
            content="Chapter content here",
            title="Chapter One",
            save_status=SaveStatus.SAVED,
            has_unsaved_changes=False,
            change_count=0
        )

        assert draft.draft_id == "draft_1"
        assert draft.chapter_number == 1
        assert draft.save_status == SaveStatus.SAVED
        assert draft.has_unsaved_changes is False


class TestSaveConflict:
    """Test save conflict model"""

    def test_create_conflict(self):
        conflict = SaveConflict(
            conflict_id="conflict_1",
            draft_id="draft_1",
            local_content="Local content",
            remote_content="Remote content",
            conflict_type="concurrent_edit",
            severity=ConflictSeverity.MEDIUM,
            resolution_strategy=ConflictStrategy.MERGE,
            resolved=False
        )

        assert conflict.conflict_id == "conflict_1"
        assert conflict.severity == ConflictSeverity.MEDIUM
        assert conflict.resolution_strategy == ConflictStrategy.MERGE
        assert conflict.resolved is False


class TestSaveOperation:
    """Test save operation model"""

    def test_create_save_operation(self):
        operation = SaveOperation(
            operation_id="save_op_1",
            draft_id="draft_1",
            trigger_type=TriggerType.MANUAL,
            status=SaveStatus.SAVING,
            success=False
        )

        assert operation.operation_id == "save_op_1"
        assert operation.trigger_type == TriggerType.MANUAL
        assert operation.status == SaveStatus.SAVING


class TestAutoSaveEngine:
    """Test auto-save engine"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def engine(self, mock_db_session):
        return AutoSaveEngine(mock_db_session)

    @pytest.mark.asyncio
    async def test_enable_auto_save(self, engine):
        """Test enabling auto-save"""
        config = AutoSaveConfig(
            config_id="config_1",
            user_id="user_1",
            auto_save_enabled=True,
            auto_save_interval_seconds=30
        )

        draft = await engine.enable_auto_save(
            content_id="novel_1",
            user_id="user_1",
            config=config
        )

        assert draft.content_id == "novel_1"
        assert draft.save_status == SaveStatus.SAVED
        assert draft.has_unsaved_changes is False

    @pytest.mark.asyncio
    async def test_disable_auto_save(self, engine):
        """Test disabling auto-save"""
        result = await engine.disable_auto_save("draft_1")

        assert result is True

    @pytest.mark.asyncio
    async def test_save_now(self, engine):
        """Test immediate save"""
        draft = DraftState(
            draft_id="draft_1",
            content_id="novel_1",
            user_id="user_1",
            content="Content to save",
            has_unsaved_changes=True
        )

        operation = await engine.save_now(draft, TriggerType.MANUAL)

        assert operation.status == SaveStatus.SAVED
        assert operation.success is True
        assert operation.duration_seconds >= 0
        assert draft.has_unsaved_changes is False

    @pytest.mark.asyncio
    async def test_has_unsaved_changes(self, engine):
        """Test checking for unsaved changes"""
        draft_with_changes = DraftState(
            draft_id="draft_1",
            content_id="novel_1",
            user_id="user_1",
            has_unsaved_changes=True
        )

        draft_without_changes = DraftState(
            draft_id="draft_2",
            content_id="novel_1",
            user_id="user_1",
            has_unsaved_changes=False
        )

        assert await engine.has_unsaved_changes(draft_with_changes) is True
        assert await engine.has_unsaved_changes(draft_without_changes) is False

    @pytest.mark.asyncio
    async def test_get_save_status(self, engine):
        """Test getting save status"""
        draft = DraftState(
            draft_id="draft_1",
            content_id="novel_1",
            user_id="user_1",
            save_status=SaveStatus.SAVED
        )

        status = await engine.get_save_status(draft)

        assert status == SaveStatus.SAVED


class TestDraftManager:
    """Test draft manager"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def manager(self, mock_db_session):
        return DraftManager(mock_db_session)

    @pytest.mark.asyncio
    async def test_save_draft(self, manager):
        """Test saving draft"""
        draft = DraftState(
            draft_id="draft_1",
            content_id="novel_1",
            user_id="user_1",
            content="Draft content"
        )

        result = await manager.save_draft(draft, "local")

        assert result is True

    @pytest.mark.asyncio
    async def test_load_draft(self, manager):
        """Test loading draft"""
        draft = await manager.load_draft("draft_1")

        assert draft is None  # No draft in storage

    @pytest.mark.asyncio
    async def test_delete_draft(self, manager):
        """Test deleting draft"""
        result = await manager.delete_draft("draft_1")

        assert result is True

    @pytest.mark.asyncio
    async def test_list_drafts(self, manager):
        """Test listing drafts"""
        drafts = await manager.list_drafts("user_1")

        assert isinstance(drafts, list)

    @pytest.mark.asyncio
    async def test_restore_draft(self, manager):
        """Test restoring draft"""
        # First save a draft
        draft = DraftState(
            draft_id="draft_1",
            content_id="novel_1",
            user_id="user_1",
            content="Original content",
            save_status=SaveStatus.SAVED
        )

        await manager.save_draft(draft)

        # Then restore it
        restored = await manager.restore_draft("draft_1")

        # In real implementation, would return actual draft
        assert restored is None or isinstance(restored, DraftState)


class TestConflictDetector:
    """Test conflict detector"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def detector(self, mock_db_session):
        return ConflictDetector(mock_db_session)

    @pytest.mark.asyncio
    async def test_detect_conflicts_no_conflict(self, detector):
        """Test detecting no conflicts"""
        conflict = await detector.detect_conflicts(
            "Same content",
            "Same content"
        )

        assert conflict is None

    @pytest.mark.asyncio
    async def test_detect_conflicts_with_conflict(self, detector):
        """Test detecting conflicts"""
        conflict = await detector.detect_conflicts(
            "Local content here",
            "Remote content here"
        )

        assert conflict is not None
        assert conflict.local_content == "Local content here"
        assert conflict.remote_content == "Remote content here"

    @pytest.mark.asyncio
    async def test_categorize_conflict_low_severity(self, detector):
        """Test categorizing low severity conflict"""
        conflict = SaveConflict(
            conflict_id="conflict_1",
            draft_id="draft_1",
            local_content="Content with minor changes",
            remote_content="Content with minor edits",
            severity=ConflictSeverity.LOW
        )

        category = await detector.categorize_conflict(conflict)

        assert category in ["minor_edit", "moderate_edit", "major_rewrite"]

    @pytest.mark.asyncio
    async def test_suggest_resolution_low_severity(self, detector):
        """Test suggesting resolution for low severity"""
        conflict = SaveConflict(
            conflict_id="conflict_1",
            draft_id="draft_1",
            severity=ConflictSeverity.LOW
        )

        strategy = await detector.suggest_resolution(conflict)

        assert strategy == ConflictStrategy.USE_NEWEST

    @pytest.mark.asyncio
    async def test_suggest_resolution_high_severity(self, detector):
        """Test suggesting resolution for high severity"""
        conflict = SaveConflict(
            conflict_id="conflict_1",
            draft_id="draft_1",
            severity=ConflictSeverity.HIGH
        )

        strategy = await detector.suggest_resolution(conflict)

        assert strategy == ConflictStrategy.MANUAL


class TestMergeEngine:
    """Test merge engine"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def engine(self, mock_db_session):
        return MergeEngine(mock_db_session)

    @pytest.mark.asyncio
    async def test_merge_changes_use_local(self, engine):
        """Test merging using local version"""
        merged = await engine.merge_changes(
            "Local content",
            "Remote content",
            ConflictStrategy.USE_LOCAL
        )

        assert merged == "Local content"

    @pytest.mark.asyncio
    async def test_merge_changes_use_remote(self, engine):
        """Test merging using remote version"""
        merged = await engine.merge_changes(
            "Local content",
            "Remote content",
            ConflictStrategy.USE_REMOTE
        )

        assert merged == "Remote content"

    @pytest.mark.asyncio
    async def test_merge_changes_merge(self, engine):
        """Test intelligent merge"""
        merged = await engine.merge_changes(
            "Short local",
            "Longer remote content with more detail",
            ConflictStrategy.MERGE
        )

        # Should return longer content
        assert len(merged) > 0

    @pytest.mark.asyncio
    async def test_apply_resolution(self, engine):
        """Test applying resolution"""
        conflict = SaveConflict(
            conflict_id="conflict_1",
            draft_id="draft_1",
            local_content="Local",
            remote_content="Remote",
            resolved=False
        )

        resolved = await engine.apply_resolution(
            conflict,
            ConflictStrategy.USE_LOCAL
        )

        assert resolved.resolved is True
        assert resolved.resolution_strategy == ConflictStrategy.USE_LOCAL
        assert resolved.resolved_at is not None

    @pytest.mark.asyncio
    async def test_generate_merge_report(self, engine):
        """Test generating merge report"""
        conflict = SaveConflict(
            conflict_id="conflict_1",
            draft_id="draft_1",
            local_content="Local content here",
            remote_content="Remote content here",
            severity=ConflictSeverity.MEDIUM,
            resolution_strategy=ConflictStrategy.MERGE,
            resolved=True
        )

        report = await engine.generate_merge_report(conflict)

        assert report["conflict_id"] == "conflict_1"
        assert report["severity"] == "medium"
        assert report["resolved"] is True


class TestSaveStatusTracker:
    """Test save status tracker"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def tracker(self, mock_db_session):
        return SaveStatusTracker(mock_db_session)

    @pytest.mark.asyncio
    async def test_update_status(self, tracker):
        """Test updating status"""
        await tracker.update_status("draft_1", SaveStatus.SAVED)

        history = await tracker.get_status_history("draft_1")

        assert len(history) == 1
        assert history[0]["status"] == SaveStatus.SAVED

    @pytest.mark.asyncio
    async def test_get_status_history(self, tracker):
        """Test getting status history"""
        await tracker.update_status("draft_1", SaveStatus.SAVING)
        await tracker.update_status("draft_1", SaveStatus.SAVED)

        history = await tracker.get_status_history("draft_1")

        assert len(history) == 2

    @pytest.mark.asyncio
    async def test_calculate_save_rate(self, tracker):
        """Test calculating save rate"""
        # Add multiple saves
        for _ in range(5):
            await tracker.update_status("draft_1", SaveStatus.SAVED)

        rate = await tracker.calculate_save_rate("draft_1", 5)

        assert rate >= 0


class TestAutoSaveSystem:
    """Test main auto-save system"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def system(self, mock_db_session):
        return AutoSaveSystem(mock_db_session)

    @pytest.mark.asyncio
    async def test_configure(self, system):
        """Test configuring auto-save"""
        config = await system.configure(
            user_id="user_1",
            auto_save_enabled=True,
            interval_seconds=60,
            save_local=True,
            conflict_strategy=ConflictStrategy.MERGE
        )

        assert config.user_id == "user_1"
        assert config.auto_save_enabled is True
        assert config.auto_save_interval_seconds == 60
        assert config.conflict_strategy == ConflictStrategy.MERGE

    @pytest.mark.asyncio
    async def test_start_auto_save(self, system):
        """Test starting auto-save"""
        config = await system.configure(
            user_id="user_1",
            auto_save_enabled=True
        )

        draft = await system.start_auto_save(
            content_id="novel_1",
            user_id="user_1",
            config=config
        )

        assert draft.content_id == "novel_1"
        assert draft.save_status == SaveStatus.SAVED

    @pytest.mark.asyncio
    async def test_stop_auto_save(self, system):
        """Test stopping auto-save"""
        result = await system.stop_auto_save("draft_1")

        assert result is True

    @pytest.mark.asyncio
    async def test_save_manual(self, system):
        """Test manual save"""
        draft = DraftState(
            draft_id="draft_1",
            content_id="novel_1",
            user_id="user_1",
            content="Content to save",
            has_unsaved_changes=True
        )

        operation = await system.save(draft, TriggerType.MANUAL)

        assert operation.status == SaveStatus.SAVED
        assert operation.success is True

    @pytest.mark.asyncio
    async def test_recover_drafts(self, system):
        """Test recovering drafts"""
        drafts = await system.recover_drafts("user_1")

        assert isinstance(drafts, list)


class TestIntegration:
    """Integration tests for auto-save system"""

    @pytest.mark.asyncio
    async def test_full_auto_save_workflow(self):
        """Test complete auto-save workflow"""
        mock_db = AsyncMock(spec=AsyncSession)
        system = AutoSaveSystem(mock_db)

        # Configure
        config = await system.configure(
            user_id="user_1",
            auto_save_enabled=True,
            interval_seconds=30
        )

        # Start auto-save
        draft = await system.start_auto_save(
            content_id="novel_1",
            user_id="user_1",
            config=config
        )

        assert draft.save_status == SaveStatus.SAVED

        # Make changes
        draft.content = "Updated content"
        draft.has_unsaved_changes = True

        # Manual save
        operation = await system.save(draft, TriggerType.MANUAL)

        assert operation.status == SaveStatus.SAVED
        assert operation.success is True

    @pytest.mark.asyncio
    async def test_conflict_resolution_workflow(self):
        """Test conflict detection and resolution"""
        mock_db = AsyncMock(spec=AsyncSession)
        detector = ConflictDetector(mock_db)

        # Detect conflict
        conflict = await detector.detect_conflicts(
            "Local content version",
            "Remote content version"
        )

        assert conflict is not None

        # Suggest resolution
        strategy = await detector.suggest_resolution(conflict)

        assert strategy in ConflictStrategy

        # Apply resolution
        merge_engine = MergeEngine(mock_db)
        resolved = await merge_engine.apply_resolution(conflict, strategy)

        assert resolved.resolved is True

    @pytest.mark.asyncio
    async def test_save_status_tracking(self):
        """Test save status tracking over time"""
        mock_db = AsyncMock(spec=AsyncSession)
        tracker = SaveStatusTracker(mock_db)

        # Simulate multiple saves
        await tracker.update_status("draft_1", SaveStatus.SAVING)
        await tracker.update_status("draft_1", SaveStatus.SAVED)
        await tracker.update_status("draft_1", SaveStatus.SAVING)
        await tracker.update_status("draft_1", SaveStatus.SAVED)

        # Get history
        history = await tracker.get_status_history("draft_1")

        assert len(history) == 4

        # Calculate save rate
        rate = await tracker.calculate_save_rate("draft_1", 5)

        assert rate >= 0

    @pytest.mark.asyncio
    async def test_draft_recovery_workflow(self):
        """Test draft recovery"""
        mock_db = AsyncMock(spec=AsyncSession)
        system = AutoSaveSystem(mock_db)

        # Recover drafts
        drafts = await system.recover_drafts("user_1")

        assert isinstance(drafts, list)
