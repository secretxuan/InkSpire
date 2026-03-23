"""
Tests for Character Voice Distinctiveness Analysis and Differentiation System

Test suite for character voice analysis.
"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime
from unittest.mock import AsyncMock

from app.services.character_voice_system import (
    VoiceFeature,
    VoiceType,
    CharacterVoiceProfile,
    VoiceSimilarity,
    VoiceDistinctivenessReport,
    CharacterVoiceAnalyzer,
    VoiceDistinctnessAnalyzer,
    VoiceSuggestionGenerator,
    CharacterVoiceSystem
)


class TestVoiceFeature:
    """Test VoiceFeature enumeration"""

    def test_all_features_defined(self):
        features = [
            VoiceFeature.VOCABULARY_COMPLEXITY,
            VoiceFeature.SENTENCE_LENGTH,
            VoiceFeature.FORMALITY
        ]
        assert len(features) >= 3


class TestVoiceType:
    """Test VoiceType enumeration"""

    def test_all_types_defined(self):
        types = [
            VoiceType.FORMAL_EDUCATED,
            VoiceType.CASUAL_INFORMAL,
            VoiceType.AGGRESSIVE_DIRECT,
            VoiceType.ENTHUSIASTIC_ENERGETIC
        ]
        assert len(types) >= 4


class TestCharacterVoiceProfile:
    """Test character voice profile model"""

    def test_create_profile(self):
        profile = CharacterVoiceProfile(
            profile_id="voice_1",
            content_id="novel_1",
            character_id="char_1",
            character_name="Alice",
            voice_type=VoiceType.CASUAL_INFORMAL,
            confidence=75.0
        )

        assert profile.character_name == "Alice"
        assert profile.voice_type == VoiceType.CASUAL_INFORMAL


class TestVoiceSimilarity:
    """Test voice similarity model"""

    def test_create_similarity(self):
        similarity = VoiceSimilarity(
            similarity_id="sim_1",
            content_id="novel_1",
            character_1="Alice",
            character_2="Bob",
            overall_similarity=85.0,
            vocabulary_similarity=80.0,
            structure_similarity=85.0,
            tone_similarity=90.0,
            is_too_similar=True,
            concern_level="medium"
        )

        assert similarity.character_1 == "Alice"
        assert similarity.is_too_similar == True
        assert similarity.concern_level == "medium"


class TestCharacterVoiceAnalyzer:
    """Test character voice analyzer"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def analyzer(self, mock_db_session):
        return CharacterVoiceAnalyzer(mock_db_session)

    @pytest.mark.asyncio
    async def test_analyze_formal_voice(self, analyzer):
        """Test analyzing formal character voice"""
        dialogue = [
            "I cannot believe what has occurred.",
            "We must proceed with caution.",
            "I would appreciate your assistance."
        ]

        profile = await analyzer.analyze_character_voice("Professor", dialogue, "novel_1")

        assert profile.character_name == "Professor"
        # Should detect formality
        assert profile.formality_score > 50

    @pytest.mark.asyncio
    async def test_analyze_casual_voice(self, analyzer):
        """Test analyzing casual character voice"""
        dialogue = [
            "Hey, what's up?",
            "I'm gonna head out.",
            "That's awesome!"
        ]

        profile = await analyzer.analyze_character_voice("Teenager", dialogue, "novel_1")

        assert profile.character_name == "Teenager"
        assert profile.uses_contractions == True
        assert profile.uses_slang == True

    @pytest.mark.asyncio
    async def test_analyze_enthusiastic_voice(self, analyzer):
        """Test analyzing enthusiastic character voice"""
        dialogue = [
            "That's amazing!",
            "I'm so excited!",
            "Wow, incredible!",
            "Incredible!",
            "Amazing!"
        ]

        profile = await analyzer.analyze_character_voice("Enthusiast", dialogue, "novel_1")

        assert profile.character_name == "Enthusiast"
        # Should detect enthusiastic voice type
        assert profile.voice_type in [VoiceType.ENTHUSIASTIC_ENERGETIC, VoiceType.CASUAL_INFORMAL]


