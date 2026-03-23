"""
Tests for Auto-save and Recovery System

Round 180: 自动保存恢复系统
"""

import pytest
from datetime import datetime, timedelta
from app.services.auto_save_manager import (
    AutoSaveManager,
    SaveStatus,
    SaveType,
    SavePoint,
    SaveConflict,
    DraftRecovery
)


class TestSaveStatus:
    """Test SaveStatus enum"""

    def test_all_statuses(self):
        """Test all statuses are defined"""
        assert SaveStatus.IDLE == "idle"
        assert SaveStatus.SAVING == "saving"
        assert SaveStatus.SAVED == "saved"
        assert SaveStatus.ERROR == "error"
        assert SaveStatus.CONFLICT == "conflict"


class TestSaveType:
    """Test SaveType enum"""

    def test_all_types(self):
        """Test all types are defined"""
        assert SaveType.AUTO == "auto"
        assert SaveType.MANUAL == "manual"
        assert SaveType.RECOVERY == "recovery"
        assert SaveType.SYNC == "sync"


class TestSavePoint:
    """Test SavePoint dataclass"""

    def test_create_save_point(self):
        """Test creating a save point"""
        save = SavePoint(
            save_id="test_save",
            content="Test content",
            timestamp=datetime.now(),
            save_type=SaveType.AUTO,
            user_id=1,
            novel_id=5
        )

        assert save.save_id == "test_save"
        assert save.content == "Test content"
        assert save.is_automatic is True


class TestSaveConflict:
    """Test SaveConflict dataclass"""

    def test_create_save_conflict(self):
        """Test creating a save conflict"""
        local = SavePoint(
            save_id="local",
            content="Local content",
            timestamp=datetime.now(),
            save_type=SaveType.MANUAL,
            user_id=1,
            novel_id=1
        )

        remote = SavePoint(
            save_id="remote",
            content="Remote content",
            timestamp=datetime.now(),
            save_type=SaveType.SYNC,
            user_id=1,
            novel_id=1
        )

        conflict = SaveConflict(
            conflict_id="conflict_1",
            local_save=local,
            remote_save=remote,
            detected_at=datetime.now()
        )

        assert conflict.conflict_id == "conflict_1"
        assert conflict.resolved is False


class TestDraftRecovery:
    """Test DraftRecovery dataclass"""

    def test_create_draft_recovery(self):
        """Test creating draft recovery"""
        recovery = DraftRecovery(
            recovery_id="recovery_1",
            user_id=1,
            draft_type="chapter",
            draft_id=5,
            content="Recovered content",
            metadata={},
            created_at=datetime.now()
        )

        assert recovery.recovery_id == "recovery_1"
        assert recovery.recovered is False


