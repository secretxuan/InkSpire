"""
Author Career Management and Planning System

This system provides comprehensive tools for authors to manage their
writing career, track performance across multiple works, and make
informed career decisions.
"""

from typing import Dict, List, Optional, Any, Tuple, Set
from dataclasses import dataclass, field
from datetime import datetime, date, timedelta
from enum import Enum
import json
import re
import random
from collections import Counter, defaultdict
from decimal import Decimal

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, func, desc


class CareerPhase(str, Enum):
    """Phases of an author's career"""
    DEBUT = "debut"  # First work
    EMERGING = "emerging"  # Building audience
    ESTABLISHED = "established"  # Consistent readership
    MIDCAREER = "midcareer"  # Experienced with backlist
    VETERAN = "veteran"  # Long-established
    LEGACY = "legacy"  # Classic status


class GoalType(str, Enum):
    """Types of career goals"""
    SALES_TARGET = "sales_target"  # Number of books sold
    REVENUE_TARGET = "revenue_target"  # Income goal
    AUDIENCE_GROWTH = "audience_growth"  # Reader base expansion
    AWARD_RECOGNITION = "award_recognition"  # Literary awards
    BESTSELLER_STATUS = "bestseller_status"  # Bestseller list
    BRAND_BUILDING = "brand_building"  # Author brand development
    GENRE_EXPANSION = "genre_expansion"  # Write in multiple genres
    SERIES_COMPLETION = "series_completion"  # Finish series
    PUBLICATION_CONTRACT = "publication_contract"  # Traditional publishing


class ProjectType(str, Enum):
    """Types of writing projects"""
    NOVEL = "novel"  # Full-length novel
    NOVELLA = "novella"  # Short novel
    SHORT_STORY = "short_story"  # Short fiction
    SERIES = "series"  # Multi-book series
    ANTHOLOGY = "anthology"  # Collection of works
    NON_FICTION = "non_fiction"  # Non-fiction work
    SEQUEL = "sequel"  # Follow-up to previous work
    PREQUEL = "prequel"  # Before previous work
    SPIN_OFF = "spin_off"  # Derived from previous work


@dataclass
class CareerMilestone:
    """Milestone in author's career"""
    milestone_id: str
    author_id: int

    # Info
    title: str
    description: str
    achieved: bool = False

    # Date
    target_date: Optional[date] = None
    achieved_date: Optional[date] = None

    # Category
    category: str = ""  # "sales", "readership", "recognition"

    # Significance
    importance: float = 0.5  # 0-1


@dataclass
class WritingProject:
    """Writing project in career plan"""
    project_id: str
    author_id: int

    # Basic info
    title: str
    project_type: ProjectType
    genre: str

    # Status
    status: str = "planning"  # planning, writing, editing, published
    completion_percentage: float = 0.0  # 0-1

    # Timeline
    start_date: Optional[date] = None
    target_completion: Optional[date] = None
    actual_completion: Optional[date] = None

    # Performance
    estimated_words: int = 0
    actual_words: int = 0
    sales_count: int = 0
    revenue: Decimal = Decimal("0.00")

    # Priority
    priority: int = 0  # 1-10, higher is more important
    dependencies: List[str] = field(default_factory=list)  # Other project IDs


@dataclass
class CareerGoal:
    """Career goal for author"""
    goal_id: str
    author_id: int

    # Goal definition
    goal_type: GoalType
    title: str
    description: str

    # Targets
    target_value: float = 0.0  # Numeric target
    current_value: float = 0.0  # Current progress

    # Timeline
    start_date: date = field(default_factory=date.today)
    target_date: Optional[date] = None
    achieved_date: Optional[date] = None

    # Status
    status: str = "active"  # active, achieved, abandoned, postponed

    # Progress tracking
    milestones: List[str] = field(default_factory=list)
    action_items: List[str] = field(default_factory=list)