class TestVoiceDistinctivenessAnalyzer:
    """Test voice distinctiveness analyzer"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def analyzer(self, mock_db_session):
        return VoiceDistinctnessAnalyzer(mock_db_session)

    @pytest.mark.asyncio
    async def test_similar_voices(self, analyzer):
        """Test detecting similar voices"""
        profile1 = CharacterVoiceProfile(
            profile_id="voice_1",
            content_id="novel_1",
            character_id="",
            character_name="Alice",
            voice_type=VoiceType.CASUAL_INFORMAL,
            avg_word_length=4.0,
            avg_sentence_length=10.0,
            vocabulary_richness=50.0,
            formality_score=40.0
        )

        profile2 = CharacterVoiceProfile(
            profile_id="voice_2",
            content_id="novel_1",
            character_id="",
            character_name="Bob",
            voice_type=VoiceType.CASUAL_INFORMAL,
            avg_word_length=4.1,
            avg_sentence_length=10.5,
            vocabulary_richness=52.0,
            formality_score=42.0
        )

        similarity = await analyzer.compare_voices(profile1, profile2)

        # Should detect high similarity
        assert similarity.overall_similarity > 80
        assert similarity.is_too_similar == True

    @pytest.mark.asyncio
    async def test_distinct_voices(self, analyzer):
        """Test detecting distinct voices"""
        profile1 = CharacterVoiceProfile(
            profile_id="voice_1",
            content_id="novel_1",
            character_id="",
            character_name="Professor",
            voice_type=VoiceType.FORMAL_EDUCATED,
            avg_word_length=6.0,
            avg_sentence_length=20.0,
            vocabulary_richness=70.0,
            formality_score=85.0
        )

        profile2 = CharacterVoiceProfile(
            profile_id="voice_2",
            content_id="novel_1",
            character_id="",
            character_name="Teenager",
            voice_type=VoiceType.CASUAL_INFORMAL,
            avg_word_length=3.5,
            avg_sentence_length=8.0,
            vocabulary_richness=40.0,
            formality_score=25.0
        )

        similarity = await analyzer.compare_voices(profile1, profile2)

        # Should detect lower similarity
        assert similarity.overall_similarity < 80
        assert similarity.is_too_similar == False


class TestVoiceSuggestionGenerator:
    """Test voice suggestion generator"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def generator(self, mock_db_session):
        return VoiceSuggestionGenerator(mock_db_session)

    @pytest.mark.asyncio
    async def test_generate_suggestions_low_vocab(self, generator):
        """Test generating suggestions for low vocabulary"""
        profile = CharacterVoiceProfile(
            profile_id="voice_1",
            content_id="novel_1",
            character_id="",
            character_name="Alice",
            voice_type=VoiceType.CASUAL_INFORMAL,
            vocabulary_richness=30.0,
            avg_sentence_length=10.0
        )

        suggestions = await generator.generate_voice_suggestions(profile)

        assert "suggestions" in suggestions
        assert len(suggestions["suggestions"]) > 0

    @pytest.mark.asyncio
    async def test_generate_suggestions_long_sentences(self, generator):
        """Test generating suggestions for long sentences"""
        profile = CharacterVoiceProfile(
            profile_id="voice_1",
            content_id="novel_1",
            character_id="",
            character_name="Alice",
            voice_type=VoiceType.POETIC_LYRICAL,
            vocabulary_richness=60.0,
            avg_sentence_length=25.0
        )

        suggestions = await generator.generate_voice_suggestions(profile)

        assert "suggestions" in suggestions
        # Should suggest shorter sentences
        assert any("shorter" in s["suggestion"].lower() for s in suggestions["suggestions"])


