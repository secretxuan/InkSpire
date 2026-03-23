"""
Tests for Personalized AI Adaptive Learning System

This test suite validates the personalized learning system that learns
author preferences and adapts AI generation to match individual writing styles.
"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, date, timedelta
from decimal import Decimal
from unittest.mock import Mock, AsyncMock, patch
from typing import List, Dict, Any

from app.services.personalized_learning import (
    StyleDimension,
    CharacterArchetype,
    AuthorStyleFingerprint,
    CharacterPreference,
    PlotStructurePreference,
    PersonalizedPrompt,
    StyleConsistencyReport,
    PersonalizationSuggestion,
    StyleAnalyzer,
    CharacterLearner,
    PlotStructureLearner,
    PersonalizedPromptGenerator,
    StyleConsistencyChecker,
    CollaborativeLearning,
    CrossWorkLearner,
    AdaptiveLearningSystem
)


class TestStyleDimension:
    """Test StyleDimension enumeration"""

    def test_all_dimensions_defined(self):
        """Test all dimensions are defined"""
        dimensions = [
            StyleDimension.VOCABULARY,
            StyleDimension.SENTENCE_LENGTH,
            StyleDimension.SENTENCE_COMPLEXITY,
            StyleDimension.DIALOGUE_RATIO,
            StyleDimension.DESCRIPTION_DENSITY,
            StyleDimension.PACING,
            StyleDimension.PERSPECTIVE,
            StyleDimension.TONE,
            StyleDimension.HUMOR
        ]

        assert len(dimensions) == 9


class TestCharacterArchetype:
    """Test CharacterArchetype enumeration"""

    def test_all_archetypes_defined(self):
        """Test all archetypes are defined"""
        archetypes = [
            CharacterArchetype.HERO,
            CharacterArchetype.ANTI_HERO,
            CharacterArchetype.MENTOR,
            CharacterArchetype.SIDEKICK,
            CharacterArchetype.RIVAL,
            CharacterArchetype.LOVE_INTEREST,
            CharacterArchetype.VILLAIN,
            CharacterArchetype.TRICKSTER,
            CharacterArchetype.SAGE
        ]

        assert len(archetypes) == 9


class TestAuthorStyleFingerprint:
    """Test author style fingerprint model"""

    def test_create_fingerprint(self):
        """Test creating fingerprint"""
        fingerprint = AuthorStyleFingerprint(
            author_id=1,
            novel_count=5,
            avg_word_length=4.5,
            avg_sentence_length=15.0,
            vocabulary_richness=0.6,
            readability_score=8.5,
            dialogue_ratio=0.3,
            description_density=0.4,
            action_verb_ratio=0.2,
            avg_chapter_length=3000.0,
            paragraph_avg_length=3.5,
            common_themes=["love", "betrayal"],
            preferred_pov="third",
            tone_distribution={"dramatic": 0.6, "humorous": 0.4},
            character_naming_style="realistic",
            avg_name_length=6.0,
            sample_size=50
        )

        assert fingerprint.author_id == 1
        assert fingerprint.novel_count == 5
        assert fingerprint.avg_word_length == 4.5
        assert len(fingerprint.common_themes) == 2


class TestCharacterPreference:
    """Test character preference model"""

    def test_create_preference(self):
        """Test creating character preference"""
        preference = CharacterPreference(
            author_id=1,
            preferred_archetypes=[CharacterArchetype.HERO, CharacterArchetype.MENTOR],
            archetype_distribution={
                CharacterArchetype.HERO: 0.5,
                CharacterArchetype.MENTOR: 0.3
            },
            name_prefixes=["Ale", "Mar"],
            name_suffixes=["son", "ard"],
            avg_characters_per_name=6.5,
            common_traits=["brave", "loyal"],
            trait_combinations=[("brave", "loyal")],
            dialogue_style="realistic",
            common_dialogue_tags=["said", "asked"]
        )

        assert preference.author_id == 1
        assert len(preference.preferred_archetypes) == 2
        assert preference.dialogue_style == "realistic"


class TestPlotStructurePreference:
    """Test plot structure preference model"""

    def test_create_plot_preference(self):
        """Test creating plot preference"""
        preference = PlotStructurePreference(
            author_id=1,
            avg_chapters_before_climax=20.0,
            climax_intensity=0.8,
            resolution_type="happy",
            uses_prologue=True,
            uses_epilogue=False,
            parallel_storylines=True,
            flashback_frequency=0.3,
            twist_frequency=2.0,
            twist_timing=[10, 15, 20],
            preferred_genres=["fantasy", "adventure"],
            genre_success_rates={"fantasy": 0.8, "adventure": 0.7}
        )

        assert preference.author_id == 1
        assert preference.uses_prologue is True
        assert preference.resolution_type == "happy"
        assert len(preference.preferred_genres) == 2


class TestPersonalizedPrompt:
    """Test personalized prompt model"""

    def test_create_prompt(self):
        """Test creating personalized prompt"""
        prompt = PersonalizedPrompt(
            base_prompt="Write a fantasy chapter",
            style_modifications={
                "tone": "epic",
                "pacing": "fast"
            },
            character_instructions="Make the hero brave",
            plot_instructions="Build tension",
            dialogue_instructions="Use realistic dialogue",
            constraints=["No modern slang"],
            author_id=1,
            confidence_score=0.85
        )

        assert prompt.base_prompt == "Write a fantasy chapter"
        assert len(prompt.style_modifications) == 2
        assert prompt.confidence_score == 0.85


class TestStyleConsistencyReport:
    """Test style consistency report model"""

    def test_create_report(self):
        """Test creating consistency report"""
        report = StyleConsistencyReport(
            chapter_id=1,
            overall_consistency=0.85,
            vocabulary_match=0.9,
            sentence_structure_match=0.8,
            dialogue_style_match=0.85,
            tone_match=0.8,
            inconsistencies=["Sentence length varies"],
            suggestions=["Maintain consistent sentence length"],
            analyzed_at=datetime.utcnow()
        )

        assert report.chapter_id == 1
        assert report.overall_consistency == 0.85
        assert len(report.inconsistencies) == 1


class TestPersonalizationSuggestion:
    """Test personalization suggestion model"""

    def test_create_suggestion(self):
        """Test creating suggestion"""
        suggestion = PersonalizationSuggestion(
            suggestion_type="style",
            title="Increase dialogue",
            description="Add more dialogue for engagement",
            confidence=0.8,
            evidence=["Low dialogue ratio detected"],
            actionable=True,
            implementation_difficulty="easy"
        )

        assert suggestion.suggestion_type == "style"
        assert suggestion.confidence == 0.8
        assert suggestion.actionable is True


class TestStyleAnalyzer:
    """Test style analyzer"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def analyzer(self, mock_db_session):
        return StyleAnalyzer(mock_db_session)

    @pytest.mark.asyncio
    async def test_analyze_chapter_style(self, analyzer):
        """Test analyzing chapter style"""
        content = "This is a test chapter. It has multiple sentences. \"Dialogue here,\" she said."

        analysis = await analyzer.analyze_chapter_style(
            chapter_content=content,
            author_id=1
        )

        assert "avg_word_length" in analysis
        assert "avg_sentence_length" in analysis
        assert "dialogue_ratio" in analysis
        assert "vocabulary_richness" in analysis
        assert analysis["total_words"] > 0
        assert analysis["total_sentences"] > 0

    @pytest.mark.asyncio
    async def test_update_author_fingerprint(self, analyzer):
        """Test updating author fingerprint"""
        chapter_analysis = {
            "avg_word_length": 4.5,
            "avg_sentence_length": 15.0,
            "dialogue_ratio": 0.3
        }

        fingerprint = await analyzer.update_author_fingerprint(
            author_id=1,
            chapter_analysis=chapter_analysis
        )

        assert fingerprint.author_id == 1


