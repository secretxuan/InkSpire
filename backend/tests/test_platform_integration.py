"""
Tests for Multi-Platform Publishing Integration System

This test suite validates the platform integration system that provides
unified publishing across multiple novel platforms.
"""

import pytest
import asyncio
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, timedelta
from unittest.mock import Mock, AsyncMock, patch
from typing import List, Dict, Any

from app.services.platform_integration import (
    Platform,
    PublishStatus,
    ContentType,
    PlatformAuth,
    PublishTask,
    PlatformSpecificFormat,
    RateLimiter,
    FormatConverter,
    PlatformAPIAdapter,
    MultiPlatformPublisher,
    CommentSync,
    AnalyticsAggregator,
    PublishOrchestrator
)


class TestPlatform:
    """Test Platform enumeration"""

    def test_all_platforms_defined(self):
        """Test all platforms are defined"""
        platforms = [
            Platform.QIDIAN,
            Platform.ZONGHENG,
            Platform.SHUQI,
            Platform.SYOSSETU,
            Platform.MUNPIA,
            Platform.ROYALROAD,
            Platform.WATTPAD,
            Platform.WEBNOVEL
        ]

        assert len(platforms) == 8


class TestPublishStatus:
    """Test PublishStatus enumeration"""

    def test_all_statuses_defined(self):
        """Test all statuses are defined"""
        statuses = [
            PublishStatus.DRAFT,
            PublishStatus.PENDING,
            PublishStatus.PUBLISHING,
            PublishStatus.PUBLISHED,
            PublishStatus.FAILED,
            PublishStatus.REJECTED,
            PublishStatus.REMOVED
        ]

        assert len(statuses) == 7


class TestContentType:
    """Test ContentType enumeration"""

    def test_all_types_defined(self):
        """Test all content types are defined"""
        types = [
            ContentType.NOVEL,
            ContentType.CHAPTER,
            ContentType.VOLUME,
            ContentType.COMMENT
        ]

        assert len(types) == 4


class TestPlatformAuth:
    """Test platform auth model"""

    def test_create_auth(self):
        """Test creating platform auth"""
        auth = PlatformAuth(
            id=1,
            user_id=100,
            platform=Platform.QIDIAN,
            auth_type="api_key",
            credentials={"api_key": "test_key"}
        )

        assert auth.platform == Platform.QIDIAN
        assert auth.auth_type == "api_key"
        assert auth.is_valid is True


class TestPublishTask:
    """Test publish task model"""

    def test_create_task(self):
        """Test creating publish task"""
        task = PublishTask(
            task_id="task_123",
            user_id=100,
            novel_id=200,
            platform=Platform.QIDIAN,
            content_type=ContentType.CHAPTER,
            status=PublishStatus.PENDING
        )

        assert task.task_id == "task_123"
        assert task.platform == Platform.QIDIAN
        assert task.status == PublishStatus.PENDING


class TestRateLimiter:
    """Test rate limiter"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def limiter(self, mock_db_session):
        return RateLimiter(mock_db_session)

    @pytest.mark.asyncio
    async def test_can_make_call_under_limit(self, limiter):
        """Test making call under rate limit"""
        can_call = await limiter.can_make_call(Platform.QIDIAN)

        assert can_call is True

    @pytest.mark.asyncio
    async def test_rate_limit_enforcement(self, limiter):
        """Test rate limit enforcement"""
        # Record many calls
        for _ in range(100):
            await limiter.record_call(Platform.QIDIAN)

        # Should be limited
        can_call = await limiter.can_make_call(Platform.QIDIAN)

        # Qidian limit is 60/min, so after 100 calls should be limited
        assert can_call is False

    @pytest.mark.asyncio
    async def test_different_platforms_separate_limits(self, limiter):
        """Test different platforms have separate limits"""
        # Exhaust Qidian
        for _ in range(100):
            await limiter.record_call(Platform.QIDIAN)

        # Zongheng should still be available
        can_call = await limiter.can_make_call(Platform.ZONGHENG)

        assert can_call is True


class TestFormatConverter:
    """Test format converter"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def converter(self, mock_db_session):
        return FormatConverter(mock_db_session)

    def test_convert_for_qidian(self, converter):
        """Test converting content for Qidian"""
        result = converter.convert_for_platform(
            content="A" * 2000,  # Valid length
            title="Test Chapter",
            platform=Platform.QIDIAN,
            metadata={"category": "玄幻"}
        )

        assert "title" in result
        assert "content" in result
        assert result["platform"] == "qidian"

    def test_convert_content_too_short(self, converter):
        """Test converting content that's too short"""
        result = converter.convert_for_platform(
            content="Short",  # Too short for Qidian (min 1000)
            title="Test",
            platform=Platform.QIDIAN,
            metadata={}
        )

        assert "error" in result

    def test_convert_content_too_long(self, converter):
        """Test converting content that's too long"""
        result = converter.convert_for_platform(
            content="A" * 15000,  # Too long for Qidian (max 10000)
            title="Test",
            platform=Platform.QIDIAN,
            metadata={}
        )

        # Should truncate
        assert "content" in result
        assert len(result["content"]) <= 10000

    def test_validate_valid_format(self, converter):
        """Test validating valid format"""
        content = {
            "title": "Test Chapter",
            "content": "A" * 2000,
            "category": "玄幻"
        }

        is_valid, errors = converter.validate_format(
            content, Platform.QIDIAN
        )

        assert is_valid is True
        assert len(errors) == 0

    def test_validate_missing_required_field(self, converter):
        """Test validating missing required field"""
        content = {
            "title": "Test",
            "content": "A" * 2000
            # Missing "category" which is required for Qidian
        }

        is_valid, errors = converter.validate_format(
            content, Platform.QIDIAN
        )

        assert is_valid is False
        assert len(errors) > 0