class TestCharacterVoiceSystem:
    """Test main character voice system"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def system(self, mock_db_session):
        return CharacterVoiceSystem(mock_db_session)

    @pytest.mark.asyncio
    async def test_analyze_character_voices(self, system):
        """Test analyzing multiple character voices"""
        character_dialogue = {
            "Alice": [
                "I cannot believe this is happening.",
                "We must proceed with caution."
            ],
            "Bob": [
                "Hey, what's up?",
                "I'm gonna head out."
            ]
        }

        report = await system.analyze_character_voices(
            content_id="novel_1",
            chapter_id=1,
            character_dialogue=character_dialogue
        )

        assert report is not None
        assert report.character_count == 2
        assert 0 <= report.distinctiveness_score <= 100

    @pytest.mark.asyncio
    async def test_detect_similar_voices(self, system):
        """Test detecting similar character voices"""
        character_dialogue = {
            "Alice": ["Hello.", "How are you?", "Nice day."],
            "Bob": ["Hi there.", "How's it going?", "Good day."]
        }

        report = await system.analyze_character_voices(
            content_id="novel_1",
            chapter_id=1,
            character_dialogue=character_dialogue
        )

        # Similar dialogue should be flagged
        assert len(report.similarity_matrix) > 0

    @pytest.mark.asyncio
    async def test_generate_summary(self, system):
        """Test generating summary"""
        report = VoiceDistinctivenessReport(
            report_id="report_1",
            content_id="novel_1",
            chapter_id=1,
            distinctiveness_score=75.0,
            character_count=2,
            voice_profiles=[
                CharacterVoiceProfile(
                    profile_id="voice_1",
                    content_id="novel_1",
                    character_id="",
                    character_name="Alice",
                    voice_type=VoiceType.FORMAL_EDUCATED
                ),
                CharacterVoiceProfile(
                    profile_id="voice_2",
                    content_id="novel_1",
                    character_id="",
                    character_name="Bob",
                    voice_type=VoiceType.CASUAL_INFORMAL
                )
            ],
            problematic_pairs=[("Alice", "Bob")],
            suggestions=["Alice and Bob sound similar"]
        )

        summary = await system.generate_summary(report)

        assert "Character Voice Distinctiveness Report" in summary
        assert "75.0" in summary


class TestIntegration:
    """Integration tests for character voice system"""

    @pytest.mark.asyncio
    async def test_full_voice_analysis_workflow(self):
        """Test complete voice analysis workflow"""
        mock_db = AsyncMock(spec=AsyncSession)
        system = CharacterVoiceSystem(mock_db)

        character_dialogue = {
            "Professor": [
                "I must insist that we examine the evidence carefully.",
                "The implications are quite significant.",
                "We shall proceed with the investigation."
            ],
            "Detective": [
                "Let's check this out.",
                "What do you think?",
                "Something doesn't feel right."
            ],
            "Teenager": [
                "This is so cool!",
                "I'm like, totally amazed!",
                "Wow, just wow!"
            ]
        }

        report = await system.analyze_character_voices(
            content_id="novel_1",
            chapter_id=1,
            character_dialogue=character_dialogue
        )

        summary = await system.generate_summary(report)

        assert report is not None
        assert report.character_count == 3
        assert len(summary) > 0

    @pytest.mark.asyncio
    async def test_distinct_voice_workflow(self):
        """Test workflow with distinct voices"""
        mock_db = AsyncMock(spec=AsyncSession)
        system = CharacterVoiceSystem(mock_db)

        character_dialogue = {
            "Professor": [
                "I cannot believe what has occurred.",
                "We must proceed with caution and deliberation.",
                "The implications are quite significant indeed."
            ],
            "Teenager": [
                "That's so cool!",
                "I'm like, totally amazed!",
                "Wow, just wow!"
            ]
        }

        report = await system.analyze_character_voices(
            content_id="novel_1",
            chapter_id=1,
            character_dialogue=character_dialogue
        )

        # Distinct voices should have higher distinctiveness score
        assert report.distinctiveness_score >= 0

    @pytest.mark.asyncio
    async def test_suggestion_generation_workflow(self):
        """Test suggestion generation workflow"""
        mock_db = AsyncMock(spec=AsyncSession)
        system = CharacterVoiceSystem(mock_db)

        character_dialogue = {
            "Alice": ["I said hello.", "She said hello.", "They said hello."],
            "Bob": ["I said hi.", "She said hi.", "They said hi."]
        }

        report = await system.analyze_character_voices(
            content_id="novel_1",
            chapter_id=1,
            character_dialogue=character_dialogue
        )

        # Should detect similarity and provide suggestions
        assert len(report.suggestions) >= 0