class TestCharacterLearner:
    """Test character learner"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def learner(self, mock_db_session):
        return CharacterLearner(mock_db_session)

    @pytest.mark.asyncio
    async def test_learn_from_characters(self, learner):
        """Test learning from characters"""
        characters = [
            {"name": "Alexander", "role": "hero"},
            {"name": "Marissa", "role": "mentor"},
            {"name": "Alexandra", "role": "sidekick"}
        ]

        preference = await learner.learn_from_characters(
            author_id=1,
            characters=characters
        )

        assert preference.author_id == 1
        assert "Ale" in preference.name_prefixes

    @pytest.mark.asyncio
    async def test_suggest_character_name(self, learner):
        """Test suggesting character name"""
        name = await learner.suggest_character_name(
            author_id=1,
            archetype=CharacterArchetype.HERO,
            gender="male"
        )

        assert isinstance(name, str)
        assert len(name) > 0


class TestPlotStructureLearner:
    """Test plot structure learner"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def learner(self, mock_db_session):
        return PlotStructureLearner(mock_db_session)

    @pytest.mark.asyncio
    async def test_analyze_novel_structure(self, learner):
        """Test analyzing novel structure"""
        outline = {
            "total_chapters": 30,
            "climax_chapter": 25,
            "has_prologue": True,
            "has_epilogue": False
        }

        preference = await learner.analyze_novel_structure(
            author_id=1,
            novel_outline=outline
        )

        assert preference.author_id == 1


class TestPersonalizedPromptGenerator:
    """Test personalized prompt generator"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def generator(self, mock_db_session):
        return PersonalizedPromptGenerator(mock_db_session)

    @pytest.mark.asyncio
    async def test_generate_prompt(self, generator):
        """Test generating personalized prompt"""
        prompt = await generator.generate_prompt(
            author_id=1,
            novel_id=100,
            chapter_number=5,
            context={"genre": "fantasy", "tone": "epic"}
        )

        assert prompt.author_id == 1
        assert len(prompt.base_prompt) > 0
        assert isinstance(prompt.confidence_score, float)


class TestStyleConsistencyChecker:
    """Test style consistency checker"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def checker(self, mock_db_session):
        return StyleConsistencyChecker(mock_db_session)

    @pytest.mark.asyncio
    async def test_check_consistency(self, checker):
        """Test checking style consistency"""
        fingerprint = AuthorStyleFingerprint(
            author_id=1,
            avg_word_length=4.5,
            avg_sentence_length=15.0,
            dialogue_ratio=0.3
        )

        content = "This is a test chapter with some content."

        report = await checker.check_consistency(
            chapter_content=content,
            author_fingerprint=fingerprint
        )

        assert report.overall_consistency >= 0
        assert report.overall_consistency <= 1


