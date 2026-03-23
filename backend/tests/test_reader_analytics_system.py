"""Tests for Reader Analytics System"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from unittest.mock import AsyncMock
from app.services.reader_analytics_system import (
    ChapterAnalytics,
    CharacterPopularity,
    ABTest,
    DropOffAnalysis,
    FeedbackType,
    EngagementMetric,
    ReaderAnalyticsSystem
)


class TestFeedbackType:
    def test_all_types(self):
        assert FeedbackType.RATING == "rating"
        assert FeedbackType.COMMENT == "comment"
        assert FeedbackType.BOOKMARK == "bookmark"
        assert FeedbackType.READ_TIME == "read_time"
        assert FeedbackType.DROP_OFF == "drop_off"
        assert FeedbackType.SHARE == "share"


class TestEngagementMetric:
    def test_all_metrics(self):
        assert EngagementMetric.VIEWS == "views"
        assert EngagementMetric.UNIQUE_READERS == "unique_readers"
        assert EngagementMetric.COMPLETION_RATE == "completion_rate"
        assert EngagementMetric.AVG_READING_TIME == "avg_reading_time"


class TestChapterAnalytics:
    def test_create_analytics(self):
        analytics = ChapterAnalytics(
            analytics_id="analytics_1",
            novel_id="novel_1",
            chapter_number=5,
            total_views=1000,
            completion_rate=0.85
        )
        assert analytics.chapter_number == 5
        assert analytics.completion_rate == 0.85


class TestCharacterPopularity:
    def test_create_popularity(self):
        popularity = CharacterPopularity(
            analysis_id="pop_1",
            novel_id="novel_1",
            character_id="char_1",
            character_name="Hero",
            reader_interest_score=0.9
        )
        assert popularity.character_name == "Hero"
        assert popularity.reader_interest_score == 0.9


class TestABTest:
    def test_create_ab_test(self):
        test = ABTest(
            test_id="abtest_1",
            novel_id="novel_1",
            name="Hero's Fate Test",
            test_type="character_death",
            version_a_description="Hero survives",
            version_b_description="Hero sacrifices himself"
        )
        assert test.name == "Hero's Fate Test"
        assert test.test_type == "character_death"


class TestDropOffAnalysis:
    def test_create_analysis(self):
        analysis = DropOffAnalysis(
            analysis_id="drop_1",
            novel_id="novel_1",
            highest_drop_off_chapter=7,
            drop_off_percentage=0.35
        )
        assert analysis.highest_drop_off_chapter == 7
        assert analysis.drop_off_percentage == 0.35


@pytest.mark.asyncio
async def test_get_chapter_analytics():
    system = ReaderAnalyticsSystem(AsyncMock())
    analytics = await system.get_chapter_analytics("novel_1", 5)
    assert analytics.chapter_number == 5


@pytest.mark.asyncio
async def test_analyze_novel_performance():
    system = ReaderAnalyticsSystem(AsyncMock())
    performance = await system.analyze_novel_performance("novel_1")
    assert "total_views" in performance
    assert "most_popular_chapter" in performance


@pytest.mark.asyncio
async def test_track_reading_time():
    system = ReaderAnalyticsSystem(AsyncMock())
    result = await system.track_reading_time("user_1", 5, 12.5)
    assert result is True


@pytest.mark.asyncio
async def test_record_drop_off():
    system = ReaderAnalyticsSystem(AsyncMock())
    result = await system.record_drop_off("user_1", 7)
    assert result is True


@pytest.mark.asyncio
async def test_analyze_drop_offs():
    system = ReaderAnalyticsSystem(AsyncMock())
    analysis = await system.analyze_drop_offs("novel_1")
    assert analysis.novel_id == "novel_1"


@pytest.mark.asyncio
async def test_create_ab_test():
    system = ReaderAnalyticsSystem(AsyncMock())
    test = await system.create_ab_test(
        "novel_1",
        "Ending Choice",
        "ending",
        "Happy ending",
        "Tragic ending"
    )
    assert test.name == "Ending Choice"
    assert test.version_a_description == "Happy ending"


@pytest.mark.asyncio
async def test_record_ab_test_view():
    system = ReaderAnalyticsSystem(AsyncMock())
    result = await system.record_ab_test_view("abtest_1", "user_1", "A")
    assert result is True


@pytest.mark.asyncio
async def test_analyze_ab_test_results():
    system = ReaderAnalyticsSystem(AsyncMock())
    winner, confidence = await system.analyze_ab_test_results("abtest_1")
    assert winner == "inconclusive"


@pytest.mark.asyncio
async def test_get_character_popularity():
    system = ReaderAnalyticsSystem(AsyncMock())
    popularity = await system.get_character_popularity("novel_1")
    assert isinstance(popularity, list)


@pytest.mark.asyncio
async def test_generate_improvement_suggestions():
    system = ReaderAnalyticsSystem(AsyncMock())
    suggestions = await system.generate_improvement_suggestions("novel_1")
    assert isinstance(suggestions, list)


@pytest.mark.asyncio
async def test_compare_with_genre_benchmarks():
    system = ReaderAnalyticsSystem(AsyncMock())
    comparison = await system.compare_with_genre_benchmarks("novel_1", "fantasy")
    assert "above_average_metrics" in comparison


@pytest.mark.asyncio
async def test_predict_reader_retention():
    system = ReaderAnalyticsSystem(AsyncMock())
    prediction = await system.predict_reader_retention("novel_1")
    assert "at_risk_readers" in prediction
    assert "retention_probability" in prediction


@pytest.mark.asyncio
async def test_identify_viral_chapters():
    system = ReaderAnalyticsSystem(AsyncMock())
    viral = await system.identify_viral_chapters("novel_1")
    assert isinstance(viral, list)


@pytest.mark.asyncio
async def test_analyze_reading_patterns():
    system = ReaderAnalyticsSystem(AsyncMock())
    patterns = await system.analyze_reading_patterns("novel_1")
    assert "binge_readers" in patterns


@pytest.mark.asyncio
async def test_generate_feedback_report():
    system = ReaderAnalyticsSystem(AsyncMock())
    report = await system.generate_feedback_report("novel_1")
    assert "summary" in report
    assert "key_insights" in report
    assert "action_items" in report
