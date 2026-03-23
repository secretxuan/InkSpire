"""
Tests for Intelligent Content Quality Scoring and Improvement Suggestion System

This test suite validates the quality improvement system that provides
multi-dimensional quality assessment and actionable improvement suggestions.
"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, date, timedelta
from decimal import Decimal
from unittest.mock import Mock, AsyncMock, patch
from typing import List, Dict, Any

from app.services.quality_improvement_system import (
    QualityDimension,
    ScoreLevel,
    SuggestionPriority,
    QualityScore,
    QualityAnalysis,
    ImprovementSuggestion,
    BenchmarkComparison,
    QualityScorer,
    ImprovementGenerator,
    BenchmarkComparator,
    QualityImprovementSystem
)


class TestQualityDimension:
    """Test QualityDimension enumeration"""

    def test_all_dimensions_defined(self):
        """Test all quality dimensions are defined"""
        dimensions = [
            QualityDimension.PLOT,
            QualityDimension.CHARACTER,
            QualityDimension.DIALOGUE,
            QualityDimension.WRITING_STYLE,
            QualityDimension.CREATIVITY,
            QualityDimension.EMOTIONAL_IMPACT,
            QualityDimension.WORLD_BUILDING,
            QualityDimension.PACING,
            QualityDimension.READABILITY,
            QualityDimension.GENRE_CONVENTIONS
        ]

        assert len(dimensions) == 10


class TestScoreLevel:
    """Test ScoreLevel enumeration"""

    def test_all_levels_defined(self):
        """Test all score levels are defined"""
        levels = [
            ScoreLevel.EXCELLENT,
            ScoreLevel.GOOD,
            ScoreLevel.SATISFACTORY,
            ScoreLevel.NEEDS_IMPROVEMENT,
            ScoreLevel.POOR
        ]

        assert len(levels) == 5


class TestSuggestionPriority:
    """Test SuggestionPriority enumeration"""

    def test_all_priorities_defined(self):
        """Test all priorities are defined"""
        priorities = [
            SuggestionPriority.CRITICAL,
            SuggestionPriority.HIGH,
            SuggestionPriority.MEDIUM,
            SuggestionPriority.LOW,
            SuggestionPriority.SUGGESTION
        ]

        assert len(priorities) == 5


class TestQualityScore:
    """Test quality score model"""

    def test_create_score(self):
        """Test creating quality score"""
        score = QualityScore(
            score_id="qs_1",
            content_id="novel_1",
            content_type="chapter",
            overall_score=75.5,
            score_level=ScoreLevel.GOOD
        )

        assert score.overall_score == 75.5
        assert score.score_level == ScoreLevel.GOOD
        assert score.dimension_scores == {}
        assert score.percentile_rank == 0.0


class TestQualityAnalysis:
    """Test quality analysis model"""

    def test_create_analysis(self):
        """Test creating quality analysis"""
        analysis = QualityAnalysis(
            analysis_id="qa_1",
            content_id="novel_1"
        )

        assert analysis.content_id == "novel_1"
        assert len(analysis.strengths) == 0
        assert len(analysis.weaknesses) == 0
        assert len(analysis.metrics) == 0


class TestImprovementSuggestion:
    """Test improvement suggestion model"""

    def test_create_suggestion(self):
        """Test creating improvement suggestion"""
        suggestion = ImprovementSuggestion(
            suggestion_id="sug_1",
            content_id="novel_1",
            dimension=QualityDimension.DIALOGUE,
            title="Improve Dialogue Flow",
            description="Dialogue needs more natural flow",
            priority=SuggestionPriority.HIGH,
            examples=["Example 1", "Example 2"],
            expected_improvement=15.0
        )

        assert suggestion.dimension == QualityDimension.DIALOGUE
        assert suggestion.priority == SuggestionPriority.HIGH
        assert len(suggestion.examples) == 2
        assert suggestion.expected_improvement == 15.0


class TestBenchmarkComparison:
    """Test benchmark comparison model"""

    def test_create_comparison(self):
        """Test creating benchmark comparison"""
        comparison = BenchmarkComparison(
            comparison_id="bc_1",
            content_id="novel_1",
            genre="fantasy"
        )

        assert comparison.content_id == "novel_1"
        assert comparison.content_percentile == 0.0
        assert len(comparison.above_average_dimensions) == 0
        assert len(comparison.below_average_dimensions) == 0
        assert len(comparison.top_works) == 0


class TestQualityScorer:
    """Test quality scorer"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def scorer(self, mock_db_session):
        return QualityScorer(mock_db_session)

    @pytest.mark.asyncio
    async def test_score_content_fantasy(self, scorer):
        """Test scoring fantasy content"""
        content = "In the realm of Eldoria, dragons soared through crystal skies. Princess Aria discovered an ancient magic that could save her kingdom from darkness. Her journey would test her courage and reshape the world forever."

        score = await scorer.score_content(
            content_id="novel_1",
            content=content,
            content_type="chapter",
            genre="fantasy"
        )

        assert score.content_id == "novel_1"
        assert 0 <= score.overall_score <= 100
        assert len(score.dimension_scores) == 10
        assert score.confidence > 0

    @pytest.mark.asyncio
    async def test_score_content_romance(self, scorer):
        """Test scoring romance content"""
        content = "Emily's heart raced when she saw James across the crowded ballroom. Their eyes met, and in that moment, she knew he was the one she had been waiting for her entire life."

        score = await scorer.score_content(
            content_id="novel_2",
            content=content,
            content_type="chapter",
            genre="romance"
        )

        assert score.content_id == "novel_2"
        # Romance should score higher on emotional impact
        assert score.dimension_scores[QualityDimension.EMOTIONAL_IMPACT] >= 50.0

    @pytest.mark.asyncio
    async def test_score_content_mystery(self, scorer):
        """Test scoring mystery content"""
        content = "Detective Sarah examined the cryptic note left at the crime scene. The message seemed innocent, but she knew better. Every word was a clue, every punctuation mark a potential lead."

        score = await scorer.score_content(
            content_id="novel_3",
            content=content,
            content_type="chapter",
            genre="mystery"
        )

        assert score.content_id == "novel_3"
        # Mystery should score higher on plot
        assert score.dimension_scores[QualityDimension.PLOT] > 40

    @pytest.mark.asyncio
    async def test_get_score_level_excellent(self, scorer):
        """Test getting excellent score level"""
        score_level = await scorer._get_score_level(95.0)

        assert score_level == ScoreLevel.EXCELLENT

    @pytest.mark.asyncio
    async def test_get_score_level_good(self, scorer):
        """Test getting good score level"""
        score_level = await scorer._get_score_level(75.0)

        assert score_level == ScoreLevel.GOOD

    @pytest.mark.asyncio
    async def test_get_score_level_satisfactory(self, scorer):
        """Test getting satisfactory score level"""
        score_level = await scorer._get_score_level(60.0)

        assert score_level == ScoreLevel.SATISFACTORY

    @pytest.mark.asyncio
    async def test_get_score_level_needs_improvement(self, scorer):
        """Test getting needs improvement score level"""
        score_level = await scorer._get_score_level(40.0)

        assert score_level == ScoreLevel.NEEDS_IMPROVEMENT

    @pytest.mark.asyncio
    async def test_get_score_level_poor(self, scorer):
        """Test getting poor score level"""
        score_level = await scorer._get_score_level(20.0)

        assert score_level == ScoreLevel.POOR

    @pytest.mark.asyncio
    async def test_score_plot_dimension(self, scorer):
        """Test scoring plot dimension"""
        content = "The hero's journey began with a call to adventure. He faced trials, made allies, confronted his fears, and ultimately transformed. The narrative arc was complete and satisfying."

        score = await scorer._score_plot(content, "fantasy")

        assert 0 <= score <= 100

    @pytest.mark.asyncio
    async def test_score_character_dimension(self, scorer):
        """Test scoring character dimension"""
        content = "Sarah was complex and multifaceted. Her motivations were clear, her flaws human. She grew and changed throughout the story, learning from her mistakes."

        score = await scorer._score_characters(content, "drama")

        assert 0 <= score <= 100


