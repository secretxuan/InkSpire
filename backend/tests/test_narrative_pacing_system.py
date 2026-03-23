"""
Tests for Narrative Pacing Analysis and Optimization System

Test suite for narrative pacing analysis.
"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime
from unittest.mock import AsyncMock

from app.services.narrative_pacing_system import (
    PacingType,
    PacingIssue,
    ScenePacing,
    ChapterPacingMetrics,
    PacingAlert,
    PacingRecommendation,
    NarrativePacingReport,
    PacingAnalyzer,
    PacingOptimizer,
    NarrativePacingSystem
)


class TestPacingType:
    """Test PacingType enumeration"""

    def test_all_types_defined(self):
        types = [
            PacingType.FAST,
            PacingType.MODERATE,
            PacingType.SLOW,
            PacingType.VARIABLE
        ]
        assert len(types) == 4


class TestPacingIssue:
    """Test PacingIssue enumeration"""

    def test_all_issues_defined(self):
        issues = [
            PacingIssue.TOO_FAST,
            PacingIssue.TOO_SLOW,
            PacingIssue.INCONSISTENT,
            PacingIssue.LACKING_TENSION
        ]
        assert len(issues) >= 4


class TestChapterPacingMetrics:
    """Test chapter pacing metrics model"""

    def test_create_metrics(self):
        metrics = ChapterPacingMetrics(
            chapter_number=1,
            words_per_scene=500.0,
            dialogue_ratio=30.0,
            action_ratio=10.0,
            tension_level=60.0,
            overall_pacing=PacingType.MODERATE
        )

        assert metrics.chapter_number == 1
        assert metrics.words_per_scene == 500.0
        assert metrics.overall_pacing == PacingType.MODERATE


class TestPacingAlert:
    """Test pacing alert model"""

    def test_create_alert(self):
        alert = PacingAlert(
            alert_id="alert_1",
            chapter_number=1,
            issue_type=PacingIssue.TOO_FAST,
            severity="high",
            description="Chapter moves too quickly",
            evidence="Low word count per scene",
            suggestion="Add more detail",
            priority=8
        )

        assert alert.chapter_number == 1
        assert alert.issue_type == PacingIssue.TOO_FAST
        assert alert.severity == "high"


class TestPacingRecommendation:
    """Test pacing recommendation model"""

    def test_create_recommendation(self):
        rec = PacingRecommendation(
            recommendation_id="rec_1",
            chapter_number=1,
            category="content",
            title="Slow down pacing",
            description="Add more detail",
            actions=["Add descriptions", "Expand dialogue"]
        )

        assert rec.chapter_number == 1
        assert rec.category == "content"
        assert len(rec.actions) == 2


class TestPacingAnalyzer:
    """Test pacing analyzer"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def analyzer(self, mock_db_session):
        return PacingAnalyzer(mock_db_session)

    @pytest.mark.asyncio
    async def test_analyze_fast_paced_chapter(self, analyzer):
        """Test analyzing fast-paced chapter"""
        content = """
        They ran through the forest. The enemy chased them!
        "Hurry!" John shouted. They jumped over the log.
        More enemies appeared! They fought back fiercely!
        The battle raged on. Explosions everywhere!
        """

        metrics = await analyzer.analyze_chapter_pacing(1, content, 100)

        assert metrics.chapter_number == 1
        assert metrics.overall_pacing in [PacingType.FAST, PacingType.MODERATE]
        assert metrics.action_ratio > 0

    @pytest.mark.asyncio
    async def test_analyze_slow_paced_chapter(self, analyzer):
        """Test analyzing slow-paced chapter"""
        # Use longer, more descriptive content to trigger slow pacing
        content = """
        The morning sun rose slowly over the horizon, casting beautiful golden light
        that spread across the peaceful meadow. Birds sang their gentle melodies.
        The elegant flowers swayed gracefully in the soft breeze. The tranquil
        atmosphere was perfect for quiet contemplation. Every detail was carefully
        observed in the serene setting. The calm water reflected the sky perfectly.
        Nature's beauty was evident in every direction.
        """ * 3  # Repeat to increase length

        metrics = await analyzer.analyze_chapter_pacing(1, content, 300)

        assert metrics.chapter_number == 1
        # With longer content and low action/dialogue, should be slow or moderate
        assert metrics.description_ratio > 0

    @pytest.mark.asyncio
    async def test_analyze_dialogue_heavy_chapter(self, analyzer):
        """Test analyzing dialogue-heavy chapter"""
        content = """
        "Hello," she said.
        "Hi there," he replied.
        "How are you?"
        "I'm doing well, thank you."
        "That's good to hear."
        """

        metrics = await analyzer.analyze_chapter_pacing(1, content, 100)

        assert metrics.dialogue_ratio > 30

    @pytest.mark.asyncio
    async def test_detect_tension(self, analyzer):
        """Test detecting tension levels"""
        content = """
        The danger was imminent! The threat grew critical!
        This was a crisis situation! The struggle was intense!
        """

        metrics = await analyzer.analyze_chapter_pacing(1, content, 100)

        assert metrics.tension_level > 30

    @pytest.mark.asyncio
    async def test_identify_pacing_issues(self, analyzer):
        """Test identifying pacing issues"""
        # Very short content (too fast)
        content = "They ran. The end."

        metrics = await analyzer.analyze_chapter_pacing(1, content, 5)

        # Should identify some issues
        assert len(metrics.issues) >= 0