@dataclass
class CareerAnalytics:
    """Career performance analytics"""
    analytics_id: str
    author_id: int

    # Overall stats
    total_works: int = 0
    total_words: int = 0
    total_sales: int = 0
    total_revenue: Decimal = Decimal("0.00")

    # Performance trends
    sales_trend: List[Tuple[date, int]] = field(default_factory=list)
    revenue_trend: List[Tuple[date, Decimal]] = field(default_factory=list)
    readership_growth: List[Tuple[date, int]] = field(default_factory=list)

    # Genre performance
    performance_by_genre: Dict[str, Dict[str, float]] = field(default_factory=dict)

    # Recent performance
    recent_sales_velocity: float = 0.0  # Sales per day
    average_rating: float = 0.0  # 0-5
    review_count: int = 0


@dataclass
class CareerPlan:
    """Comprehensive career plan"""
    plan_id: str
    author_id: int

    # Current phase
    current_phase: CareerPhase

    # Goals
    short_term_goals: List[CareerGoal] = field(default_factory=list)
    medium_term_goals: List[CareerGoal] = field(default_factory=list)
    long_term_goals: List[CareerGoal] = field(default_factory=list)

    # Projects
    projects: List[WritingProject] = field(default_factory=list)

    # Milestones
    milestones: List[CareerMilestone] = field(default_factory=list)

    # Strategy
    focus_genres: List[str] = field(default_factory=list)
    release_strategy: str = ""
    brand_positioning: str = ""

    # Timeline
    plan_start_date: date = field(default_factory=date.today)
    plan_duration_months: int = 12

    # Analytics
    analytics: Optional[CareerAnalytics] = None

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class CareerInsight:
    """AI-generated career insight"""
    insight_id: str
    author_id: int

    # Insight
    category: str  # "strength", "opportunity", "warning", "recommendation"
    title: str
    description: str

    # Evidence
    data_points: List[str] = field(default_factory=list)

    # Actionability
    action_items: List[str] = field(default_factory=list)
    priority: str = "medium"  # "low", "medium", "high"

    # Metadata
    generated_at: datetime = field(default_factory=datetime.utcnow)


class CareerAnalyzer:
    """
    Analyze author career performance

    Features:
    - Performance metrics
    - Trend analysis
    - Genre comparison
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def analyze_career_performance(
        self,
        author_id: int,
        works: List[Dict[str, Any]]
    ) -> CareerAnalytics:
        """Analyze overall career performance"""
        analytics = CareerAnalytics(
            analytics_id=f"analytics_{author_id}",
            author_id=author_id
        )

        # Calculate totals
        analytics.total_works = len(works)
        analytics.total_words = sum(w.get("word_count", 0) for w in works)
        analytics.total_sales = sum(w.get("sales", 0) for w in works)
        analytics.total_revenue = sum(
            Decimal(str(w.get("revenue", 0))) for w in works
        )

        # Analyze genre performance
        genre_stats = defaultdict(lambda: {
            "works": 0,
            "sales": 0,
            "revenue": Decimal("0.00"),
            "rating": 0.0
        })

        for work in works:
            genre = work.get("genre", "unknown")
            genre_stats[genre]["works"] += 1
            genre_stats[genre]["sales"] += work.get("sales", 0)
            genre_stats[genre]["revenue"] += Decimal(str(work.get("revenue", 0)))
            genre_stats[genre]["rating"] += work.get("rating", 0)

        # Calculate averages
        for genre, stats in genre_stats.items():
            if stats["works"] > 0:
                stats["rating"] /= stats["works"]

        analytics.performance_by_genre = dict(genre_stats)

        return analytics

    async def identify_career_phase(
        self,
        analytics: CareerAnalytics
    ) -> CareerPhase:
        """Identify author's current career phase"""
        works = analytics.total_works
        sales = analytics.total_sales

        if works == 0:
            return CareerPhase.DEBUT
        elif works < 3 and sales < 1000:
            return CareerPhase.EMERGING
        elif works < 10 and sales < 10000:
            return CareerPhase.ESTABLISHED
        elif works < 20 and sales < 50000:
            return CareerPhase.MIDCAREER
        elif works < 50:
            return CareerPhase.VETERAN
        else:
            return CareerPhase.LEGACY