class TestAutoSaveManager:
    """Test AutoSaveManager"""

    @pytest.fixture
    def manager(self):
        return AutoSaveManager(auto_save_interval=30)

    def test_init(self, manager):
        """Test initialization"""
        assert manager.auto_save_interval == 30
        assert manager.save_points == {}
        assert manager.save_status == {}
        assert manager.conflicts == []

    def test_create_save_point(self, manager):
        """Test creating a save point"""
        save = manager.create_save_point(
            content="Test content",
            user_id=1,
            novel_id=5
        )

        assert save.save_id in manager.save_points
        assert save.content == "Test content"
        assert save.user_id == 1
        assert save.novel_id == 5

    def test_create_save_point_with_chapter(self, manager):
        """Test creating save point for chapter"""
        save = manager.create_save_point(
            content="Chapter content",
            user_id=1,
            novel_id=5,
            chapter_number=3
        )

        assert save.chapter_number == 3
        assert save.word_count > 0

    def test_get_latest_save(self, manager):
        """Test getting latest save"""
        # Create multiple saves
        save1 = manager.create_save_point("Content 1", 1, 5)
        import time
        time.sleep(0.01)
        save2 = manager.create_save_point("Content 2", 1, 5)

        latest = manager.get_latest_save(5)

        assert latest is not None
        assert latest.save_id == save2.save_id
        assert latest.content == "Content 2"

    def test_get_latest_save_none(self, manager):
        """Test getting latest save when none exist"""
        latest = manager.get_latest_save(999)
        assert latest is None

    def test_get_save_history(self, manager):
        """Test getting save history"""
        # Create saves
        manager.create_save_point("Content 1", 1, 5)
        manager.create_save_point("Content 2", 1, 5)
        manager.create_save_point("Content 3", 1, 5)

        history = manager.get_save_history(5, limit=2)

        assert len(history) == 2
        # Should be sorted by timestamp descending
        assert history[0].content == "Content 3"

    def test_restore_save_point(self, manager):
        """Test restoring save point"""
        save = manager.create_save_point("Original content", 1, 5)

        restored = manager.restore_save_point(save.save_id)

        assert restored is not None
        assert restored.save_id == save.save_id
        assert restored.content == "Original content"

    def test_restore_save_point_not_found(self, manager):
        """Test restoring non-existent save point"""
        restored = manager.restore_save_point("nonexistent")
        assert restored is None

    def test_create_recovery_draft(self, manager):
        """Test creating recovery draft"""
        recovery = manager.create_recovery_draft(
            user_id=1,
            draft_type="chapter",
            draft_id=5,
            content="Recovered content"
        )

        assert recovery.recovery_id in manager.recoverable_drafts
        assert recovery.content == "Recovered content"
        assert recovery.recovered is False

    def test_get_recoverable_drafts(self, manager):
        """Test getting recoverable drafts"""
        # Create recovery drafts
        manager.create_recovery_draft(1, "chapter", 5, "Content 1")
        manager.create_recovery_draft(1, "novel", 6, "Content 2")
        manager.create_recovery_draft(2, "chapter", 7, "Content 3")  # Different user

        drafts = manager.get_recoverable_drafts(1)

        assert len(drafts) == 2
        assert all(d.user_id == 1 for d in drafts)

    def test_get_recoverable_drafts_filter_by_type(self, manager):
        """Test filtering recoverable drafts by type"""
        manager.create_recovery_draft(1, "chapter", 5, "Content 1")
        manager.create_recovery_draft(1, "novel", 6, "Content 2")

        chapter_drafts = manager.get_recoverable_drafts(1, draft_type="chapter")

        assert len(chapter_drafts) == 1
        assert chapter_drafts[0].draft_type == "chapter"

    def test_recover_draft(self, manager):
        """Test recovering a draft"""
        recovery = manager.create_recovery_draft(1, "chapter", 5, "Content")

        recovered = manager.recover_draft(recovery.recovery_id)

        assert recovered is not None
        assert recovered.recovered is True
        assert recovered.recovered_at is not None

    def test_detect_save_conflict(self, manager):
        """Test detecting save conflict"""
        # Create initial save
        manager.create_save_point("Original", 1, 5)

        # Detect conflict (local and remote both differ from original)
        conflict = manager.detect_save_conflict(
            local_content="Local changes",
            remote_content="Remote changes",
            user_id=1,
            novel_id=5
        )

        assert conflict is not None
        assert conflict.resolved is False
        assert len(manager.conflicts) == 1

    def test_detect_save_conflict_no_conflict(self, manager):
        """Test when no conflict exists"""
        # Local and remote are the same
        conflict = manager.detect_save_conflict(
            local_content="Same content",
            remote_content="Same content",
            user_id=1,
            novel_id=5
        )

        assert conflict is None

    def test_resolve_conflict_local(self, manager):
        """Test resolving conflict with local version"""
        # Create initial save
        manager.create_save_point("Original", 1, 5)

        # Create a conflict
        conflict = manager.detect_save_conflict(
            local_content="Local changes",
            remote_content="Remote changes",
            user_id=1,
            novel_id=5
        )

        assert conflict is not None

        # Resolve with local
        success = manager.resolve_conflict(conflict.conflict_id, "local")

        assert success is True
        assert conflict.resolved is True
        assert conflict.resolution == "local"

    def test_resolve_conflict_remote(self, manager):
        """Test resolving conflict with remote version"""
        # Create initial save
        manager.create_save_point("Original", 1, 5)

        conflict = manager.detect_save_conflict(
            local_content="Local changes",
            remote_content="Remote changes",
            user_id=1,
            novel_id=5
        )

        success = manager.resolve_conflict(conflict.conflict_id, "remote")

        assert success is True
        assert conflict.resolution == "remote"

    def test_resolve_conflict_merge(self, manager):
        """Test resolving conflict with merge"""
        # Create initial save
        manager.create_save_point("Original", 1, 5)

        conflict = manager.detect_save_conflict(
            local_content="Local",
            remote_content="Remote",
            user_id=1,
            novel_id=5
        )

        merged_content = "Merged content"
        success = manager.resolve_conflict(
            conflict.conflict_id,
            "merge",
            merge_content=merged_content
        )

        assert success is True
        assert conflict.resolution == "merge"

    def test_get_unresolved_conflicts(self, manager):
        """Test getting unresolved conflicts"""
        # Create initial saves
        manager.create_save_point("Original1", 1, 5)
        manager.create_save_point("Original2", 1, 6)

        # Create conflicts
        conflict1 = manager.detect_save_conflict("L1", "R1", 1, 5)
        conflict2 = manager.detect_save_conflict("L2", "R2", 1, 6)

        # Resolve one
        manager.resolve_conflict(conflict1.conflict_id, "local")

        unresolved = manager.get_unresolved_conflicts(1)

        assert len(unresolved) == 1
        assert unresolved[0].conflict_id == conflict2.conflict_id

    def test_get_save_status(self, manager):
        """Test getting save status"""
        # Initially idle
        status = manager.get_save_status(5)
        assert status == SaveStatus.IDLE

        # After save, should be saved
        manager.create_save_point("Content", 1, 5)
        status = manager.get_save_status(5)
        assert status == SaveStatus.SAVED

    def test_trigger_auto_save(self, manager):
        """Test triggering auto-save"""
        save = manager.trigger_auto_save(
            content="Auto-saved content",
            user_id=1,
            novel_id=5
        )

        assert save is not None
        assert save.save_type == SaveType.AUTO
        assert save.content == "Auto-saved content"

    def test_trigger_auto_save_too_soon(self, manager):
        """Test that auto-save respects interval"""
        # Create initial save
        manager.create_save_point("Content 1", 1, 5)

        # Try to auto-save again immediately (should not save)
        save = manager.trigger_auto_save("Content 2", 1, 5, force=False)

        # Should not save because interval hasn't passed
        assert save is None

    def test_trigger_auto_save_force(self, manager):
        """Test forcing auto-save regardless of interval"""
        manager.create_save_point("Content 1", 1, 5)

        # Force save
        save = manager.trigger_auto_save("Content 2", 1, 5, force=True)

        assert save is not None
        assert save.content == "Content 2"

    def test_should_auto_save(self, manager):
        """Test checking if auto-save should trigger"""
        # Never saved - should save
        assert manager.should_auto_save(5) is True

        # Just saved - should not save yet
        manager.create_save_point("Content", 1, 5)
        assert manager.should_auto_save(5) is False

    def test_cleanup_old_saves(self, manager):
        """Test cleaning up old saves"""
        # Create saves
        for i in range(15):  # Create 15 saves
            manager.create_save_point(f"Content {i}", 1, 5)

        # Clean up, keeping only 10 most recent
        cleaned = manager.cleanup_old_saves(1, keep_days=0, keep_count=10)

        assert cleaned >= 5  # At least 5 should be cleaned

    def test_get_save_statistics(self, manager):
        """Test getting save statistics"""
        # Create various saves
        manager.create_save_point("Content 1", 1, 5)
        manager.create_save_point("Content 2", 1, 5)
        manager.create_save_point("Content 3", 1, 6)

        stats = manager.get_save_statistics(1)

        assert stats["total_saves"] == 3
        assert stats["auto_saves"] == 3  # All are auto by default
        assert stats["unique_drafts"] == 2  # Novel 5 and 6

    def test_export_saves(self, manager):
        """Test exporting saves"""
        # Create saves
        manager.create_save_point("Content 1", 1, 5)
        manager.create_save_point("Content 2", 1, 5)

        exported = manager.export_saves(5)

        assert len(exported) == 2
        assert "content" in exported[0]
        assert "timestamp" in exported[0]

    def test_import_saves(self, manager):
        """Test importing saves"""
        save_data = [
            {
                "content": "Imported 1",
                "timestamp": datetime.now().isoformat(),
                "save_type": "manual",
                "word_count": 2,
                "cursor_position": 0
            },
            {
                "content": "Imported 2",
                "timestamp": datetime.now().isoformat(),
                "save_type": "auto",
                "word_count": 2,
                "cursor_position": 0
            }
        ]

        imported = manager.import_saves(save_data, user_id=1)

        assert imported == 2

    def test_clear_all_saves(self, manager):
        """Test clearing all saves for user"""
        # Create saves for user 1
        manager.create_save_point("Content 1", 1, 5)
        manager.create_save_point("Content 2", 1, 6)

        # Create save for user 2
        manager.create_save_point("Content 3", 2, 7)

        # Clear user 1's saves
        cleared = manager.clear_all_saves(1)

        assert cleared == 2

        # User 2's saves should remain
        user2_saves = manager.get_save_statistics(2)["total_saves"]
        assert user2_saves == 1