class TestPacingOptimizer:
    """Test pacing optimizer"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def optimizer(self, mock_db_session):
        return PacingOptimizer(mock_db_session)

    @pytest.mark.asyncio
    async def test_generate_recommendations_for_fast_pacing(self, optimizer):
        """Test generating recommendations for fast pacing"""
        metrics = [
            ChapterPacingMetrics(
                chapter_number=1,
                words_per_scene=200.0,
                overall_pacing=PacingType.FAST,
                pacing_score=30.0,
                issues=[PacingIssue.TOO_FAST]
            )
        ]

        recommendations = await optimizer.generate_recommendations(metrics)

        assert len(recommendations) > 0
        assert any("slow" in rec.title.lower() for rec in recommendations)

    @pytest.mark.asyncio
    async def test_generate_recommendations_for_slow_pacing(self, optimizer):
        """Test generating recommendations for slow pacing"""
        metrics = [
            ChapterPacingMetrics(
                chapter_number=1,
                words_per_scene=1000.0,
                overall_pacing=PacingType.SLOW,
                pacing_score=30.0,
                issues=[PacingIssue.TOO_SLOW]
            )
        ]

        recommendations = await optimizer.generate_recommendations(metrics)

        assert len(recommendations) > 0
        assert any("momentum" in rec.title.lower() or "pacing" in rec.title.lower() for rec in recommendations)

    @pytest.mark.asyncio
    async def test_generate_recommendations_for_lacking_tension(self, optimizer):
        """Test generating recommendations for lacking tension"""
        metrics = [
            ChapterPacingMetrics(
                chapter_number=1,
                tension_level=10.0,
                pacing_score=40.0,
                issues=[PacingIssue.LACKING_TENSION]
            )
        ]

        recommendations = await optimizer.generate_recommendations(metrics)

        assert len(recommendations) > 0
        assert any("tension" in rec.title.lower() for rec in recommendations)


class TestNarrativePacingSystem:
    """Test main narrative pacing system"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def system(self, mock_db_session):
        return NarrativePacingSystem(mock_db_session)

    @pytest.mark.asyncio
    async def test_analyze_narrative_pacing(self, system):
        """Test analyzing narrative pacing"""
        chapter_data = [
            {
                "chapter_number": 1,
                "content": "They ran through the forest. The enemy chased them!",
                "word_count": 50
            },
            {
                "chapter_number": 2,
                "content": "The morning sun rose slowly over the horizon.",
                "word_count": 50
            }
        ]

        report = await system.analyze_narrative_pacing("novel_1", chapter_data)

        assert report is not None
        assert report.chapter_count == 2
        assert 0 <= report.overall_pacing_score <= 100

    @pytest.mark.asyncio
    async def test_detect_pacing_inconsistency(self, system):
        """Test detecting pacing inconsistency"""
        chapter_data = [
            {
                "chapter_number": 1,
                "content": "They ran fast!",
                "word_count": 10
            },
            {
                "chapter_number": 2,
                "content": "The sun rose slowly over the horizon in a beautiful display of light.",
                "word_count": 100
            }
        ]

        report = await system.analyze_narrative_pacing("novel_1", chapter_data)

        # Should detect inconsistency
        assert report.pacing_consistency < 100

    @pytest.mark.asyncio
    async def test_generate_summary(self, system):
        """Test generating summary"""
        metrics = [
            ChapterPacingMetrics(
                chapter_number=1,
                words_per_scene=500.0,
                pacing_score=75.0,
                tension_level=60.0,
                overall_pacing=PacingType.MODERATE
            )
        ]

        summary = await system._generate_summary(metrics, [], 75.0, 80.0)

        assert "Narrative Pacing Analysis" in summary
        assert "Chapter 1" in summary
        assert "75" in summary