class GoalManager:
    """
    Manage career goals

    Features:
    - Goal creation
    - Progress tracking
    - Achievement detection
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_goal(
        self,
        author_id: int,
        goal_type: GoalType,
        title: str,
        target_value: float,
        target_date: Optional[date] = None
    ) -> CareerGoal:
        """Create new career goal"""
        return CareerGoal(
            goal_id=f"goal_{author_id}_{random.randint(1000, 9999)}",
            author_id=author_id,
            goal_type=goal_type,
            title=title,
            description=f"Achieve {title}",
            target_value=target_value,
            target_date=target_date
        )

    async def update_goal_progress(
        self,
        goal: CareerGoal,
        new_value: float
    ) -> None:
        """Update goal progress"""
        goal.current_value = new_value

        # Check if achieved
        if goal.current_value >= goal.target_value:
            goal.status = "achieved"
            goal.achieved_date = date.today()

    async def check_goal_achievement(
        self,
        goal: CareerGoal
    ) -> bool:
        """Check if goal is achieved"""
        return goal.current_value >= goal.target_value


class ProjectPlanner:
    """
    Plan writing projects

    Features:
    - Project scheduling
    - Dependency management
    - Timeline estimation
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_project(
        self,
        author_id: int,
        title: str,
        project_type: ProjectType,
        genre: str,
        priority: int
    ) -> WritingProject:
        """Create new writing project"""
        return WritingProject(
            project_id=f"project_{author_id}_{random.randint(1000, 9999)}",
            author_id=author_id,
            title=title,
            project_type=project_type,
            genre=genre,
            priority=priority
        )

    async def estimate_project_timeline(
        self,
        project: WritingProject,
        author_speed: float  # words per day
    ) -> Tuple[int, int]:
        """
        Estimate project timeline

        Returns:
            (estimated_days, estimated_months)
        """
        words_needed = project.estimated_words

        # Account for non-writing days
        writing_days_per_week = 5
        weeks_per_month = 4

        daily_words = author_speed
        weekly_words = daily_words * writing_days_per_week
        monthly_words = weekly_words * weeks_per_month

        # Estimate
        estimated_months = max(1, int(words_needed / monthly_words))
        estimated_days = estimated_months * 30

        return estimated_days, estimated_months

    async def schedule_projects(
        self,
        projects: List[WritingProject]
    ) -> List[Dict[str, Any]]:
        """Schedule projects based on priority and dependencies"""
        scheduled = []

        # Sort by priority (higher first)
        sorted_projects = sorted(projects, key=lambda p: p.priority, reverse=True)

        current_date = date.today()

        for project in sorted_projects:
            # Estimate duration
            days, months = await self.estimate_project_timeline(project, 2000)

            start_date = current_date
            end_date = date.fromordinal(
                current_date.toordinal() + days
            )

            scheduled.append({
                "project": project,
                "start_date": start_date,
                "end_date": end_date,
                "duration_days": days
            })

            # Move to next project
            current_date = end_date + timedelta(days=30)  # Buffer between projects

        return scheduled


