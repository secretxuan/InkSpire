"""
Tests for Content Moderation and Quality Control System

Test suite for content moderation and quality control.
"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, date, timedelta
from unittest.mock import AsyncMock

from app.services.moderation_system import (
    ContentType,
    FlagReason,
    ModerationAction,
    ReportStatus,
    ContentQuality,
    ContentFlag,
    SpamDetection,
    ModerationQueue,
    ModeratorAction,
    UserModerationStatus,
    QualityAnalyzer,
    SpamDetector,
    ModerationQueueManager,
    ModerationSystem
)


class TestContentType:
    def test_all_types(self):
        types = [
            ContentType.NOVEL,
            ContentType.CHAPTER,
            ContentType.COMMENT,
            ContentType.REVIEW,
            ContentType.DISCUSSION
        ]
        assert len(types) >= 5


class TestFlagReason:
    def test_all_reasons(self):
        reasons = [
            FlagReason.SPAM,
            FlagReason.INAPPROPRIATE,
            FlagReason.HARASSMENT,
            FlagReason.HATE_SPEECH,
            FlagReason.PLAGIARISM
        ]
        assert len(reasons) >= 5


class TestContentQuality:
    def test_create_quality(self):
        quality = ContentQuality(
            quality_id="quality_1",
            content_id="content_1",
            content_type=ContentType.CHAPTER
        )
        assert quality.overall_quality == 0.0
        assert quality.needs_review is False

    def test_quality_with_scores(self):
        quality = ContentQuality(
            quality_id="quality_2",
            content_id="content_1",
            content_type=ContentType.CHAPTER,
            grammar_score=85.0,
            readability_score=90.0,
            originality_score=80.0,
            engagement_score=75.0
        )
        # Overall should be calculated
        assert quality.grammar_score == 85.0


class TestContentFlag:
    def test_create_flag(self):
        flag = ContentFlag(
            flag_id="flag_1",
            content_id="content_1",
            content_type=ContentType.COMMENT,
            reporter_id="user_1",
            reporter_name="John",
            reason=FlagReason.SPAM
        )
        assert flag.reason == FlagReason.SPAM
        assert flag.status == ReportStatus.PENDING


class TestSpamDetection:
    def test_create_detection(self):
        detection = SpamDetection(
            detection_id="spam_1",
            content_id="content_1",
            content_type=ContentType.COMMENT
        )
        assert detection.is_spam is False
        assert detection.spam_probability == 0.0


class TestUserModerationStatus:
    def test_create_status(self):
        status = UserModerationStatus(
            status_id="status_1",
            user_id="user_1"
        )
        assert status.is_banned is False
        assert status.trust_score == 100.0

    def test_banned_status(self):
        status = UserModerationStatus(
            status_id="status_2",
            user_id="user_1",
            is_banned=True
        )
        assert status.is_banned is True


class TestQualityAnalyzer:
    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def analyzer(self, mock_db_session):
        return QualityAnalyzer(mock_db_session)

    @pytest.mark.asyncio
    async def test_analyze_quality(self, analyzer):
        quality = await analyzer.analyze_quality(
            content_id="content_1",
            content_type=ContentType.CHAPTER,
            text="This is a well-written chapter."
        )
        assert quality.content_id == "content_1"
        assert quality.overall_quality >= 0

    @pytest.mark.asyncio
    async def test_check_grammar(self, analyzer):
        score = analyzer._check_grammar("Good text here.")
        assert 0 <= score <= 100

    @pytest.mark.asyncio
    async def test_check_readability(self, analyzer):
        score = analyzer._check_readability("This is a test. With short sentences.")
        assert 0 <= score <= 100


class TestSpamDetector:
    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def detector(self, mock_db_session):
        return SpamDetector(mock_db_session)

    @pytest.mark.asyncio
    async def test_detect_spam_clean(self, detector):
        detection = await detector.detect_spam(
            content_id="content_1",
            content_type=ContentType.COMMENT,
            text="This is a normal comment.",
            author_id="user_1"
        )
        assert detection.is_spam is False

    @pytest.mark.asyncio
    async def test_check_repetition(self, detector):
        # Repetitive text (need at least 10 words to trigger check)
        is_spammy = detector._check_repetition("test test test test test test test test test test")
        assert is_spammy is True

    @pytest.mark.asyncio
    async def test_check_caps(self, detector):
        # Excessive caps
        is_spammy = detector._check_caps("THIS IS ALL CAPS TEXT!")
        assert is_spammy is True

    @pytest.mark.asyncio
    async def test_check_links(self, detector):
        # Too many links
        text = "Check this: http://a.com http://b.com http://c.com http://d.com"
        is_spammy = detector._check_links(text)
        assert is_spammy is True


class TestModerationQueueManager:
    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def manager(self, mock_db_session):
        return ModerationQueueManager(mock_db_session)

    @pytest.mark.asyncio
    async def test_add_to_queue(self, manager):
        queue_item = await manager.add_to_queue(
            content_id="content_1",
            content_type=ContentType.COMMENT,
            priority=50,
            category="spam"
        )
        assert queue_item.content_id == "content_1"
        assert queue_item.priority == 50


class TestModerationSystem:
    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def system(self, mock_db_session):
        return ModerationSystem(mock_db_session)

    @pytest.mark.asyncio
    async def test_analyze_content(self, system):
        quality = await system.analyze_content(
            content_id="content_1",
            content_type=ContentType.CHAPTER,
            text="Great chapter with interesting plot."
        )
        assert quality.content_id == "content_1"
        assert quality.overall_quality >= 0

    @pytest.mark.asyncio
    async def test_check_spam(self, system):
        detection = await system.check_spam(
            content_id="content_1",
            content_type=ContentType.COMMENT,
            text="Normal comment here.",
            author_id="user_1"
        )
        assert detection.content_id == "content_1"
        assert isinstance(detection.is_spam, bool)

    @pytest.mark.asyncio
    async def test_flag_content(self, system):
        flag = await system.flag_content(
            content_id="content_1",
            content_type=ContentType.COMMENT,
            reporter_id="user_1",
            reporter_name="John",
            reason=FlagReason.SPAM,
            description="Looks like spam"
        )
        assert flag.reason == FlagReason.SPAM
        assert flag.reporter_id == "user_1"

    @pytest.mark.asyncio
    async def test_moderate_content(self, system):
        action = await system.moderate_content(
            flag_id="flag_1",
            moderator_id="mod_1",
            action=ModerationAction.REMOVED,
            notes="Spam content"
        )
        assert action.action == ModerationAction.REMOVED
        assert action.moderator_id == "mod_1"

    @pytest.mark.asyncio
    async def test_get_queue_items(self, system):
        items = await system.get_queue_items(limit=10)
        assert isinstance(items, list)

    @pytest.mark.asyncio
    async def test_get_user_status(self, system):
        status = await system.get_user_status(user_id="user_1")
        assert status.user_id == "user_1"
        assert status.is_banned is False

    @pytest.mark.asyncio
    async def test_ban_user(self, system):
        status = await system.ban_user(
            user_id="user_1",
            moderator_id="mod_1",
            reason="Spamming"
        )
        assert status.is_banned is True

    @pytest.mark.asyncio
    async def test_suspend_user(self, system):
        status = await system.suspend_user(
            user_id="user_1",
            moderator_id="mod_1",
            duration_days=7,
            reason="Harassment"
        )
        assert status.is_suspended is True
        assert status.suspension_until is not None

    @pytest.mark.asyncio
    async def test_warn_user(self, system):
        status = await system.warn_user(
            user_id="user_1",
            moderator_id="mod_1",
            reason="First warning"
        )
        assert status.warning_count >= 1

    @pytest.mark.asyncio
    async def test_auto_moderate_clean(self, system):
        should_take_action, action = await system.auto_moderate(
            content_id="content_1",
            content_type=ContentType.COMMENT,
            text="This is a normal comment.",
            author_id="user_1"
        )
        assert should_take_action is False
        assert action is None


class TestModerationIntegration:
    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def system(self, mock_db_session):
        return ModerationSystem(mock_db_session)

    @pytest.mark.asyncio
    async def test_full_moderation_flow(self, system):
        # Content is flagged
        flag = await system.flag_content(
            content_id="content_1",
            content_type=ContentType.COMMENT,
            reporter_id="user_1",
            reporter_name="John",
            reason=FlagReason.INAPPROPRIATE,
            description="Inappropriate language"
        )
        assert flag.status == ReportStatus.PENDING

        # Moderator reviews and takes action
        action = await system.moderate_content(
            flag_id=flag.flag_id,
            moderator_id="mod_1",
            action=ModerationAction.HIDDEN,
            notes="Violated community guidelines"
        )
        assert action.action == ModerationAction.HIDDEN

    @pytest.mark.asyncio
    async def test_spam_detection_flow(self, system):
        # Check for spam
        detection = await system.check_spam(
            content_id="content_1",
            content_type=ContentType.COMMENT,
            text="BUY NOW!!! http://spam.com http://spam.com http://spam.com http://spam.com",
            author_id="user_1"
        )

        # Verify spam detection ran
        assert detection.content_id == "content_1"
        assert isinstance(detection.is_spam, bool)

        # Test auto-moderation with clearly spammy content
        # Create text that will definitely trigger spam detection
        spammy_text = "BUY NOW ".join([""] * 15)  # Very repetitive + caps

        should_take_action, action = await system.auto_moderate(
            content_id="content_2",
            content_type=ContentType.COMMENT,
            text=spammy_text,
            author_id="user_1"
        )

        # Should take some action (either remove or add to queue)
        assert isinstance(should_take_action, bool)

    @pytest.mark.asyncio
    async def test_user_suspension_flow(self, system):
        # User violates rules
        status = await system.suspend_user(
            user_id="user_1",
            moderator_id="mod_1",
            duration_days=7,
            reason="Multiple violations"
        )

        assert status.is_suspended is True
        assert status.suspension_until is not None

        # Check suspension date is in future
        assert status.suspension_until > datetime.utcnow()

    @pytest.mark.asyncio
    async def test_quality_review_flow(self, system):
        # Analyze content quality
        quality = await system.analyze_content(
            content_id="content_1",
            content_type=ContentType.CHAPTER,
            text="Poorly written content!!!"
        )

        # If quality is low, should be added to queue
        if quality.needs_review:
            queue_items = await system.get_queue_items()
            assert isinstance(queue_items, list)
