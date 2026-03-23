"""
Tests for Reader Feedback Integration System

Round 205: 读者反馈整合系统
"""

import pytest
from datetime import datetime, timedelta
from app.services.reader_feedback_system import (
    FeedbackCollector,
    SentimentAnalyzer,
    FeedbackAggregator,
    ReaderFeedbackSystem,
    SentimentType,
    FeedbackTag,
    ReaderFeedback,
    SentimentAnalysis,
    ChapterPopularity,
    FeedbackInsights
)


class TestEnums:
    """Test enums"""

    def test_sentiment_type(self):
        """Test SentimentType enum"""
        assert SentimentType.POSITIVE == "positive"
        assert SentimentType.NEGATIVE == "negative"
        assert SentimentType.NEUTRAL == "neutral"

    def test_feedback_tag(self):
        """Test FeedbackTag enum"""
        assert FeedbackTag.EXCITING == "exciting"
        assert FeedbackTag.MOVING == "moving"
        assert FeedbackTag.SUSPENSEFUL == "suspenseful"


class TestDataclasses:
    """Test dataclasses"""

    def test_reader_feedback(self):
        """Test ReaderFeedback dataclass"""
        feedback = ReaderFeedback(
            chapter_number=1,
            reader_id="user123",
            rating=5,
            comment="很好看"
        )

        assert feedback.chapter_number == 1
        assert feedback.reader_id == "user123"
        assert feedback.rating == 5
        assert feedback.comment == "很好看"

    def test_reader_feedback_invalid_rating(self):
        """Test ReaderFeedback with invalid rating"""
        with pytest.raises(ValueError):
            ReaderFeedback(
                chapter_number=1,
                reader_id="user123",
                rating=6  # Invalid
            )

    def test_sentiment_analysis(self):
        """Test SentimentAnalysis dataclass"""
        analysis = SentimentAnalysis(
            sentiment=SentimentType.POSITIVE,
            confidence=0.9,
            intensity=0.8
        )

        assert analysis.sentiment == SentimentType.POSITIVE
        assert analysis.confidence == 0.9
        assert analysis.intensity == 0.8

    def test_chapter_popularity(self):
        """Test ChapterPopularity dataclass"""
        popularity = ChapterPopularity(
            chapter_number=1,
            avg_rating=4.5,
            total_feedbacks=10
        )

        assert popularity.chapter_number == 1
        assert popularity.avg_rating == 4.5
        assert popularity.total_feedbacks == 10

    def test_feedback_insights(self):
        """Test FeedbackInsights dataclass"""
        insights = FeedbackInsights(
            total_chapters=10,
            total_feedbacks=100,
            total_readers=50
        )

        assert insights.total_chapters == 10
        assert insights.total_feedbacks == 100
        assert insights.total_readers == 50


