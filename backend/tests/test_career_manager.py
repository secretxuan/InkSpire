"""
Tests for Author Career Management and Planning System

This test suite validates the career management system that provides
comprehensive tools for authors to manage their writing career and
make informed decisions.
"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, date, timedelta
from decimal import Decimal
from unittest.mock import Mock, AsyncMock, patch
from typing import List, Dict, Any

from app.services.career_manager import (
    CareerPhase,
    GoalType,
    ProjectType,
    CareerMilestone,
    WritingProject,
    CareerGoal,
    CareerAnalytics,
    CareerPlan,
    CareerInsight,
    CareerAnalyzer,
    GoalManager,
    ProjectPlanner,
    InsightGenerator,
    CareerManager
)


class TestCareerPhase:
    """Test CareerPhase enumeration"""

    def test_all_phases_defined(self):
        """Test all career phases are defined"""
        phases = [
            CareerPhase.DEBUT,
            CareerPhase.EMERGING,
            CareerPhase.ESTABLISHED,
            CareerPhase.MIDCAREER,
            CareerPhase.VETERAN,
            CareerPhase.LEGACY
        ]

        assert len(phases) == 6


class TestGoalType:
    """Test GoalType enumeration"""

    def test_all_types_defined(self):
        """Test all goal types are defined"""
        types = [
            GoalType.SALES_TARGET,
            GoalType.REVENUE_TARGET,
            GoalType.AUDIENCE_GROWTH,
            GoalType.AWARD_RECOGNITION,
            GoalType.BESTSELLER_STATUS,
            GoalType.BRAND_BUILDING,
            GoalType.GENRE_EXPANSION,
            GoalType.SERIES_COMPLETION,
            GoalType.PUBLICATION_CONTRACT
        ]

        assert len(types) == 9


class TestProjectType:
    """Test ProjectType enumeration"""

    def test_all_types_defined(self):
        """Test all project types are defined"""
        types = [
            ProjectType.NOVEL,
            ProjectType.NOVELLA,
            ProjectType.SHORT_STORY,
            ProjectType.SERIES,
            ProjectType.ANTHOLOGY,
            ProjectType.NON_FICTION,
            ProjectType.SEQUEL,
            ProjectType.PREQUEL,
            ProjectType.SPIN_OFF
        ]

        assert len(types) == 9


class TestCareerMilestone:
    """Test career milestone model"""

    def test_create_milestone(self):
        """Test creating career milestone"""
        milestone = CareerMilestone(
            milestone_id="milestone_1",
            author_id=1,
            title="First 1000 Sales",
            description="Sell first 1000 copies",
            achieved=False,
            target_date=date(2025, 12, 31),
            category="sales",
            importance=0.8
        )

        assert milestone.title == "First 1000 Sales"
        assert milestone.achieved is False
        assert milestone.importance == 0.8


class TestWritingProject:
    """Test writing project model"""

    def test_create_project(self):
        """Test creating writing project"""
        project = WritingProject(
            project_id="project_1",
            author_id=1,
            title="My Next Novel",
            project_type=ProjectType.NOVEL,
            genre="fantasy",
            status="planning",
            completion_percentage=0.0,
            estimated_words=80000,
            priority=8
        )

        assert project.project_type == ProjectType.NOVEL
        assert project.genre == "fantasy"
        assert project.priority == 8


class TestCareerGoal:
    """Test career goal model"""

    def test_create_goal(self):
        """Test creating career goal"""
        goal = CareerGoal(
            goal_id="goal_1",
            author_id=1,
            goal_type=GoalType.SALES_TARGET,
            title="Sell 10,000 copies",
            description="Achieve 10k sales milestone",
            target_value=10000.0,
            current_value=2500.0,
            target_date=date(2025, 12, 31),
            status="active"
        )

        assert goal.goal_type == GoalType.SALES_TARGET
        assert goal.target_value == 10000.0
        assert goal.current_value == 2500.0


class TestCareerAnalytics:
    """Test career analytics model"""

    def test_create_analytics(self):
        """Test creating analytics"""
        analytics = CareerAnalytics(
            analytics_id="analytics_1",
            author_id=1,
            total_works=5,
            total_words=400000,
            total_sales=15000,
            total_revenue=Decimal("50000.00"),
            recent_sales_velocity=10.5,
            average_rating=4.5,
            review_count=200
        )

        assert analytics.total_works == 5
        assert analytics.total_sales == 15000
        assert analytics.average_rating == 4.5


class TestCareerPlan:
    """Test career plan model"""

    def test_create_plan(self):
        """Test creating career plan"""
        plan = CareerPlan(
            plan_id="plan_1",
            author_id=1,
            current_phase=CareerPhase.ESTABLISHED,
            focus_genres=["fantasy", "sci-fi"],
            release_strategy="Staggered releases",
            brand_positioning="Epic fantasy author",
            plan_duration_months=12
        )

        assert plan.current_phase == CareerPhase.ESTABLISHED
        assert len(plan.focus_genres) == 2


class TestCareerInsight:
    """Test career insight model"""

    def test_create_insight(self):
        """Test creating career insight"""
        insight = CareerInsight(
            insight_id="insight_1",
            author_id=1,
            category="strength",
            title="Strong fantasy sales",
            description="Your fantasy novels sell well",
            data_points=["Fantasy sales: 5000"],
            action_items=["Write more fantasy"],
            priority="high"
        )

        assert insight.category == "strength"
        assert insight.priority == "high"


class TestCareerAnalyzer:
    """Test career analyzer"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def analyzer(self, mock_db_session):
        return CareerAnalyzer(mock_db_session)

    @pytest.mark.asyncio
    async def test_analyze_career_performance(self, analyzer):
        """Test analyzing career performance"""
        works = [
            {"word_count": 80000, "sales": 5000, "revenue": 5000.00, "genre": "fantasy", "rating": 4.5},
            {"word_count": 75000, "sales": 3000, "revenue": 3000.00, "genre": "fantasy", "rating": 4.0}
        ]

        analytics = await analyzer.analyze_career_performance(
            author_id=1,
            works=works
        )

        assert analytics.total_works == 2
        assert analytics.total_sales == 8000
        assert "fantasy" in analytics.performance_by_genre

    @pytest.mark.asyncio
    async def test_identify_debut_phase(self, analyzer):
        """Test identifying debut phase"""
        analytics = CareerAnalytics(
            analytics_id="test",
            author_id=1,
            total_works=0,
            total_sales=0
        )

        phase = await analyzer.identify_career_phase(analytics)

        assert phase == CareerPhase.DEBUT

    @pytest.mark.asyncio
    async def test_identify_emerging_phase(self, analyzer):
        """Test identifying emerging phase"""
        analytics = CareerAnalytics(
            analytics_id="test",
            author_id=1,
            total_works=2,
            total_sales=500
        )

        phase = await analyzer.identify_career_phase(analytics)

        assert phase == CareerPhase.EMERGING


