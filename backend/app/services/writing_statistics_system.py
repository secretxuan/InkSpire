"""
Intelligent Writing Statistics and Productivity Dashboard System

This system tracks writing habits, calculates productivity metrics,
manages goals, and provides insights to help users write more consistently.
"""

from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from datetime import datetime, timedelta, date
from enum import Enum
import json
import random
from collections import defaultdict
from statistics import mean, median

from sqlalchemy.ext.asyncio import AsyncSession


class GoalType(str, Enum):
    """Types of writing goals"""
    DAILY_WORD_COUNT = "daily_word_count"
    WEEKLY_WORD_COUNT = "weekly_word_count"
    CHAPTER_COMPLETION = "chapter_completion"
    STREAK_DAYS = "streak_days"
    SESSION_COUNT = "session_count"
    NOVEL_COMPLETION = "novel_completion"


class GoalStatus(str, Enum):
    """Status of goals"""
    ACTIVE = "active"
    COMPLETED = "completed"
    FAILED = "failed"
    PAUSED = "paused"


class AchievementType(str, Enum):
    """Types of achievements"""
    FIRST_CHAPTER = "first_chapter"
    WORD_COUNT_MILESTONE = "word_count_milestone"
    STREAK_ACHIEVEMENT = "streak_achievement"
    SPEED_ACHIEVEMENT = "speed_achievement"
    CONSISTENCY_ACHIEVEMENT = "consistency_achievement"


@dataclass
class WritingSession:
    """A writing session"""
    session_id: str
    user_id: str
    content_id: str

    # Session details
    chapter_number: Optional[int] = None
    started_at: datetime = field(default_factory=datetime.utcnow)
    ended_at: Optional[datetime] = None
    duration_seconds: float = 0.0

    # Productivity
    words_written: int = 0
    words_deleted: int = 0
    net_words: int = field(init=False)  # Calculated field

    # Quality
    typing_speed_wpm: float = 0.0  # Words per minute
    focus_score: float = 0.0  # 0-100

    # Metadata
    device: str = ""  # "desktop", "mobile", "tablet"
    location: str = ""

    def __post_init__(self):
        self.net_words = self.words_written - self.words_deleted


@dataclass
class ProductivityMetric:
    """Productivity metrics for a period"""
    metric_id: str
    user_id: str
    date: date

    # Output
    total_words_written: int = 0
    net_words: int = 0
    chapters_worked_on: int = 0

    # Activity
    total_sessions: int = 0
    total_writing_minutes: float = 0.0
    average_session_length: float = 0.0

    # Performance
    average_wpm: float = 0.0
    peak_productivity_hour: int = -1  # 0-23

    # Metadata
    calculated_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class WritingGoal:
    """A writing goal"""
    goal_id: str
    user_id: str

    # Goal details
    goal_type: GoalType
    target_value: int  # Target word count, days, etc.
    current_value: int = 0

    # Timing
    start_date: date = field(default_factory=date.today)
    end_date: Optional[date] = None
    deadline: Optional[date] = None

    # Status
    status: GoalStatus = GoalStatus.ACTIVE
    completion_percentage: float = field(init=False)  # Calculated field

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)
    achieved_at: Optional[datetime] = None

    def __post_init__(self):
        self.completion_percentage = (self.current_value / self.target_value * 100) if self.target_value > 0 else 0


@dataclass
class Achievement:
    """A user achievement"""
    achievement_id: str
    user_id: str

    # Achievement details
    achievement_type: AchievementType
    name: str
    description: str
    icon: str = ""

    # Progress
    unlocked: bool = False
    unlocked_at: Optional[datetime] = None

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class ProductivityInsight:
    """Insight about writing productivity"""
    insight_id: str
    user_id: str

    # Insight details
    insight_type: str  # "pattern", "achievement", "recommendation"
    title: str
    description: str

    # Data
    value: float = 0.0
    trend: str = ""  # "increasing", "decreasing", "stable"

    # Actionability
    actionable: bool = True
    recommendation: str = ""

    # Metadata
    generated_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class DashboardData:
    """Complete dashboard data"""
    dashboard_id: str
    user_id: str

    # Time period
    period_start: date
    period_end: date

    # Metrics
    daily_stats: List[ProductivityMetric] = field(default_factory=list)
    total_words: int = 0
    total_sessions: int = 0
    total_writing_hours: float = 0.0

    # Goals
    active_goals: List[WritingGoal] = field(default_factory=list)
    completed_goals: List[WritingGoal] = field(default_factory=list)

    # Achievements
    recent_achievements: List[Achievement] = field(default_factory=list)

    # Insights
    insights: List[ProductivityInsight] = field(default_factory=list)

    # Trends
    word_count_trend: List[int] = field(default_factory=list)
    productivity_score: float = 0.0  # 0-100

    # Streak
    current_streak_days: int = 0
    longest_streak_days: int = 0

    # Metadata
    generated_at: datetime = field(default_factory=datetime.utcnow)


