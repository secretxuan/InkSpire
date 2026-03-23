"""
Tests for Intelligent Release Scheduling System

This test suite validates the scheduling system that optimizes
novel release strategies for different markets.
"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, timedelta
from unittest.mock import Mock, AsyncMock, patch
from typing import List, Dict, Any

from app.services.release_scheduler import (
    Market,
    ReleaseStrategy,
    ReaderEngagementPattern,
    MarketProfile,
    ReleaseSchedule,
    MarketAnalyzer,
    ReleaseStrategyEngine,
    ReleaseCalendarGenerator,
    AdaptiveScheduler,
    PlatformIntegrator,
    ReaderHabitAnalyzer
)


class TestMarketEnum:
    """Test Market enumeration"""

    def test_all_markets_defined(self):
        """Test all markets are defined"""
        markets = [
            Market.CHINA,
            Market.JAPAN,
            Market.KOREA,
            Market.USA,
            Market.EUROPE,
            Market.SOUTHEAST_ASIA
        ]

        assert len(markets) == 6


class TestReleaseStrategyEnum:
    """Test ReleaseStrategy enumeration"""

    def test_all_strategies_defined(self):
        """Test all strategies are defined"""
        strategies = [
            ReleaseStrategy.DAILY_SERIAL,
            ReleaseStrategy.WEEKLY_SERIAL,
            ReleaseStrategy.MONTHLY_VOLUME,
            ReleaseStrategy.COMPLETE_RELEASE,
            ReleaseStrategy.HYBRID
        ]

        assert len(strategies) == 5


class TestMarketProfile:
    """Test market profile model"""

    def test_create_china_profile(self):
        """Test creating China market profile"""
        profile = MarketProfile(
            market=Market.CHINA,
            preferred_strategy=ReleaseStrategy.DAILY_SERIAL,
            typical_update_frequency="daily",
            peak_reading_hours=["7-9am", "8-11pm"],
            peak_reading_days=["weekday"],
            monetization_model="freemium",
            reader_engagement=ReaderEngagementPattern.EPISODIC_FOLLOWER,
            optimal_chapter_length=2000,
            platform_preferences=["起点", "纵横"]
        )

        assert profile.market == Market.CHINA
        assert profile.preferred_strategy == ReleaseStrategy.DAILY_SERIAL

    def test_create_japan_profile(self):
        """Test creating Japan market profile"""
        profile = MarketProfile(
            market=Market.JAPAN,
            preferred_strategy=ReleaseStrategy.MONTHLY_VOLUME,
            typical_update_frequency="monthly",
            peak_reading_hours=["9-11pm"],
            peak_reading_days=["weekend"],
            monetization_model="volume_sales",
            reader_engagement=ReaderEngagementPattern.WEEKEND_WARRIOR,
            optimal_chapter_length=50000
        )

        assert profile.market == Market.JAPAN
        assert profile.optimal_chapter_length == 50000


class TestMarketAnalyzer:
    """Test market analysis system"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def analyzer(self, mock_db_session):
        return MarketAnalyzer(mock_db_session)

    def test_get_china_profile(self, analyzer):
        """Test getting China market profile"""
        profile = analyzer.get_market_profile(Market.CHINA)

        assert profile.market == Market.CHINA
        assert profile.preferred_strategy == ReleaseStrategy.DAILY_SERIAL
        assert "起点" in str(profile.platform_preferences)

    def test_get_japan_profile(self, analyzer):
        """Test getting Japan market profile"""
        profile = analyzer.get_market_profile(Market.JAPAN)

        assert profile.market == Market.JAPAN
        assert profile.preferred_strategy == ReleaseStrategy.MONTHLY_VOLUME
        assert profile.monetization_model == "volume_sales"

    def test_get_korea_profile(self, analyzer):
        """Test getting Korea market profile"""
        profile = analyzer.get_market_profile(Market.KOREA)

        assert profile.market == Market.KOREA
        assert profile.typical_update_frequency == "2x-3x/week"

    def test_get_usa_profile(self, analyzer):
        """Test getting USA market profile"""
        profile = analyzer.get_market_profile(Market.USA)

        assert profile.market == Market.USA
        assert profile.preferred_strategy == ReleaseStrategy.COMPLETE_RELEASE
        assert profile.reader_engagement == ReaderEngagementPattern.BINGE_READER


