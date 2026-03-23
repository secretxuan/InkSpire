"""Tests for Analytics Dashboard System"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from unittest.mock import AsyncMock
from app.services.analytics_dashboard_system import (
    MetricType,
    TimeGranularity,
    MetricData,
    TimeSeriesData,
    ReaderEngagementMetrics,
    RetentionAnalysis,
    WritingProductivityMetrics,
    ChapterPerformance,
    AuthorDashboard,
    ComparisonReport,
    AnalyticsDashboardSystem
)


class TestMetricType:
    def test_all_metric_types(self):
        assert MetricType.WORD_COUNT == "word_count"
        assert MetricType.WRITING_TIME == "writing_time"
        assert MetricType.READER_ENGAGEMENT == "reader_engagement"
        assert MetricType.RETENTION == "retention"
        assert MetricType.RATING == "rating"
        assert MetricType.COMMENT_COUNT == "comment_count"
        assert MetricType.SHARE_COUNT == "share_count"


class TestTimeGranularity:
    def test_all_granularities(self):
        assert TimeGranularity.HOURLY == "hourly"
        assert TimeGranularity.DAILY == "daily"
        assert TimeGranularity.WEEKLY == "weekly"
        assert TimeGranularity.MONTHLY == "monthly"
        assert TimeGranularity.YEARLY == "yearly"


class TestMetricData:
    def test_create_metric_data(self):
        metric = MetricData(
            metric_id="metric_1",
            metric_type=MetricType.WORD_COUNT,
            timestamp=datetime.utcnow(),
            value=1500.0,
            user_id="user_1",
            novel_id="novel_1"
        )
        assert metric.metric_type == MetricType.WORD_COUNT
        assert metric.value == 1500.0


class TestTimeSeriesData:
    def test_create_time_series(self):
        series = TimeSeriesData(
            series_id="ts_1",
            metric_type=MetricType.WORD_COUNT,
            granularity=TimeGranularity.DAILY
        )
        assert series.metric_type == MetricType.WORD_COUNT
        assert series.granularity == TimeGranularity.DAILY


class TestReaderEngagementMetrics:
    def test_create_engagement_metrics(self):
        metrics = ReaderEngagementMetrics(
            metrics_id="engage_1",
            novel_id="novel_1"
        )
        assert metrics.novel_id == "novel_1"
        assert metrics.total_views == 0
        assert metrics.avg_completion_rate == 0.0


class TestRetentionAnalysis:
    def test_create_retention_analysis(self):
        analysis = RetentionAnalysis(
            analysis_id="retain_1",
            novel_id="novel_1"
        )
        assert analysis.novel_id == "novel_1"
        assert analysis.readers_started == 0


class TestWritingProductivityMetrics:
    def test_create_productivity_metrics(self):
        metrics = WritingProductivityMetrics(
            metrics_id="prod_1",
            user_id="user_1"
        )
        assert metrics.user_id == "user_1"
        assert metrics.total_words_written == 0
        assert metrics.writing_streak == 0


class TestChapterPerformance:
    def test_create_chapter_performance(self):
        perf = ChapterPerformance(
            performance_id="perf_1",
            novel_id="novel_1",
            chapter_number=5
        )
        assert perf.novel_id == "novel_1"
        assert perf.chapter_number == 5


class TestAuthorDashboard:
    def test_create_dashboard(self):
        dashboard = AuthorDashboard(
            dashboard_id="dash_1",
            user_id="user_1"
        )
        assert dashboard.user_id == "user_1"
        assert dashboard.total_novels == 0


class TestComparisonReport:
    def test_create_comparison_report(self):
        report = ComparisonReport(
            report_id="compare_1",
            user_id="user_1"
        )
        assert report.user_id == "user_1"
        assert report.word_count_rank == 0


# Import datetime for use in tests
from datetime import datetime


@pytest.mark.asyncio
async def test_record_metric():
    system = AnalyticsDashboardSystem(AsyncMock())
    metric = await system.record_metric(
        MetricType.WORD_COUNT,
        1500.0,
        "user_1",
        "novel_1",
        5
    )
    assert metric.metric_type == MetricType.WORD_COUNT
    assert metric.value == 1500.0


@pytest.mark.asyncio
async def test_get_time_series():
    system = AnalyticsDashboardSystem(AsyncMock())
    series = await system.get_time_series(
        MetricType.WORD_COUNT,
        "novel_1",
        TimeGranularity.DAILY,
        datetime(2025, 1, 1),
        datetime(2025, 1, 31)
    )
    assert series.metric_type == MetricType.WORD_COUNT
    assert series.granularity == TimeGranularity.DAILY


@pytest.mark.asyncio
async def test_get_reader_engagement_metrics():
    system = AnalyticsDashboardSystem(AsyncMock())
    metrics = await system.get_reader_engagement_metrics("novel_1")
    assert metrics.novel_id == "novel_1"


@pytest.mark.asyncio
async def test_analyze_retention():
    system = AnalyticsDashboardSystem(AsyncMock())
    analysis = await system.analyze_retention("novel_1")
    assert analysis.novel_id == "novel_1"


@pytest.mark.asyncio
async def test_get_chapter_performance():
    system = AnalyticsDashboardSystem(AsyncMock())
    perf = await system.get_chapter_performance("novel_1", 5)
    assert perf.novel_id == "novel_1"
    assert perf.chapter_number == 5


@pytest.mark.asyncio
async def test_get_all_chapter_performance():
    system = AnalyticsDashboardSystem(AsyncMock())
    perfs = await system.get_all_chapter_performance("novel_1")
    assert isinstance(perfs, list)


@pytest.mark.asyncio
async def test_get_writing_productivity():
    system = AnalyticsDashboardSystem(AsyncMock())
    metrics = await system.get_writing_productivity("user_1")
    assert metrics.user_id == "user_1"


@pytest.mark.asyncio
async def test_get_author_dashboard():
    system = AnalyticsDashboardSystem(AsyncMock())
    dashboard = await system.get_author_dashboard("user_1")
    assert dashboard.user_id == "user_1"


@pytest.mark.asyncio
async def test_compare_with_peers():
    system = AnalyticsDashboardSystem(AsyncMock())
    report = await system.compare_with_peers("user_1")
    assert report.user_id == "user_1"


@pytest.mark.asyncio
async def test_identify_drop_off_points():
    system = AnalyticsDashboardSystem(AsyncMock())
    points = await system.identify_drop_off_points("novel_1")
    assert isinstance(points, list)


@pytest.mark.asyncio
async def test_predict_future_performance():
    system = AnalyticsDashboardSystem(AsyncMock())
    prediction = await system.predict_future_performance("novel_1", 30)
    assert isinstance(prediction, dict)
    assert "predicted_views" in prediction


@pytest.mark.asyncio
async def test_get_reading_heatmap():
    system = AnalyticsDashboardSystem(AsyncMock())
    heatmap = await system.get_reading_heatmap("novel_1")
    assert isinstance(heatmap, dict)


@pytest.mark.asyncio
async def test_analyze_reading_patterns():
    system = AnalyticsDashboardSystem(AsyncMock())
    patterns = await system.analyze_reading_patterns("novel_1")
    assert isinstance(patterns, dict)


@pytest.mark.asyncio
async def test_get_demographic_breakdown():
    system = AnalyticsDashboardSystem(AsyncMock())
    breakdown = await system.get_demographic_breakdown("novel_1")
    assert isinstance(breakdown, dict)


@pytest.mark.asyncio
async def test_generate_insights_report():
    system = AnalyticsDashboardSystem(AsyncMock())
    insights = await system.generate_insights_report("novel_1")
    assert isinstance(insights, list)


@pytest.mark.asyncio
async def test_set_metric_alert():
    system = AnalyticsDashboardSystem(AsyncMock())
    result = await system.set_metric_alert(
        "user_1",
        MetricType.WORD_COUNT,
        1000.0,
        "above"
    )
    assert result is True


@pytest.mark.asyncio
async def test_export_analytics():
    system = AnalyticsDashboardSystem(AsyncMock())
    data = await system.export_analytics("novel_1", "csv")
    assert isinstance(data, str)


@pytest.mark.asyncio
async def test_get_real_time_stats():
    system = AnalyticsDashboardSystem(AsyncMock())
    stats = await system.get_real_time_stats("novel_1")
    assert isinstance(stats, dict)


@pytest.mark.asyncio
async def test_track_conversion_funnel():
    system = AnalyticsDashboardSystem(AsyncMock())
    funnel = await system.track_conversion_funnel("novel_1")
    assert isinstance(funnel, dict)


@pytest.mark.asyncio
async def test_analyze_sentiment_trends():
    system = AnalyticsDashboardSystem(AsyncMock())
    trends = await system.analyze_sentiment_trends("novel_1")
    assert isinstance(trends, dict)


@pytest.mark.asyncio
async def test_get_viral_metrics():
    system = AnalyticsDashboardSystem(AsyncMock())
    metrics = await system.get_viral_metrics("novel_1")
    assert isinstance(metrics, dict)


@pytest.mark.asyncio
async def test_compare_chapter_versions():
    system = AnalyticsDashboardSystem(AsyncMock())
    comparison = await system.compare_chapter_versions("novel_1", 5)
    assert isinstance(comparison, dict)


@pytest.mark.asyncio
async def test_get_momentum_score():
    system = AnalyticsDashboardSystem(AsyncMock())
    score = await system.get_momentum_score("novel_1")
    assert isinstance(score, float)


@pytest.mark.asyncio
async def test_identify_super_readers():
    system = AnalyticsDashboardSystem(AsyncMock())
    readers = await system.identify_super_readers("novel_1", 0.9)
    assert isinstance(readers, list)


@pytest.mark.asyncio
async def test_generate_weekly_report():
    system = AnalyticsDashboardSystem(AsyncMock())
    report = await system.generate_weekly_report("user_1")
    assert isinstance(report, dict)


@pytest.mark.asyncio
async def test_get_genre_benchmark():
    system = AnalyticsDashboardSystem(AsyncMock())
    benchmark = await system.get_genre_benchmark("fantasy")
    assert isinstance(benchmark, dict)


@pytest.mark.asyncio
async def test_calculate_ltv():
    system = AnalyticsDashboardSystem(AsyncMock())
    ltv = await system.calculate_ltv("user_1")
    assert isinstance(ltv, float)


@pytest.mark.asyncio
async def test_get_reading_completion_curve():
    system = AnalyticsDashboardSystem(AsyncMock())
    curve = await system.get_reading_completion_curve("novel_1")
    assert isinstance(curve, list)