class StatisticsEngine:
    """Calculate writing statistics"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def record_session(
        self,
        user_id: str,
        content_id: str,
        words_written: int,
        words_deleted: int = 0,
        duration_seconds: float = 0.0,
        chapter_number: Optional[int] = None
    ) -> WritingSession:
        """Record a writing session"""

        session = WritingSession(
            session_id=f"session_{random.randint(1000, 9999)}",
            user_id=user_id,
            content_id=content_id,
            chapter_number=chapter_number,
            words_written=words_written,
            words_deleted=words_deleted,
            duration_seconds=duration_seconds
        )

        # Calculate typing speed
        if duration_seconds > 0:
            session.typing_speed_wpm = (words_written / duration_seconds) * 60

        return session

    async def calculate_daily_stats(
        self,
        user_id: str,
        target_date: date,
        sessions: List[WritingSession]
    ) -> ProductivityMetric:
        """Calculate statistics for a day"""

        metric = ProductivityMetric(
            metric_id=f"metric_{random.randint(1000, 9999)}",
            user_id=user_id,
            date=target_date
        )

        if not sessions:
            return metric

        # Aggregate data
        metric.total_words_written = sum(s.words_written for s in sessions)
        metric.net_words = sum(s.net_words for s in sessions)
        metric.chapters_worked_on = len(set(s.chapter_number for s in sessions if s.chapter_number))
        metric.total_sessions = len(sessions)
        metric.total_writing_minutes = sum(s.duration_seconds for s in sessions) / 60
        metric.average_session_length = mean([s.duration_seconds for s in sessions]) / 60

        # Calculate average WPM
        wpms = [s.typing_speed_wpm for s in sessions if s.typing_speed_wpm > 0]
        if wpms:
            metric.average_wpm = mean(wpms)

        # Find peak productivity hour
        hour_counts = defaultdict(int)
        for session in sessions:
            hour = session.started_at.hour
            hour_counts[hour] += session.words_written

        if hour_counts:
            metric.peak_productivity_hour = max(hour_counts.items(), key=lambda x: x[1])[0]

        return metric

    async def calculate_weekly_stats(
        self,
        user_id: str,
        week_start: date,
        daily_metrics: List[ProductivityMetric]
    ) -> Dict[str, Any]:
        """Calculate weekly statistics"""

        total_words = sum(m.total_words_written for m in daily_metrics)
        total_sessions = sum(m.total_sessions for m in daily_metrics)
        total_hours = sum(m.total_writing_minutes for m in daily_metrics) / 60

        # Daily averages
        avg_daily_words = total_words / 7 if daily_metrics else 0
        avg_daily_sessions = total_sessions / 7 if daily_metrics else 0

        # Most productive day
        if daily_metrics:
            most_productive = max(daily_metrics, key=lambda m: m.total_words_written)
            most_productive_day = most_productive.date.strftime("%A")
        else:
            most_productive_day = "N/A"

        return {
            "week_start": week_start.isoformat(),
            "total_words": total_words,
            "total_sessions": total_sessions,
            "total_hours": round(total_hours, 1),
            "avg_daily_words": round(avg_daily_words),
            "avg_daily_sessions": round(avg_daily_sessions, 1),
            "most_productive_day": most_productive_day
        }

    async def identify_peak_times(
        self,
        sessions: List[WritingSession]
    ) -> List[Tuple[int, float]]:
        """Identify most productive times"""

        hour_productivity = defaultdict(float)

        for session in sessions:
            hour = session.started_at.hour
            hour_productivity[hour] += session.words_written

        # Sort by productivity
        peak_times = sorted(hour_productivity.items(), key=lambda x: x[1], reverse=True)

        return peak_times[:5]  # Top 5 hours

    async def calculate_velocity(
        self,
        daily_metrics: List[ProductivityMetric]
    ) -> Dict[str, float]:
        """Calculate writing velocity trends"""

        if len(daily_metrics) < 2:
            return {"trend": 0.0, "velocity": 0.0}

        # Calculate trend (words per day change)
        recent_words = [m.total_words_written for m in daily_metrics[-7:]]
        earlier_words = [m.total_words_written for m in daily_metrics[-14:-7]] if len(daily_metrics) >= 14 else []

        if earlier_words:
            recent_avg = mean(recent_words)
            earlier_avg = mean(earlier_words)
            trend = ((recent_avg - earlier_avg) / earlier_avg) * 100 if earlier_avg > 0 else 0
        else:
            trend = 0.0

        # Current velocity (words per day)
        velocity = mean(recent_words) if recent_words else 0.0

        return {
            "trend": round(trend, 1),  # Percentage change
            "velocity": round(velocity, 1),  # Words per day
            "consistent": len([w for w in recent_words if w > 0]) >= 5
        }


class TrendAnalyzer:
    """Analyze writing trends"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def analyze_word_count_trend(
        self,
        daily_metrics: List[ProductivityMetric]
    ) -> Dict[str, Any]:
        """Analyze word count trend over time"""

        if not daily_metrics:
            return {"trend": "no_data", "direction": 0}

        word_counts = [m.total_words_written for m in daily_metrics]

        # Calculate trend direction
        if len(word_counts) >= 7:
            recent_avg = mean(word_counts[-7:])
            earlier_avg = mean(word_counts[-14:-7]) if len(word_counts) >= 14 else recent_avg

            if recent_avg > earlier_avg * 1.1:
                direction = "increasing"
            elif recent_avg < earlier_avg * 0.9:
                direction = "decreasing"
            else:
                direction = "stable"
        else:
            direction = "insufficient_data"

        return {
            "trend": direction,
            "current_average": round(mean(word_counts[-7:]) if len(word_counts) >= 7 else mean(word_counts)),
            "peak": max(word_counts),
            "lowest": min(word_counts)
        }

    async def detect_patterns(
        self,
        sessions: List[WritingSession]
    ) -> List[Dict[str, Any]]:
        """Detect writing patterns"""

        patterns = []

        # Time of day pattern
        hour_counts = defaultdict(int)
        for session in sessions:
            hour = session.started_at.hour
            hour_counts[hour] += 1

        if hour_counts:
            peak_hour = max(hour_counts.items(), key=lambda x: x[1])[0]
            patterns.append({
                "type": "peak_time",
                "description": f"Most active around {peak_hour}:00",
                "value": peak_hour
            })

        # Session length pattern
        durations = [s.duration_seconds for s in sessions if s.duration_seconds > 0]
        if durations:
            avg_duration = mean(durations)
            patterns.append({
                "type": "session_length",
                "description": f"Average session: {int(avg_duration / 60)} minutes",
                "value": avg_duration
            })

        return patterns

    async def predict_completion(
        self,
        goal: WritingGoal,
        current_velocity: float
    ) -> Dict[str, Any]:
        """Predict goal completion"""

        if current_velocity == 0:
            return {"will_complete": False, "reason": "No recent writing activity"}

        remaining = goal.target_value - goal.current_value
        days_needed = remaining / current_velocity if current_velocity > 0 else float('inf')

        if goal.deadline:
            days_until_deadline = (goal.deadline - date.today()).days
            will_complete = days_needed <= days_until_deadline
        else:
            will_complete = True

        return {
            "will_complete": will_complete,
            "days_needed": round(days_needed, 1),
            "on_track": will_complete
        }

    async def generate_insights(
        self,
        user_id: str,
        metrics: List[ProductivityMetric],
        sessions: List[WritingSession],
        goals: List[WritingGoal]
    ) -> List[ProductivityInsight]:
        """Generate actionable insights"""

        insights = []

        # Streak insight
        recent_days_with_writing = len(set(m.date for m in metrics if m.total_words_written > 0))
        if recent_days_with_writing >= 7:
            insights.append(ProductivityInsight(
                insight_id=f"insight_{random.randint(1000, 9999)}",
                user_id=user_id,
                insight_type="achievement",
                title=f"{recent_days_with_writing}-day streak!",
                description=f"You've written for {recent_days_with_writing} consecutive days",
                value=float(recent_days_with_writing),
                trend="increasing",
                recommendation="Keep the momentum going!"
            ))

        # Productivity insight
        if metrics:
            avg_words = mean([m.total_words_written for m in metrics])
            if avg_words > 1000:
                insights.append(ProductivityInsight(
                    insight_id=f"insight_{random.randint(1000, 9999)}",
                    user_id=user_id,
                    insight_type="pattern",
                    title="Strong productivity",
                    description=f"Averaging {int(avg_words)} words per day",
                    value=avg_words,
                    trend="stable",
                    recommendation="You're in a great rhythm!"
                ))

        return insights


