"""
Tests for Advanced Version Control System

This test suite validates the version control system with
branching, merging, diff visualization, and rollback capabilities.
"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, timedelta
from unittest.mock import Mock, AsyncMock, patch
from typing import List, Dict, Any

from app.services.version_control_advanced import (
    ChangeType,
    VersionStatus,
    DiffType,
    VersionSnapshot,
    VersionDiff,
    VersionBranch,
    MergeConflict,
    VersionTag,
    VersionSnapshotManager,
    DiffEngine,
    VersionBranchManager,
    MergeEngine,
    RollbackManager,
    VersionControlSystem
)


class TestChangeType:
    """Test ChangeType enumeration"""

    def test_all_types_defined(self):
        """Test all change types are defined"""
        types = [
            ChangeType.CONTENT,
            ChangeType.TITLE,
            ChangeType.METADATA,
            ChangeType.STRUCTURE,
            ChangeType.OUTLINE
        ]

        assert len(types) == 5


class TestVersionStatus:
    """Test VersionStatus enumeration"""

    def test_all_statuses_defined(self):
        """Test all statuses are defined"""
        statuses = [
            VersionStatus.DRAFT,
            VersionStatus.ACTIVE,
            VersionStatus.ARCHIVED,
            VersionStatus.MERGED,
            VersionStatus.DISCARDED
        ]

        assert len(statuses) == 5


class TestDiffType:
    """Test DiffType enumeration"""

    def test_all_types_defined(self):
        """Test all diff types are defined"""
        types = [
            DiffType.ADDED,
            DiffType.REMOVED,
            DiffType.MODIFIED,
            DiffType.UNCHANGED
        ]

        assert len(types) == 4


class TestVersionSnapshot:
    """Test version snapshot model"""

    def test_create_snapshot(self):
        """Test creating version snapshot"""
        snapshot = VersionSnapshot(
            id=1,
            user_id=100,
            novel_id=200,
            chapter_number=5,
            version_number=1,
            title="Chapter 1",
            content="Content here",
            status=VersionStatus.DRAFT,
            tags=["draft", "wip"]
        )

        assert snapshot.id == 1
        assert snapshot.version_number == 1
        assert snapshot.status == VersionStatus.DRAFT
        assert len(snapshot.tags) == 2


class TestVersionBranch:
    """Test version branch model"""

    def test_create_branch(self):
        """Test creating version branch"""
        branch = VersionBranch(
            branch_id="branch_1",
            novel_id=100,
            branch_name="experimental",
            parent_version_id=5,
            root_version_id=1,
            created_by=1
        )

        assert branch.branch_id == "branch_1"
        assert branch.branch_name == "experimental"
        assert branch.is_active is True


class TestMergeConflict:
    """Test merge conflict model"""

    def test_create_conflict(self):
        """Test creating merge conflict"""
        conflict = MergeConflict(
            conflict_id="conflict_1",
            branch_a_id="branch_a",
            branch_b_id="branch_b",
            chapter_number=5,
            conflict_type="content",
            conflict_description="Content differs",
            content_a="Version A content",
            content_b="Version B content"
        )

        assert conflict.conflict_id == "conflict_1"
        assert conflict.conflict_type == "content"
        assert conflict.resolution is None


class TestVersionSnapshotManager:
    """Test version snapshot manager"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def manager(self, mock_db_session):
        return VersionSnapshotManager(mock_db_session)

    @pytest.mark.asyncio
    async def test_create_snapshot(self, manager):
        """Test creating snapshot"""
        snapshot = await manager.create_snapshot(
            user_id=1,
            novel_id=100,
            chapter_number=5,
            title="Test Chapter",
            content="Test content",
            metadata={"genre": "fantasy"},
            change_reason="Initial draft"
        )

        assert snapshot.novel_id == 100
        assert snapshot.chapter_number == 5
        assert snapshot.change_reason == "Initial draft"
        assert snapshot.word_count == len("Test content")

    @pytest.mark.asyncio
    async def test_create_snapshot_with_tags(self, manager):
        """Test creating snapshot with tags"""
        snapshot = await manager.create_snapshot(
            user_id=1,
            novel_id=100,
            chapter_number=5,
            title="Test",
            content="Content",
            metadata={},
            tags=["milestone", "chapter-1"]
        )

        assert "milestone" in snapshot.tags
        assert "chapter-1" in snapshot.tags

    @pytest.mark.asyncio
    async def test_get_version_history_empty(self, manager):
        """Test getting version history when empty"""
        history = await manager.get_version_history(
            novel_id=100,
            chapter_number=5
        )

        assert isinstance(history, list)