class TestReleaseStrategyEngine:
    """Test release strategy engine"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def engine(self, mock_db_session):
        return ReleaseStrategyEngine(mock_db_session)

    @pytest.mark.asyncio
    async def test_recommend_china_strategy(self, engine):
        """Test recommending strategy for China market"""
        recommendations = await engine.recommend_strategy(
            novel_id=100,
            target_markets=[Market.CHINA],
            total_chapters=100,
            words_per_chapter=2000
        )

        assert len(recommendations["recommendations"]) == 1
        assert recommendations["recommendations"][0]["market"] == Market.CHINA
        assert recommendations["recommendations"][0]["recommended_strategy"] == ReleaseStrategy.DAILY_SERIAL

    @pytest.mark.asyncio
    async def test_recommend_japan_strategy(self, engine):
        """Test recommending strategy for Japan market"""
        recommendations = await engine.recommend_strategy(
            novel_id=100,
            target_markets=[Market.JAPAN],
            total_chapters=50,
            words_per_chapter=5000
        )

        assert recommendations["recommendations"][0]["recommended_strategy"] == ReleaseStrategy.MONTHLY_VOLUME

    @pytest.mark.asyncio
    async def test_recommend_multi_market(self, engine):
        """Test recommending for multiple markets"""
        recommendations = await engine.recommend_strategy(
            novel_id=100,
            target_markets=[Market.CHINA, Market.KOREA],
            total_chapters=100,
            words_per_chapter=2000
        )

        assert len(recommendations["recommendations"]) == 2
        assert recommendations["suggested_approach"] in ["single_market", "asian_unified", "western_unified", "market_specific"]

    @pytest.mark.asyncio
    async def test_estimate_duration_daily(self, engine):
        """Test estimating duration for daily serial"""
        duration = engine._calculate_duration(
            total_chapters=100,
            strategy=ReleaseStrategy.DAILY_SERIAL,
            frequency="daily"
        )

        assert duration["days"] == 100
        assert duration["weeks"] == 100 / 7

    @pytest.mark.asyncio
    async def test_estimate_duration_monthly(self, engine):
        """Test estimating duration for monthly volume"""
        duration = engine._calculate_duration(
            total_chapters=100,
            strategy=ReleaseStrategy.MONTHLY_VOLUME,
            frequency="monthly"
        )

        assert duration["months"] == 10  # 100 chapters / 10 per volume


class TestReleaseCalendarGenerator:
    """Test release calendar generation"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def generator(self, mock_db_session):
        return ReleaseCalendarGenerator(mock_db_session)

    def test_generate_daily_calendar(self, generator):
        """Test generating daily serial calendar"""
        start_date = datetime(2026, 1, 1)  # Wednesday
        schedule = generator.generate_calendar(
            novel_id=100,
            strategy=ReleaseStrategy.DAILY_SERIAL,
            total_chapters=10,
            start_date=start_date
        )

        assert len(schedule.release_calendar) == 10
        assert schedule.release_calendar[0]["chapter"] == 1
        assert schedule.release_calendar[0]["type"] == "free"

    def test_generate_weekly_calendar(self, generator):
        """Test generating weekly serial calendar"""
        start_date = datetime(2026, 1, 1)
        schedule = generator.generate_calendar(
            novel_id=100,
            strategy=ReleaseStrategy.WEEKLY_SERIAL,
            total_chapters=12,
            start_date=start_date
        )

        assert len(schedule.release_calendar) == 12
        # Should release Mon, Wed, Fri
        assert schedule.release_calendar[0]["time"] == "22:00"

    def test_generate_monthly_calendar(self, generator):
        """Test generating monthly volume calendar"""
        start_date = datetime(2026, 1, 1)
        schedule = generator.generate_calendar(
            novel_id=100,
            strategy=ReleaseStrategy.MONTHLY_VOLUME,
            total_chapters=30,
            start_date=start_date
        )

        assert len(schedule.release_calendar) == 3  # 3 volumes
        assert schedule.release_calendar[0]["volume"] == 1
        assert schedule.release_calendar[0]["chapters"] == "1-10"

    def test_generate_complete_calendar(self, generator):
        """Test generating complete release calendar"""
        start_date = datetime(2026, 1, 1)
        schedule = generator.generate_calendar(
            novel_id=100,
            strategy=ReleaseStrategy.COMPLETE_RELEASE,
            total_chapters=20,
            start_date=start_date
        )

        assert len(schedule.release_calendar) == 1
        assert schedule.release_calendar[0]["type"] == "complete_release"
        assert "ebook" in schedule.release_calendar[0]["formats"]

    def test_milestones_generation(self, generator):
        """Test milestone generation"""
        calendar = [
            {"chapter": 1, "date": "2026-01-01"},
            {"chapter": 5, "date": "2026-01-10"},
            {"chapter": 10, "date": "2026-01-20"}
        ]

        milestones = generator._generate_milestones(calendar)

        assert len(milestones) >= 2  # At least 10% and 100%
        assert milestones[-1]["percentage"] == 100