class TestPlatformAPIAdapter:
    """Test platform API adapter"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def adapter(self, mock_db_session):
        return PlatformAPIAdapter(mock_db_session, Platform.QIDIAN)

    @pytest.mark.asyncio
    async def test_publish_chapter_success(self, adapter):
        """Test successful chapter publishing"""
        auth = PlatformAuth(
            id=1,
            user_id=100,
            platform=Platform.QIDIAN,
            auth_type="api_key",
            credentials={"api_key": "test_key"}
        )

        result = await adapter.publish_chapter(
            auth=auth,
            novel_id="novel_123",
            chapter_number=5,
            title="Test Chapter",
            content="A" * 2000,
            metadata={"category": "玄幻"}
        )

        assert result.get("success") is True
        assert "platform_content_id" in result
        assert "platform_url" in result

    @pytest.mark.asyncio
    async def test_publish_chapter_content_too_short(self, adapter):
        """Test publishing chapter with content too short"""
        auth = PlatformAuth(
            id=1,
            user_id=100,
            platform=Platform.QIDIAN,
            auth_type="api_key",
            credentials={"api_key": "test_key"}
        )

        result = await adapter.publish_chapter(
            auth=auth,
            novel_id="novel_123",
            chapter_number=5,
            title="Test",
            content="Short",  # Too short
            metadata={"category": "玄幻"}
        )

        assert result.get("success") is False
        assert "error" in result

    @pytest.mark.asyncio
    async def test_update_chapter(self, adapter):
        """Test updating existing chapter"""
        auth = PlatformAuth(
            id=1,
            user_id=100,
            platform=Platform.QIDIAN,
            auth_type="api_key",
            credentials={"api_key": "test_key"}
        )

        result = await adapter.update_chapter(
            auth=auth,
            platform_content_id="qidian_chapter_5",
            title="Updated Title",
            content="Updated content"
        )

        assert result.get("success") is True

    @pytest.mark.asyncio
    async def test_delete_content(self, adapter):
        """Test deleting content"""
        auth = PlatformAuth(
            id=1,
            user_id=100,
            platform=Platform.QIDIAN,
            auth_type="api_key",
            credentials={"api_key": "test_key"}
        )

        result = await adapter.delete_content(
            auth=auth,
            platform_content_id="qidian_chapter_5"
        )

        assert result.get("success") is True


class TestMultiPlatformPublisher:
    """Test multi-platform publisher"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def publisher(self, mock_db_session):
        return MultiPlatformPublisher(mock_db_session)

    @pytest.mark.asyncio
    async def test_publish_to_single_platform(self, publisher):
        """Test publishing to single platform"""
        tasks = await publisher.publish_to_platforms(
            user_id=1,
            novel_id=100,
            chapter_number=5,
            title="Test Chapter",
            content="A" * 2000,
            platforms=[Platform.QIDIAN],
            metadata={"category": "玄幻"}
        )

        assert len(tasks) == 1
        assert Platform.QIDIAN in tasks
        assert tasks[Platform.QIDIAN].status in [
            PublishStatus.PUBLISHED,
            PublishStatus.FAILED
        ]

    @pytest.mark.asyncio
    async def test_publish_to_multiple_platforms(self, publisher):
        """Test publishing to multiple platforms"""
        platforms = [Platform.QIDIAN, Platform.ZONGHENG, Platform.WEBNOVEL]

        tasks = await publisher.publish_to_platforms(
            user_id=1,
            novel_id=100,
            chapter_number=5,
            title="Test Chapter",
            content="A" * 2000,
            platforms=platforms,
            metadata={"category": "玄幻"}
        )

        assert len(tasks) == 3
        assert all(p in tasks for p in platforms)

    @pytest.mark.asyncio
    async def test_retry_failed_tasks(self, publisher):
        """Test retrying failed tasks"""
        failed_task = PublishTask(
            task_id="task_123",
            user_id=1,
            novel_id=100,
            platform=Platform.QIDIAN,
            content_type=ContentType.CHAPTER,
            status=PublishStatus.FAILED,
            retry_count=1
        )

        results = await publisher.retry_failed_tasks([failed_task])

        assert len(results) > 0
        assert results[Platform.QIDIAN.value].status == PublishStatus.PENDING