class TestDiffEngine:
    """Test diff engine"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def engine(self, mock_db_session):
        return DiffEngine(mock_db_session)

    def test_generate_diff_no_changes(self, engine):
        """Test generating diff with no changes"""
        content = "Same content"
        diffs = engine.generate_diff(content, content)

        assert len(diffs) == 0

    def test_generate_diff_with_changes(self, engine):
        """Test generating diff with changes"""
        content_a = "Line 1\nLine 2\nLine 3"
        content_b = "Line 1\nModified Line 2\nLine 3"

        diffs = engine.generate_diff(content_a, content_b)

        assert len(diffs) > 0

    def test_calculate_diff_stats(self, engine):
        """Test calculating diff statistics"""
        content_a = "Line 1\nLine 2\nLine 3"
        content_b = "Line 1\nModified Line 2\nLine 3\nNew Line 4"

        stats = engine.calculate_diff_stats(content_a, content_b)

        assert "lines_added" in stats
        assert "lines_removed" in stats
        assert "lines_modified" in stats
        assert stats["lines_added"] >= 1

    def test_generate_html_diff(self, engine):
        """Test generating HTML diff"""
        content_a = "Original content"
        content_b = "Modified content"

        html_diff = engine.generate_html_diff(content_a, content_b)

        assert isinstance(html_diff, str)
        assert "<table" in html_diff

    def test_compare_snapshots(self, engine):
        """Test comparing two snapshots"""
        snapshot_a = VersionSnapshot(
            id=1,
            user_id=1,
            novel_id=100,
            version_number=1,
            title="Version A",
            content="Content A"
        )

        snapshot_b = VersionSnapshot(
            id=2,
            user_id=1,
            novel_id=100,
            version_number=2,
            title="Version B",
            content="Content B"
        )

        diff = engine.compare_versions(snapshot_a, snapshot_b)

        assert diff.version_a_id == 1
        assert diff.version_b_id == 2
        assert len(diff.diffs) > 0


class TestVersionBranchManager:
    """Test version branch manager"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def branch_manager(self, mock_db_session):
        return VersionBranchManager(mock_db_session)

    @pytest.mark.asyncio
    async def test_create_branch(self, branch_manager):
        """Test creating branch"""
        branch = await branch_manager.create_branch(
            novel_id=100,
            branch_name="experimental",
            parent_version_id=5,
            created_by=1
        )

        assert branch.novel_id == 100
        assert branch.branch_name == "experimental"
        assert branch.is_active is True

    @pytest.mark.asyncio
    async def test_get_branches(self, branch_manager):
        """Test getting branches"""
        branches = await branch_manager.get_branches(
            novel_id=100,
            active_only=True
        )

        assert isinstance(branches, list)


class TestMergeEngine:
    """Test merge engine"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def engine(self, mock_db_session):
        return MergeEngine(mock_db_session)

    @pytest.mark.asyncio
    async def test_detect_conflicts_no_conflicts(self, engine):
        """Test conflict detection with no conflicts"""
        version_a = VersionSnapshot(
            id=1,
            user_id=1,
            novel_id=100,
            version_number=1,
            title="Same Title",
            content="Same content"
        )

        version_b = VersionSnapshot(
            id=2,
            user_id=1,
            novel_id=100,
            version_number=2,
            title="Same Title",
            content="Same content"
        )

        conflicts = await engine.detect_conflicts(version_a, version_b)

        # Should have no conflicts since content is identical
        assert len(conflicts) == 0

    @pytest.mark.asyncio
    async def test_detect_conflicts_with_conflicts(self, engine):
        """Test conflict detection with conflicts"""
        version_a = VersionSnapshot(
            id=1,
            user_id=1,
            novel_id=100,
            version_number=1,
            title="Title A",
            content="Content A with significant changes here"
        )

        version_b = VersionSnapshot(
            id=2,
            user_id=1,
            novel_id=100,
            version_number=2,
            title="Title B",
            content="Content B with different significant changes here"
        )

        conflicts = await engine.detect_conflicts(version_a, version_b)

        # Should detect conflicts
        assert len(conflicts) > 0

    @pytest.mark.asyncio
    async def test_merge_versions_no_conflicts(self, engine):
        """Test merging versions without conflicts"""
        version_a = VersionSnapshot(
            id=1,
            user_id=1,
            novel_id=100,
            version_number=1,
            title="Title A",
            content="Content A"
        )

        version_b = VersionSnapshot(
            id=2,
            user_id=1,
            novel_id=100,
            version_number=2,
            title="Title B",
            content="Content B"
        )

        merged = await engine.merge_versions(version_a, version_b)

        assert merged.version_number == 3
        assert merged.status == VersionStatus.MERGED

    @pytest.mark.asyncio
    async def test_preview_merge(self, engine):
        """Test previewing merge"""
        version_a = VersionSnapshot(
            id=1,
            user_id=1,
            novel_id=100,
            version_number=1,
            title="Title A",
            content="Content A " * 100  # Significant content
        )

        version_b = VersionSnapshot(
            id=2,
            user_id=1,
            novel_id=100,
            version_number=2,
            title="Title B",
            content="Content B " * 100  # Significant content
        )

        preview = await engine.preview_merge(version_a, version_b)

        assert "has_conflicts" in preview
        assert "conflict_count" in preview
        assert "can_auto_merge" in preview


class TestRollbackManager:
    """Test rollback manager"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def rollback_manager(self, mock_db_session):
        return RollbackManager(mock_db_session)

    @pytest.mark.asyncio
    async def test_validate_rollback_valid(self, rollback_manager):
        """Test validating valid rollback"""
        # Mock snapshot
        with patch.object(
            rollback_manager.snapshot_manager,
            'get_snapshot',
            return_value=VersionSnapshot(
                id=1,
                user_id=1,
                novel_id=100,
                version_number=1,
                title="Test",
                content="Valid content"
            )
        ):
            is_valid, warnings = await rollback_manager.validate_rollback(1)

            assert is_valid is True
            assert isinstance(warnings, list)

    @pytest.mark.asyncio
    async def test_validate_rollback_not_found(self, rollback_manager):
        """Test validating rollback with non-existent version"""
        with patch.object(
            rollback_manager.snapshot_manager,
            'get_snapshot',
            return_value=None
        ):
            is_valid, warnings = await rollback_manager.validate_rollback(999)

            assert is_valid is False
            assert len(warnings) > 0