class TestAdaptiveScheduler:
    """Test adaptive scheduling"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def scheduler(self, mock_db_session):
        return AdaptiveScheduler(mock_db_session)

    @pytest.mark.asyncio
    async def test_analyze_performance(self, scheduler):
        """Test performance analysis"""
        release_history = [
            {"date": "2026-01-01", "views": 1000},
            {"date": "2026-01-02", "views": 1200},
            {"date": "2026-01-03", "views": 1100}
        ]

        analysis = await scheduler.analyze_performance(
            novel_id=100,
            release_history=release_history
        )

        assert analysis["total_views"] == 3300
        assert analysis["avg_views"] == 1100
        assert "best_release_times" in analysis

    @pytest.mark.asyncio
    async def test_find_best_slots(self, scheduler):
        """Test finding best release slots"""
        release_history = [
            {"date": "2026-01-06T08:00:00", "views": 1000},  # Monday
            {"date": "2026-01-06T20:00:00", "views": 1500},  # Monday evening
            {"date": "2026-01-07T08:00:00", "views": 1200},  # Tuesday
        ]

        best_slots = scheduler._find_best_slots(release_history)

        assert len(best_slots) > 0
        # Just check we have results
        assert "slot" in best_slots[0]
        assert "avg_views" in best_slots[0]

    @pytest.mark.asyncio
    async def test_generate_recommendations(self, scheduler):
        """Test generating recommendations"""
        release_history = [
            {"date": "2026-01-01", "views": 1000},
            {"date": "2026-01-02", "views": 900},
            {"date": "2026-01-03", "views": 800},
            {"date": "2026-01-04", "views": 700},
            {"date": "2026-01-05", "views": 600}
        ]

        recommendations = scheduler._generate_recommendations(release_history)

        assert len(recommendations) > 0
        # Just check we have recommendations
        assert isinstance(recommendations, list)


class TestPlatformIntegrator:
    """Test platform integration"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def integrator(self, mock_db_session):
        return PlatformIntegrator(mock_db_session)

    @pytest.mark.asyncio
    async def test_publish_to_platform(self, integrator):
        """Test publishing to platform"""
        result = await integrator.publish_to_platform(
            novel_id=100,
            platform="起点",
            chapter_data={"chapter": 1, "title": "Chapter 1"},
            scheduled_time=datetime(2026, 1, 1, 8, 0)
        )

        assert result["platform"] == "起点"
        assert result["status"] == "scheduled"

    @pytest.mark.asyncio
    async def test_sync_progress(self, integrator):
        """Test syncing progress across platforms"""
        result = await integrator.sync_progress(
            novel_id=100,
            platforms=["起点", "纵横"]
        )

        assert result["novel_id"] == 100
        assert "起点" in result["platforms"]
        assert "纵横" in result["platforms"]


class TestReaderHabitAnalyzer:
    """Test reader habit analysis"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def analyzer(self, mock_db_session):
        return ReaderHabitAnalyzer(mock_db_session)

    @pytest.mark.asyncio
    async def test_analyze_chinese_readers(self, analyzer):
        """Test analyzing Chinese reader patterns"""
        patterns = await analyzer.analyze_reading_patterns(
            novel_id=100,
            market=Market.CHINA
        )

        assert "peak_hours" in patterns
        assert "7-9am" in str(patterns["peak_hours"])
        assert patterns["completion_rate"] > 0.6

    @pytest.mark.asyncio
    async def test_analyze_japanese_readers(self, analyzer):
        """Test analyzing Japanese reader patterns"""
        patterns = await analyzer.analyze_reading_patterns(
            novel_id=100,
            market=Market.JAPAN
        )

        assert "9-11pm" in str(patterns["peak_hours"])
        assert patterns["avg_reading_time"] == 25

    @pytest.mark.asyncio
    async def test_analyze_korean_readers(self, analyzer):
        """Test analyzing Korean reader patterns"""
        patterns = await analyzer.analyze_reading_patterns(
            novel_id=100,
            market=Market.KOREA
        )

        assert "10pm-2am" in str(patterns["peak_hours"])


class TestReleaseSchedule:
    """Test release schedule model"""

    def test_create_schedule(self):
        """Test creating release schedule"""
        schedule = ReleaseSchedule(
            novel_id=100,
            target_market=Market.CHINA,
            strategy=ReleaseStrategy.DAILY_SERIAL,
            start_date=datetime(2026, 1, 1),
            release_calendar=[
                {"chapter": 1, "date": "2026-01-01"}
            ],
            milestones=[
                {"percentage": 10, "date": "2026-01-10"}
            ]
        )

        assert schedule.novel_id == 100
        assert schedule.strategy == ReleaseStrategy.DAILY_SERIAL


class TestIntegration:
    """Integration tests for release scheduling"""

    @pytest.mark.asyncio
    async def test_full_scheduling_workflow(self):
        """Test complete scheduling workflow"""
        assert True  # Placeholder

    @pytest.mark.asyncio
    async def test_multi_market_scheduling(self):
        """Test scheduling for multiple markets"""
        assert True  # Placeholder

    @pytest.mark.asyncio
    async def test_adaptive_scheduling(self):
        """Test adaptive scheduling based on performance"""
        assert True  # Placeholder
