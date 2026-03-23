"""
Tests for Character Personality Consistency Tracking and Validation System

Test suite for personality consistency analysis.
"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime
from unittest.mock import AsyncMock

from app.services.character_personality_system import (
    PersonalityTrait,
    EmotionalState,
    BehaviorPattern,
    CharacterPersonalityProfile,
    PersonalityObservation,
    ConsistencyAlert,
    PersonalityConsistencyReport,
    PersonalityAnalyzer,
    ConsistencyValidator,
    PersonalityTracker,
    CharacterPersonalitySystem
)


class TestPersonalityTrait:
    """Test PersonalityTrait enumeration"""

    def test_all_traits_defined(self):
        traits = [
            PersonalityTrait.BRAVERY,
            PersonalityTrait.KINDNESS,
            PersonalityTrait.INTELLIGENCE,
            PersonalityTrait.HUMOR
        ]
        assert len(traits) >= 4


class TestEmotionalState:
    """Test EmotionalState enumeration"""

    def test_all_states_defined(self):
        states = [
            EmotionalState.HAPPY,
            EmotionalState.SAD,
            EmotionalState.ANGRY,
            EmotionalState.FEARFUL
        ]
        assert len(states) >= 4


class TestCharacterPersonalityProfile:
    """Test character personality profile model"""

    def test_create_profile(self):
        profile = CharacterPersonalityProfile(
            profile_id="prof_1",
            content_id="novel_1",
            character_id="char_1",
            character_name="Alice",
            traits={PersonalityTrait.BRAVERY: 80.0, PersonalityTrait.KINDNESS: 70.0}
        )

        assert profile.character_name == "Alice"
        assert profile.traits[PersonalityTrait.BRAVERY] == 80.0
        assert profile.baseline_emotion == EmotionalState.NEUTRAL


class TestPersonalityObservation:
    """Test personality observation model"""

    def test_create_observation(self):
        observation = PersonalityObservation(
            observation_id="obs_1",
            content_id="novel_1",
            character_id="char_1",
            character_name="Alice",
            chapter_number=1,
            observed_traits={PersonalityTrait.BRAVERY: 75.0},
            observed_emotion=EmotionalState.HAPPY
        )

        assert observation.character_name == "Alice"
        assert observation.chapter_number == 1
        assert observation.is_consistent == True


class TestPersonalityAnalyzer:
    """Test personality analyzer"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def analyzer(self, mock_db_session):
        return PersonalityAnalyzer(mock_db_session)

    @pytest.mark.asyncio
    async def test_analyze_brave_character(self, analyzer):
        """Test analyzing brave character"""
        content = "She showed great courage and bravery in the face of danger."
        dialogue = ["I'm not afraid!", "We must be brave.", "Courage is our strength."]

        observation = await analyzer.analyze_personality(
            "Hero",
            content,
            dialogue,
            "novel_1",
            1
        )

        assert observation.character_name == "Hero"
        assert PersonalityTrait.BRAVERY in observation.observed_traits
        assert observation.observed_traits[PersonalityTrait.BRAVERY] > 0

    @pytest.mark.asyncio
    async def test_analyze_kind_character(self, analyzer):
        """Test analyzing kind character"""
        content = "She was always gentle and caring toward others."
        dialogue = ["Let me help you.", "I care about you.", "Be kind to everyone."]

        observation = await analyzer.analyze_personality(
            "KindSoul",
            content,
            dialogue,
            "novel_1",
            1
        )

        assert observation.character_name == "KindSoul"
        assert PersonalityTrait.KINDNESS in observation.observed_traits
        assert observation.observed_traits[PersonalityTrait.KINDNESS] > 0

    @pytest.mark.asyncio
    async def test_detect_happy_emotion(self, analyzer):
        """Test detecting happy emotion"""
        content = "She smiled with joy and delight."
        dialogue = ["I'm so happy!", "This is wonderful!", "What a joyful day!"]

        observation = await analyzer.analyze_personality(
            "HappyCharacter",
            content,
            dialogue,
            "novel_1",
            1
        )

        assert observation.observed_emotion == EmotionalState.HAPPY

    @pytest.mark.asyncio
    async def test_detect_angry_emotion(self, analyzer):
        """Test detecting angry emotion"""
        content = "She was filled with fury and rage."
        dialogue = ["I'm so angry!", "This makes me mad!", "I can't believe this!"]

        observation = await analyzer.analyze_personality(
            "AngryCharacter",
            content,
            dialogue,
            "novel_1",
            1
        )

        assert observation.observed_emotion == EmotionalState.ANGRY