class GoalManager:
    """Manage writing goals"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def set_goal(
        self,
        user_id: str,
        goal_type: GoalType,
        target_value: int,
        deadline: Optional[date] = None
    ) -> WritingGoal:
        """Set a writing goal"""

        goal = WritingGoal(
            goal_id=f"goal_{random.randint(1000, 9999)}",
            user_id=user_id,
            goal_type=goal_type,
            target_value=target_value,
            deadline=deadline
        )

        return goal

    async def update_progress(
        self,
        goal: WritingGoal,
        additional_value: int
    ) -> WritingGoal:
        """Update goal progress"""

        goal.current_value += additional_value
        goal.completion_percentage = (goal.current_value / goal.target_value) * 100 if goal.target_value > 0 else 0

        # Check if completed
        if goal.current_value >= goal.target_value:
            goal.status = GoalStatus.COMPLETED
            goal.achieved_at = datetime.utcnow()

        return goal

    async def check_goal_status(
        self,
        goal: WritingGoal
    ) -> Dict[str, Any]:
        """Check goal status"""

        on_track = True
        status_message = "On track"

        if goal.deadline:
            days_remaining = (goal.deadline - date.today()).days
            if days_remaining < 0:
                on_track = False
                status_message = "Deadline passed"
            elif goal.completion_percentage < (days_remaining / 30) * 100:  # Rough estimate
                on_track = False
                status_message = "Behind schedule"

        return {
            "goal_id": goal.goal_id,
            "status": goal.status.value,
            "completion_percentage": round(goal.completion_percentage, 1),
            "on_track": on_track,
            "message": status_message
        }

    async def calculate_goal_completion(
        self,
        goal: WritingGoal
    ) -> float:
        """Calculate goal completion percentage"""

        if goal.target_value == 0:
            return 0.0

        return (goal.current_value / goal.target_value) * 100


class AchievementEngine:
    """Manage user achievements"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def check_achievements(
        self,
        user_id: str,
        sessions: List[WritingSession],
        metrics: List[ProductivityMetric]
    ) -> List[Achievement]:
        """Check for new achievements"""

        achievements = []
        total_words = sum(m.total_words_written for m in metrics)
        total_chapters = len(set(s.chapter_number for s in sessions if s.chapter_number))

        # First chapter
        if total_chapters >= 1:
            achievements.append(Achievement(
                achievement_id=f"achievement_{random.randint(1000, 9999)}",
                user_id=user_id,
                achievement_type=AchievementType.FIRST_CHAPTER,
                name="First Chapter",
                description="Completed your first chapter",
                icon="📝",
                unlocked=True,
                unlocked_at=datetime.utcnow()
            ))

        # Word count milestones
        if total_words >= 10000:
            achievements.append(Achievement(
                achievement_id=f"achievement_{random.randint(1000, 9999)}",
                user_id=user_id,
                achievement_type=AchievementType.WORD_COUNT_MILESTONE,
                name="10K Words",
                description="Wrote 10,000 words",
                icon="🎯",
                unlocked=True,
                unlocked_at=datetime.utcnow()
            ))

        return achievements

    async def unlock_achievement(
        self,
        user_id: str,
        achievement_type: AchievementType,
        name: str,
        description: str
    ) -> Achievement:
        """Unlock an achievement"""

        achievement = Achievement(
            achievement_id=f"achievement_{random.randint(1000, 9999)}",
            user_id=user_id,
            achievement_type=achievement_type,
            name=name,
            description=description,
            unlocked=True,
            unlocked_at=datetime.utcnow()
        )

        return achievement

    async def get_user_achievements(
        self,
        user_id: str
    ) -> List[Achievement]:
        """Get user's achievements"""

        # In real implementation, would query database
        return []

    async def suggest_next_achievements(
        self,
        user_id: str,
        current_stats: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """Suggest next achievable achievements"""

        suggestions = []

        total_words = current_stats.get("total_words", 0)

        if total_words < 50000:
            suggestions.append({
                "name": "50K Words",
                "description": "Write 50,000 words total",
                "progress": f"{total_words} / 50000",
                "icon": "📚"
            })

        if total_words < 100000:
            suggestions.append({
                "name": "100K Words",
                "description": "Write 100,000 words total",
                "progress": f"{total_words} / 100000",
                "icon": "🏆"
            })

        return suggestions


class DashboardGenerator:
    """Generate productivity dashboard"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def generate_dashboard(
        self,
        user_id: str,
        period_start: date,
        period_end: date,
        daily_metrics: List[ProductivityMetric],
        sessions: List[WritingSession],
        goals: List[WritingGoal],
        achievements: List[Achievement]
    ) -> DashboardData:
        """Generate complete dashboard"""

        dashboard = DashboardData(
            dashboard_id=f"dashboard_{random.randint(1000, 9999)}",
            user_id=user_id,
            period_start=period_start,
            period_end=period_end
        )

        # Metrics
        dashboard.daily_stats = daily_metrics
        dashboard.total_words = sum(m.total_words_written for m in daily_metrics)
        dashboard.total_sessions = sum(m.total_sessions for m in daily_metrics)
        dashboard.total_writing_hours = sum(m.total_writing_minutes for m in daily_metrics) / 60

        # Goals
        dashboard.active_goals = [g for g in goals if g.status == GoalStatus.ACTIVE]
        dashboard.completed_goals = [g for g in goals if g.status == GoalStatus.COMPLETED]

        # Achievements
        dashboard.recent_achievements = achievements[:10]

        # Word count trend
        dashboard.word_count_trend = [m.total_words_written for m in daily_metrics]

        # Calculate productivity score
        if daily_metrics:
            avg_words = mean([m.total_words_written for m in daily_metrics])
            consistency = len([m for m in daily_metrics if m.total_words_written > 0]) / len(daily_metrics)
            dashboard.productivity_score = (avg_words / 1000 * 0.5 + consistency * 100 * 0.5)
            dashboard.productivity_score = min(100, dashboard.productivity_score)

        # Streak
        dashboard.current_streak_days = await self._calculate_streak(daily_metrics)
        dashboard.longest_streak_days = await self._calculate_longest_streak(daily_metrics)

        return dashboard

    async def _calculate_streak(
        self,
        metrics: List[ProductivityMetric]
    ) -> int:
        """Calculate current writing streak"""

        if not metrics:
            return 0

        streak = 0
        today = date.today()

        for i in range(len(metrics)):
            metric_date = metrics[-(i+1)].date
            if (today - metric_date).days == i and metrics[-(i+1)].total_words_written > 0:
                streak += 1
            else:
                break

        return streak

    async def _calculate_longest_streak(
        self,
        metrics: List[ProductivityMetric]
    ) -> int:
        """Calculate longest writing streak"""

        if not metrics:
            return 0

        longest_streak = 0
        current_streak = 0

        for metric in metrics:
            if metric.total_words_written > 0:
                current_streak += 1
                longest_streak = max(longest_streak, current_streak)
            else:
                current_streak = 0

        return longest_streak


class WritingStatisticsSystem:
    """Main writing statistics system"""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.statistics_engine = StatisticsEngine(db)
        self.trend_analyzer = TrendAnalyzer(db)
        self.goal_manager = GoalManager(db)
        self.achievement_engine = AchievementEngine(db)
        self.dashboard_generator = DashboardGenerator(db)

    async def record_session(
        self,
        user_id: str,
        content_id: str,
        words_written: int,
        words_deleted: int = 0,
        duration_seconds: float = 0.0,
        chapter_number: Optional[int] = None
    ) -> WritingSession:
        """Record a writing session"""

        return await self.statistics_engine.record_session(
            user_id=user_id,
            content_id=content_id,
            words_written=words_written,
            words_deleted=words_deleted,
            duration_seconds=duration_seconds,
            chapter_number=chapter_number
        )

    async def set_goal(
        self,
        user_id: str,
        goal_type: GoalType,
        target_value: int,
        deadline: Optional[date] = None
    ) -> WritingGoal:
        """Set a writing goal"""

        return await self.goal_manager.set_goal(
            user_id=user_id,
            goal_type=goal_type,
            target_value=target_value,
            deadline=deadline
        )

    async def update_goal_progress(
        self,
        goal_id: str,
        additional_value: int
    ) -> WritingGoal:
        """Update goal progress"""

        # In real implementation, would fetch goal from DB
        goal = WritingGoal(
            goal_id=goal_id,
            user_id="",
            goal_type=GoalType.DAILY_WORD_COUNT,
            target_value=1000
        )

        return await self.goal_manager.update_progress(goal, additional_value)

    async def generate_dashboard(
        self,
        user_id: str,
        period_days: int = 30
    ) -> DashboardData:
        """Generate productivity dashboard"""

        # In real implementation, would fetch data from DB
        period_end = date.today()
        period_start = period_end - timedelta(days=period_days)

        return await self.dashboard_generator.generate_dashboard(
            user_id=user_id,
            period_start=period_start,
            period_end=period_end,
            daily_metrics=[],
            sessions=[],
            goals=[],
            achievements=[]
        )

    async def get_insights(
        self,
        user_id: str
    ) -> List[ProductivityInsight]:
        """Get productivity insights"""

        # In real implementation, would fetch user data and generate insights
        return await self.trend_analyzer.generate_insights(
            user_id=user_id,
            metrics=[],
            sessions=[],
            goals=[]
        )