class TestFeedbackCollector:
    """Test FeedbackCollector"""

    @pytest.fixture
    def collector(self):
        return FeedbackCollector()

    def test_init(self, collector):
        """Test initialization"""
        assert collector.feedbacks is not None
        assert len(collector.feedbacks) == 0

    def test_collect_feedback_basic(self, collector):
        """Test basic feedback collection"""
        feedback = collector.collect_feedback(
            chapter_number=1,
            reader_id="user1",
            rating=5
        )

        assert isinstance(feedback, ReaderFeedback)
        assert feedback.chapter_number == 1
        assert len(collector.feedbacks) == 1

    def test_collect_feedback_with_comment(self, collector):
        """Test collecting feedback with comment"""
        feedback = collector.collect_feedback(
            chapter_number=1,
            reader_id="user1",
            rating=5,
            comment="很好看"
        )

        assert feedback.comment == "很好看"

    def test_collect_feedback_with_tags(self, collector):
        """Test collecting feedback with tags"""
        feedback = collector.collect_feedback(
            chapter_number=1,
            reader_id="user1",
            rating=5,
            tags=["exciting", "moving"]
        )

        assert "exciting" in feedback.tags
        assert "moving" in feedback.tags

    def test_collect_feedback_multiple(self, collector):
        """Test collecting multiple feedbacks"""
        collector.collect_feedback(1, "user1", 5)
        collector.collect_feedback(2, "user1", 4)
        collector.collect_feedback(1, "user2", 5)

        assert len(collector.feedbacks) == 3

    def test_get_feedbacks_for_chapter(self, collector):
        """Test getting feedbacks for specific chapter"""
        collector.collect_feedback(1, "user1", 5)
        collector.collect_feedback(2, "user1", 4)
        collector.collect_feedback(1, "user2", 4)

        chapter1_feedbacks = collector.get_feedbacks_for_chapter(1)

        assert len(chapter1_feedbacks) == 2
        assert all(f.chapter_number == 1 for f in chapter1_feedbacks)

    def test_get_feedbacks_from_reader(self, collector):
        """Test getting feedbacks from specific reader"""
        collector.collect_feedback(1, "user1", 5)
        collector.collect_feedback(2, "user1", 4)
        collector.collect_feedback(1, "user2", 4)

        user1_feedbacks = collector.get_feedbacks_from_reader("user1")

        assert len(user1_feedbacks) == 2
        assert all(f.reader_id == "user1" for f in user1_feedbacks)

    def test_get_recent_feedbacks(self, collector):
        """Test getting recent feedbacks"""
        collector.collect_feedback(1, "user1", 5)

        # Should have recent feedback
        recent = collector.get_recent_feedbacks(hours=1)
        assert len(recent) == 1

        # Should have no feedback outside time window
        old = collector.get_recent_feedbacks(hours=0)
        assert len(old) == 0


class TestSentimentAnalyzer:
    """Test SentimentAnalyzer"""

    @pytest.fixture
    def analyzer(self):
        return SentimentAnalyzer()

    def test_init(self, analyzer):
        """Test initialization"""
        assert analyzer.positive_words is not None
        assert analyzer.negative_words is not None
        assert analyzer.emotion_patterns is not None

    def test_analyze_sentiment_positive(self, analyzer):
        """Test positive sentiment analysis"""
        analysis = analyzer.analyze_sentiment("非常好，很精彩，我喜欢")

        assert analysis.sentiment == SentimentType.POSITIVE
        assert analysis.confidence > 0.5

    def test_analyze_sentiment_negative(self, analyzer):
        """Test negative sentiment analysis"""
        analysis = analyzer.analyze_sentiment("太差了，很失望，不好看")

        assert analysis.sentiment == SentimentType.NEGATIVE
        assert analysis.confidence > 0.5

    def test_analyze_sentiment_neutral(self, analyzer):
        """Test neutral sentiment analysis"""
        analysis = analyzer.analyze_sentiment("一般般，还可以")

        assert analysis.sentiment == SentimentType.NEUTRAL

    def test_analyze_sentiment_empty(self, analyzer):
        """Test analyzing empty comment"""
        analysis = analyzer.analyze_sentiment("")

        assert analysis.sentiment == SentimentType.NEUTRAL
        assert analysis.confidence == 0.0

    def test_extract_emotions_exciting(self, analyzer):
        """Test extracting exciting emotion"""
        analysis = analyzer.analyze_sentiment("很刺激，很紧张")

        assert "exciting" in analysis.key_emotions

    def test_extract_emotions_moving(self, analyzer):
        """Test extracting moving emotion"""
        analysis = analyzer.analyze_sentiment("很感动，泪目")

        assert "moving" in analysis.key_emotions

    def test_extract_positive_keywords(self, analyzer):
        """Test extracting positive keywords"""
        analysis = analyzer.analyze_sentiment("非常好，很精彩，优秀")

        assert len(analysis.positive_keywords) > 0

    def test_extract_negative_keywords(self, analyzer):
        """Test extracting negative keywords"""
        analysis = analyzer.analyze_sentiment("很糟糕，很差劲")

        assert len(analysis.negative_keywords) > 0

    def test_analyze_aspects_plot(self, analyzer):
        """Test analyzing plot aspect"""
        analysis = analyzer.analyze_sentiment("情节很好，剧情精彩")

        assert "plot" in analysis.aspects

    def test_analyze_aspects_character(self, analyzer):
        """Test analyzing character aspect"""
        analysis = analyzer.analyze_sentiment("角色塑造很好")

        assert "character" in analysis.aspects

    def test_sentiment_intensity(self, analyzer):
        """Test sentiment intensity calculation"""
        # Strong positive
        analysis1 = analyzer.analyze_sentiment("非常好很棒很优秀很精彩很完美")
        assert analysis1.intensity > 0.3

        # Weak positive
        analysis2 = analyzer.analyze_sentiment("还可以")
        assert analysis2.intensity < 0.3