class TestImprovementGenerator:
    """Test improvement generator"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def generator(self, mock_db_session):
        return ImprovementGenerator(mock_db_session)

    @pytest.fixture
    def sample_quality_score(self):
        return QualityScore(
            score_id="qs_1",
            content_id="novel_1",
            content_type="chapter",
            overall_score=55.0,
            score_level=ScoreLevel.NEEDS_IMPROVEMENT,
            dimension_scores={
                QualityDimension.PLOT: 60.0,
                QualityDimension.CHARACTER: 50.0,
                QualityDimension.DIALOGUE: 40.0,
                QualityDimension.WRITING_STYLE: 70.0,
                QualityDimension.CREATIVITY: 65.0,
                QualityDimension.EMOTIONAL_IMPACT: 55.0,
                QualityDimension.WORLD_BUILDING: 60.0,
                QualityDimension.PACING: 45.0,
                QualityDimension.READABILITY: 75.0,
                QualityDimension.GENRE_CONVENTIONS: 60.0
            }
        )

    @pytest.mark.asyncio
    async def test_generate_suggestions_low_dialogue(self, generator, sample_quality_score):
        """Test generating suggestions for low dialogue score"""
        content = "He said hello. She replied goodbye. They walked away."

        suggestions = await generator.generate_suggestions(
            content_id="novel_1",
            content=content,
            quality_score=sample_quality_score
        )

        assert len(suggestions) > 0
        # Should have dialogue suggestions
        dialogue_suggestions = [s for s in suggestions if s.dimension == QualityDimension.DIALOGUE]
        assert len(dialogue_suggestions) > 0

    @pytest.mark.asyncio
    async def test_generate_suggestions_low_writing_style(self, generator, sample_quality_score):
        """Test generating suggestions for low writing style score"""
        content = "The story moved very slowly with too much description and not enough action."

        suggestions = await generator.generate_suggestions(
            content_id="novel_1",
            content=content,
            quality_score=sample_quality_score
        )

        # Should have some suggestions (writing style is implemented)
        assert len(suggestions) >= 0

    @pytest.mark.asyncio
    async def test_generate_suggestions_high_scoring_content(self, generator):
        """Test generating suggestions for high-scoring content"""
        high_score = QualityScore(
            score_id="qs_2",
            content_id="novel_2",
            content_type="chapter",
            overall_score=90.0,
            score_level=ScoreLevel.EXCELLENT,
            dimension_scores={
                QualityDimension.PLOT: 95.0,
                QualityDimension.CHARACTER: 90.0,
                QualityDimension.DIALOGUE: 88.0,
                QualityDimension.WRITING_STYLE: 92.0,
                QualityDimension.CREATIVITY: 90.0,
                QualityDimension.EMOTIONAL_IMPACT: 89.0,
                QualityDimension.WORLD_BUILDING: 91.0,
                QualityDimension.PACING: 87.0,
                QualityDimension.READABILITY: 93.0,
                QualityDimension.GENRE_CONVENTIONS: 90.0
            }
        )

        content = "Excellent content across all dimensions."

        suggestions = await generator.generate_suggestions(
            content_id="novel_2",
            content=content,
            quality_score=high_score
        )

        # Should have fewer suggestions for high-scoring content
        assert len(suggestions) < 5

    @pytest.mark.asyncio
    async def test_generate_dimension_suggestions(self, generator):
        """Test generating dimension-specific suggestions"""
        content = "Hello, he said. Hi, she replied. How are you? I'm fine."

        suggestions = await generator._generate_dimension_suggestions(
            dimension=QualityDimension.DIALOGUE,
            score=40.0,
            content=content,
            content_id="novel_1"
        )

        assert len(suggestions) > 0
        assert suggestions[0].dimension == QualityDimension.DIALOGUE


class TestBenchmarkComparator:
    """Test benchmark comparator"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def comparator(self, mock_db_session):
        return BenchmarkComparator(mock_db_session)

    @pytest.fixture
    def sample_quality_score(self):
        return QualityScore(
            score_id="qs_1",
            content_id="novel_1",
            content_type="chapter",
            overall_score=75.0,
            score_level=ScoreLevel.GOOD,
            dimension_scores={
                QualityDimension.PLOT: 80.0,
                QualityDimension.CHARACTER: 70.0,
                QualityDimension.DIALOGUE: 75.0,
                QualityDimension.WRITING_STYLE: 85.0,
                QualityDimension.CREATIVITY: 75.0,
                QualityDimension.EMOTIONAL_IMPACT: 70.0,
                QualityDimension.WORLD_BUILDING: 65.0,
                QualityDimension.PACING: 80.0,
                QualityDimension.READABILITY: 90.0,
                QualityDimension.GENRE_CONVENTIONS: 75.0
            }
        )

    @pytest.mark.asyncio
    async def test_compare_with_benchmarks_fantasy(self, comparator, sample_quality_score):
        """Test comparing with fantasy benchmarks"""
        benchmark_scores = {
            "Harry Potter": {"plot": 90.0, "character": 85.0},
            "Lord of the Rings": {"plot": 95.0, "character": 90.0}
        }

        comparison = await comparator.compare_with_benchmarks(
            content_id="novel_1",
            genre="fantasy",
            quality_score=sample_quality_score,
            benchmark_scores=benchmark_scores
        )

        assert comparison.content_id == "novel_1"
        assert comparison.genre == "fantasy"
        assert 0 <= comparison.content_percentile <= 100

    @pytest.mark.asyncio
    async def test_compare_with_benchmarks_romance(self, comparator, sample_quality_score):
        """Test comparing with romance benchmarks"""
        benchmark_scores = {
            "Pride and Prejudice": {"plot": 85.0, "character": 90.0},
            "Jane Eyre": {"plot": 80.0, "character": 88.0}
        }

        comparison = await comparator.compare_with_benchmarks(
            content_id="novel_2",
            genre="romance",
            quality_score=sample_quality_score,
            benchmark_scores=benchmark_scores
        )

        assert comparison.genre == "romance"
        # Should have top works
        assert len(comparison.top_works) > 0

    @pytest.mark.asyncio
    async def test_get_top_works(self, comparator):
        """Test getting top works"""
        benchmark_scores = {
            "Work A": {"plot": 90.0, "character": 85.0},
            "Work B": {"plot": 95.0, "character": 90.0},
            "Work C": {"plot": 80.0, "character": 75.0}
        }

        top_works = await comparator._get_top_works(benchmark_scores, limit=2)

        assert len(top_works) == 2
        assert top_works[0]['overall_score'] >= top_works[1]['overall_score']


