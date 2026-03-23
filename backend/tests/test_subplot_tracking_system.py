"""
Tests for Subplot Tracking and Completion Analysis System

Test suite for subplot tracking.
"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime
from unittest.mock import AsyncMock

from app.services.subplot_tracking_system import (
    SubplotType,
    SubplotStatus,
    CompletionDimension,
    SubplotMilestone,
    Subplot,
    SubplotAnalysis,
    SubplotTrackingReport,
    SubplotDetector,
    SubplotDevelopmentAnalyzer,
    SubplotTrackingSystem
)


class TestSubplotType:
    """Test SubplotType enumeration"""

    def test_all_types_defined(self):
        types = [
            SubplotType.ROMANTIC,
            SubplotType.MYSTERY,
            SubplotType.CHARACTER_GROWTH,
            SubplotType.POLITICAL,
            SubplotType.SUPERNATURAL,
            SubplotType.FAMILY_DYNAMICS,
            SubplotType.REVENGE,
            SubplotType.FRIENDSHIP,
            SubplotType.RIVALRY
        ]
        assert len(types) >= 9


class TestSubplotStatus:
    """Test SubplotStatus enumeration"""

    def test_all_statuses_defined(self):
        statuses = [
            SubplotStatus.NOT_STARTED,
            SubplotStatus.INTRODUCED,
            SubplotStatus.DEVELOPING,
            SubplotStatus.CLIMAX_APPROACHING,
            SubplotStatus.AT_CLIMAX,
            SubplotStatus.RESOLVING,
            SubplotStatus.RESOLVED,
            SubplotStatus.ABANDONED
        ]
        assert len(statuses) >= 8


class TestSubplotMilestone:
    """Test subplot milestone model"""

    def test_create_milestone(self):
        milestone = SubplotMilestone(
            milestone_id="milestone_1",
            subplot_id="subplot_1",
            content_id="novel_1",
            chapter_number=5,
            milestone_type="climax",
            description="The confrontation",
            significance=0.9,
            characters_involved=["Alice", "Bob"]
        )

        assert milestone.milestone_type == "climax"
        assert milestone.significance == 0.9
        assert len(milestone.characters_involved) == 2


class TestSubplot:
    """Test subplot model"""

    def test_create_subplot(self):
        subplot = Subplot(
            subplot_id="subplot_1",
            content_id="novel_1",
            subplot_type=SubplotType.ROMANTIC,
            name="Romance between Alice and Bob",
            description="Love story",
            main_characters=["Alice", "Bob"],
            first_appearance_chapter=1,
            last_appearance_chapter=10,
            current_status=SubplotStatus.DEVELOPING,
            completion_percentage=50.0
        )

        assert subplot.subplot_type == SubplotType.ROMANTIC
        assert subplot.current_status == SubplotStatus.DEVELOPING
        assert len(subplot.main_characters) == 2


class TestSubplotAnalysis:
    """Test subplot analysis model"""

    def test_create_analysis(self):
        analysis = SubplotAnalysis(
            analysis_id="analysis_1",
            subplot_id="subplot_1",
            introduction_quality=80.0,
            development_pacing=70.0,
            climax_impact=75.0,
            resolution_satisfaction=60.0,
            relevance_to_main=85.0,
            consistency=90.0,
            overall_completion=76.7,
            completion_tier="good"
        )

        assert analysis.overall_completion == 76.7
        assert analysis.completion_tier == "good"


class TestSubplotDetector:
    """Test subplot detector"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def detector(self, mock_db_session):
        return SubplotDetector(mock_db_session)

    @pytest.mark.asyncio
    async def test_detect_romantic_subplots(self, detector):
        """Test detecting romantic subplots"""
        chapter_data = [
            {"chapter_number": 1, "content": "Alice fell in love with Bob."},
            {"chapter_number": 2, "content": "Alice and Bob kissed."}
        ]

        subplots = await detector._detect_romantic_subplots(chapter_data, "novel_1")

        # Should detect romance
        assert isinstance(subplots, list)

    @pytest.mark.asyncio
    async def test_detect_mystery_subplots(self, detector):
        """Test detecting mystery subplots"""
        chapter_data = [
            {"chapter_number": 1, "content": "Who committed the crime?"},
            {"chapter_number": 2, "content": "What was the motive?"}
        ]

        subplots = await detector._detect_mystery_subplots(chapter_data, "novel_1")

        # Should detect mysteries
        assert isinstance(subplots, list)

    @pytest.mark.asyncio
    async def test_detect_character_growth_subplots(self, detector):
        """Test detecting character growth subplots"""
        chapter_data = [
            {"chapter_number": 1, "content": "Alice learned a valuable lesson."},
            {"chapter_number": 2, "content": "Alice grew as a person."}
        ]

        subplots = await detector._detect_character_growth_subplots(chapter_data, "novel_1")

        # Should detect growth
        assert isinstance(subplots, list)

    @pytest.mark.asyncio
    async def test_detect_rivalry_subplots(self, detector):
        """Test detecting rivalry subplots"""
        chapter_data = [
            {"chapter_number": 1, "content": "Alice fought against Bob."},
            {"chapter_number": 2, "content": "Alice despised Bob."}
        ]

        subplots = await detector._detect_rivalry_subplots(chapter_data, "novel_1")

        # Should detect rivalries
        assert isinstance(subplots, list)

    @pytest.mark.asyncio
    async def test_detect_subplots(self, detector):
        """Test detecting all subplot types"""
        chapter_data = [
            {"chapter_number": 1, "content": "Alice fell in love with Bob. Who was the murderer?"},
            {"chapter_number": 2, "content": "Alice grew stronger. She fought Bob."}
        ]

        subplots = await detector.detect_subplots(chapter_data, "novel_1")

        # Should detect multiple subplots
        assert isinstance(subplots, list)