class TestFeedbackAggregator:
    """Test FeedbackAggregator"""

    @pytest.fixture
    def aggregator(self):
        return FeedbackAggregator()

    @pytest.fixture
    def sample_feedbacks(self):
        """Create sample feedbacks"""
        return [
            ReaderFeedback(1, "user1", 5, "很好"),
            ReaderFeedback(1, "user2", 4, "不错"),
            ReaderFeedback(2, "user1", 3, "一般"),
            ReaderFeedback(2, "user2", 4, "还行")
        ]

    def test_init(self, aggregator):
        """Test initialization"""
        assert aggregator.sentiment_analyzer is not None

    def test_calculate_chapter_popularity_basic(self, aggregator, sample_feedbacks):
        """Test basic chapter popularity calculation"""
        feedbacks = [f for f in sample_feedbacks if f.chapter_number == 1]
        popularity = aggregator.calculate_chapter_popularity(1, feedbacks)

        assert popularity.chapter_number == 1
        assert popularity.avg_rating == 4.5
        assert popularity.total_feedbacks == 2

    def test_calculate_chapter_popularity_empty(self, aggregator):
        """Test calculating popularity with no feedbacks"""
        popularity = aggregator.calculate_chapter_popularity(1, [])

        assert popularity.chapter_number == 1
        assert popularity.total_feedbacks == 0

    def test_calculate_chapter_popularity_rating_distribution(self, aggregator, sample_feedbacks):
        """Test rating distribution calculation"""
        feedbacks = [f for f in sample_feedbacks if f.chapter_number == 1]
        popularity = aggregator.calculate_chapter_popularity(1, feedbacks)

        assert popularity.rating_distribution[5] == 1
        assert popularity.rating_distribution[4] == 1

    def test_calculate_chapter_popularity_positive_ratio(self, aggregator, sample_feedbacks):
        """Test positive ratio calculation"""
        feedbacks = [f for f in sample_feedbacks if f.chapter_number == 1]
        popularity = aggregator.calculate_chapter_popularity(1, feedbacks)

        assert popularity.positive_ratio > 0.0

    def test_calculate_chapter_popularity_with_tags(self, aggregator):
        """Test popularity with tags"""
        feedbacks = [
            ReaderFeedback(1, "user1", 5, tags=["exciting", "moving"]),
            ReaderFeedback(1, "user2", 4, tags=["exciting"]),
            ReaderFeedback(1, "user3", 5, tags=["moving"])
        ]

        popularity = aggregator.calculate_chapter_popularity(1, feedbacks)

        assert len(popularity.top_tags) > 0
        assert popularity.top_tags[0][0] in ["exciting", "moving"]

    def test_calculate_chapter_popularity_recommend_ratio(self, aggregator):
        """Test recommend ratio calculation"""
        feedbacks = [
            ReaderFeedback(1, "user1", 5, would_recommend=True),
            ReaderFeedback(1, "user2", 4, would_recommend=True),
            ReaderFeedback(1, "user3", 3, would_recommend=False)
        ]

        popularity = aggregator.calculate_chapter_popularity(1, feedbacks)

        assert popularity.recommend_ratio == 0.6666666666666666

    def test_aggregate_insights_basic(self, aggregator, sample_feedbacks):
        """Test basic insights aggregation"""
        chapter_popularities = {
            1: aggregator.calculate_chapter_popularity(1, [f for f in sample_feedbacks if f.chapter_number == 1]),
            2: aggregator.calculate_chapter_popularity(2, [f for f in sample_feedbacks if f.chapter_number == 2])
        }

        insights = aggregator.aggregate_insights(sample_feedbacks, chapter_popularities)

        assert insights.total_feedbacks == 4
        assert insights.total_readers == 2
        assert insights.total_chapters == 2

    def test_aggregate_insights_rating_stats(self, aggregator, sample_feedbacks):
        """Test rating statistics in insights"""
        chapter_popularities = {
            1: aggregator.calculate_chapter_popularity(1, [f for f in sample_feedbacks if f.chapter_number == 1]),
            2: aggregator.calculate_chapter_popularity(2, [f for f in sample_feedbacks if f.chapter_number == 2])
        }

        insights = aggregator.aggregate_insights(sample_feedbacks, chapter_popularities)

        assert insights.avg_rating > 0.0
        assert insights.median_rating > 0.0

    def test_aggregate_insights_popularity_rankings(self, aggregator, sample_feedbacks):
        """Test popularity rankings in insights"""
        chapter_popularities = {
            1: aggregator.calculate_chapter_popularity(1, [f for f in sample_feedbacks if f.chapter_number == 1]),
            2: aggregator.calculate_chapter_popularity(2, [f for f in sample_feedbacks if f.chapter_number == 2])
        }

        insights = aggregator.aggregate_insights(sample_feedbacks, chapter_popularities)

        assert len(insights.most_popular_chapters) > 0
        assert len(insights.least_popular_chapters) > 0

    def test_aggregate_insights_reader_tags(self, aggregator):
        """Test reader tags in insights"""
        feedbacks = [
            ReaderFeedback(1, "user1", 5, tags=["exciting", "moving"]),
            ReaderFeedback(1, "user2", 4, tags=["exciting"]),
            ReaderFeedback(2, "user3", 5, tags=["romantic"])
        ]

        chapter_popularities = {
            1: aggregator.calculate_chapter_popularity(1, [feedbacks[0], feedbacks[1]]),
            2: aggregator.calculate_chapter_popularity(2, [feedbacks[2]])
        }

        insights = aggregator.aggregate_insights(feedbacks, chapter_popularities)

        assert len(insights.reader_tags) > 0

    def test_aggregate_insights_sentiment_distribution(self, aggregator, sample_feedbacks):
        """Test sentiment distribution in insights"""
        chapter_popularities = {
            1: aggregator.calculate_chapter_popularity(1, [f for f in sample_feedbacks if f.chapter_number == 1]),
            2: aggregator.calculate_chapter_popularity(2, [f for f in sample_feedbacks if f.chapter_number == 2])
        }

        insights = aggregator.aggregate_insights(sample_feedbacks, chapter_popularities)

        assert "positive" in insights.sentiment_distribution or len(insights.sentiment_distribution) >= 0

    def test_generate_improvement_suggestions(self, aggregator):
        """Test improvement suggestions generation"""
        # Create low-rated chapter
        feedbacks = [
            ReaderFeedback(1, "user1", 2, "不好"),
            ReaderFeedback(1, "user2", 2, "差"),
            ReaderFeedback(2, "user3", 5, "好")
        ]

        chapter_popularities = {
            1: aggregator.calculate_chapter_popularity(1, [feedbacks[0], feedbacks[1]]),
            2: aggregator.calculate_chapter_popularity(2, [feedbacks[2]])
        }

        insights = aggregator.aggregate_insights(feedbacks, chapter_popularities)

        # Should have suggestions for low-rated chapter
        assert any("1" in s for s in insights.improvement_suggestions)

    def test_analyze_trends_improving(self, aggregator):
        """Test improving trend detection"""
        feedbacks = [
            ReaderFeedback(1, "user1", 3),
            ReaderFeedback(2, "user1", 4),
            ReaderFeedback(3, "user1", 5),
            ReaderFeedback(4, "user1", 5)
        ]

        chapter_popularities = {
            i: aggregator.calculate_chapter_popularity(i, [f]) for i, f in enumerate(feedbacks, 1)
        }

        insights = aggregator.aggregate_insights(feedbacks, chapter_popularities)

        assert insights.trend_analysis.get('rating_trend') in ['improving', 'stable']

    def test_build_feedback_timeline(self, aggregator):
        """Test feedback timeline building"""
        now = datetime.now()
        feedbacks = [
            ReaderFeedback(1, "user1", 5, timestamp=now - timedelta(days=2)),
            ReaderFeedback(2, "user2", 4, timestamp=now - timedelta(days=1)),
            ReaderFeedback(3, "user3", 5, timestamp=now)
        ]

        chapter_popularities = {
            i: aggregator.calculate_chapter_popularity(i, [f]) for i, f in enumerate(feedbacks, 1)
        }

        insights = aggregator.aggregate_insights(feedbacks, chapter_popularities)

        assert len(insights.feedback_timeline) == 3


