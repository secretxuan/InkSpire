"""
Tests for Writing Statistics and Productivity Dashboard System

Test suite for writing statistics and productivity tracking.
"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, date, timedelta
from unittest.mock import AsyncMock

from app.services.writing_statistics_system import (
    GoalType,
    GoalStatus,
    AchievementType,
    WritingSession,
    ProductivityMetric,
    WritingGoal,
    Achievement,
    ProductivityInsight,
    DashboardData,
    StatisticsEngine,
    TrendAnalyzer,
    GoalManager,
    AchievementEngine,
    DashboardGenerator,
    WritingStatisticsSystem
)


class TestGoalType:
    """Test GoalType enumeration"""
    def test_all_types_defined(self):
        types = [
            GoalType.DAILY_WORD_COUNT,
            GoalType.WEEKLY_WORD_COUNT,
            GoalType.CHAPTER_COMPLETION,
            GoalType.STREAK_DAYS,
            GoalType.SESSION_COUNT,
            GoalType.NOVEL_COMPLETION
        ]
        assert len(types) >= 6


class TestGoalStatus:
    """Test GoalStatus enumeration"""
    def test_all_statuses_defined(self):
        statuses = [
            GoalStatus.ACTIVE,
            GoalStatus.COMPLETED,
            GoalStatus.FAILED,
            GoalStatus.PAUSED
        ]
        assert len(statuses) >= 4


class TestAchievementType:
    """Test AchievementType enumeration"""
    def test_all_types_defined(self):
        types = [
            AchievementType.FIRST_CHAPTER,
            AchievementType.WORD_COUNT_MILESTONE,
            AchievementType.STREAK_ACHIEVEMENT,
            AchievementType.SPEED_ACHIEVEMENT,
            AchievementType.CONSISTENCY_ACHIEVEMENT
        ]
        assert len(types) >= 5


class TestWritingSession:
    """Test writing session model"""
    def test_create_session(self):
        session = WritingSession(
            session_id="session_1",
            user_id="user_1",
            content_id="novel_1",
            chapter_number=1,
            words_written=500,
            words_deleted=50,
            duration_seconds=600.0
        )
        assert session.net_words == 450


class TestProductivityMetric:
    """Test productivity metric model"""
    def test_create_metric(self):
        metric = ProductivityMetric(
            metric_id="metric_1",
            user_id="user_1",
            date=date.today(),
            total_words_written=1000,
            total_sessions=2
        )
        assert metric.total_words_written == 1000


class TestWritingGoal:
    """Test writing goal model"""
    def test_create_goal(self):
        goal = WritingGoal(
            goal_id="goal_1",
            user_id="user_1",
            goal_type=GoalType.DAILY_WORD_COUNT,
            target_value=2000,
            current_value=500
        )
        assert goal.completion_percentage == 25.0


class TestAchievement:
    """Test achievement model"""
    def test_create_achievement(self):
        achievement = Achievement(
            achievement_id="achievement_1",
            user_id="user_1",
            achievement_type=AchievementType.WORD_COUNT_MILESTONE,
            name="10K Words",
            description="Wrote 10,000 words"
        )
        assert achievement.unlocked is False


class TestStatisticsEngine:
    """Test statistics engine"""
    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def engine(self, mock_db_session):
        return StatisticsEngine(mock_db_session)

    @pytest.mark.asyncio
    async def test_record_session(self, engine):
        session = await engine.record_session(
            user_id="user_1",
            content_id="novel_1",
            words_written=500,
            duration_seconds=300.0
        )
        assert session.words_written == 500
        assert session.net_words == 500

    @pytest.mark.asyncio
    async def test_calculate_daily_stats(self, engine):
        sessions = [
            WritingSession(
                session_id="s1",
                user_id="user_1",
                content_id="novel_1",
                words_written=500,
                duration_seconds=300.0
            )
        ]
        metric = await engine.calculate_daily_stats("user_1", date.today(), sessions)
        assert metric.total_words_written == 500
        assert metric.total_sessions == 1


class TestGoalManager:
    """Test goal manager"""
    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def manager(self, mock_db_session):
        return GoalManager(mock_db_session)

    @pytest.mark.asyncio
    async def test_set_goal(self, manager):
        goal = await manager.set_goal(
            user_id="user_1",
            goal_type=GoalType.DAILY_WORD_COUNT,
            target_value=2000
        )
        assert goal.target_value == 2000

    @pytest.mark.asyncio
    async def test_update_progress(self, manager):
        goal = WritingGoal(
            goal_id="goal_1",
            user_id="user_1",
            goal_type=GoalType.DAILY_WORD_COUNT,
            target_value=2000
        )
        updated = await manager.update_progress(goal, 500)
        assert updated.current_value == 500
        assert updated.completion_percentage == 25.0


class TestAchievementEngine:
    """Test achievement engine"""
    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def engine(self, mock_db_session):
        return AchievementEngine(mock_db_session)

    @pytest.mark.asyncio
    async def test_check_achievements(self, engine):
        sessions = [
            WritingSession(
                session_id="s1",
                user_id="user_1",
                content_id="novel_1",
                chapter_number=1,
                words_written=15000
            )
        ]
        metrics = [
            ProductivityMetric(
                metric_id="m1",
                user_id="user_1",
                date=date.today(),
                total_words_written=15000
            )
        ]
        achievements = await engine.check_achievements("user_1", sessions, metrics)
        assert len(achievements) >= 1


class TestWritingStatisticsSystem:
    """Test main system"""
    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def system(self, mock_db_session):
        return WritingStatisticsSystem(mock_db_session)

    @pytest.mark.asyncio
    async def test_record_session(self, system):
        session = await system.record_session(
            user_id="user_1",
            content_id="novel_1",
            words_written=1000
        )
        assert session.words_written == 1000

    @pytest.mark.asyncio
    async def test_set_goal(self, system):
        goal = await system.set_goal(
            user_id="user_1",
            goal_type=GoalType.DAILY_WORD_COUNT,
            target_value=2000
        )
        assert goal.target_value == 2000

    @pytest.mark.asyncio
    async def test_generate_dashboard(self, system):
        dashboard = await system.generate_dashboard("user_1", 30)
        assert dashboard.user_id == "user_1"
        assert isinstance(dashboard.daily_stats, list)