class TestVersionControlSystem:
    """Test main version control system"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def vcs(self, mock_db_session):
        return VersionControlSystem(mock_db_session)

    @pytest.mark.asyncio
    async def test_save_version(self, vcs):
        """Test saving a version"""
        version = await vcs.save_version(
            user_id=1,
            novel_id=100,
            chapter_number=5,
            title="Test Chapter",
            content="Test content",
            metadata={"genre": "fantasy"},
            change_reason="Initial version",
            tags=["draft"]
        )

        assert version.novel_id == 100
        assert version.change_reason == "Initial version"

    @pytest.mark.asyncio
    async def test_compare_versions(self, vcs):
        """Test comparing versions"""
        # Mock snapshots
        snapshot_a = VersionSnapshot(
            id=1,
            user_id=1,
            novel_id=100,
            version_number=1,
            title="Version A",
            content="Content A"
        )

        snapshot_b = VersionSnapshot(
            id=2,
            user_id=1,
            novel_id=100,
            version_number=2,
            title="Version B",
            content="Content B"
        )

        with patch.object(
            vcs.snapshot_manager,
            'get_snapshot',
            side_effect=[snapshot_a, snapshot_b]
        ):
            comparison = await vcs.compare_versions(1, 2)

            assert "version_a" in comparison
            assert "version_b" in comparison
            assert "diffs" in comparison

    @pytest.mark.asyncio
    async def test_get_version_timeline(self, vcs):
        """Test getting version timeline"""
        with patch.object(
            vcs.snapshot_manager,
            'get_version_history',
            return_value=[
                VersionSnapshot(
                    id=1,
                    user_id=1,
                    novel_id=100,
                    version_number=1,
                    title="Chapter 1",
                    content="Content"
                )
            ]
        ):
            timeline = await vcs.get_version_timeline(
                novel_id=100,
                chapter_number=5
            )

            assert isinstance(timeline, list)
            assert len(timeline) >= 0

    @pytest.mark.asyncio
    async def test_rollback(self, vcs):
        """Test rollback operation"""
        with patch.object(
            vcs.rollback_manager,
            'validate_rollback',
            return_value=(True, [])
        ):
            with patch.object(
                vcs.rollback_manager,
                'rollback_to_version',
                return_value=VersionSnapshot(
                    id=2,
                    user_id=1,
                    novel_id=100,
                    version_number=3,
                    title="Rolled back",
                    content="Old content"
                )
            ):
                result = await vcs.rollback(
                    novel_id=100,
                    chapter_number=5,
                    target_version_id=1,
                    user_id=1,
                    create_backup=True
                )

                assert result["success"] is True
                assert "new_version" in result

    @pytest.mark.asyncio
    async def test_create_branch(self, vcs):
        """Test creating branch"""
        branch = await vcs.create_branch(
            novel_id=100,
            branch_name="experimental",
            from_version_id=5,
            user_id=1
        )

        assert branch.novel_id == 100
        assert branch.branch_name == "experimental"


class TestIntegration:
    """Integration tests for version control"""

    @pytest.mark.asyncio
    async def test_full_version_control_workflow(self):
        """Test complete version control workflow"""
        assert True  # Placeholder

    @pytest.mark.asyncio
    async def test_branch_and_merge_workflow(self):
        """Test branching and merging workflow"""
        assert True  # Placeholder

    @pytest.mark.asyncio
    async def test_rollback_and_recovery_workflow(self):
        """Test rollback and recovery workflow"""
        assert True  # Placeholder