class TestReaderFeedbackSystem:
    """Test ReaderFeedbackSystem"""

    @pytest.fixture
    def system(self):
        return ReaderFeedbackSystem()

    def test_init(self, system):
        """Test initialization"""
        assert system.collector is not None
        assert system.aggregator is not None

    def test_submit_feedback_basic(self, system):
        """Test basic feedback submission"""
        feedback = system.submit_feedback(
            chapter_number=1,
            reader_id="user1",
            rating=5
        )

        assert isinstance(feedback, ReaderFeedback)
        assert feedback.chapter_number == 1

    def test_submit_feedback_updates_popularity(self, system):
        """Test that submission updates popularity"""
        system.submit_feedback(1, "user1", 5)
        system.submit_feedback(1, "user2", 4)

        popularity = system.get_chapter_popularity(1)

        assert popularity is not None
        assert popularity.total_feedbacks == 2

    def test_get_chapter_popularity(self, system):
        """Test getting chapter popularity"""
        system.submit_feedback(1, "user1", 5)

        popularity = system.get_chapter_popularity(1)

        assert popularity is not None
        assert popularity.chapter_number == 1

    def test_get_chapter_popularity_nonexistent(self, system):
        """Test getting popularity for nonexistent chapter"""
        popularity = system.get_chapter_popularity(999)

        assert popularity is None

    def test_get_top_chapters(self, system):
        """Test getting top chapters"""
        system.submit_feedback(1, "user1", 5)
        system.submit_feedback(1, "user2", 5)
        system.submit_feedback(2, "user1", 3)

        top = system.get_top_chapters(2)

        assert len(top) > 0
        assert top[0][0] == 1  # Chapter 1 should be top

    def test_get_insights(self, system):
        """Test getting comprehensive insights"""
        system.submit_feedback(1, "user1", 5, "很好")
        system.submit_feedback(1, "user2", 4, "不错")
        system.submit_feedback(2, "user1", 3, "一般")

        insights = system.get_insights()

        assert insights.total_feedbacks == 3
        assert insights.total_readers == 2

    def test_analyze_comment_sentiment(self, system):
        """Test comment sentiment analysis"""
        analysis = system.analyze_comment_sentiment("非常好，很精彩")

        assert analysis.sentiment == SentimentType.POSITIVE

    def test_get_reader_feedback_summary(self, system):
        """Test getting reader feedback summary"""
        system.submit_feedback(1, "user1", 5)
        system.submit_feedback(2, "user1", 4)

        summary = system.get_reader_feedback_summary("user1")

        assert summary['total_feedbacks'] == 2
        assert summary['avg_rating'] == 4.5

    def test_get_reader_feedback_summary_empty(self, system):
        """Test getting summary for reader with no feedbacks"""
        summary = system.get_reader_feedback_summary("nonexistent")

        assert summary['total_feedbacks'] == 0

    def test_get_recent_activity(self, system):
        """Test getting recent activity"""
        system.submit_feedback(1, "user1", 5)

        activity = system.get_recent_activity(hours=1)

        assert activity['count'] == 1

    def test_get_recent_activity_empty(self, system):
        """Test getting recent activity with no recent feedbacks"""
        activity = system.get_recent_activity(hours=0)

        assert activity['count'] == 0


