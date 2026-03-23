"""
Tests for Reader Engagement System

Test suite for reader engagement, comments, reviews, and analytics.
"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, date
from unittest.mock import AsyncMock

from app.services.reader_engagement_system import (
    EngagementType,
    RatingScale,
    ReaderComment,
    ReaderReview,
    ReadingProgress,
    ReaderBookmark,
    EngagementMetrics,
    ReaderEngagementSystem
)


class TestEngagementType:
    def test_all_types(self):
        types = [
            EngagementType.COMMENT,
            EngagementType.REVIEW,
            EngagementType.RATING,
            EngagementType.BOOKMARK,
            EngagementType.HIGHLIGHT,
            EngagementType.FOLLOW
        ]
        assert len(types) >= 6


class TestRatingScale:
    def test_all_scales(self):
        scales = [
            RatingScale.FIVE_STAR,
            RatingScale.TEN_POINT,
            RatingScale.THUMBS_UP
        ]
        assert len(scales) >= 3


class TestReaderComment:
    def test_create_comment(self):
        comment = ReaderComment(
            comment_id="comment_1",
            content_id="novel_1",
            chapter_number=1,
            user_id="user_1",
            user_name="John",
            text="Great chapter!"
        )
        assert comment.text == "Great chapter!"
        assert comment.likes == 0
        assert comment.status == "active"

    def test_comment_with_parent(self):
        comment = ReaderComment(
            comment_id="comment_2",
            content_id="novel_1",
            user_id="user_2",
            user_name="Jane",
            text="I agree!",
            parent_id="comment_1"
        )
        assert comment.parent_id == "comment_1"


class TestReaderReview:
    def test_create_review(self):
        review = ReaderReview(
            review_id="review_1",
            content_id="novel_1",
            user_id="user_1",
            user_name="John",
            rating=5,
            title="Amazing!",
            text="Best novel ever"
        )
        assert review.rating == 5
        assert review.rating_scale == RatingScale.FIVE_STAR
        assert review.helpful_count == 0

    def test_review_different_scale(self):
        review = ReaderReview(
            review_id="review_2",
            content_id="novel_1",
            user_id="user_2",
            user_name="Jane",
            rating=8,
            rating_scale=RatingScale.TEN_POINT
        )
        assert review.rating == 8
        assert review.rating_scale == RatingScale.TEN_POINT


class TestReadingProgress:
    def test_create_progress(self):
        progress = ReadingProgress(
            progress_id="progress_1",
            content_id="novel_1",
            user_id="user_1",
            current_chapter=5,
            current_position=1000,
            percentage_complete=10.0
        )
        assert progress.current_chapter == 5
        assert progress.percentage_complete == 10.0

    def test_progress_with_completed_chapters(self):
        progress = ReadingProgress(
            progress_id="progress_2",
            content_id="novel_1",
            user_id="user_1",
            chapters_completed=[1, 2, 3, 4]
        )
        assert len(progress.chapters_completed) == 4


class TestReaderBookmark:
    def test_create_bookmark(self):
        bookmark = ReaderBookmark(
            bookmark_id="bookmark_1",
            content_id="novel_1",
            user_id="user_1",
            chapter_number=10,
            position=500,
            title="Great scene",
            note="Come back to this"
        )
        assert bookmark.chapter_number == 10
        assert bookmark.title == "Great scene"
        assert bookmark.note == "Come back to this"


class TestEngagementMetrics:
    def test_create_metrics(self):
        metrics = EngagementMetrics(
            metrics_id="metrics_1",
            content_id="novel_1"
        )
        assert metrics.total_comments == 0
        assert metrics.average_rating == 0.0

    def test_metrics_with_data(self):
        metrics = EngagementMetrics(
            metrics_id="metrics_2",
            content_id="novel_1",
            total_comments=100,
            total_reviews=50,
            average_rating=4.5,
            total_readers=1000,
            active_readers=500
        )
        assert metrics.total_comments == 100
        assert metrics.average_rating == 4.5
        assert metrics.completion_rate == 0.0


class TestReaderEngagementSystem:
    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def system(self, mock_db_session):
        return ReaderEngagementSystem(mock_db_session)

    @pytest.mark.asyncio
    async def test_add_comment(self, system):
        comment = await system.add_comment(
            content_id="novel_1",
            user_id="user_1",
            user_name="John",
            text="Great opening!",
            chapter_number=1
        )
        assert comment.text == "Great opening!"
        assert comment.chapter_number == 1
        assert comment.status == "active"

    @pytest.mark.asyncio
    async def test_add_comment_without_chapter(self, system):
        comment = await system.add_comment(
            content_id="novel_1",
            user_id="user_1",
            user_name="John",
            text="Great novel!"
        )
        assert comment.chapter_number is None
        assert comment.content_id == "novel_1"

    @pytest.mark.asyncio
    async def test_add_review_with_title(self, system):
        review = await system.add_review(
            content_id="novel_1",
            user_id="user_1",
            user_name="John",
            rating=5,
            title="Amazing",
            text="Best novel ever"
        )
        assert review.rating == 5
        assert review.title == "Amazing"
        assert review.text == "Best novel ever"

    @pytest.mark.asyncio
    async def test_add_review_simple(self, system):
        review = await system.add_review(
            content_id="novel_1",
            user_id="user_1",
            user_name="John",
            rating=4
        )
        assert review.rating == 4
        assert review.title == ""
        assert review.text == ""

    @pytest.mark.asyncio
    async def test_update_reading_progress(self, system):
        progress = await system.update_reading_progress(
            content_id="novel_1",
            user_id="user_1",
            chapter_number=5,
            position=1000
        )
        assert progress.current_chapter == 5
        assert progress.current_position == 1000
        assert progress.percentage_complete == 10.0  # 5/50 * 100

    @pytest.mark.asyncio
    async def test_update_progress_advanced_chapter(self, system):
        progress = await system.update_reading_progress(
            content_id="novel_1",
            user_id="user_1",
            chapter_number=25,
            position=5000
        )
        assert progress.current_chapter == 25
        assert progress.percentage_complete == 50.0  # 25/50 * 100

    @pytest.mark.asyncio
    async def test_get_engagement_metrics(self, system):
        metrics = await system.get_engagement_metrics(
            content_id="novel_1"
        )
        assert metrics.content_id == "novel_1"
        assert metrics.total_comments == 0
        assert metrics.total_reviews == 0
        assert metrics.total_readers == 0


class TestReaderEngagementIntegration:
    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def system(self, mock_db_session):
        return ReaderEngagementSystem(mock_db_session)

    @pytest.mark.asyncio
    async def test_full_reader_journey(self, system):
        # Reader starts reading
        progress = await system.update_reading_progress(
            content_id="novel_1",
            user_id="user_1",
            chapter_number=1,
            position=0
        )
        assert progress.current_chapter == 1

        # Reader comments
        comment = await system.add_comment(
            content_id="novel_1",
            user_id="user_1",
            user_name="Alice",
            text="Love the first chapter!",
            chapter_number=1
        )
        assert comment.text == "Love the first chapter!"

        # Reader progresses
        progress = await system.update_reading_progress(
            content_id="novel_1",
            user_id="user_1",
            chapter_number=10,
            position=5000
        )
        assert progress.current_chapter == 10

        # Reader leaves review
        review = await system.add_review(
            content_id="novel_1",
            user_id="user_1",
            user_name="Alice",
            rating=5,
            title="Great so far!",
            text="Can't wait to read more"
        )
        assert review.rating == 5

        # Get metrics
        metrics = await system.get_engagement_metrics("novel_1")
        assert metrics.content_id == "novel_1"