class TestIntegration:
    """Integration tests for auto-save manager"""

    def test_complete_auto_save_workflow(self):
        """Test complete auto-save workflow"""
        manager = AutoSaveManager(auto_save_interval=1)

        # User starts editing
        content_v1 = "Initial content"

        # Auto-save triggered
        save1 = manager.trigger_auto_save(content_v1, 1, 5)
        assert save1 is not None

        # User makes changes
        content_v2 = "Updated content with more text"

        # Wait for interval (simulate)
        import time
        time.sleep(1.1)

        # Auto-save should trigger now
        assert manager.should_auto_save(5) is True

        save2 = manager.trigger_auto_save(content_v2, 1, 5)
        assert save2 is not None
        assert save2.content == content_v2

        # Check history
        history = manager.get_save_history(5)
        assert len(history) >= 2

    def test_crash_recovery_workflow(self):
        """Test crash recovery workflow"""
        manager = AutoSaveManager()

        # User is editing when crash occurs
        recovery = manager.create_recovery_draft(
            user_id=1,
            draft_type="chapter",
            draft_id=5,
            content="Unsaved work",
            metadata={"chapter_number": 3}
        )

        # After restart, check for recoverable drafts
        drafts = manager.get_recoverable_drafts(1)
        assert len(drafts) == 1

        # User recovers the draft
        recovered = manager.recover_draft(recovery.recovery_id)
        assert recovered.recovered is True

        # Draft should no longer appear in recoverable list
        drafts_after = manager.get_recoverable_drafts(1)
        assert len(drafts_after) == 0

    def test_conflict_detection_and_resolution(self):
        """Test complete conflict workflow"""
        manager = AutoSaveManager()

        # Create initial save
        manager.create_save_point("Original content", 1, 5)

        # User A edits locally
        local_content = "User A's version with important changes"

        # User B edits remotely (or same user on different device)
        remote_content = "User B's version with different changes"

        # Conflict detected
        conflict = manager.detect_save_conflict(
            local_content=local_content,
            remote_content=remote_content,
            user_id=1,
            novel_id=5
        )

        assert conflict is not None

        # User chooses to keep local version
        manager.resolve_conflict(conflict.conflict_id, "local")

        # Verify resolution
        latest_save = manager.get_latest_save(5)
        assert latest_save.content == local_content

    def test_multi_draft_auto_save(self):
        """Test auto-save across multiple drafts"""
        manager = AutoSaveManager(auto_save_interval=30)

        # User has multiple drafts open
        manager.create_save_point("Novel content", 1, 1)
        manager.create_save_point("Chapter 1", 1, 1, chapter_number=1)
        manager.create_save_point("Chapter 2", 1, 1, chapter_number=2)

        # Each draft should have correct status
        status_novel = manager.get_save_status(1)
        status_ch1 = manager.get_save_status(1, chapter_number=1)
        status_ch2 = manager.get_save_status(1, chapter_number=2)

        assert status_novel == SaveStatus.SAVED
        assert status_ch1 == SaveStatus.SAVED
        assert status_ch2 == SaveStatus.SAVED

    def test_save_and_restore_cycle(self):
        """Test complete save and restore cycle"""
        manager = AutoSaveManager()

        # Create multiple save points
        saves = []
        for i in range(5):
            save = manager.create_save_point(
                content=f"Version {i}",
                user_id=1,
                novel_id=5,
                save_type=SaveType.MANUAL
            )
            saves.append(save)

        # Get history
        history = manager.get_save_history(5)
        assert len(history) == 5

        # Restore to an earlier version
        restored = manager.restore_save_point(saves[2].save_id)
        assert restored.content == "Version 2"

    def test_statistics_aggregation(self):
        """Test statistics across all user activity"""
        manager = AutoSaveManager()

        # Simulate user activity
        for i in range(10):
            manager.create_save_point(f"Auto save {i}", 1, 5)

        for i in range(5):
            manager.create_save_point(
                f"Manual save {i}",
                user_id=1,
                novel_id=5,
                save_type=SaveType.MANUAL
            )

        # Create initial save for conflict detection
        manager.create_save_point("Original", 1, 6)

        # Create some conflicts
        manager.detect_save_conflict("Local", "Remote", 1, 6)

        # Get statistics
        stats = manager.get_save_statistics(1)

        assert stats["total_saves"] == 16  # 10 auto + 5 manual + 1 initial
        assert stats["auto_saves"] == 11  # 10 auto + 1 initial
        assert stats["manual_saves"] == 5
        assert stats["unresolved_conflicts"] == 1