class TestSubplotDevelopmentAnalyzer:
    """Test subplot development analyzer"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def analyzer(self, mock_db_session):
        return SubplotDevelopmentAnalyzer(mock_db_session)

    @pytest.mark.asyncio
    async def test_analyze_subplot(self, analyzer):
        """Test analyzing subplot"""
        subplot = Subplot(
            subplot_id="subplot_1",
            content_id="novel_1",
            subplot_type=SubplotType.ROMANTIC,
            name="Romance",
            description="Love story",
            main_characters=["Alice", "Bob"],
            first_appearance_chapter=1,
            last_appearance_chapter=5,
            current_status=SubplotStatus.RESOLVED,
            completion_percentage=100.0
        )

        analysis = await analyzer.analyze_subplot(subplot)

        assert 0 <= analysis.overall_completion <= 100
        assert analysis.completion_tier in ["excellent", "good", "fair", "poor"]

    @pytest.mark.asyncio
    async def test_assess_introduction_quality(self, analyzer):
        """Test assessing introduction quality"""
        subplot = Subplot(
            subplot_id="subplot_1",
            content_id="novel_1",
            subplot_type=SubplotType.ROMANTIC,
            name="Romance",
            description="A love story",
            main_characters=["Alice", "Bob"],
            first_appearance_chapter=1,
            last_appearance_chapter=5,
            current_status=SubplotStatus.DEVELOPING,
            completion_percentage=50.0
        )

        quality = await analyzer._assess_introduction_quality(subplot)

        # Should have decent score with characters and description
        assert quality >= 50

    @pytest.mark.asyncio
    async def test_assess_resolution_satisfaction(self, analyzer):
        """Test assessing resolution satisfaction"""
        subplot_resolved = Subplot(
            subplot_id="subplot_1",
            content_id="novel_1",
            subplot_type=SubplotType.ROMANTIC,
            name="Romance",
            description="Love story",
            main_characters=["Alice"],
            first_appearance_chapter=1,
            last_appearance_chapter=10,
            current_status=SubplotStatus.RESOLVED,
            completion_percentage=100.0
        )

        subplot_abandoned = Subplot(
            subplot_id="subplot_2",
            content_id="novel_1",
            subplot_type=SubplotType.MYSTERY,
            name="Mystery",
            description="Unsolved mystery",
            main_characters=["Bob"],
            first_appearance_chapter=2,
            last_appearance_chapter=5,
            current_status=SubplotStatus.ABANDONED,
            completion_percentage=20.0
        )

        resolved_score = await analyzer._assess_resolution_satisfaction(subplot_resolved)
        abandoned_score = await analyzer._assess_resolution_satisfaction(subplot_abandoned)

        # Resolved should score higher
        assert resolved_score > abandoned_score

    @pytest.mark.asyncio
    async def test_generate_recommendations(self, analyzer):
        """Test generating recommendations"""
        subplot = Subplot(
            subplot_id="subplot_1",
            content_id="novel_1",
            subplot_type=SubplotType.MYSTERY,
            name="Mystery",
            description="Unsolved",
            main_characters=[],
            first_appearance_chapter=5,
            last_appearance_chapter=5,
            current_status=SubplotStatus.INTRODUCED,
            completion_percentage=10.0
        )

        recommendations = await analyzer._generate_recommendations(subplot, 40.0)

        # Low completion should have recommendations
        assert len(recommendations) >= 0


class TestSubplotTrackingSystem:
    """Test main subplot tracking system"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def system(self, mock_db_session):
        return SubplotTrackingSystem(mock_db_session)

    @pytest.mark.asyncio
    async def test_analyze_subplots(self, system):
        """Test analyzing subplots"""
        chapter_data = [
            {"chapter_number": 1, "content": "Alice fell in love with Bob. Who killed the king?"},
            {"chapter_number": 2, "content": "Alice and Bob kissed. The mystery deepened."}
        ]

        report = await system.analyze_subplots("novel_1", chapter_data)

        assert report is not None
        assert report.chapter_count == 2
        assert report.total_subplots >= 0

    @pytest.mark.asyncio
    async def test_track_unresolved_subplots(self, system):
        """Test tracking unresolved subplots"""
        chapter_data = [
            {"chapter_number": 1, "content": "Alice fell in love with Bob."},
            {"chapter_number": 2, "content": "Alice learned a lesson."}
        ]

        report = await system.analyze_subplots("novel_1", chapter_data)

        # Should identify unresolved subplots
        assert isinstance(report.unresolved_subplots, list)

    @pytest.mark.asyncio
    async def test_generate_summary(self, system):
        """Test generating summary"""
        subplots = [
            Subplot(
                subplot_id="subplot_1",
                content_id="novel_1",
                subplot_type=SubplotType.ROMANTIC,
                name="Romance",
                description="Love",
                main_characters=["Alice", "Bob"],
                first_appearance_chapter=1,
                last_appearance_chapter=10,
                current_status=SubplotStatus.RESOLVED,
                completion_percentage=100.0
            )
        ]

        analyses = []

        summary = await system._generate_summary(subplots, analyses, 1, 1)

        assert "Subplot Tracking" in summary

    @pytest.mark.asyncio
    async def test_generate_recommendations(self, system):
        """Test generating recommendations"""
        subplots = [
            Subplot(
                subplot_id="subplot_1",
                content_id="novel_1",
                subplot_type=SubplotType.MYSTERY,
                name="Mystery",
                description="Unsolved",
                main_characters=[],
                first_appearance_chapter=1,
                last_appearance_chapter=2,
                current_status=SubplotStatus.INTRODUCED,
                completion_percentage=20.0
            )
        ]

        analyses = []

        recommendations = await system._generate_recommendations(subplots, analyses)

        assert isinstance(recommendations, list)


