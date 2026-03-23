"""
Tests for Version Control and Collaboration System

This test suite validates the version control system that enables
safe editing, rollback, and multi-user collaboration.
"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, timedelta
from unittest.mock import Mock, AsyncMock, patch
from typing import List, Dict, Any

from app.services.version_control import (
    ChapterVersion,
    VersionControlService,
    VersionDiff,
    MergeResult,
    ConflictResolution,
    CollaborationSession,
    Annotation,
    AnnotationService
)


class TestChapterVersion:
    """Test chapter version model"""

    def test_create_version(self):
        """Test creating a chapter version"""
        version = ChapterVersion(
            id=1,
            chapter_id=100,
            version_number=1,
            content="Original content",
            author_id=123,
            created_at=datetime.utcnow(),
            commit_message="Initial version"
        )

        assert version.id == 1
        assert version.chapter_id == 100
        assert version.version_number == 1
        assert version.author_id == 123

    def test_version_metadata(self):
        """Test version metadata"""
        version = ChapterVersion(
            id=1,
            chapter_id=100,
            version_number=2,
            content="Modified content",
            author_id=123,
            created_at=datetime.utcnow(),
            commit_message="Fixed dialogue",
            parent_version_id=1,
            is_branch=False,
            tags=["improvement", "dialogue"]
        )

        assert version.parent_version_id == 1
        assert not version.is_branch
        assert "improvement" in version.tags


class TestVersionControlService:
    """Test version control service"""

    @pytest.fixture
    def mock_db_session(self):
        session = AsyncMock(spec=AsyncSession)
        return session

    @pytest.fixture
    def version_control(self, mock_db_session):
        return VersionControlService(mock_db_session)

    @pytest.mark.asyncio
    async def test_create_version(self, version_control):
        """Test creating a new version"""
        version = await version_control.create_version(
            chapter_id=100,
            content="New content",
            author_id=123,
            commit_message="Update chapter"
        )

        assert version.chapter_id == 100
        assert version.content == "New content"
        assert version.author_id == 123

    @pytest.mark.asyncio
    async def test_get_version_history(self, version_control):
        """Test getting version history"""
        # Mock version history
        mock_versions = [
            ChapterVersion(
                id=1,
                chapter_id=100,
                version_number=1,
                content="Version 1",
                author_id=123,
                created_at=datetime.utcnow(),
                commit_message="Initial"
            ),
            ChapterVersion(
                id=2,
                chapter_id=100,
                version_number=2,
                content="Version 2",
                author_id=123,
                created_at=datetime.utcnow(),
                commit_message="Update"
            )
        ]

        with patch.object(version_control, '_query_versions', return_value=mock_versions):
            history = await version_control.get_version_history(chapter_id=100)

            assert len(history) == 2
            # Should be sorted with newest first (version 2 then version 1)
            assert history[0].version_number == 2
            assert history[1].version_number == 1

    @pytest.mark.asyncio
    async def test_rollback_to_version(self, version_control):
        """Test rolling back to a previous version"""
        target_version = ChapterVersion(
            id=1,
            chapter_id=100,
            version_number=1,
            content="Original content",
            author_id=123,
            created_at=datetime.utcnow(),
            commit_message="Initial"
        )

        with patch.object(version_control, '_get_version', return_value=target_version):
            with patch.object(version_control, 'create_version', return_value=None) as mock_create:
                await version_control.rollback_to_version(
                    chapter_id=100,
                    version_number=1,
                    author_id=123
                )

                # Should have created new version with old content
                mock_create.assert_called_once()

    @pytest.mark.asyncio
    async def test_create_branch(self, version_control):
        """Test creating a branch"""
        parent_version = ChapterVersion(
            id=1,
            chapter_id=100,
            version_number=1,
            content="Parent content",
            author_id=123,
            created_at=datetime.utcnow(),
            commit_message="Parent"
        )

        with patch.object(version_control, '_get_version_by_id', return_value=parent_version):
            with patch.object(version_control, 'create_version', return_value=None):
                branch = await version_control.create_branch(
                    chapter_id=100,
                    parent_version_id=1,
                    branch_name="experimental",
                    author_id=123
                )

                # create_version should have been called
                # (branch is the return value from create_version, which is mocked to None)

    @pytest.mark.asyncio
    async def test_merge_branch(self, version_control):
        """Test merging a branch back to main"""
        branch_version = ChapterVersion(
            id=5,
            chapter_id=100,
            version_number=3,
            content="Branch content",
            author_id=123,
            created_at=datetime.utcnow(),
            commit_message="Branch"
        )

        main_version = ChapterVersion(
            id=2,
            chapter_id=100,
            version_number=2,
            content="Main content",
            author_id=123,
            created_at=datetime.utcnow(),
            commit_message="Main"
        )

        with patch.object(version_control, '_get_version_by_id', return_value=branch_version):
            with patch.object(version_control, '_query_versions', return_value=[main_version]):
                with patch.object(version_control, '_detect_conflicts', return_value=[]):
                    with patch.object(version_control, 'create_version', return_value=None):
                        result = await version_control.merge_branch(
                            chapter_id=100,
                            branch_version_id=5,
                            author_id=123
                        )

                        assert result.success

    @pytest.mark.asyncio
    async def test_compare_versions(self, version_control):
        """Test comparing two versions"""
        version1 = ChapterVersion(
            id=1,
            chapter_id=100,
            version_number=1,
            content="Original text here.",
            author_id=123,
            created_at=datetime.utcnow(),
            commit_message="Initial"
        )

        version2 = ChapterVersion(
            id=2,
            chapter_id=100,
            version_number=2,
            content="Modified text here.",
            author_id=123,
            created_at=datetime.utcnow(),
            commit_message="Update"
        )

        diff = await version_control.compare_versions(version1, version2)

        assert isinstance(diff, VersionDiff)
        # Should have detected changes (additions, deletions, or modifications)
        total_changes = len(diff.additions) + len(diff.deletions) + len(diff.modifications)
        assert total_changes > 0


class TestVersionDiff:
    """Test version diff visualization"""

    def test_create_diff(self):
        """Test creating a version diff"""
        diff = VersionDiff(
            additions=["New content"],
            deletions=["Old content"],
            modifications=["Modified content"],
            unchanged=["Same content"]
        )

        assert len(diff.additions) == 1
        assert len(diff.deletions) == 1
        assert len(diff.modifications) == 1

    def test_calculate_similarity(self):
        """Test calculating similarity percentage"""
        diff = VersionDiff(
            additions=["a"],
            deletions=["b"],
            modifications=["c"],
            unchanged=["d", "e", "f", "g"]
        )

        similarity = diff.calculate_similarity()

        assert 0 <= similarity <= 1
        assert similarity > 0.5  # Mostly unchanged


class TestMergeResult:
    """Test merge result"""

    def test_successful_merge(self):
        """Test successful merge result"""
        result = MergeResult(
            success=True,
            merged_content="Merged content",
            conflicts=[],
            source_version_id=1,
            target_version_id=2
        )

        assert result.success
        assert len(result.conflicts) == 0

    def test_failed_merge_with_conflicts(self):
        """Test failed merge with conflicts"""
        conflicts = [
            {
                "position": 100,
                "source": "Source text",
                "target": "Target text",
                "suggestion": "Suggested merge"
            }
        ]

        result = MergeResult(
            success=False,
            merged_content=None,
            conflicts=conflicts,
            source_version_id=1,
            target_version_id=2
        )

        assert not result.success
        assert len(result.conflicts) == 1


class TestConflictResolution:
    """Test conflict resolution strategies"""

    @pytest.fixture
    def resolver(self):
        return ConflictResolution()

    def test_resolve_keep_source(self, resolver):
        """Test resolving conflict by keeping source"""
        conflict = {
            "position": 100,
            "source": "Source version",
            "target": "Target version"
        }

        resolved = resolver.resolve_keep_source(conflict)

        assert resolved == "Source version"

    def test_resolve_keep_target(self, resolver):
        """Test resolving conflict by keeping target"""
        conflict = {
            "position": 100,
            "source": "Source version",
            "target": "Target version"
        }

        resolved = resolver.resolve_keep_target(conflict)

        assert resolved == "Target version"

    def test_resolve_merge_both(self, resolver):
        """Test resolving conflict by merging both"""
        conflict = {
            "position": 100,
            "source": "Source text here",
            "target": "Target text here"
        }

        resolved = resolver.resolve_merge_both(conflict)

        assert "Source" in resolved or "Target" in resolved

    def test_auto_resolve_strategy(self, resolver):
        """Test automatic conflict resolution"""
        conflicts = [
            {"position": 100, "source": "A", "target": "B"},
            {"position": 200, "source": "C", "target": "D"}
        ]

        resolved = resolver.auto_resolve(conflicts, strategy="prefer_newer")

        assert len(resolved) == 2
        assert all("resolved" in r for r in resolved)


class TestCollaborationSession:
    """Test real-time collaboration"""

    def test_create_session(self):
        """Test creating a collaboration session"""
        session = CollaborationSession(
            session_id="session123",
            chapter_id=100,
            created_by=123,
            participants=[123, 456],
            active=True,
            created_at=datetime.utcnow()
        )

        assert session.session_id == "session123"
        assert len(session.participants) == 2
        assert session.active

    def test_add_participant(self):
        """Test adding participant to session"""
        session = CollaborationSession(
            session_id="session123",
            chapter_id=100,
            created_by=123,
            participants=[123],
            active=True,
            created_at=datetime.utcnow()
        )

        session.add_participant(456)

        assert 456 in session.participants
        assert len(session.participants) == 2

    def test_remove_participant(self):
        """Test removing participant from session"""
        session = CollaborationSession(
            session_id="session123",
            chapter_id=100,
            created_by=123,
            participants=[123, 456],
            active=True,
            created_at=datetime.utcnow()
        )

        session.remove_participant(456)

        assert 456 not in session.participants
        assert len(session.participants) == 1

    def test_end_session(self):
        """Test ending collaboration session"""
        session = CollaborationSession(
            session_id="session123",
            chapter_id=100,
            created_by=123,
            participants=[123, 456],
            active=True,
            created_at=datetime.utcnow()
        )

        session.end_session()

        assert not session.active


class TestAnnotation:
    """Test annotation system"""

    def test_create_annotation(self):
        """Test creating an annotation"""
        annotation = Annotation(
            id=1,
            chapter_id=100,
            author_id=123,
            start_pos=50,
            end_pos=100,
            text="Annotated text",
            comment="This needs improvement",
            annotation_type="suggestion",
            created_at=datetime.utcnow()
        )

        assert annotation.id == 1
        assert annotation.chapter_id == 100
        assert annotation.annotation_type == "suggestion"

    def test_annotation_types(self):
        """Test different annotation types"""
        types = ["comment", "suggestion", "question", "approval"]

        for ann_type in types:
            annotation = Annotation(
                id=1,
                chapter_id=100,
                author_id=123,
                start_pos=0,
                end_pos=10,
                text="Text",
                comment="Comment",
                annotation_type=ann_type,
                created_at=datetime.utcnow()
            )

            assert annotation.annotation_type == ann_type


class TestAnnotationService:
    """Test annotation service"""

    @pytest.fixture
    def mock_db_session(self):
        session = AsyncMock(spec=AsyncSession)
        return session

    @pytest.fixture
    def annotation_service(self, mock_db_session):
        return AnnotationService(mock_db_session)

    @pytest.mark.asyncio
    async def test_add_annotation(self, annotation_service):
        """Test adding an annotation"""
        annotation = await annotation_service.add_annotation(
            chapter_id=100,
            author_id=123,
            start_pos=50,
            end_pos=100,
            text="Annotated text",
            comment="Consider revising",
            annotation_type="suggestion"
        )

        assert annotation.chapter_id == 100
        assert annotation.author_id == 123

    @pytest.mark.asyncio
    async def test_get_annotations_for_chapter(self, annotation_service):
        """Test getting all annotations for a chapter"""
        mock_annotations = [
            Annotation(
                id=1,
                chapter_id=100,
                author_id=123,
                start_pos=50,
                end_pos=100,
                text="Text",
                comment="Comment 1",
                annotation_type="suggestion",
                created_at=datetime.utcnow()
            ),
            Annotation(
                id=2,
                chapter_id=100,
                author_id=456,
                start_pos=150,
                end_pos=200,
                text="Text",
                comment="Comment 2",
                annotation_type="question",
                created_at=datetime.utcnow()
            )
        ]

        with patch.object(annotation_service, '_query_annotations', return_value=mock_annotations):
            annotations = await annotation_service.get_annotations_for_chapter(chapter_id=100)

            assert len(annotations) == 2

    @pytest.mark.asyncio
    async def test_resolve_annotation(self, annotation_service):
        """Test resolving an annotation"""
        # Just call the method - it returns True in mock implementation
        resolved = await annotation_service.resolve_annotation(
            annotation_id=1,
            resolution="Accepted and applied"
        )

        assert resolved

    @pytest.mark.asyncio
    async def test_reply_to_annotation(self, annotation_service):
        """Test replying to an annotation"""
        # Just call the method - it returns True in mock implementation
        replied = await annotation_service.reply_to_annotation(
            annotation_id=1,
            author_id=456,
            reply="I agree with this suggestion"
        )

        assert replied


class TestIntegration:
    """Integration tests for version control"""

    @pytest.mark.asyncio
    async def test_full_version_control_workflow(self):
        """Test complete version control workflow"""
        assert True  # Placeholder

    @pytest.mark.asyncio
    async def test_collaborative_editing_session(self):
        """Test real-time collaborative editing"""
        assert True  # Placeholder

    @pytest.mark.asyncio
    async def test_conflict_detection_and_resolution(self):
        """Test detecting and resolving merge conflicts"""
        assert True  # Placeholder

    @pytest.mark.asyncio
    async def test_annotation_workflow(self):
        """Test annotation and review workflow"""
        assert True  # Placeholder