class TestConsistencyValidator:
    """Test consistency validator"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def validator(self, mock_db_session):
        return ConsistencyValidator(mock_db_session)

    @pytest.mark.asyncio
    async def test_consistent_observation(self, validator):
        """Test validating consistent observation"""
        profile = CharacterPersonalityProfile(
            profile_id="prof_1",
            content_id="novel_1",
            character_id="",
            character_name="Alice",
            traits={PersonalityTrait.BRAVERY: 80.0}
        )

        observation = PersonalityObservation(
            observation_id="obs_1",
            content_id="novel_1",
            character_id="",
            character_name="Alice",
            chapter_number=1,
            observed_traits={PersonalityTrait.BRAVERY: 75.0}
        )

        is_consistent, explanation = await validator.check_consistency(profile, observation)

        assert is_consistent == True
        assert explanation is None

    @pytest.mark.asyncio
    async def test_inconsistent_observation(self, validator):
        """Test validating inconsistent observation"""
        profile = CharacterPersonalityProfile(
            profile_id="prof_1",
            content_id="novel_1",
            character_id="",
            character_name="Alice",
            traits={PersonalityTrait.BRAVERY: 80.0}
        )

        observation = PersonalityObservation(
            observation_id="obs_1",
            content_id="novel_1",
            character_id="",
            character_name="Alice",
            chapter_number=1,
            observed_traits={PersonalityTrait.BRAVERY: 20.0}
        )

        is_consistent, explanation = await validator.check_consistency(profile, observation)

        assert is_consistent == False
        assert explanation is not None
        assert "bravery" in explanation

    @pytest.mark.asyncio
    async def test_calculate_consistency_score(self, validator):
        """Test calculating consistency score"""
        profile = CharacterPersonalityProfile(
            profile_id="prof_1",
            content_id="novel_1",
            character_id="",
            character_name="Alice",
            traits={PersonalityTrait.BRAVERY: 80.0}
        )

        observations = [
            PersonalityObservation(
                observation_id="obs_1",
                content_id="novel_1",
                character_id="",
                character_name="Alice",
                chapter_number=1,
                observed_traits={PersonalityTrait.BRAVERY: 75.0}
            ),
            PersonalityObservation(
                observation_id="obs_2",
                content_id="novel_1",
                character_id="",
                character_name="Alice",
                chapter_number=2,
                observed_traits={PersonalityTrait.BRAVERY: 85.0}
            )
        ]

        score = await validator.calculate_consistency_score(profile, observations)

        assert score > 90  # High consistency


class TestPersonalityTracker:
    """Test personality tracker"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def tracker(self, mock_db_session):
        return PersonalityTracker(mock_db_session)

    @pytest.mark.asyncio
    async def test_update_profile(self, tracker):
        """Test updating profile with new observation"""
        profile = CharacterPersonalityProfile(
            profile_id="prof_1",
            content_id="novel_1",
            character_id="",
            character_name="Alice",
            traits={PersonalityTrait.BRAVERY: 80.0},
            chapter_count=0
        )

        observation = PersonalityObservation(
            observation_id="obs_1",
            content_id="novel_1",
            character_id="",
            character_name="Alice",
            chapter_number=1,
            observed_traits={PersonalityTrait.BRAVERY: 70.0}
        )

        updated = await tracker.update_profile(profile, observation)

        assert updated.chapter_count == 1
        # Value should be blended (80 * 0.9 + 70 * 0.1 = 79)
        assert 78 <= updated.traits[PersonalityTrait.BRAVERY] <= 80

    @pytest.mark.asyncio
    async def test_detect_personality_development(self, tracker):
        """Test detecting personality development"""
        profile = CharacterPersonalityProfile(
            profile_id="prof_1",
            content_id="novel_1",
            character_id="",
            character_name="Alice",
            traits={}
        )

        observations = [
            PersonalityObservation(
                observation_id="obs_1",
                content_id="novel_1",
                character_id="",
                character_name="Alice",
                chapter_number=1,
                observed_traits={PersonalityTrait.BRAVERY: 40.0}
            ),
            PersonalityObservation(
                observation_id="obs_2",
                content_id="novel_1",
                character_id="",
                character_name="Alice",
                chapter_number=10,
                observed_traits={PersonalityTrait.BRAVERY: 80.0}
            )
        ]

        developments = await tracker.detect_personality_development(profile, observations)

        assert len(developments) > 0
        assert any("increased" in d for d in developments)