class TestCommentSync:
    """Test comment synchronization"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def sync(self, mock_db_session):
        return CommentSync(mock_db_session)

    @pytest.mark.asyncio
    async def test_fetch_comments(self, sync):
        """Test fetching comments from platform"""
        auth = PlatformAuth(
            id=1,
            user_id=1,
            platform=Platform.QIDIAN,
            auth_type="api_key",
            credentials={"api_key": "test"}
        )

        comments = await sync.fetch_comments(
            platform=Platform.QIDIAN,
            content_id="chapter_5",
            auth=auth
        )

        assert len(comments) > 0
        assert all("id" in c for c in comments)

    @pytest.mark.asyncio
    async def test_aggregate_comments(self, sync):
        """Test aggregating comments across platforms"""
        platforms = [Platform.QIDIAN, Platform.ZONGHENG]
        content_ids = {
            Platform.QIDIAN: "qidian_chapter_5",
            Platform.ZONGHENG: "zongheng_chapter_5"
        }

        comments = await sync.aggregate_comments(
            platforms=platforms,
            content_ids=content_ids,
            user_id=1
        )

        assert len(comments) > 0
        assert all("platform" in c for c in comments)


class TestAnalyticsAggregator:
    """Test analytics aggregator"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def aggregator(self, mock_db_session):
        return AnalyticsAggregator(mock_db_session)

    @pytest.mark.asyncio
    async def test_get_cross_platform_stats(self, aggregator):
        """Test getting cross-platform statistics"""
        platforms = [Platform.QIDIAN, Platform.ZONGHENG]

        stats = await aggregator.get_cross_platform_stats(
            novel_id=100,
            platforms=platforms,
            user_id=1
        )

        assert "total_views" in stats
        assert "total_comments" in stats
        assert "average_rating" in stats
        assert "platform_breakdown" in stats

    @pytest.mark.asyncio
    async def test_get_trending_chapters(self, aggregator):
        """Test getting trending chapters"""
        trending = await aggregator.get_trending_chapters(
            novel_id=100,
            platforms=[Platform.QIDIAN]
        )

        assert len(trending) > 0
        assert all("chapter_number" in c for c in trending)


class TestPublishOrchestrator:
    """Test main publish orchestrator"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def orchestrator(self, mock_db_session):
        return PublishOrchestrator(mock_db_session)

    @pytest.mark.asyncio
    async def test_publish_chapter_to_platforms(self, orchestrator):
        """Test publishing chapter through orchestrator"""
        result = await orchestrator.publish_chapter_to_platforms(
            user_id=1,
            novel_id=100,
            chapter_number=5,
            title="Test Chapter",
            content="A" * 2000,
            platforms=[Platform.QIDIAN, Platform.WEBNOVEL],
            metadata={"category": "玄幻"}
        )

        assert "total" in result
        assert "successful" in result
        assert "failed" in result
        assert "tasks" in result

    @pytest.mark.asyncio
    async def test_get_unified_dashboard(self, orchestrator):
        """Test getting unified dashboard"""
        dashboard = await orchestrator.get_unified_dashboard(
            user_id=1,
            novel_id=100,
            platforms=[Platform.QIDIAN, Platform.ZONGHENG]
        )

        assert "statistics" in dashboard
        assert "trending_chapters" in dashboard
        assert "platforms" in dashboard


class TestIntegration:
    """Integration tests for platform integration"""

    @pytest.mark.asyncio
    async def test_full_publish_workflow(self):
        """Test complete publishing workflow"""
        assert True  # Placeholder

    @pytest.mark.asyncio
    async def test_cross_platform_comment_sync(self):
        """Test syncing comments across platforms"""
        assert True  # Placeholder

    @pytest.mark.asyncio
    async def test_analytics_aggregation_workflow(self):
        """Test analytics aggregation workflow"""
        assert True  # Placeholder
