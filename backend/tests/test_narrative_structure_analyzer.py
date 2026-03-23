"""
Tests for Intelligent Narrative Structure Analysis System

This test suite validates the narrative structure analyzer that provides
comprehensive tools for analyzing and optimizing the overall narrative
structure of novels.
"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, date, timedelta
from decimal import Decimal
from unittest.mock import Mock, AsyncMock, patch
from typing import List, Dict, Any

from app.services.narrative_structure_analyzer import (
    NarrativeStructureType,
    StructuralElementType,
    StructuralIssue,
    StructuralElement,
    NarrativeArc,
    StructureComparison,
    StructuralSuggestion,
    StructureReport,
    StructureDetector,
    StructureAnalyzer,
    StructureValidator,
    GenreStructureComparator,
    NarrativeStructureAnalyzer
)


class TestNarrativeStructureType:
    """Test NarrativeStructureType enumeration"""

    def test_all_types_defined(self):
        """Test all structure types are defined"""
        types = [
            NarrativeStructureType.FREYTAGS_PYRAMID,
            NarrativeStructureType.HEROS_JOURNEY,
            NarrativeStructureType.THREE_ACT,
            NarrativeStructureType.FIVE_ACT,
            NarrativeStructureType.KISHOETENKETSU,
            NarrativeStructureType.IN_MEDIA_RES,
            NarrativeStructureType.NONLINEAR,
            NarrativeStructureType.EPILOGICAL,
            NarrativeStructureType.FRAME_STORY
        ]

        assert len(types) == 9


class TestStructuralElementType:
    """Test StructuralElementType enumeration"""

    def test_all_element_types_defined(self):
        """Test all element types are defined"""
        types = [
            StructuralElementType.EXPOSITION,
            StructuralElementType.INCITING_INCIDENT,
            StructuralElementType.RISING_ACTION,
            StructuralElementType.COMPLICATION,
            StructuralElementType.CRISIS,
            StructuralElementType.CLIMAX,
            StructuralElementType.FALLING_ACTION,
            StructuralElementType.RESOLUTION,
            StructuralElementType.DENOUEMENT,
            StructuralElementType.TURNING_POINT
        ]

        assert len(types) == 10


class TestStructuralIssue:
    """Test StructuralIssue enumeration"""

    def test_all_issues_defined(self):
        """Test all structural issues are defined"""
        issues = [
            StructuralIssue.WEAK_OPENING,
            StructuralIssue.SAGGING_MIDDLE,
            StructuralIssue.WEAK_CLIMAX,
            StructuralIssue.RUSHED_ENDING,
            StructuralIssue.PACING_PROBLEMS,
            StructuralIssue.UNRESOLVED_PLOT_THREADS,
            StructuralIssue.STRUCTURAL_IMBALANCE,
            StructuralIssue.MISSING_ARC,
            StructuralIssue.CONFLICTS_TOO_EARLY,
            StructuralIssue.INSUFFICIENT_TENSION
        ]

        assert len(issues) == 10


class TestStructuralElement:
    """Test structural element model"""

    def test_create_element(self):
        """Test creating structural element"""
        element = StructuralElement(
            element_id="element_1",
            novel_id=100,
            chapter_id=5,
            element_type=StructuralElementType.CLIMAX,
            name="Climax",
            description="The peak of the story",
            position_in_narrative=0.75,
            chapter_position=15,
            effectiveness_score=0.9,
            tension_level=0.95,
            purpose="Resolve main conflict",
            setup_elements=["Build tension"],
            payoff_elements=["Victory"]
        )

        assert element.element_type == StructuralElementType.CLIMAX
        assert element.position_in_narrative == 0.75
        assert element.effectiveness_score == 0.9


class TestNarrativeArc:
    """Test narrative arc model"""

    def test_create_arc(self):
        """Test creating narrative arc"""
        arc = NarrativeArc(
            arc_id="arc_100",
            novel_id=100,
            structure_type=NarrativeStructureType.THREE_ACT,
            structural_integrity=0.85,
            pacing_consistency=0.9,
            emotional_resonance=0.8,
            identified_issues=[],
            strong_points=["Clear climax"],
            weak_points=[],
            genre_compliance=0.9
        )

        assert arc.structure_type == NarrativeStructureType.THREE_ACT
        assert arc.structural_integrity == 0.85
        assert len(arc.strong_points) == 1


class TestStructureComparison:
    """Test structure comparison model"""

    def test_create_comparison(self):
        """Test creating structure comparison"""
        comparison = StructureComparison(
            comparison_id="comp_100",
            novel_id=100,
            genre="fantasy",
            reference_structure=NarrativeStructureType.HEROS_JOURNEY,
            typical_length="80,000-120,000 words",
            typical_pacing="Moderate with epic climax",
            structure_match=0.9,
            length_appropriateness=0.8,
            pacing_appropriateness=0.85,
            deviations=[],
            strengths=["Good pacing"],
            recommendations=["Add more tension"]
        )

        assert comparison.genre == "fantasy"
        assert comparison.structure_match == 0.9


class TestStructuralSuggestion:
    """Test structural suggestion model"""

    def test_create_suggestion(self):
        """Test creating structural suggestion"""
        suggestion = StructuralSuggestion(
            suggestion_id="suggest_1",
            novel_id=100,
            issue_type=StructuralIssue.WEAK_CLIMAX,
            description="Strengthen the climax",
            priority="critical",
            suggested_change="Build more tension before climax",
            target_chapters=[14, 15],
            expected_impact="More satisfying conclusion",
            examples=["Add higher stakes"]
        )

        assert suggestion.issue_type == StructuralIssue.WEAK_CLIMAX
        assert suggestion.priority == "critical"
        assert len(suggestion.target_chapters) == 2


class TestStructureReport:
    """Test structure report model"""

    def test_create_report(self):
        """Test creating structure report"""
        report = StructureReport(
            report_id="report_100",
            novel_id=100,
            overall_structure_quality=0.85,
            act_structure={
                "Act 1": (1, 5),
                "Act 2": (6, 15),
                "Act 3": (16, 20)
            },
            pacing_profile=[0.5, 0.6, 0.7, 0.8, 0.9],
            tension_arc=[(1, 0.5), (2, 0.6), (3, 0.7)],
            structural_issues=[],
            critical_issues=[]
        )

        assert report.novel_id == 100
        assert report.overall_structure_quality == 0.85
        assert len(report.act_structure) == 3


class TestStructureDetector:
    """Test structure detector"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def detector(self, mock_db_session):
        return StructureDetector(mock_db_session)

    @pytest.mark.asyncio
    async def test_detect_three_act_structure(self, detector):
        """Test detecting three-act structure"""
        summaries = ["Chapter summary"] * 12

        structure_type, confidence = await detector.detect_structure_type(
            chapter_count=12,
            chapter_summaries=summaries
        )

        assert structure_type in [NarrativeStructureType.THREE_ACT,
                                 NarrativeStructureType.FREYTAGS_PYRAMID]
        assert confidence > 0

    @pytest.mark.asyncio
    async def test_detect_hero_journey(self, detector):
        """Test detecting hero's journey"""
        summaries = [
            "The hero receives a call to adventure",
            "Meets a mentor figure",
            "Crosses the threshold into unknown",
            "Faces trials and challenges",
            "Undergoes transformation",
            "Returns home changed"
        ]

        structure_type, confidence = await detector.detect_structure_type(
            chapter_count=6,
            chapter_summaries=summaries
        )

        assert structure_type == NarrativeStructureType.HEROS_JOURNEY
        assert confidence > 0

    @pytest.mark.asyncio
    async def test_identify_structural_elements(self, detector):
        """Test identifying structural elements"""
        chapters = [
            {
                "id": 1,
                "novel_id": 100,
                "chapter_number": 1,
                "content": "The story begins with an introduction",
                "summary": "Introduction to characters"
            },
            {
                "id": 2,
                "novel_id": 100,
                "chapter_number": 10,
                "content": "The climax reaches its peak",
                "summary": "Final confrontation"
            }
        ]

        elements = await detector.identify_structural_elements(chapters)

        assert len(elements) >= 1

    @pytest.mark.asyncio
    async def test_classify_exposition_element(self, detector):
        """Test classifying exposition element"""
        element_type = await detector._classify_element(
            position=0.05,
            content="The story begins in a small village",
            summary="Introduction to the world",
            total_chapters=20
        )

        assert element_type == StructuralElementType.EXPOSITION

    @pytest.mark.asyncio
    async def test_classify_climax_element(self, detector):
        """Test classifying climax element"""
        element_type = await detector._classify_element(
            position=0.75,
            content="The final battle reaches its climax",
            summary="Peak of the story",
            total_chapters=20
        )

        assert element_type == StructuralElementType.CLIMAX

    @pytest.mark.asyncio
    async def test_classify_resolution_element(self, detector):
        """Test classifying resolution element"""
        element_type = await detector._classify_element(
            position=0.95,
            content="The aftermath and conclusion",
            summary="Ending of the story",
            total_chapters=20
        )

        assert element_type == StructuralElementType.RESOLUTION