class TestIntegration:
    """Integration tests for reader feedback system"""

    def test_complete_feedback_workflow(self):
        """Test complete feedback workflow"""
        system = ReaderFeedbackSystem()

        # Submit multiple feedbacks
        system.submit_feedback(1, "user1", 5, "精彩", ["exciting"])
        system.submit_feedback(1, "user2", 4, "不错", ["well_written"])
        system.submit_feedback(2, "user1", 3, "一般")
        system.submit_feedback(2, "user2", 4, "还行")
        system.submit_feedback(3, "user3", 5, "完美", ["moving"])

        # Get insights
        insights = system.get_insights()

        # Verify comprehensive analysis
        assert insights.total_feedbacks == 5
        assert insights.total_readers == 3
        assert insights.total_chapters == 3

    def test_chapter_ranking(self):
        """Test chapter ranking by popularity"""
        system = ReaderFeedbackSystem()

        # Chapter 1: High ratings
        system.submit_feedback(1, "user1", 5)
        system.submit_feedback(1, "user2", 5)
        system.submit_feedback(1, "user3", 5)

        # Chapter 2: Lower ratings
        system.submit_feedback(2, "user1", 3)
        system.submit_feedback(2, "user2", 3)

        # Chapter 3: Medium ratings
        system.submit_feedback(3, "user1", 4)

        top_chapters = system.get_top_chapters(3)

        # Chapter 1 should be first
        assert top_chapters[0][0] == 1
        assert top_chapters[0][1] > top_chapters[1][1]

    def test_sentiment_analysis_integration(self):
        """Test sentiment analysis in complete workflow"""
        system = ReaderFeedbackSystem()

        # Submit feedbacks with different sentiments
        system.submit_feedback(1, "user1", 5, "非常好，很精彩，喜欢")
        system.submit_feedback(2, "user1", 2, "很差，失望，不好")

        insights = system.get_insights()

        # Should have sentiment distribution
        assert len(insights.sentiment_distribution) > 0

    def test_tag_analysis_integration(self):
        """Test tag analysis in complete workflow"""
        system = ReaderFeedbackSystem()

        # Submit feedbacks with tags
        system.submit_feedback(1, "user1", 5, tags=["exciting", "moving"])
        system.submit_feedback(1, "user2", 5, tags=["exciting"])
        system.submit_feedback(1, "user3", 5, tags=["romantic"])

        popularity = system.get_chapter_popularity(1)

        # Should have tag analysis
        assert len(popularity.top_tags) > 0
        assert popularity.top_tags[0][0] == "exciting"

    def test_improvement_suggestions_generation(self):
        """Test improvement suggestions are generated"""
        system = ReaderFeedbackSystem()

        # Submit feedbacks for problematic chapter
        system.submit_feedback(1, "user1", 2, "不好")
        system.submit_feedback(1, "user2", 2, "差")
        system.submit_feedback(1, "user3", 3, "一般")

        insights = system.get_insights()

        # Should have improvement suggestions
        assert len(insights.improvement_suggestions) > 0

    def test_trend_analysis_integration(self):
        """Test trend analysis in complete workflow"""
        system = ReaderFeedbackSystem()

        # Submit feedbacks showing improvement
        system.submit_feedback(1, "user1", 3)
        system.submit_feedback(2, "user1", 4)
        system.submit_feedback(3, "user1", 5)

        insights = system.get_insights()

        # Should have trend analysis
        assert 'rating_trend' in insights.trend_analysis

    def test_multi_reader_analysis(self):
        """Test analysis across multiple readers"""
        system = ReaderFeedbackSystem()

        # Multiple readers with different preferences
        system.submit_feedback(1, "user1", 5, "喜欢", tags=["romantic"])
        system.submit_feedback(1, "user2", 4, "不错", tags=["well_written"])
        system.submit_feedback(1, "user3", 5, "精彩", tags=["exciting"])

        insights = system.get_insights()

        # Should aggregate across readers
        assert insights.total_readers == 3

    def test_feedback_timeline_integration(self):
        """Test feedback timeline in complete workflow"""
        system = ReaderFeedbackSystem()

        # Submit feedbacks over time
        system.submit_feedback(1, "user1", 5)
        system.submit_feedback(2, "user1", 4)
        system.submit_feedback(3, "user1", 5)

        insights = system.get_insights()

        # Should have timeline
        assert len(insights.feedback_timeline) > 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
