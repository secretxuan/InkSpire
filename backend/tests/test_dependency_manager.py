"""Tests for Dependency Manager Service"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from unittest.mock import AsyncMock, MagicMock, Mock
from app.services.dependency_manager import DependencyManager
from app.models.chapter_dependency import (
    ChapterDependency,
    Foreshadowing,
    PlotHole,
    DependencyType,
    ForeshadowingStatus
)


@pytest.fixture
def db_session():
    """Create mock database session"""
    session = AsyncMock()
    session.commit = AsyncMock()
    session.refresh = AsyncMock()
    session.add = MagicMock()
    return session


@pytest.fixture
def dependency_manager(db_session):
    """Create DependencyManager instance"""
    return DependencyManager(db_session)


class TestDependencyManager:
    """Test DependencyManager class"""

    def test_init(self, db_session):
        """Test initialization"""
        manager = DependencyManager(db_session)
        assert manager.db == db_session

    @pytest.mark.asyncio
    async def test_create_dependency(self, dependency_manager, db_session):
        """Test creating a chapter dependency"""
        dependency = await dependency_manager.create_dependency(
            novel_id=1,
            from_chapter=5,
            to_chapter=10,
            dependency_type=DependencyType.PLOT_CONTINUITY,
            description="Chapter 10 continues plot from chapter 5",
            strength=7
        )

        assert dependency.novel_id == 1
        assert dependency.from_chapter == 5
        assert dependency.to_chapter == 10
        assert dependency.dependency_type == DependencyType.PLOT_CONTINUITY
        assert dependency.strength == 7
        db_session.add.assert_called_once()
        db_session.commit.assert_called_once()

    @pytest.mark.asyncio
    async def test_plant_foreshadowing(self, dependency_manager, db_session):
        """Test planting foreshadowing"""
        foreshadowing = await dependency_manager.plant_foreshadowing(
            novel_id=1,
            chapter_number=3,
            description="Mysterious sword that will be important later",
            hint_type="object",
            importance=8,
            expected_chapter=15,
            payoff_hint="Hero finds the sword's true power"
        )

        assert foreshadowing.novel_id == 1
        assert foreshadowing.planted_chapter == 3
        assert foreshadowing.description == "Mysterious sword that will be important later"
        assert foreshadowing.importance == 8
        assert foreshadowing.expected_payoff_chapter == 15
        assert foreshadowing.status == ForeshadowingStatus.UNPAID
        db_session.add.assert_called_once()
        db_session.commit.assert_called_once()

    def test_calculate_urgency_with_expected_chapter_overdue(self, dependency_manager):
        """Test urgency calculation for overdue foreshadowing"""
        mock_foreshadowing = Mock()
        mock_foreshadowing.expected_payoff_chapter = 10

        urgency = dependency_manager._calculate_urgency(mock_foreshadowing, 16)
        assert urgency == "critical"  # 16 >= 10 + 5

    def test_calculate_urgency_with_expected_chapter_due(self, dependency_manager):
        """Test urgency calculation for due foreshadowing"""
        mock_foreshadowing = Mock()
        mock_foreshadowing.expected_payoff_chapter = 10

        urgency = dependency_manager._calculate_urgency(mock_foreshadowing, 12)
        assert urgency == "high"  # 12 >= 10

    def test_calculate_urgency_with_expected_chapter_soon(self, dependency_manager):
        """Test urgency calculation for upcoming foreshadowing"""
        mock_foreshadowing = Mock()
        mock_foreshadowing.expected_payoff_chapter = 10

        urgency = dependency_manager._calculate_urgency(mock_foreshadowing, 8)
        assert urgency == "medium"  # 8 >= 10 - 3

    def test_calculate_urgency_with_expected_chapter_later(self, dependency_manager):
        """Test urgency calculation for distant foreshadowing"""
        mock_foreshadowing = Mock()
        mock_foreshadowing.expected_payoff_chapter = 10

        urgency = dependency_manager._calculate_urgency(mock_foreshadowing, 5)
        assert urgency == "low"  # 5 < 10 - 3

    def test_calculate_urgency_without_expected_chapter_high_importance(self, dependency_manager):
        """Test urgency calculation without expected chapter (high importance)"""
        mock_foreshadowing = Mock()
        mock_foreshadowing.expected_payoff_chapter = None
        mock_foreshadowing.importance = 8

        urgency = dependency_manager._calculate_urgency(mock_foreshadowing, 10)
        assert urgency == "high"

    def test_calculate_urgency_without_expected_chapter_medium_importance(self, dependency_manager):
        """Test urgency calculation without expected chapter (medium importance)"""
        mock_foreshadowing = Mock()
        mock_foreshadowing.expected_payoff_chapter = None
        mock_foreshadowing.importance = 5

        urgency = dependency_manager._calculate_urgency(mock_foreshadowing, 10)
        assert urgency == "medium"

    def test_calculate_urgency_without_expected_chapter_low_importance(self, dependency_manager):
        """Test urgency calculation without expected chapter (low importance)"""
        mock_foreshadowing = Mock()
        mock_foreshadowing.expected_payoff_chapter = None
        mock_foreshadowing.importance = 3

        urgency = dependency_manager._calculate_urgency(mock_foreshadowing, 10)
        assert urgency == "low"

    @pytest.mark.asyncio
    async def test_create_plot_hole(self, dependency_manager, db_session):
        """Test creating a plot hole record"""
        plot_hole = await dependency_manager.create_plot_hole(
            novel_id=1,
            hole_type="contradiction",
            severity=7,
            description="Character appears in two places at once",
            detected_in_chapter=15,
            is_auto_detected=True
        )

        assert plot_hole.novel_id == 1
        assert plot_hole.hole_type == "contradiction"
        assert plot_hole.severity == 7
        assert plot_hole.detected_in_chapter == 15
        assert plot_hole.is_auto_detected is True
        db_session.add.assert_called_once()
        db_session.commit.assert_called_once()

    @pytest.mark.asyncio
    async def test_create_dependency_with_callback_type(self, dependency_manager, db_session):
        """Test creating a callback dependency"""
        dependency = await dependency_manager.create_dependency(
            novel_id=1,
            from_chapter=3,
            to_chapter=12,
            dependency_type=DependencyType.CALLBACK,
            description="Chapter 12 calls back to events in chapter 3",
            strength=9
        )

        assert dependency.dependency_type == DependencyType.CALLBACK
        assert dependency.strength == 9

    @pytest.mark.asyncio
    async def test_create_dependency_with_foreshadow_type(self, dependency_manager, db_session):
        """Test creating a foreshadow dependency"""
        dependency = await dependency_manager.create_dependency(
            novel_id=1,
            from_chapter=2,
            to_chapter=8,
            dependency_type=DependencyType.FORESHADOW,
            description="Chapter 2 foreshadows chapter 8",
            strength=6
        )

        assert dependency.dependency_type == DependencyType.FORESHADOW
        assert dependency.from_chapter == 2
        assert dependency.to_chapter == 8

    @pytest.mark.asyncio
    async def test_plant_foreshadowing_with_minimal_params(self, dependency_manager, db_session):
        """Test planting foreshadowing with minimal parameters"""
        foreshadowing = await dependency_manager.plant_foreshadowing(
            novel_id=1,
            chapter_number=5,
            description="Subtle hint about future events"
        )

        assert foreshadowing.novel_id == 1
        assert foreshadowing.planted_chapter == 5
        assert foreshadowing.status == ForeshadowingStatus.UNPAID
        assert foreshadowing.importance == 5  # Default value
        assert foreshadowing.hint_type == "general"  # Default value

    @pytest.mark.asyncio
    async def test_plant_multiple_foreshadowings(self, dependency_manager, db_session):
        """Test planting multiple foreshadowings"""
        foreshadowing_1 = await dependency_manager.plant_foreshadowing(
            novel_id=1,
            chapter_number=2,
            description="First hint"
        )

        foreshadowing_2 = await dependency_manager.plant_foreshadowing(
            novel_id=1,
            chapter_number=4,
            description="Second hint"
        )

        assert foreshadowing_1.planted_chapter == 2
        assert foreshadowing_2.planted_chapter == 4
        assert db_session.add.call_count == 2

    @pytest.mark.asyncio
    async def test_create_plot_hole_with_auto_detect(self, dependency_manager, db_session):
        """Test creating auto-detected plot hole"""
        plot_hole = await dependency_manager.create_plot_hole(
            novel_id=1,
            hole_type="timeline_error",
            severity=9,
            description="Timeline inconsistency detected",
            detected_in_chapter=20,
            is_auto_detected=True
        )

        assert plot_hole.is_auto_detected is True
        assert plot_hole.severity == 9
        assert plot_hole.hole_type == "timeline_error"

    @pytest.mark.asyncio
    async def test_create_plot_hole_manual_report(self, dependency_manager, db_session):
        """Test creating manually reported plot hole"""
        plot_hole = await dependency_manager.create_plot_hole(
            novel_id=1,
            hole_type="character_inconsistency",
            severity=5,
            description="Reader reported inconsistency",
            detected_in_chapter=7,
            is_auto_detected=False
        )

        assert plot_hole.is_auto_detected is False
        assert plot_hole.severity == 5
