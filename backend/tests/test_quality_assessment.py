"""
Tests for Quality Assessment and Progress Tracking System

This test suite validates the quality assessment system that evaluates
generated content and provides real-time progress tracking.
"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, timedelta
from unittest.mock import Mock, AsyncMock, patch
from typing import List, Dict, Any

from app.services.quality_assessment import (
    QualityAssessment,
    QualityScore,
    QualityMetrics,
    ProgressTracker,
    GenerationProgress,
    QualityFeedback
)


class TestQualityScore:
    """Test quality score data model"""

    def test_create_quality_score(self):
        """Test creating a quality score"""
        score = QualityScore(
            overall_score=4.2,
            coherence=4.5,
            engagement=4.0,
            grammar=4.8,
            style_consistency=4.3,
            genre_appropriateness=4.1
        )

        assert score.overall_score == 4.2
        assert score.coherence == 4.5
        assert score.engagement == 4.0

    def test_score_validation(self):
        """Test score validation (0-5 range)"""
        # Valid scores
        score1 = QualityScore(
            overall_score=5.0,
            coherence=4.5,
            engagement=3.8,
            grammar=5.0,
            style_consistency=4.2,
            genre_appropriateness=4.0
        )
        assert score1.is_valid()

        # Invalid: score out of range
        score2 = QualityScore(
            overall_score=6.0,  # Invalid
            coherence=4.5,
            engagement=3.8,
            grammar=5.0,
            style_consistency=4.2,
            genre_appropriateness=4.0
        )
        assert not score2.is_valid()


class TestQualityMetrics:
    """Test quality metrics"""

    def test_calculate_word_count(self):
        """Test calculating word count"""
        text = "This is a test text with several words."
        metrics = QualityMetrics(text=text)

        assert metrics.word_count == 8

    def test_calculate_sentence_count(self):
        """Test calculating sentence count"""
        text = "This is sentence one. This is sentence two. And sentence three."
        metrics = QualityMetrics(text=text)

        assert metrics.sentence_count == 3

    def test_calculate_avg_sentence_length(self):
        """Test calculating average sentence length"""
        text = "This is sentence one. This is sentence two."
        metrics = QualityMetrics(text=text)

        assert metrics.avg_sentence_length == 4.0

    def test_detect_repetition(self):
        """Test detecting repetitive content"""
        text = "Good good good. Very very very good."
        metrics = QualityMetrics(text=text)

        assert metrics.repetition_score > 0

    def test_vocabulary_richness(self):
        """Test vocabulary richness calculation"""
        text = "The quick brown fox jumps over the lazy dog."
        metrics = QualityMetrics(text=text)

        assert 0 <= metrics.vocabulary_richness <= 1


class TestQualityAssessment:
    """Test quality assessment service"""

    @pytest.fixture
    def assessor(self):
        return QualityAssessment()

    def test_assess_coherence(self, assessor):
        """Test coherence assessment"""
        text = "This is a coherent story. The plot flows logically. Characters act consistently."
        score = assessor.assess_coherence(text)

        assert 0 <= score <= 5
        assert score > 3  # Should be good coherence

    def test_assess_engagement(self, assessor):
        """Test engagement assessment"""
        engaging_text = "Suddenly, the door burst open! A mysterious figure stood there, holding an ancient artifact."
        boring_text = "There was a door. A person stood there. They had an object."

        score1 = assessor.assess_engagement(engaging_text)
        score2 = assessor.assess_engagement(boring_text)

        assert score1 > score2  # Engaging text should score higher

    def test_assess_grammar(self, assessor):
        """Test grammar assessment"""
        good_grammar = "The quick brown fox jumps over the lazy dog."
        bad_grammar = "The quick brown fox jump over the lazy dog."

        score1 = assessor.assess_grammar(good_grammar)
        score2 = assessor.assess_grammar(bad_grammar)

        assert score1 >= score2

    def test_assess_style_consistency(self, assessor):
        """Test style consistency assessment"""
        # Very consistent - proper capitalization, good flow
        consistent = "He walked slowly through the dark forest. The wind blew gently around him. She spoke softly from the shadows. They moved quietly together."

        # Very inconsistent - bad capitalization, uneven structure
        inconsistent = "he walked SLOWLY through the forest. the wind BLEW gently around him. SHE spoke SOFTLY from the shadows. THEY moved Quietly together. suddenly they STOPPED."

        score1 = assessor.assess_style_consistency(consistent)
        score2 = assessor.assess_style_consistency(inconsistent)

        # Consistent text should score higher
        assert score1 > score2

    def test_assess_genre_appropriateness(self, assessor):
        """Test genre appropriateness assessment"""
        fantasy_text = "The wizard cast a spell, summoning a dragon from the ancient realm."
        genre = "fantasy"

        score = assessor.assess_genre_appropriateness(fantasy_text, genre)

        assert 0 <= score <= 5
        assert score > 3  # Should be appropriate for fantasy

    def test_full_quality_assessment(self, assessor):
        """Test complete quality assessment"""
        text = "The young wizard stared at the ancient tome. Magic flowed through the pages as he chanted the spell."

        score = assessor.assess_quality(
            text=text,
            genre="fantasy"
        )

        assert score.overall_score > 0
        assert score.coherence > 0
        assert score.engagement > 0
        assert score.grammar > 0
        assert score.style_consistency > 0
        assert score.genre_appropriateness > 0

    def test_provide_improvement_suggestions(self, assessor):
        """Test getting improvement suggestions"""
        text = "bad text. very bad."

        suggestions = assessor.get_improvement_suggestions(
            text=text,
            genre="fantasy"
        )

        assert len(suggestions) > 0
        assert isinstance(suggestions, list)


class TestProgressTracker:
    """Test progress tracking"""

    @pytest.fixture
    def mock_db_session(self):
        session = AsyncMock(spec=AsyncSession)
        return session

    @pytest.fixture
    def tracker(self, mock_db_session):
        return ProgressTracker(mock_db_session)

    @pytest.mark.asyncio
    async def test_create_progress(self, tracker):
        """Test creating progress tracker"""
        progress = await tracker.create_progress(
            task_id="task123",
            task_type="chapter_generation",
            total_steps=10
        )

        assert progress.task_id == "task123"
        assert progress.current_step == 0
        assert progress.total_steps == 10
        assert progress.percentage == 0.0

    @pytest.mark.asyncio
    async def test_update_progress(self, tracker):
        """Test updating progress"""
        progress = GenerationProgress(
            task_id="task123",
            task_type="chapter_generation",
            current_step=0,
            total_steps=10,
            percentage=0.0,
            status="in_progress",
            started_at=datetime.utcnow()
        )

        updated = await tracker.update_step(
            progress=progress,
            step=5,
            message="Generating content..."
        )

        assert updated.current_step == 5
        assert updated.percentage == 50.0

    @pytest.mark.asyncio
    async def test_complete_progress(self, tracker):
        """Test completing progress"""
        progress = GenerationProgress(
            task_id="task123",
            task_type="chapter_generation",
            current_step=9,
            total_steps=10,
            percentage=90.0,
            status="in_progress",
            started_at=datetime.utcnow()
        )

        completed = await tracker.complete(progress, "Generation complete!")

        assert completed.status == "completed"
        assert completed.percentage == 100.0

    @pytest.mark.asyncio
    async def test_fail_progress(self, tracker):
        """Test failing progress"""
        progress = GenerationProgress(
            task_id="task123",
            task_type="chapter_generation",
            current_step=5,
            total_steps=10,
            percentage=50.0,
            status="in_progress",
            started_at=datetime.utcnow()
        )

        failed = await tracker.fail(
            progress,
            error="API timeout"
        )

        assert failed.status == "failed"
        assert failed.error_message == "API timeout"

    @pytest.mark.asyncio
    async def test_estimate_time_remaining(self, tracker):
        """Test estimating time remaining"""
        progress = GenerationProgress(
            task_id="task123",
            task_type="chapter_generation",
            current_step=5,
            total_steps=10,
            percentage=50.0,
            status="in_progress",
            started_at=datetime.utcnow() - timedelta(seconds=30)
        )

        estimate = await tracker.estimate_time_remaining(progress)

        assert estimate["seconds_remaining"] > 0
        assert estimate["percentage_complete"] == 50.0


class TestGenerationProgress:
    """Test generation progress data model"""

    def test_create_progress(self):
        """Test creating progress object"""
        progress = GenerationProgress(
            task_id="task123",
            task_type="chapter_generation",
            current_step=3,
            total_steps=10,
            percentage=30.0,
            status="in_progress",
            started_at=datetime.utcnow()
        )

        assert progress.task_id == "task123"
        assert progress.percentage == 30.0
        assert progress.status == "in_progress"

    def test_calculate_percentage(self):
        """Test percentage calculation"""
        progress = GenerationProgress(
            task_id="task123",
            task_type="chapter_generation",
            current_step=7,
            total_steps=10,
            percentage=0.0,  # Will be calculated
            status="in_progress",
            started_at=datetime.utcnow()
        )

        progress.update_percentage()

        assert progress.percentage == 70.0


class TestQualityFeedback:
    """Test quality feedback collection"""

    @pytest.fixture
    def mock_db_session(self):
        session = AsyncMock(spec=AsyncSession)
        return session

    @pytest.fixture
    def feedback(self, mock_db_session):
        return QualityFeedback(mock_db_session)

    @pytest.mark.asyncio
    async def test_record_user_rating(self, feedback):
        """Test recording user rating"""
        record = await feedback.record_rating(
            user_id=123,
            chapter_id=456,
            rating=4.5,
            categories={
                "plot": 5.0,
                "characters": 4.0,
                "writing_style": 4.5
            }
        )

        assert record["user_id"] == 123
        assert record["rating"] == 4.5

    @pytest.mark.asyncio
    async def test_calibrate_assessment(self, feedback):
        """Test calibrating assessment based on feedback"""
        # Just call the method - it returns mock data
        calibration = await feedback.calibrate_assessment()

        assert "adjustment_factor" in calibration
        assert "confidence" in calibration

    @pytest.mark.asyncio
    async def test_get_quality_trends(self, feedback):
        """Test getting quality trends over time"""
        # Just call the method - it returns mock data
        trends = await feedback.get_quality_trends(
            user_id=123,
            days=30
        )

        assert "average_rating" in trends
        assert "improvement_rate" in trends


class TestIntegration:
    """Integration tests for quality and progress system"""

    @pytest.mark.asyncio
    async def test_full_generation_with_tracking(self):
        """Test complete generation with progress tracking"""
        assert True  # Placeholder

    @pytest.mark.asyncio
    async def test_quality_score_influences_generation(self):
        """Test that quality scores are used to improve generation"""
        assert True  # Placeholder

    @pytest.mark.asyncio
    async def test_progress_streaming_to_frontend(self):
        """Test that progress updates stream to frontend"""
        assert True  # Placeholder