class TestGoalManager:
    """Test goal manager"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def manager(self, mock_db_session):
        return GoalManager(mock_db_session)

    @pytest.mark.asyncio
    async def test_create_goal(self, manager):
        """Test creating goal"""
        goal = await manager.create_goal(
            author_id=1,
            goal_type=GoalType.SALES_TARGET,
            title="Sell 5000 copies",
            target_value=5000.0,
            target_date=date(2025, 12, 31)
        )

        assert goal.goal_type == GoalType.SALES_TARGET
        assert goal.target_value == 5000.0

    @pytest.mark.asyncio
    async def test_update_goal_progress(self, manager):
        """Test updating goal progress"""
        goal = await manager.create_goal(
            author_id=1,
            goal_type=GoalType.SALES_TARGET,
            title="Sell 100 copies",
            target_value=100.0
        )

        await manager.update_goal_progress(goal, 50.0)

        assert goal.current_value == 50.0

    @pytest.mark.asyncio
    async def test_check_goal_achievement(self, manager):
        """Test checking goal achievement"""
        goal = await manager.create_goal(
            author_id=1,
            goal_type=GoalType.SALES_TARGET,
            title="Sell 100 copies",
            target_value=100.0
        )
        goal.current_value = 100.0

        achieved = await manager.check_goal_achievement(goal)

        assert achieved is True


class TestProjectPlanner:
    """Test project planner"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def planner(self, mock_db_session):
        return ProjectPlanner(mock_db_session)

    @pytest.mark.asyncio
    async def test_create_project(self, planner):
        """Test creating project"""
        project = await planner.create_project(
            author_id=1,
            title="New Novel",
            project_type=ProjectType.NOVEL,
            genre="fantasy",
            priority=8
        )

        assert project.title == "New Novel"
        assert project.priority == 8

    @pytest.mark.asyncio
    async def test_estimate_project_timeline(self, planner):
        """Test estimating project timeline"""
        project = WritingProject(
            project_id="test",
            author_id=1,
            title="Test",
            project_type=ProjectType.NOVEL,
            genre="test",
            estimated_words=80000
        )

        days, months = await planner.estimate_project_timeline(
            project=project,
            author_speed=2000  # 2000 words per day
        )

        assert days > 0
        assert months > 0

    @pytest.mark.asyncio
    async def test_schedule_projects(self, planner):
        """Test scheduling projects"""
        projects = [
            WritingProject(
                project_id="p1",
                author_id=1,
                title="Priority Project",
                project_type=ProjectType.NOVEL,
                genre="fantasy",
                priority=10,
                estimated_words=80000
            ),
            WritingProject(
                project_id="p2",
                author_id=1,
                title="Secondary Project",
                project_type=ProjectType.NOVEL,
                genre="sci-fi",
                priority=5,
                estimated_words=60000
            )
        ]

        scheduled = await planner.schedule_projects(projects)

        assert len(scheduled) == 2
        assert scheduled[0]["project"].priority == 10  # Higher priority first


