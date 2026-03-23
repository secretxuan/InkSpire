"""Tests for Comment Analytics System"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from unittest.mock import AsyncMock
from datetime import datetime
from app.services.comment_analytics_system import (
    SentimentType,
    CommentQuality,
    TopicCategory,
    CommentSentiment,
    CommentTopic,
    CommentQualityScore,
    OpinionLeader,
    CommentTrend,
    CommentCluster,
    CommentAnalyticsSystem
)


class TestSentimentType:
    def test_all_types(self):
        assert SentimentType.VERY_POSITIVE == "very_positive"
        assert SentimentType.POSITIVE == "positive"
        assert SentimentType.NEUTRAL == "neutral"
        assert SentimentType.NEGATIVE == "negative"
        assert SentimentType.VERY_NEGATIVE == "very_negative"


class TestCommentQuality:
    def test_all_qualities(self):
        assert CommentQuality.EXCELLENT == "excellent"
        assert CommentQuality.GOOD == "good"
        assert CommentQuality.AVERAGE == "average"
        assert CommentQuality.POOR == "poor"
        assert CommentQuality.SPAM == "spam"


class TestTopicCategory:
    def test_all_categories(self):
        assert TopicCategory.PLOT == "plot"
        assert TopicCategory.CHARACTER == "character"
        assert TopicCategory.WRITING_STYLE == "writing_style"
        assert TopicCategory.PACING == "pacing"


# Dataclass tests
class TestCommentSentiment:
    def test_create_sentiment(self):
        sentiment = CommentSentiment(
            sentiment_id="sent_1",
            comment_id="comment_1",
            sentiment=SentimentType.POSITIVE
        )
        assert sentiment.sentiment == SentimentType.POSITIVE


class TestCommentTopic:
    def test_create_topic(self):
        topic = CommentTopic(
            topic_id="topic_1",
            comment_id="comment_1",
            category=TopicCategory.CHARACTER,
            topic="Character development"
        )
        assert topic.category == TopicCategory.CHARACTER


class TestCommentQualityScore:
    def test_create_quality(self):
        quality = CommentQualityScore(
            score_id="quality_1",
            comment_id="comment_1",
            quality=CommentQuality.GOOD
        )
        assert quality.quality == CommentQuality.GOOD


class TestOpinionLeader:
    def test_create_leader(self):
        leader = OpinionLeader(
            leader_id="leader_1",
            user_id="user_1",
            novel_id="novel_1"
        )
        assert leader.influence_score == 0.0


class TestCommentTrend:
    def test_create_trend(self):
        trend = CommentTrend(
            trend_id="trend_1",
            novel_id="novel_1",
            start_date=datetime.utcnow(),
            end_date=datetime.utcnow()
        )
        assert trend.novel_id == "novel_1"


class TestCommentCluster:
    def test_create_cluster(self):
        cluster = CommentCluster(
            cluster_id="cluster_1",
            novel_id="novel_1",
            common_topic="Plot twists"
        )
        assert cluster.common_topic == "Plot twists"


# Async tests
@pytest.mark.asyncio
async def test_analyze_sentiment():
    system = CommentAnalyticsSystem(AsyncMock())
    sentiment = await system.analyze_sentiment("Great chapter!", "comment_1")
    assert sentiment.comment_id == "comment_1"


@pytest.mark.asyncio
async def test_extract_topics():
    system = CommentAnalyticsSystem(AsyncMock())
    topics = await system.extract_topics("The character development is amazing", "comment_1")
    assert isinstance(topics, list)


@pytest.mark.asyncio
async def test_assess_quality():
    system = CommentAnalyticsSystem(AsyncMock())
    quality = await system.assess_quality("This comment is very thoughtful", "comment_1")
    assert quality.comment_id == "comment_1"


@pytest.mark.asyncio
async def test_identify_opinion_leaders():
    system = CommentAnalyticsSystem(AsyncMock())
    leaders = await system.identify_opinion_leaders("novel_1", 5)
    assert isinstance(leaders, list)


@pytest.mark.asyncio
async def test_get_comment_trend():
    system = CommentAnalyticsSystem(AsyncMock())
    trend = await system.get_comment_trend(
        "novel_1",
        datetime(2025, 1, 1),
        datetime(2025, 1, 31)
    )
    assert trend.novel_id == "novel_1"


@pytest.mark.asyncio
async def test_cluster_comments():
    system = CommentAnalyticsSystem(AsyncMock())
    clusters = await system.cluster_comments("novel_1", 5)
    assert isinstance(clusters, list)


@pytest.mark.asyncio
async def test_generate_comment_report():
    system = CommentAnalyticsSystem(AsyncMock())
    report = await system.generate_comment_report("novel_1")
    assert isinstance(report, dict)


@pytest.mark.asyncio
async def test_detect_controversial_chapters():
    system = CommentAnalyticsSystem(AsyncMock())
    chapters = await system.detect_controversial_chapters("novel_1")
    assert isinstance(chapters, list)


@pytest.mark.asyncio
async def test_analyze_chapter_sentiment():
    system = CommentAnalyticsSystem(AsyncMock())
    analysis = await system.analyze_chapter_sentiment("novel_1", 5)
    assert isinstance(analysis, dict)


@pytest.mark.asyncio
async def test_suggest_moderation():
    system = CommentAnalyticsSystem(AsyncMock())
    needs, reason = await system.suggest_moderation("Spam comment", "comment_1")
    assert needs is False


@pytest.mark.asyncio
async def test_track_sentiment_shift():
    system = CommentAnalyticsSystem(AsyncMock())
    shift = await system.track_sentiment_shift("novel_1", 5)
    assert isinstance(shift, dict)


@pytest.mark.asyncio
async def test_identify_trolling():
    system = CommentAnalyticsSystem(AsyncMock())
    is_troll, confidence = await system.identify_trolling("user_1", "novel_1")
    assert is_troll is False


@pytest.mark.asyncio
async def test_get_comment_word_cloud():
    system = CommentAnalyticsSystem(AsyncMock())
    cloud = await system.get_comment_word_cloud("novel_1", 5)
    assert isinstance(cloud, dict)


@pytest.mark.asyncio
async def test_compare_comment_sentiment():
    system = CommentAnalyticsSystem(AsyncMock())
    comparison = await system.compare_comment_sentiment("novel_1", 5, 10)
    assert isinstance(comparison, dict)


@pytest.mark.asyncio
async def test_analyze_reader_engagement_patterns():
    system = CommentAnalyticsSystem(AsyncMock())
    patterns = await system.analyze_reader_engagement_patterns("novel_1")
    assert isinstance(patterns, dict)


@pytest.mark.asyncio
async def test_predict_comment_impact():
    system = CommentAnalyticsSystem(AsyncMock())
    impact = await system.predict_comment_impact("Amazing story!")
    assert isinstance(impact, dict)


@pytest.mark.asyncio
async def test_get_top_commenters():
    system = CommentAnalyticsSystem(AsyncMock())
    top = await system.get_top_commenters("novel_1", "quality")
    assert isinstance(top, list)


@pytest.mark.asyncio
async def test_analyze_review_helpfulness():
    system = CommentAnalyticsSystem(AsyncMock())
    helpfulness = await system.analyze_review_helpfulness("review_1")
    assert helpfulness == 0.0


@pytest.mark.asyncio
async def test_detect_review_bombs():
    system = CommentAnalyticsSystem(AsyncMock())
    is_bombed = await system.detect_review_bombs("novel_1", 24)
    assert is_bombed is False


@pytest.mark.asyncio
async def test_suggest_comment_responses():
    system = CommentAnalyticsSystem(AsyncMock())
    responses = await system.suggest_comment_responses("comment_1", "professional")
    assert isinstance(responses, list)


@pytest.mark.asyncio
async def test_analyze_reader_demographics():
    system = CommentAnalyticsSystem(AsyncMock())
    demographics = await system.analyze_reader_demographics("novel_1", 100)
    assert isinstance(demographics, dict)


@pytest.mark.asyncio
async def test_track_opinion_leader_evolution():
    system = CommentAnalyticsSystem(AsyncMock())
    evolution = await system.track_opinion_leader_evolution("user_1", "novel_1")
    assert isinstance(evolution, dict)


@pytest.mark.asyncio
async def test_generate_sentiment_heatmap():
    system = CommentAnalyticsSystem(AsyncMock())
    heatmap = await system.generate_sentiment_heatmap("novel_1")
    assert isinstance(heatmap, dict)


@pytest.mark.asyncio
async def test_identify_emotional_keywords():
    system = CommentAnalyticsSystem(AsyncMock())
    keywords = await system.identify_emotional_keywords("novel_1")
    assert isinstance(keywords, dict)