class InsightGenerator:
    """
    Generate career insights

    Features:
    - Strength identification
    - Opportunity detection
    - Trend analysis
    - Recommendations
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def generate_insights(
        self,
        plan: CareerPlan
    ) -> List[CareerInsight]:
        """Generate AI-powered career insights"""
        insights = []

        # Analyze strengths
        if plan.analytics and plan.analytics.performance_by_genre:
            best_genre = max(
                plan.analytics.performance_by_genre.items(),
                key=lambda x: x[1]["sales"]
            )

            insights.append(CareerInsight(
                insight_id=f"insight_strength_{random.randint(1000, 9999)}",
                author_id=plan.author_id,
                category="strength",
                title=f"Strong performance in {best_genre[0]}",
                description=f"Your {best_genre[0]} works are performing well",
                data_points=[f"{best_genre[1]['sales']} sales"],
                action_items=[f"Consider writing more {best_genre[0]} works"],
                priority="high"
            ))

        # Check for opportunities
        if len(plan.focus_genres) < 2:
            insights.append(CareerInsight(
                insight_id=f"insight_opp_{random.randint(1000, 9999)}",
                author_id=plan.author_id,
                category="opportunity",
                title="Genre expansion opportunity",
                description="Writing in multiple genres can expand your audience",
                data_points=["Currently focused on one genre"],
                action_items=[
                    "Experiment with a different genre",
                    "Write a short story in a new genre"
                ],
                priority="medium"
            ))

        return insights


class CareerManager:
    """
    Main career management system

    Features:
    - Career planning
    - Goal tracking
    - Project management
    - Analytics
    - Insights
    """

    def __init__(self, db: AsyncSession):
        self.db = db
        self.analyzer = CareerAnalyzer(db)
        self.goal_manager = GoalManager(db)
        self.planner = ProjectPlanner(db)
        self.insight_generator = InsightGenerator(db)

    async def create_career_plan(
        self,
        author_id: int,
        focus_genres: List[str]
    ) -> CareerPlan:
        """Create new career plan"""
        # Analyze current state
        analytics = await self.analyzer.analyze_career_performance(
            author_id, []
        )

        # Determine phase
        phase = await self.analyzer.identify_career_phase(analytics)

        plan = CareerPlan(
            plan_id=f"plan_{author_id}",
            author_id=author_id,
            current_phase=phase,
            focus_genres=focus_genres,
            analytics=analytics
        )

        return plan

    async def add_goal_to_plan(
        self,
        plan: CareerPlan,
        goal_type: GoalType,
        title: str,
        target_value: float,
        timeframe: str
    ) -> CareerGoal:
        """Add goal to career plan"""
        # Calculate target date
        target_date = None
        if timeframe == "short":
            target_date = date.today() + timedelta(days=90)
        elif timeframe == "medium":
            target_date = date.today() + timedelta(days=365)
        elif timeframe == "long":
            target_date = date.today() + timedelta(days=365 * 3)

        goal = await self.goal_manager.create_goal(
            author_id=plan.author_id,
            goal_type=goal_type,
            title=title,
            target_value=target_value,
            target_date=target_date
        )

        plan.short_term_goals.append(goal)
        return goal

    async def add_project_to_plan(
        self,
        plan: CareerPlan,
        title: str,
        project_type: ProjectType,
        genre: str,
        priority: int
    ) -> WritingProject:
        """Add project to career plan"""
        project = await self.planner.create_project(
            author_id=plan.author_id,
            title=title,
            project_type=project_type,
            genre=genre,
            priority=priority
        )

        plan.projects.append(project)
        return project

    async def generate_career_insights(
        self,
        plan: CareerPlan
    ) -> List[CareerInsight]:
        """Generate career insights"""
        return await self.insight_generator.generate_insights(plan)

    async def update_plan_progress(
        self,
        plan: CareerPlan
    ) -> None:
        """Update progress on all goals and projects"""
        # Update goals
        for goal in plan.short_term_goals + plan.medium_term_goals + plan.long_term_goals:
            await self.goal_manager.check_goal_achievement(goal)

        # Update projects
        for project in plan.projects:
            if project.actual_words >= project.estimated_words:
                project.completion_percentage = 1.0
            else:
                project.completion_percentage = (
                    project.actual_words / max(1, project.estimated_words)
                )

        plan.updated_at = datetime.utcnow()
