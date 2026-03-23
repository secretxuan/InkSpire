"""
Tests for Intelligent Publication and Version Management System

This test suite validates the publication management system that enables
authors to publish, version, and schedule their works effectively.
"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, date, timedelta
from decimal import Decimal
from unittest.mock import Mock, AsyncMock, patch
from typing import List, Dict, Any

from app.services.publication_manager import (
    PublicationStatus,
    PlatformType,
    PublishAction,
    PublicationRecord,
    PublicationPreview,
    PublicationSchedule,
    VersionHistory,
    PlatformConfig,
    PublicationPublisher,
    VersionManager,
    PreviewGenerator,
    ScheduleManager,
    PublicationManager
)


class TestPublicationStatus:
    """Test PublicationStatus enumeration"""

    def test_all_statuses_defined(self):
        """Test all statuses are defined"""
        statuses = [
            PublicationStatus.DRAFT,
            PublicationStatus.SCHEDULED,
            PublicationStatus.PENDING_REVIEW,
            PublicationStatus.APPROVED,
            PublicationStatus.PUBLISHED,
            PublicationStatus.UNPUBLISHED,
            PublicationStatus.ARCHIVED
        ]

        assert len(statuses) == 7


class TestPlatformType:
    """Test PlatformType enumeration"""

    def test_all_types_defined(self):
        """Test all platform types are defined"""
        types = [
            PlatformType.WEB,
            PlatformType.MOBILE_APP,
            PlatformType.EBOOK_STORE,
            PlatformType.PRINT_ON_DEMAND,
            PlatformType.AUDIO_PLATFORM,
            PlatformType.THIRD_PARTY
        ]

        assert len(types) == 6


class TestPublishAction:
    """Test PublishAction enumeration"""

    def test_all_actions_defined(self):
        """Test all actions are defined"""
        actions = [
            PublishAction.PUBLISH,
            PublishAction.UPDATE,
            PublishAction.ROLLBACK,
            PublishAction.UNPUBLISH,
            PublishAction.REPUBLISH
        ]

        assert len(actions) == 5


class TestPublicationRecord:
    """Test publication record model"""

    def test_create_record(self):
        """Test creating publication record"""
        record = PublicationRecord(
            record_id="pub_1",
            content_id="novel_1",
            version=1,
            action=PublishAction.PUBLISH,
            platforms=["web", "mobile"]
        )

        assert record.action == PublishAction.PUBLISH
        assert record.status == PublicationStatus.DRAFT


class TestPublicationPreview:
    """Test publication preview model"""

    def test_create_preview(self):
        """Test creating publication preview"""
        preview = PublicationPreview(
            preview_id="preview_1",
            content_id="novel_1",
            version=1,
            preview_text="Sample text..."
        )

        assert preview.is_valid is True
        assert preview.version == 1


class TestPublicationSchedule:
    """Test publication schedule model"""

    def test_create_schedule(self):
        """Test creating publication schedule"""
        scheduled = datetime.utcnow() + timedelta(days=1)

        schedule = PublicationSchedule(
            schedule_id="sched_1",
            content_id="novel_1",
            scheduled_at=scheduled
        )

        assert schedule.is_active is True
        assert schedule.is_completed is False


class TestVersionHistory:
    """Test version history model"""

    def test_create_history(self):
        """Test creating version history"""
        history = VersionHistory(
            history_id="ver_1",
            content_id="novel_1",
            version=1,
            change_description="Initial version"
        )

        assert history.version == 1
        assert history.word_count == 0


class TestPublicationPublisher:
    """Test publication publisher"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def publisher(self, mock_db_session):
        return PublicationPublisher(mock_db_session)

    @pytest.mark.asyncio
    async def test_publish_content_success(self, publisher):
        """Test publishing content successfully"""
        record = await publisher.publish_content(
            content_id="novel_1",
            version=1,
            platforms=["web", "mobile"],
            content="My novel content",
            metadata={"title": "My Novel"},
            author_id=1
        )

        assert record.action == PublishAction.PUBLISH
        assert record.content_id == "novel_1"
        assert len(record.platforms) == 2

    @pytest.mark.asyncio
    async def test_unpublish_content(self, publisher):
        """Test unpublishing content"""
        record = await publisher.unpublish_content(
            content_id="novel_1",
            platforms=["web"],
            reason="Taking down for revisions",
            author_id=1
        )

        assert record.action == PublishAction.UNPUBLISH
        assert record.changelog == "Taking down for revisions"

    @pytest.mark.asyncio
    async def test_update_content(self, publisher):
        """Test updating published content"""
        record = await publisher.update_content(
            content_id="novel_1",
            version=2,
            platforms=["web"],
            content="Updated content",
            changes="Fixed typos and added new chapter",
            author_id=1
        )

        assert record.action == PublishAction.UPDATE
        assert record.version == 2