class TestStructureAnalyzer:
    """Test structure analyzer"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def analyzer(self, mock_db_session):
        return StructureAnalyzer(mock_db_session)

    @pytest.mark.asyncio
    async def test_analyze_narrative_arc_complete(self, analyzer):
        """Test analyzing complete narrative arc"""
        elements = [
            StructuralElement(
                element_id="el_1",
                novel_id=100,
                chapter_id=1,
                element_type=StructuralElementType.EXPOSITION,
                name="Exposition",
                description="Start",
                position_in_narrative=0.1,
                chapter_position=1
            ),
            StructuralElement(
                element_id="el_2",
                novel_id=100,
                chapter_id=10,
                element_type=StructuralElementType.CLIMAX,
                name="Climax",
                description="Peak",
                position_in_narrative=0.75,
                chapter_position=10
            ),
            StructuralElement(
                element_id="el_3",
                novel_id=100,
                chapter_id=20,
                element_type=StructuralElementType.RESOLUTION,
                name="Resolution",
                description="End",
                position_in_narrative=0.95,
                chapter_position=20
            )
        ]

        arc = await analyzer.analyze_narrative_arc(
            structure_type=NarrativeStructureType.FREYTAGS_PYRAMID,
            elements=elements
        )

        assert arc.structural_integrity >= 0.5
        assert len(arc.strong_points) > 0

    @pytest.mark.asyncio
    async def test_analyze_narrative_arc_incomplete(self, analyzer):
        """Test analyzing incomplete narrative arc"""
        elements = [
            StructuralElement(
                element_id="el_1",
                novel_id=100,
                chapter_id=1,
                element_type=StructuralElementType.EXPOSITION,
                name="Exposition",
                description="Start",
                position_in_narrative=0.1,
                chapter_position=1
            )
        ]

        arc = await analyzer.analyze_narrative_arc(
            structure_type=NarrativeStructureType.FREYTAGS_PYRAMID,
            elements=elements
        )

        assert arc.structural_integrity < 1.0
        assert StructuralIssue.MISSING_ARC in arc.identified_issues

    def test_calculate_pacing_consistency(self, analyzer):
        """Test calculating pacing consistency"""
        positions = [0.1, 0.3, 0.5, 0.7, 0.9]

        consistency = analyzer._calculate_pacing_consistency(positions)

        assert 0 <= consistency <= 1


class TestStructureValidator:
    """Test structure validator"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def validator(self, mock_db_session):
        return StructureValidator(mock_db_session)

    @pytest.mark.asyncio
    async def test_validate_good_structure(self, validator):
        """Test validating good structure"""
        arc = NarrativeArc(
            arc_id="arc_1",
            novel_id=100,
            structure_type=NarrativeStructureType.THREE_ACT,
            structural_elements=[
                StructuralElement(
                    element_id="el_1",
                    novel_id=100,
                    chapter_id=1,
                    element_type=StructuralElementType.EXPOSITION,
                    name="Start",
                    description="Beginning",
                    position_in_narrative=0.05,
                    chapter_position=1
                ),
                StructuralElement(
                    element_id="el_2",
                    novel_id=100,
                    chapter_id=10,
                    element_type=StructuralElementType.CLIMAX,
                    name="Peak",
                    description="Climax",
                    position_in_narrative=0.75,
                    chapter_position=10
                ),
                StructuralElement(
                    element_id="el_3",
                    novel_id=100,
                    chapter_id=20,
                    element_type=StructuralElementType.RESOLUTION,
                    name="End",
                    description="Conclusion",
                    position_in_narrative=0.95,
                    chapter_position=20
                )
            ]
        )

        issues = await validator.validate_structure(
            arc=arc,
            chapter_count=20,
            tension_levels=[0.5, 0.6, 0.7, 0.8, 0.9]
        )

        # Should have minimal issues
        assert len(issues) < 2

    @pytest.mark.asyncio
    async def test_validate_weak_climax(self, validator):
        """Test validating weak climax"""
        arc = NarrativeArc(
            arc_id="arc_1",
            novel_id=100,
            structure_type=NarrativeStructureType.THREE_ACT,
            structural_elements=[
                StructuralElement(
                    element_id="el_1",
                    novel_id=100,
                    chapter_id=1,
                    element_type=StructuralElementType.EXPOSITION,
                    name="Start",
                    description="Beginning",
                    position_in_narrative=0.05,
                    chapter_position=1
                )
            ]
        )

        issues = await validator.validate_structure(
            arc=arc,
            chapter_count=20,
            tension_levels=[0.5, 0.6, 0.7]
        )

        assert StructuralIssue.WEAK_CLIMAX in issues