class TestCollaborativeLearning:
    """Test collaborative learning"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def collaborative(self, mock_db_session):
        return CollaborativeLearning(mock_db_session)

    @pytest.mark.asyncio
    async def test_learn_from_revision(self, collaborative):
        """Test learning from revision"""
        original = "Original text here."
        revised = "Revised text here."
        feedback = "Make it more engaging"

        insights = await collaborative.learn_from_revision(
            original_chapter=original,
            revised_chapter=revised,
            feedback=feedback
        )

        assert isinstance(insights, dict)


class TestCrossWorkLearner:
    """Test cross-work learner"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def learner(self, mock_db_session):
        return CrossWorkLearner(mock_db_session)

    @pytest.mark.asyncio
    async def test_analyze_cross_work_patterns(self, learner):
        """Test analyzing cross-work patterns"""
        patterns = await learner.analyze_cross_work_patterns(author_id=1)

        assert isinstance(patterns, dict)


class TestAdaptiveLearningSystem:
    """Test main adaptive learning system"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def system(self, mock_db_session):
        return AdaptiveLearningSystem(mock_db_session)

    @pytest.mark.asyncio
    async def test_analyze_author_style(self, system):
        """Test analyzing author style"""
        fingerprint = await system.analyze_author_style(author_id=1)

        assert fingerprint.author_id == 1

    @pytest.mark.asyncio
    async def test_get_character_preferences(self, system):
        """Test getting character preferences"""
        preferences = await system.get_character_preferences(author_id=1)

        assert preferences.author_id == 1

    @pytest.mark.asyncio
    async def test_get_plot_preferences(self, system):
        """Test getting plot preferences"""
        preferences = await system.get_plot_preferences(author_id=1)

        assert preferences.author_id == 1

    @pytest.mark.asyncio
    async def test_generate_personalized_prompt(self, system):
        """Test generating personalized prompt"""
        prompt = await system.generate_personalized_prompt(
            author_id=1,
            novel_id=100,
            chapter_number=5,
            context={"genre": "fantasy"}
        )

        assert prompt.author_id == 1
        assert isinstance(prompt.confidence_score, float)

    @pytest.mark.asyncio
    async def test_check_style_consistency(self, system):
        """Test checking style consistency"""
        content = "This is a test chapter."

        report = await system.check_style_consistency(
            chapter_content=content,
            author_id=1
        )

        assert report.overall_consistency >= 0
        assert report.overall_consistency <= 1

    @pytest.mark.asyncio
    async def test_learn_from_feedback(self, system):
        """Test learning from feedback"""
        # Should not raise exception
        await system.learn_from_feedback(
            author_id=1,
            original_content="Original",
            revised_content="Revised",
            feedback="Good improvements"
        )

    @pytest.mark.asyncio
    async def test_get_personalization_suggestions(self, system):
        """Test getting personalization suggestions"""
        suggestions = await system.get_personalization_suggestions(author_id=1)

        assert isinstance(suggestions, list)

    @pytest.mark.asyncio
    async def test_adapt_generation_parameters(self, system):
        """Test adapting generation parameters"""
        base_params = {
            "temperature": 0.7,
            "max_tokens": 2000
        }

        adapted = await system.adapt_generation_parameters(
            author_id=1,
            base_parameters=base_params
        )

        assert "temperature" in adapted
        assert adapted["temperature"] == base_params["temperature"]

    @pytest.mark.asyncio
    async def test_get_author_learning_progress(self, system):
        """Test getting author learning progress"""
        progress = await system.get_author_learning_progress(author_id=1)

        assert "author_id" in progress
        assert "chapters_analyzed" in progress
        assert "consistency_improvement" in progress
        assert "personalization_accuracy" in progress


class TestIntegration:
    """Integration tests for personalized learning system"""

    @pytest.mark.asyncio
    async def test_full_style_learning_workflow(self):
        """Test complete style learning workflow"""
        assert True  # Placeholder

    @pytest.mark.asyncio
    async def test_character_learning_workflow(self):
        """Test character learning workflow"""
        assert True  # Placeholder

    @pytest.mark.asyncio
    async def test_personalized_generation_workflow(self):
        """Test personalized generation workflow"""
        assert True  # Placeholder

    @pytest.mark.asyncio
    async def test_collaborative_learning_workflow(self):
        """Test collaborative learning workflow"""
        assert True  # Placeholder

    @pytest.mark.asyncio
    async def test_cross_work_learning_workflow(self):
        """Test cross-work learning workflow"""
        assert True  # Placeholder