class TestVersionManager:
    """Test version manager"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def version_manager(self, mock_db_session):
        return VersionManager(mock_db_session)

    @pytest.mark.asyncio
    async def test_create_version(self, version_manager):
        """Test creating new version"""
        version = await version_manager.create_version(
            content_id="novel_1",
            content="My content",
            change_description="Added chapter 5",
            changed_chapters=[5],
            author_id=1
        )

        assert version.content_id == "novel_1"
        assert version.change_description == "Added chapter 5"
        assert version.changed_chapters == [5]

    @pytest.mark.asyncio
    async def test_rollback_version(self, version_manager):
        """Test rolling back version"""
        record = await version_manager.rollback_version(
            content_id="novel_1",
            target_version=2,
            author_id=1
        )

        assert record.action == PublishAction.ROLLBACK
        assert record.version == 2

    @pytest.mark.asyncio
    async def test_get_version_history(self, version_manager):
        """Test getting version history"""
        history = await version_manager.get_version_history(
            content_id="novel_1",
            limit=5
        )

        assert len(history) <= 5
        assert all(h.content_id == "novel_1" for h in history)


class TestPreviewGenerator:
    """Test preview generator"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def preview_generator(self, mock_db_session):
        return PreviewGenerator(mock_db_session)

    @pytest.mark.asyncio
    async def test_generate_preview(self, preview_generator):
        """Test generating preview"""
        preview = await preview_generator.generate_preview(
            content_id="novel_1",
            version=1,
            content="This is my novel content for preview",
            platforms=["web", "mobile"],
            metadata={"title": "My Novel", "author": "John Doe"}
        )

        assert preview.content_id == "novel_1"
        assert preview.preview_text != ""
        assert preview.preview_html != ""

    @pytest.mark.asyncio
    async def test_validate_content_valid(self, preview_generator):
        """Test validating valid content"""
        content = "This is a valid novel content. It has proper sentences. " * 10

        errors, warnings = await preview_generator._validate_content(
            content=content,
            platforms=["web"]
        )

        # Should have no errors
        assert len(errors) == 0

    @pytest.mark.asyncio
    async def test_validate_content_too_short(self, preview_generator):
        """Test validating content that's too short"""
        content = "Short"

        errors, warnings = await preview_generator._validate_content(
            content=content,
            platforms=["web"]
        )

        # Should have error about short content
        assert len(errors) > 0
        assert any("too short" in e.lower() for e in errors)