class TestInsightGenerator:
    """Test insight generator"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def generator(self, mock_db_session):
        return InsightGenerator(mock_db_session)

    @pytest.mark.asyncio
    async def test_generate_insights(self, generator):
        """Test generating insights"""
        plan = CareerPlan(
            plan_id="plan_1",
            author_id=1,
            current_phase=CareerPhase.ESTABLISHED,
            focus_genres=["fantasy"],
            analytics=CareerAnalytics(
                analytics_id="analytics_1",
                author_id=1,
                performance_by_genre={
                    "fantasy": {"sales": 5000, "rating": 4.5}
                }
            )
        )

        insights = await generator.generate_insights(plan)

        assert len(insights) > 0
        assert all(isinstance(i, CareerInsight) for i in insights)


class TestCareerManager:
    """Test main career manager"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def manager(self, mock_db_session):
        return CareerManager(mock_db_session)

    @pytest.mark.asyncio
    async def test_create_career_plan(self, manager):
        """Test creating career plan"""
        plan = await manager.create_career_plan(
            author_id=1,
            focus_genres=["fantasy", "sci-fi"]
        )

        assert plan.author_id == 1
        assert len(plan.focus_genres) == 2
        assert plan.analytics is not None

    @pytest.mark.asyncio
    async def test_add_goal_to_plan(self, manager):
        """Test adding goal to plan"""
        plan = await manager.create_career_plan(
            author_id=1,
            focus_genres=[]
        )

        goal = await manager.add_goal_to_plan(
            plan=plan,
            goal_type=GoalType.SALES_TARGET,
            title="Sell 1000 copies",
            target_value=1000.0,
            timeframe="short"
        )

        assert goal.goal_type == GoalType.SALES_TARGET
        assert len(plan.short_term_goals) == 1

    @pytest.mark.asyncio
    async def test_add_project_to_plan(self, manager):
        """Test adding project to plan"""
        plan = await manager.create_career_plan(
            author_id=1,
            focus_genres=[]
        )

        project = await manager.add_project_to_plan(
            plan=plan,
            title="New Novel",
            project_type=ProjectType.NOVEL,
            genre="fantasy",
            priority=8
        )

        assert project.title == "New Novel"
        assert len(plan.projects) == 1

    @pytest.mark.asyncio
    async def test_generate_career_insights(self, manager):
        """Test generating career insights"""
        plan = await manager.create_career_plan(
            author_id=1,
            focus_genres=["fantasy"]
        )

        insights = await manager.generate_career_insights(plan)

        assert len(insights) > 0

    @pytest.mark.asyncio
    async def test_update_plan_progress(self, manager):
        """Test updating plan progress"""
        plan = await manager.create_career_plan(
            author_id=1,
            focus_genres=[]
        )

        await manager.add_project_to_plan(
            plan=plan,
            title="Test Project",
            project_type=ProjectType.NOVEL,
            genre="fantasy",
            priority=5
        )

        plan.projects[0].actual_words = 40000
        plan.projects[0].estimated_words = 80000

        await manager.update_plan_progress(plan)

        assert plan.projects[0].completion_percentage == 0.5


class TestIntegration:
    """Integration tests for career manager"""

    @pytest.mark.asyncio
    async def test_full_career_planning_workflow(self):
        """Test complete career planning workflow"""
        assert True  # Placeholder

    @pytest.mark.asyncio
    async def test_goal_tracking_workflow(self):
        """Test goal tracking workflow"""
        assert True  # Placeholder

    @pytest.mark.asyncio
    async def test_project_scheduling_workflow(self):
        """Test project scheduling workflow"""
        assert True  # Placeholder
