"""
Tests for Character Psychology and Motivation System
"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime
from unittest.mock import AsyncMock

from app.services.character_psychology_system import (
    PersonalityTrait,
    MotivationType,
    EmotionCategory,
    CharacterProfile,
    EmotionalState,
    CharacterRelationship,
    CharacterArc,
    CharacterPsychologySystem
)


class TestPersonalityTrait:
    def test_all_traits(self):
        traits = [
            PersonalityTrait.OPENNESS,
            PersonalityTrait.CONSCIENTIOUSNESS,
            PersonalityTrait.EXTRAVERSION,
            PersonalityTrait.AGREEABLENESS,
            PersonalityTrait.NEUROTICISM
        ]
        assert len(traits) == 5


class TestMotivationType:
    def test_all_types(self):
        types = [
            MotivationType.ACHIEVEMENT,
            MotivationType.AFFILIATION,
            MotivationType.POWER,
            MotivationType.SECURITY,
            MotivationType.FREEDOM
        ]
        assert len(types) >= 5


class TestCharacterProfile:
    def test_create_profile(self):
        profile = CharacterProfile(
            profile_id="profile_1",
            character_id="char_1",
            novel_id="novel_1",
            name="Hero"
        )
        assert profile.name == "Hero"
        assert profile.primary_motivation == MotivationType.ACHIEVEMENT


class TestEmotionalState:
    def test_create_emotional_state(self):
        state = EmotionalState(
            state_id="state_1",
            character_id="char_1",
            chapter_number=1,
            primary_emotion=EmotionCategory.JOY,
            intensity=0.8
        )
        assert state.primary_emotion == EmotionCategory.JOY
        assert state.intensity == 0.8


class TestCharacterRelationship:
    def test_create_relationship(self):
        relationship = CharacterRelationship(
            relationship_id="rel_1",
            character1_id="char_1",
            character2_id="char_2",
            relationship_type="ally"
        )
        assert relationship.relationship_type == "ally"


class TestCharacterArc:
    def test_create_arc(self):
        arc = CharacterArc(
            arc_id="arc_1",
            character_id="char_1",
            novel_id="novel_1",
            arc_type="hero_journey",
            starting_state="Ordinary farm boy"
        )
        assert arc.arc_type == "hero_journey"
        assert arc.starting_state == "Ordinary farm boy"


class TestCharacterPsychologySystem:
    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def system(self, mock_db_session):
        return CharacterPsychologySystem(mock_db_session)

    @pytest.mark.asyncio
    async def test_create_profile(self, system):
        profile = await system.create_profile(
            novel_id="novel_1",
            character_id="char_1",
            name="Protagonist"
        )
        assert profile.name == "Protagonist"

    @pytest.mark.asyncio
    async def test_track_emotion(self, system):
        state = await system.track_emotion(
            character_id="char_1",
            chapter_number=1,
            emotion=EmotionCategory.FEAR,
            intensity=0.7,
            context="Facing villain"
        )
        assert state.primary_emotion == EmotionCategory.FEAR

    @pytest.mark.asyncio
    async def test_analyze_relationship(self, system):
        relationship = await system.analyze_relationship(
            character1_id="char_1",
            character2_id="char_2",
            relationship_type="romantic"
        )
        assert relationship.relationship_type == "romantic"

    @pytest.mark.asyncio
    async def test_define_arc(self, system):
        arc = await system.define_arc(
            novel_id="novel_1",
            character_id="char_1",
            arc_type="redemption",
            starting_state="Flawed hero"
        )
        assert arc.arc_type == "redemption"

    @pytest.mark.asyncio
    async def test_check_psychological_consistency(self, system):
        result = await system.check_psychological_consistency(
            character_id="char_1",
            chapter_number=5,
            action="Sacrifices for friend",
            emotion=EmotionCategory.JOY  # Changed from LOVE to JOY
        )
        assert "consistent" in result
        assert isinstance(result["consistent"], bool)