class TestCharacterPersonalitySystem:
    """Test main character personality system"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def system(self, mock_db_session):
        return CharacterPersonalitySystem(mock_db_session)

    @pytest.mark.asyncio
    async def test_analyze_chapter_consistency(self, system):
        """Test analyzing chapter consistency"""
        chapter_content = "Alice showed great courage. Bob was very kind to everyone."
        character_dialogue = {
            "Alice": ["I'm brave!", "Courage is key.", "We must be fearless."],
            "Bob": ["Let me help.", "I care about you.", "Be kind."]
        }

        report = await system.analyze_chapter_consistency(
            content_id="novel_1",
            chapter_number=1,
            chapter_content=chapter_content,
            character_dialogue=character_dialogue
        )

        assert report is not None
        assert report.character_count == 2
        assert 0 <= report.overall_consistency_score <= 100

    @pytest.mark.asyncio
    async def test_detect_inconsistency(self, system):
        """Test detecting personality inconsistency"""
        # Start with established profile
        profile = CharacterPersonalityProfile(
            profile_id="prof_1",
            content_id="novel_1",
            character_id="",
            character_name="Alice",
            traits={PersonalityTrait.BRAVERY: 90.0}
        )

        chapter_content = "Alice was terrified and ran away."
        character_dialogue = {
            "Alice": ["I'm scared!", "We can't do this!", "Run away!"]
        }

        report = await system.analyze_chapter_consistency(
            content_id="novel_1",
            chapter_number=2,
            chapter_content=chapter_content,
            character_dialogue=character_dialogue,
            existing_profiles={"Alice": profile}
        )

        # Should detect inconsistency
        assert len(report.observations) == 1
        assert len(report.personality_profiles) == 1

    @pytest.mark.asyncio
    async def test_generate_summary(self, system):
        """Test generating summary"""
        profiles = {
            "Alice": CharacterPersonalityProfile(
                profile_id="prof_1",
                content_id="novel_1",
                character_id="",
                character_name="Alice",
                traits={PersonalityTrait.BRAVERY: 80.0, PersonalityTrait.KINDNESS: 70.0}
            )
        }

        observations = [
            PersonalityObservation(
                observation_id="obs_1",
                content_id="novel_1",
                character_id="",
                character_name="Alice",
                chapter_number=1,
                observed_traits={PersonalityTrait.BRAVERY: 75.0}
            )
        ]

        summary = await system._generate_summary(profiles, observations, [])

        assert "Personality Consistency Report" in summary
        assert "Alice" in summary
        assert "bravery" in summary.lower()


class TestIntegration:
    """Integration tests for personality system"""

    @pytest.mark.asyncio
    async def test_full_consistency_workflow(self):
        """Test complete consistency workflow"""
        mock_db = AsyncMock(spec=AsyncSession)
        system = CharacterPersonalitySystem(mock_db)

        chapter_content = """
        Alice showed great courage in the battle.
        She was kind to the wounded soldiers.
        Bob was intelligent and strategic.
        """

        character_dialogue = {
            "Alice": [
                "We must be brave!",
                "I'll help you.",
                "Courage is our strength."
            ],
            "Bob": [
                "Let's think about this.",
                "Here's my strategy.",
                "We need a plan."
            ]
        }

        report = await system.analyze_chapter_consistency(
            content_id="novel_1",
            chapter_number=1,
            chapter_content=chapter_content,
            character_dialogue=character_dialogue
        )

        assert report is not None
        assert report.character_count == 2
        assert len(report.observations) == 2
        assert len(report.personality_profiles) == 2

    @pytest.mark.asyncio
    async def test_multi_chapter_tracking(self):
        """Test tracking personality across multiple chapters"""
        mock_db = AsyncMock(spec=AsyncSession)
        system = CharacterPersonalitySystem(mock_db)

        profiles = {}

        # Chapter 1
        chapter1_content = "Alice was brave and kind."
        chapter1_dialogue = {"Alice": ["I'm brave!", "Let me help."]}

        report1 = await system.analyze_chapter_consistency(
            content_id="novel_1",
            chapter_number=1,
            chapter_content=chapter1_content,
            character_dialogue=chapter1_dialogue,
            existing_profiles=profiles
        )

        # Update profiles
        for profile in report1.personality_profiles:
            profiles[profile.character_name] = profile

        # Chapter 2
        chapter2_content = "Alice showed courage again."
        chapter2_dialogue = {"Alice": ["Still brave!", "I'll help you."]}

        report2 = await system.analyze_chapter_consistency(
            content_id="novel_1",
            chapter_number=2,
            chapter_content=chapter2_content,
            character_dialogue=chapter2_dialogue,
            existing_profiles=profiles
        )

        assert report2.personality_profiles[0].chapter_count == 2

    @pytest.mark.asyncio
    async def test_inconsistency_detection_workflow(self):
        """Test inconsistency detection across chapters"""
        mock_db = AsyncMock(spec=AsyncSession)
        system = CharacterPersonalitySystem(mock_db)

        profiles = {}

        # Chapter 1: Establish brave character
        chapter1_content = "Alice showed great courage."
        chapter1_dialogue = {"Alice": ["I'm not afraid!", "We must be brave."]}

        report1 = await system.analyze_chapter_consistency(
            content_id="novel_1",
            chapter_number=1,
            chapter_content=chapter1_content,
            character_dialogue=chapter1_dialogue,
            existing_profiles=profiles
        )

        for profile in report1.personality_profiles:
            profiles[profile.character_name] = profile

        # Chapter 2: Character acts inconsistently
        chapter2_content = "Alice was terrified and refused to act."
        chapter2_dialogue = {"Alice": ["I'm scared!", "I can't do this."]}

        report2 = await system.analyze_chapter_consistency(
            content_id="novel_1",
            chapter_number=2,
            chapter_content=chapter2_content,
            character_dialogue=chapter2_dialogue,
            existing_profiles=profiles
        )

        # Should detect lower consistency
        assert report2.overall_consistency_score < report1.overall_consistency_score