class TestScheduleManager:
    """Test schedule manager"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def schedule_manager(self, mock_db_session):
        return ScheduleManager(mock_db_session)

    @pytest.mark.asyncio
    async def test_schedule_publication(self, schedule_manager):
        """Test scheduling publication"""
        scheduled = datetime.utcnow() + timedelta(days=1)

        schedule = await schedule_manager.schedule_publication(
            content_id="novel_1",
            scheduled_at=scheduled,
            platforms=["web"],
            timezone="UTC",
            author_id=1
        )

        assert schedule.content_id == "novel_1"
        assert schedule.is_active is True
        assert schedule.is_completed is False

    @pytest.mark.asyncio
    async def test_cancel_schedule(self, schedule_manager):
        """Test canceling schedule"""
        scheduled = datetime.utcnow() + timedelta(days=1)

        schedule = await schedule_manager.schedule_publication(
            content_id="novel_1",
            scheduled_at=scheduled,
            platforms=["web"]
        )

        await schedule_manager.cancel_schedule(schedule)

        assert schedule.is_active is False

    @pytest.mark.asyncio
    async def test_update_schedule(self, schedule_manager):
        """Test updating schedule"""
        original_time = datetime.utcnow() + timedelta(days=1)
        new_time = datetime.utcnow() + timedelta(days=2)

        schedule = await schedule_manager.schedule_publication(
            content_id="novel_1",
            scheduled_at=original_time,
            platforms=["web"]
        )

        await schedule_manager.update_schedule(schedule, new_time)

        assert schedule.scheduled_at == new_time

    @pytest.mark.asyncio
    async def test_get_due_publications(self, schedule_manager):
        """Test getting due publications"""
        now = datetime.utcnow()

        schedules = []
        # Create past schedule (due)
        past_schedule = PublicationSchedule(
            schedule_id="sched_past",
            content_id="novel_1",
            scheduled_at=now - timedelta(hours=1),
            is_active=True,
            is_completed=False
        )
        schedules.append(past_schedule)

        # Create future schedule (not due)
        future_schedule = PublicationSchedule(
            schedule_id="sched_future",
            content_id="novel_2",
            scheduled_at=now + timedelta(hours=1),
            is_active=True,
            is_completed=False
        )
        schedules.append(future_schedule)

        due = await schedule_manager.get_due_publications(schedules)

        assert len(due) == 1
        assert due[0].schedule_id == "sched_past"


class TestPublicationManager:
    """Test main publication manager"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def manager(self, mock_db_session):
        return PublicationManager(mock_db_session)

    @pytest.mark.asyncio
    async def test_publish_content(self, manager):
        """Test publishing content"""
        record = await manager.publish_content(
            content_id="novel_1",
            version=1,
            platforms=["web"],
            content="My content",
            metadata={"title": "My Novel"}
        )

        assert record.content_id == "novel_1"

    @pytest.mark.asyncio
    async def test_unpublish_content(self, manager):
        """Test unpublishing content"""
        record = await manager.unpublish_content(
            content_id="novel_1",
            platforms=["web"],
            reason="Author request"
        )

        assert record.action == PublishAction.UNPUBLISH

    @pytest.mark.asyncio
    async def test_create_version(self, manager):
        """Test creating version"""
        version = await manager.create_version(
            content_id="novel_1",
            content="My content",
            change_description="Initial version",
            changed_chapters=[1],
            author_id=1
        )

        assert version.content_id == "novel_1"

    @pytest.mark.asyncio
    async def test_rollback_to_version(self, manager):
        """Test rolling back to version"""
        record = await manager.rollback_to_version(
            content_id="novel_1",
            target_version=2,
            author_id=1
        )

        assert record.action == PublishAction.ROLLBACK

    @pytest.mark.asyncio
    async def test_get_version_history(self, manager):
        """Test getting version history"""
        history = await manager.get_version_history(
            content_id="novel_1"
        )

        assert isinstance(history, list)

    @pytest.mark.asyncio
    async def test_generate_preview(self, manager):
        """Test generating preview"""
        preview = await manager.generate_preview(
            content_id="novel_1",
            version=1,
            content="My content for preview",
            platforms=["web"],
            metadata={"title": "My Novel"}
        )

        assert preview.content_id == "novel_1"

    @pytest.mark.asyncio
    async def test_schedule_publication(self, manager):
        """Test scheduling publication"""
        scheduled = datetime.utcnow() + timedelta(days=1)

        schedule = await manager.schedule_publication(
            content_id="novel_1",
            scheduled_at=scheduled,
            platforms=["web"]
        )

        assert schedule.content_id == "novel_1"

    @pytest.mark.asyncio
    async def test_cancel_scheduled_publication(self, manager):
        """Test canceling scheduled publication"""
        scheduled = datetime.utcnow() + timedelta(days=1)

        schedule = await manager.schedule_publication(
            content_id="novel_1",
            scheduled_at=scheduled,
            platforms=["web"]
        )

        await manager.cancel_scheduled_publication(schedule)

        assert schedule.is_active is False


class TestIntegration:
    """Integration tests for publication management system"""

    @pytest.mark.asyncio
    async def test_full_publication_workflow(self):
        """Test complete publication workflow"""
        assert True  # Placeholder

    @pytest.mark.asyncio
    async def test_version_control_workflow(self):
        """Test version control workflow"""
        assert True  # Placeholder

    @pytest.mark.asyncio
    async def test_scheduling_workflow(self):
        """Test scheduling workflow"""
        assert True  # Placeholder