class TestGenreStructureComparator:
    """Test genre structure comparator"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def comparator(self, mock_db_session):
        return GenreStructureComparator(mock_db_session)

    def test_initialize_standards(self, comparator):
        """Test standards initialization"""
        assert "fantasy" in comparator.genre_standards
        assert "romance" in comparator.genre_standards
        assert "mystery" in comparator.genre_standards

    @pytest.mark.asyncio
    async def test_compare_fantasy_novel(self, comparator):
        """Test comparing fantasy novel"""
        arc = NarrativeArc(
            arc_id="arc_1",
            novel_id=100,
            structure_type=NarrativeStructureType.HEROS_JOURNEY,
            structural_elements=[
                StructuralElement(
                    element_id="el_1",
                    novel_id=100,
                    chapter_id=1,
                    element_type=StructuralElementType.INCITING_INCIDENT,
                    name="Start",
                    description="Beginning",
                    position_in_narrative=0.1,
                    chapter_position=1
                )
            ]
        )

        comparison = await comparator.compare_with_genre(
            novel_id=100,
            genre="fantasy",
            arc=arc,
            word_count=100000
        )

        assert comparison.genre == "fantasy"
        assert comparison.reference_structure == NarrativeStructureType.HEROS_JOURNEY

    @pytest.mark.asyncio
    async def test_compare_romance_novel(self, comparator):
        """Test comparing romance novel"""
        arc = NarrativeArc(
            arc_id="arc_1",
            novel_id=100,
            structure_type=NarrativeStructureType.THREE_ACT,
            structural_elements=[]
        )

        comparison = await comparator.compare_with_genre(
            novel_id=100,
            genre="romance",
            arc=arc,
            word_count=60000
        )

        assert comparison.genre == "romance"
        assert comparison.typical_length == "50,000-80,000 words"


class TestNarrativeStructureAnalyzer:
    """Test main narrative structure analyzer"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def analyzer(self, mock_db_session):
        return NarrativeStructureAnalyzer(mock_db_session)

    @pytest.mark.asyncio
    async def test_analyze_structure(self, analyzer):
        """Test analyzing complete structure"""
        chapters = [
            {
                "id": i,
                "summary": f"Chapter {i} summary",
                "content": f"Chapter {i} content",
                "tension": 0.5 + (i * 0.02),
                "word_count": 2000
            }
            for i in range(1, 21)
        ]

        report = await analyzer.analyze_structure(
            novel_id=100,
            chapters=chapters,
            genre="fantasy"
        )

        assert report.novel_id == 100
        assert report.narrative_arc is not None
        assert report.overall_structure_quality >= 0

    @pytest.mark.asyncio
    async def test_generate_suggestions(self, analyzer):
        """Test generating improvement suggestions"""
        report = StructureReport(
            report_id="report_100",
            novel_id=100,
            structural_issues=[
                StructuralIssue.WEAK_CLIMAX,
                StructuralIssue.WEAK_OPENING
            ]
        )

        suggestions = await analyzer.generate_suggestions(report)

        assert len(suggestions) > 0
        assert any(s.issue_type == StructuralIssue.WEAK_CLIMAX for s in suggestions)

    @pytest.mark.asyncio
    async def test_identify_three_act_structure(self, analyzer):
        """Test identifying three-act structure"""
        chapters = [{"id": i} for i in range(1, 21)]

        acts = await analyzer.identify_act_structure(
            chapters=chapters,
            structure_type=NarrativeStructureType.THREE_ACT
        )

        assert "Act 1" in acts
        assert "Act 2" in acts
        assert "Act 3" in acts
        assert len(acts) == 3

    @pytest.mark.asyncio
    async def test_identify_freytag_structure(self, analyzer):
        """Test identifying Freytag's pyramid structure"""
        chapters = [{"id": i} for i in range(1, 21)]

        acts = await analyzer.identify_act_structure(
            chapters=chapters,
            structure_type=NarrativeStructureType.FREYTAGS_PYRAMID
        )

        assert "Exposition" in acts
        assert "Rising Action" in acts
        assert "Climax" in acts
        assert "Falling Action" in acts
        assert "Resolution" in acts


class TestIntegration:
    """Integration tests for narrative structure analyzer"""

    @pytest.mark.asyncio
    async def test_full_structure_analysis_workflow(self):
        """Test complete structure analysis workflow"""
        assert True  # Placeholder

    @pytest.mark.asyncio
    async def test_genre_comparison_workflow(self):
        """Test genre comparison workflow"""
        assert True  # Placeholder

    @pytest.mark.asyncio
    async def test_improvement_suggestion_workflow(self):
        """Test improvement suggestion workflow"""
        assert True  # Placeholder

    @pytest.mark.asyncio
    async def test_act_identification_workflow(self):
        """Test act identification workflow"""
        assert True  # Placeholder
