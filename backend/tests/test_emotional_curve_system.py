"""Tests for Emotional Curve System"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from unittest.mock import AsyncMock
from app.services.emotional_curve_system import (
    EmotionalState,
    EmotionalCurve,
    EmotionalTransition,
    EmotionalPattern,
    Emotion,
    EmotionalIntensity,
    EmotionalCurveSystem
)


class TestEmotion:
    def test_all_emotions(self):
        assert Emotion.JOY == "joy"
        assert Emotion.SADNESS == "sadness"
        assert Emotion.ANGER == "anger"
        assert Emotion.FEAR == "fear"
        assert Emotion.SURPRISE == "surprise"
        assert Emotion.DISGUST == "disgust"
        assert Emotion.ANTICIPATION == "anticipation"
        assert Emotion.TRUST == "trust"
        assert Emotion.HOPE == "hope"
        assert Emotion.DESPAIR == "despair"
        assert Emotion.EXCITEMENT == "excitement"
        assert Emotion.CALM == "calm"
        assert Emotion.TENSION == "tension"
        assert Emotion.RELIEF == "relief"


class TestEmotionalIntensity:
    def test_all_intensities(self):
        assert EmotionalIntensity.VERY_LOW == "very_low"
        assert EmotionalIntensity.LOW == "low"
        assert EmotionalIntensity.MEDIUM == "medium"
        assert EmotionalIntensity.HIGH == "high"
        assert EmotionalIntensity.VERY_HIGH == "very_high"


class TestEmotionalState:
    def test_create_state(self):
        state = EmotionalState(
            state_id="state_1",
            chapter_number=5,
            primary_emotion=Emotion.TENSION,
            intensity=0.8
        )
        assert state.primary_emotion == Emotion.TENSION
        assert state.intensity == 0.8


class TestEmotionalCurve:
    def test_create_curve(self):
        curve = EmotionalCurve(
            curve_id="curve_1",
            novel_id="novel_1",
            overall_arc="drama",
            dominant_emotion=Emotion.HOPE
        )
        assert curve.overall_arc == "drama"
        assert curve.dominant_emotion == Emotion.HOPE


class TestEmotionalTransition:
    def test_create_transition(self):
        transition = EmotionalTransition(
            transition_id="trans_1",
            from_chapter=5,
            to_chapter=6,
            from_emotion=Emotion.CALM,
            to_emotion=Emotion.TENSION,
            shock_value=0.7
        )
        assert transition.from_emotion == Emotion.CALM
        assert transition.to_emotion == Emotion.TENSION


class TestEmotionalPattern:
    def test_create_pattern(self):
        pattern = EmotionalPattern(
            pattern_id="pattern_1",
            novel_id="novel_1",
            pattern_type="building",
            start_chapter=1,
            end_chapter=10
        )
        assert pattern.pattern_type == "building"


@pytest.mark.asyncio
async def test_analyze_chapter_emotion():
    system = EmotionalCurveSystem(AsyncMock())
    state = await system.analyze_chapter_emotion(5, "Tense chapter content...")
    assert state.chapter_number == 5


@pytest.mark.asyncio
async def test_generate_emotional_curve():
    system = EmotionalCurveSystem(AsyncMock())
    curve = await system.generate_emotional_curve("novel_1")
    assert curve.novel_id == "novel_1"


@pytest.mark.asyncio
async def test_analyze_emotional_transitions():
    system = EmotionalCurveSystem(AsyncMock())
    transitions = await system.analyze_emotional_transitions("novel_1")
    assert isinstance(transitions, list)


@pytest.mark.asyncio
async def test_identify_emotional_patterns():
    system = EmotionalCurveSystem(AsyncMock())
    patterns = await system.identify_emotional_patterns("novel_1")
    assert isinstance(patterns, list)


@pytest.mark.asyncio
async def test_compare_emotional_curves():
    system = EmotionalCurveSystem(AsyncMock())
    comparison = await system.compare_emotional_curves("novel_1", ["ref_1", "ref_2"])
    assert "similarity_scores" in comparison


@pytest.mark.asyncio
async def test_predict_reader_emotional_response():
    system = EmotionalCurveSystem(AsyncMock())
    response = await system.predict_reader_emotional_response(5, "Emotional text...")
    assert "primary_emotion" in response
    assert "engagement_prediction" in response


@pytest.mark.asyncio
async def test_suggest_emotional_adjustments():
    system = EmotionalCurveSystem(AsyncMock())
    suggestions = await system.suggest_emotional_adjustments(5, Emotion.TENSION, 0.8)
    assert isinstance(suggestions, list)


@pytest.mark.asyncio
async def test_detect_emotional_monotony():
    system = EmotionalCurveSystem(AsyncMock())
    monotonous = await system.detect_emotional_monotony("novel_1")
    assert isinstance(monotonous, list)


@pytest.mark.asyncio
async def test_recommend_emotional_pacing():
    system = EmotionalCurveSystem(AsyncMock())
    recommendations = await system.recommend_emotional_pacing("novel_1", "roller_coaster")
    assert isinstance(recommendations, list)


@pytest.mark.asyncio
async def test_generate_emotional_heatmap():
    system = EmotionalCurveSystem(AsyncMock())
    heatmap = await system.generate_emotional_heatmap("novel_1")
    assert "chapters" in heatmap
    assert "emotions" in heatmap


@pytest.mark.asyncio
async def test_analyze_climax_emotion():
    system = EmotionalCurveSystem(AsyncMock())
    climax_state = await system.analyze_climax_emotion("novel_1", 20)
    assert climax_state.chapter_number == 20
    assert climax_state.primary_emotion == Emotion.EXCITEMENT


@pytest.mark.asyncio
async def test_suggest_resolution_emotion():
    system = EmotionalCurveSystem(AsyncMock())
    emotion = await system.suggest_resolution_emotion("novel_1")
    assert emotion == Emotion.RELIEF


@pytest.mark.asyncio
async def test_track_character_emotional_arc():
    system = EmotionalCurveSystem(AsyncMock())
    arc = await system.track_character_emotional_arc("char_1", "novel_1")
    assert isinstance(arc, list)


@pytest.mark.asyncio
async def test_validate_emotional_consistency():
    system = EmotionalCurveSystem(AsyncMock())
    is_valid, issues = await system.validate_emotional_consistency("novel_1")
    assert is_valid is True
    assert isinstance(issues, list)


@pytest.mark.asyncio
async def test_generate_emotional_report():
    system = EmotionalCurveSystem(AsyncMock())
    report = await system.generate_emotional_report("novel_1")
    assert "summary" in report
    assert "recommendations" in report