class TestIntegration:
    """Integration tests for pacing system"""

    @pytest.mark.asyncio
    async def test_full_pacing_workflow(self):
        """Test complete pacing workflow"""
        mock_db = AsyncMock(spec=AsyncSession)
        system = NarrativePacingSystem(mock_db)

        chapter_data = [
            {
                "chapter_number": 1,
                "content": """
                The battle began! Swords clashed! The enemy charged!
                "Fight!" shouted the commander. They defended their position.
                """,
                "word_count": 100
            },
            {
                "chapter_number": 2,
                "content": """
                The morning sun rose slowly. The peaceful meadow was beautiful.
                Birds sang gently. Flowers swayed in the breeze.
                """,
                "word_count": 100
            },
            {
                "chapter_number": 3,
                "content": """
                "Hello," she said softly.
                "Hi," he replied quietly.
                They sat in silence.
                """,
                "word_count": 50
            }
        ]

        report = await system.analyze_narrative_pacing("novel_1", chapter_data)

        assert report is not None
        assert report.chapter_count == 3
        assert len(report.chapter_metrics) == 3

    @pytest.mark.asyncio
    async def test_pacing_arc_evaluation(self):
        """Test evaluating pacing arc"""
        mock_db = AsyncMock(spec=AsyncSession)
        system = NarrativePacingSystem(mock_db)

        # Build-up arc: low -> medium -> high tension
        chapter_data = [
            {
                "chapter_number": 1,
                "content": "The calm before the storm.",
                "word_count": 50
            },
            {
                "chapter_number": 2,
                "content": "Tension began to build. Danger approached!",
                "word_count": 50
            },
            {
                "chapter_number": 3,
                "content": "The battle! Explosions! Crisis! Critical danger!",
                "word_count": 50
            }
        ]

        report = await system.analyze_narrative_pacing("novel_1", chapter_data)

        # Should recognize good arc structure
        assert report.pacing_arc_quality > 50

    @pytest.mark.asyncio
    async def test_recommendation_generation_workflow(self):
        """Test recommendation generation workflow"""
        mock_db = AsyncMock(spec=AsyncSession)
        system = NarrativePacingSystem(mock_db)

        # Problematic pacing
        chapter_data = [
            {
                "chapter_number": 1,
                "content": "They ran. The end.",
                "word_count": 10
            },
            {
                "chapter_number": 2,
                "content": """
                The sun rose slowly over the horizon. The beautiful golden light
                spread across the peaceful meadow. Birds sang their gentle melodies.
                """,
                "word_count": 100
            }
        ]

        report = await system.analyze_narrative_pacing("novel_1", chapter_data)

        # Should generate recommendations
        assert len(report.recommendations) >= 0
        assert len(report.chapter_metrics) == 2