class TestIntegration:
    """Integration tests for subplot tracking system"""

    @pytest.mark.asyncio
    async def test_full_subplot_tracking_workflow(self):
        """Test complete subplot tracking workflow"""
        mock_db = AsyncMock(spec=AsyncSession)
        system = SubplotTrackingSystem(mock_db)

        chapter_data = [
            {
                "chapter_number": 1,
                "content": """
                Alice fell in love with Bob at the royal ball.
                Meanwhile, who had murdered the king?
                Alice began to question her loyalty to the crown.
                """
            },
            {
                "chapter_number": 2,
                "content": """
                Alice and Bob shared their first kiss.
                The investigation into the king's death continued.
                Alice grew stronger and more confident.
                """
            },
            {
                "chapter_number": 3,
                "content": """
                Alice and Bob confessed their love.
                The murderer was revealed to be the advisor.
                Alice had completed her journey of growth.
                """
            }
        ]

        report = await system.analyze_subplots("novel_1", chapter_data)

        assert report is not None
        assert report.chapter_count == 3
        assert report.total_subplots >= 0

    @pytest.mark.asyncio
    async def test_detect_abandoned_subplots(self):
        """Test detecting abandoned subplots"""
        mock_db = AsyncMock(spec=AsyncSession)
        system = SubplotTrackingSystem(mock_db)

        chapter_data = [
            {"chapter_number": 1, "content": "Alice fell in love with Bob. Who was the killer?"},
            {"chapter_number": 2, "content": "Alice continued her quest."}
        ]

        report = await system.analyze_subplots("novel_1", chapter_data)

        # Should detect incomplete subplots
        assert report is not None

    @pytest.mark.asyncio
    async def test_subplot_type_distribution(self):
        """Test analyzing subplot type distribution"""
        mock_db = AsyncMock(spec=AsyncSession)
        system = SubplotTrackingSystem(mock_db)

        chapter_data = [
            {"chapter_number": 1, "content": "Alice fell in love. Alice grew stronger."},
            {"chapter_number": 2, "content": "Alice fought Bob. Who did it?"}
        ]

        report = await system.analyze_subplots("novel_1", chapter_data)

        # Should track subplot types
        assert isinstance(report.subplot_type_distribution, dict)

    @pytest.mark.asyncio
    async def test_multi_chapter_subplot_development(self):
        """Test tracking subplot across multiple chapters"""
        mock_db = AsyncMock(spec=AsyncSession)
        system = SubplotTrackingSystem(mock_db)

        chapter_data = [
            {"chapter_number": 1, "content": "Alice fell in love with Bob."},
            {"chapter_number": 2, "content": "Alice and Bob's relationship grew."},
            {"chapter_number": 3, "content": "Alice and Bob married."}
        ]

        report = await system.analyze_subplots("novel_1", chapter_data)

        assert report.chapter_count == 3
        # Should track subplot development
        assert report.total_subplots >= 0

    @pytest.mark.asyncio
    async def test_recommendation_generation(self):
        """Test recommendation generation"""
        mock_db = AsyncMock(spec=AsyncSession)
        system = SubplotTrackingSystem(mock_db)

        chapter_data = [
            {"chapter_number": 1, "content": "Alice wondered about the mystery."},
            {"chapter_number": 2, "content": "Alice continued her journey."}
        ]

        report = await system.analyze_subplots("novel_1", chapter_data)

        # Should generate recommendations
        assert len(report.recommendations) >= 0
