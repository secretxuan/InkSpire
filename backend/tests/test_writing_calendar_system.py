"""Tests for Writing Calendar System"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from unittest.mock import AsyncMock
from app.services.writing_calendar_system import (
    WritingGoal,
    WritingSession,
    Streak,
    WritingCalendar,
    Achievement,
    GoalType,
    GoalStatus,
    WritingCalendarSystem
)
from datetime import date, datetime


class TestGoalType:
    def test_all_types(self):
        assert GoalType.DAILY_WORD_COUNT == "daily_word_count"
        assert GoalType.WEEKLY_CHAPTERS == "weekly_chapters"
        assert GoalType.MONTHLY_NOVEL == "monthly_novel"
        assert GoalType.TOTAL_WORD_COUNT == "total_word_count"
        assert GoalType.DEADLINE == "deadline"
        assert GoalType.STREAK == "streak"


class TestGoalStatus:
    def test_all_statuses(self):
        assert GoalStatus.NOT_STARTED == "not_started"
        assert GoalStatus.IN_PROGRESS == "in_progress"
        assert GoalStatus.ACHIEVED == "achieved"
        assert GoalStatus.FAILED == "failed"
        assert GoalStatus.PAUSED == "paused"


class TestWritingGoal:
    def test_create_goal(self):
        goal = WritingGoal(
            goal_id="goal_1",
            user_id="user_1",
            novel_id="novel_1",
            goal_type=GoalType.DAILY_WORD_COUNT,
            target_value=2000.0,
            unit="words",
            status=GoalStatus.IN_PROGRESS
        )
        assert goal.goal_type == GoalType.DAILY_WORD_COUNT
        assert goal.target_value == 2000.0


class TestWritingSession:
    def test_create_session(self):
        session = WritingSession(
            session_id="session_1",
            user_id="user_1",
            novel_id="novel_1",
            start_time=datetime.utcnow(),
            words_written=500
        )
        assert session.words_written == 500


class TestStreak:
    def test_create_streak(self):
        streak = Streak(
            streak_id="streak_1",
            user_id="user_1",
            current_streak=7,
            longest_streak=30
        )
        assert streak.current_streak == 7
        assert streak.longest_streak == 30


class TestWritingCalendar:
    def test_create_calendar(self):
        calendar = WritingCalendar(
            calendar_id="cal_1",
            user_id="user_1",
            year=2025,
            month=3,
            active_days=20,
            total_words=50000
        )
        assert calendar.year == 2025
        assert calendar.month == 3


class TestAchievement:
    def test_create_achievement(self):
        achievement = Achievement(
            achievement_id="achieve_1",
            user_id="user_1",
            title="First Chapter Complete",
            description="You completed your first chapter!",
            icon="📝"
        )
        assert achievement.title == "First Chapter Complete"
        assert achievement.icon == "📝"


@pytest.mark.asyncio
async def test_create_goal():
    system = WritingCalendarSystem(AsyncMock())
    goal = await system.create_goal("user_1", "novel_1", GoalType.DAILY_WORD_COUNT, 2000.0, None)
    assert goal.goal_type == GoalType.DAILY_WORD_COUNT
    assert goal.target_value == 2000.0


@pytest.mark.asyncio
async def test_update_goal_progress():
    system = WritingCalendarSystem(AsyncMock())
    goal = await system.update_goal_progress("goal_1", 50.0)
    assert goal.progress_percentage == 50.0


@pytest.mark.asyncio
async def test_check_goal_achievement():
    system = WritingCalendarSystem(AsyncMock())
    achieved, suggestions = await system.check_goal_achievement("goal_1")
    assert achieved is True
    assert isinstance(suggestions, list)


@pytest.mark.asyncio
async def test_start_writing_session():
    system = WritingCalendarSystem(AsyncMock())
    session = await system.start_writing_session("user_1", "novel_1")
    assert session.session_id.startswith("session_")


@pytest.mark.asyncio
async def test_end_writing_session():
    system = WritingCalendarSystem(AsyncMock())
    session = await system.end_writing_session("session_1", 1500, 0.8)
    assert session.words_written == 1500


@pytest.mark.asyncio
async def test_update_streak():
    system = WritingCalendarSystem(AsyncMock())
    streak = await system.update_streak("user_1")
    assert streak.user_id == "user_1"
    assert isinstance(streak.current_streak, int)


@pytest.mark.asyncio
async def test_get_calendar_view():
    system = WritingCalendarSystem(AsyncMock())
    calendar = await system.get_calendar_view("user_1", 2025, 3)
    assert calendar.year == 2025
    assert calendar.month == 3


@pytest.mark.asyncio
async def test_generate_writing_report():
    system = WritingCalendarSystem(AsyncMock())
    report = await system.generate_writing_report("user_1", date(2025, 3, 1), date(2025, 3, 31))
    assert "total_words" in report
    assert "total_sessions" in report


@pytest.mark.asyncio
async def test_suggest_writing_schedule():
    system = WritingCalendarSystem(AsyncMock())
    schedule = await system.suggest_writing_schedule("user_1", "goal_1")
    assert "recommended_schedule" in schedule
    assert "daily_targets" in schedule


@pytest.mark.asyncio
async def test_check_goal_feasibility():
    system = WritingCalendarSystem(AsyncMock())
    feasible, confidence, issues = await system.check_goal_feasibility(
        "user_1",
        GoalType.TOTAL_WORD_COUNT,
        100000.0,
        datetime(2025, 12, 31)
    )
    assert feasible is True
    assert confidence >= 0.0
    assert isinstance(issues, list)


@pytest.mark.asyncio
async def test_award_achievement():
    system = WritingCalendarSystem(AsyncMock())
    achievement = await system.award_achievement("user_1", "word_count_100k")
    assert achievement.user_id == "user_1"
    assert achievement.achievement_type == "word_count_100k"


@pytest.mark.asyncio
async def test_get_user_achievements():
    system = WritingCalendarSystem(AsyncMock())
    achievements = await system.get_user_achievements("user_1")
    assert isinstance(achievements, list)


@pytest.mark.asyncio
async def test_create_milestone():
    system = WritingCalendarSystem(AsyncMock())
    result = await system.create_milestone("goal_1", "25% Complete", 25000.0)
    assert result is True


@pytest.mark.asyncio
async def test_get_goal_progress_chart():
    system = WritingCalendarSystem(AsyncMock())
    chart = await system.get_goal_progress_chart("goal_1")
    assert "chart_type" in chart
    assert "data_points" in chart


@pytest.mark.asyncio
async def test_analyze_productivity_patterns():
    system = WritingCalendarSystem(AsyncMock())
    patterns = await system.analyze_productivity_patterns("user_1", 30)
    assert "most_productive_hour" in patterns
    assert "avg_session_length" in patterns


@pytest.mark.asyncio
async def test_send_goal_reminder():
    system = WritingCalendarSystem(AsyncMock())
    result = await system.send_goal_reminder("goal_1", "deadline_approaching")
    assert result is True


@pytest.mark.asyncio
async def test_suggest_goals():
    system = WritingCalendarSystem(AsyncMock())
    suggestions = await system.suggest_goals("user_1", "novel_1")
    assert isinstance(suggestions, list)


@pytest.mark.asyncio
async def test_celebrate_milestone():
    system = WritingCalendarSystem(AsyncMock())
    celebration = await system.celebrate_milestone("milestone_1")
    assert "message" in celebration
    assert "animation" in celebration


@pytest.mark.asyncio
async def test_get_writer_stats():
    system = WritingCalendarSystem(AsyncMock())
    stats = await system.get_writer_stats("user_1")
    assert "total_words_written" in stats
    assert "current_streak" in stats
    assert "goals_achieved" in stats


@pytest.mark.asyncio
async def test_compare_with_peers():
    system = WritingCalendarSystem(AsyncMock())
    comparison = await system.compare_with_peers("user_1", "daily_word_count")
    assert "user_percentile" in comparison
    assert "avg_value" in comparison


@pytest.mark.asyncio
async def test_generate_motivational_message():
    system = WritingCalendarSystem(AsyncMock())
    message = await system.generate_motivational_message("user_1")
    assert isinstance(message, str)