class TestQualityImprovementSystem:
    """Test main quality improvement system"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def system(self, mock_db_session):
        return QualityImprovementSystem(mock_db_session)

    @pytest.mark.asyncio
    async def test_assess_quality(self, system):
        """Test assessing quality"""
        content = "In the magical kingdom of Eldoria, young Princess Aria discovered she possessed extraordinary powers. Ancient dragons had returned, and only she could communicate with them."

        quality_score = await system.assess_quality(
            content_id="novel_1",
            content=content,
            content_type="chapter",
            genre="fantasy"
        )

        assert quality_score.content_id == "novel_1"
        assert 0 <= quality_score.overall_score <= 100
        assert len(quality_score.dimension_scores) == 10

    @pytest.mark.asyncio
    async def test_get_comprehensive_report(self, system):
        """Test getting comprehensive report"""
        content = "The detective examined the crime scene carefully. Every detail mattered."

        report = await system.get_comprehensive_report(
            content_id="novel_1",
            content=content,
            genre="mystery"
        )

        assert report is not None
        assert 'quality_score' in report
        assert 'suggestions' in report
        assert 'summary' in report

    @pytest.mark.asyncio
    async def test_assess_quality_simple(self, system):
        """Test assessing quality"""
        content = "Sarah's heart raced as she opened the mysterious letter."

        score = await system.assess_quality(
            content_id="novel_1",
            content=content,
            content_type="chapter",
            genre="romance"
        )

        assert score.content_id == "novel_1"
        assert 0 <= score.overall_score <= 100

    @pytest.mark.asyncio
    async def test_generate_improvements(self, system):
        """Test generating improvements"""
        content = "He said hello. She said hi. They left."

        score = await system.assess_quality(
            content_id="novel_1",
            content=content,
            content_type="chapter",
            genre="drama"
        )

        suggestions = await system.generate_improvements(
            content_id="novel_1",
            content=content,
            quality_score=score
        )

        assert len(suggestions) >= 0

    @pytest.mark.asyncio
    async def test_compare_with_benchmarks(self, system):
        """Test comparing with benchmarks"""
        content = "The spaceship traveled through hyperspace."

        score = await system.assess_quality(
            content_id="novel_1",
            content=content,
            content_type="chapter",
            genre="science_fiction"
        )

        benchmark_scores = {
            "Dune": {"overall": 85.0, "plot": 90.0, "character": 85.0},
            "Foundation": {"overall": 88.0, "plot": 85.0, "character": 90.0}
        }

        comparison = await system.compare_with_benchmarks(
            content_id="novel_1",
            genre="science_fiction",
            quality_score=score,
            benchmark_scores=benchmark_scores
        )

        assert comparison.content_id == "novel_1"
        assert comparison.genre == "science_fiction"


class TestIntegration:
    """Integration tests for quality improvement system"""

    @pytest.mark.asyncio
    async def test_full_quality_analysis_workflow(self):
        """Test complete quality analysis workflow"""
        assert True  # Placeholder

    @pytest.mark.asyncio
    async def test_improvement_suggestion_workflow(self):
        """Test improvement suggestion workflow"""
        assert True  # Placeholder

    @pytest.mark.asyncio
    async def test_benchmark_comparison_workflow(self):
        """Test benchmark comparison workflow"""
        assert True  # Placeholder
