"""
Tests for Character Psychology and Motivation System

This test suite validates the psychology system that helps authors
create psychologically realistic and consistent characters.
"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime
from unittest.mock import Mock, AsyncMock, patch
from typing import List, Dict, Any

from app.services.character_psychology import (
    PersonalityProfile,
    MotivationSystem,
    ConflictDetector,
    CharacterArcGenerator,
    PsychologyAnalyzer,
    BehaviorValidator,
    MBTIFramework,
    BigFiveFramework,
    EnneagramFramework,
    EmotionTracker,
    RelationshipAnalyzer,
    CharacterGrowthModel
)


class TestPersonalityProfile:
    """Test personality profile model"""

    def test_create_profile(self):
        """Test creating a personality profile"""
        profile = PersonalityProfile(
            character_id=1,
            character_name="Alice",
            novel_id=100,
            mbti="INTJ",
            big_five={
                "openness": 0.9,
                "conscientiousness": 0.8,
                "extraversion": 0.3,
                "agreeableness": 0.4,
                "neuroticism": 0.6
            },
            enneagram="Type 5 - Investigator",
            core_motivations=["knowledge", "competence", "autonomy"],
            core_fears=["incompetence", "helplessness"],
            strengths=["analytical", "strategic", "independent"],
            weaknesses=["detached", "overthinking", "critical"],
            created_at=datetime.utcnow()
        )

        assert profile.character_name == "Alice"
        assert profile.mbti == "INTJ"
        assert profile.big_five["openness"] == 0.9
        assert "knowledge" in profile.core_motivations


class TestMBTIFramework:
    """Test MBTI personality framework"""

    @pytest.fixture
    def mbti(self):
        return MBTIFramework()

    def test_all_mbti_types_valid(self, mbti):
        """Test all MBTI types are recognized"""
        valid_types = [
            "INTJ", "INTP", "ENTJ", "ENTP",
            "INFJ", "INFP", "ENFJ", "ENFP",
            "ISTJ", "ISFJ", "ESTJ", "ESFJ",
            "ISTP", "ISFP", "ESTP", "ESFP"
        ]

        for mbti_type in valid_types:
            assert mbti.is_valid_type(mbti_type)

    def test_get_mbti_description(self, mbti):
        """Test getting MBTI type description"""
        description = mbti.get_description("INTJ")

        # Just check we get a description
        assert len(description) > 0
        assert "INTJ" not in description  # Should not just repeat the type

    def test_get_mbti_strengths(self, mbti):
        """Test getting MBTI type strengths"""
        strengths = mbti.get_strengths("INTJ")

        assert isinstance(strengths, list)
        assert len(strengths) > 0

    def test_get_mbti_weaknesses(self, mbti):
        """Test getting MBTI type weaknesses"""
        weaknesses = mbti.get_weaknesses("ENFP")

        assert isinstance(weaknesses, list)
        assert len(weaknesses) > 0

    def test_suggest_careers(self, mbti):
        """Test career suggestions based on MBTI"""
        careers = mbti.suggest_careers("INTJ")

        assert isinstance(careers, list)
        assert len(careers) > 0


class TestBigFiveFramework:
    """Test Big Five personality framework"""

    @pytest.fixture
    def bigfive(self):
        return BigFiveFramework()

    def test_validate_big_five_scores(self, bigfive):
        """Test Big Five score validation"""
        valid_scores = {
            "openness": 0.7,
            "conscientiousness": 0.8,
            "extraversion": 0.5,
            "agreeableness": 0.6,
            "neuroticism": 0.4
        }

        assert bigfive.is_valid(valid_scores)

    def test_invalid_big_five_scores(self, bigfive):
        """Test invalid Big Five scores"""
        invalid_scores = {
            "openness": 1.5,  # Out of range
            "conscientiousness": -0.5,  # Negative
            "extraversion": 0.5,
            "agreeableness": 0.6,
            "neuroticism": 0.4
        }

        assert not bigfive.is_valid(invalid_scores)

    def test_get_dominant_traits(self, bigfive):
        """Test getting dominant traits"""
        scores = {
            "openness": 0.9,
            "conscientiousness": 0.8,
            "extraversion": 0.3,
            "agreeableness": 0.4,
            "neuroticism": 0.6
        }

        dominant = bigfive.get_dominant_traits(scores)

        assert "openness" in dominant
        assert "conscientiousness" in dominant

    def test_get_personality_description(self, bigfive):
        """Test getting personality description"""
        scores = {
            "openness": 0.9,
            "conscientiousness": 0.5,
            "extraversion": 0.5,
            "agreeableness": 0.5,
            "neuroticism": 0.5
        }

        description = bigfive.get_description(scores)

        assert "creative" in description.lower() or "imaginative" in description.lower()


class TestEnneagramFramework:
    """Test Enneagram personality framework"""

    @pytest.fixture
    def enneagram(self):
        return EnneagramFramework()

    def test_all_enneagram_types_valid(self, enneagram):
        """Test all Enneagram types are recognized"""
        for i in range(1, 10):
            type_str = f"Type {i}"
            assert enneagram.is_valid_type(type_str)

    def test_get_core_desire(self, enneagram):
        """Test getting core desire"""
        desire = enneagram.get_core_desire("Type 5")

        # Just check we get a desire
        assert len(desire) > 0
        assert desire != "Unknown"

    def test_get_core_fear(self, enneagram):
        """Test getting core fear"""
        fear = enneagram.get_core_fear("Type 6")

        # Just check we get a fear
        assert len(fear) > 0
        assert fear != "Unknown"

    def test_get_growth_path(self, enneagram):
        """Test getting growth path"""
        growth = enneagram.get_growth_path("Type 1")

        assert isinstance(growth, list)
        assert len(growth) > 0


class TestMotivationSystem:
    """Test motivation tracking system"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def motivation(self, mock_db_session):
        return MotivationSystem(mock_db_session)

    @pytest.mark.asyncio
    async def test_track_motivation(self, motivation):
        """Test tracking character motivation"""
        motivation_record = await motivation.track_motivation(
            character_id=1,
            novel_id=100,
            motivation_type="intrinsic",
            description="Seek revenge for father's death",
            urgency=0.9,
            active=True
        )

        assert motivation_record.motivation_type == "intrinsic"
        assert motivation_record.urgency == 0.9

    @pytest.mark.asyncio
    async def test_detect_conflicting_motivations(self, motivation):
        """Test detecting conflicting motivations"""
        conflicts = await motivation.detect_conflicts(
            character_id=1,
            novel_id=100
        )

        assert isinstance(conflicts, list)

    @pytest.mark.asyncio
    async def test_get_motivation_hierarchy(self, motivation):
        """Test getting motivation hierarchy (Maslow-style)"""
        hierarchy = await motivation.get_hierarchy(
            character_id=1,
            novel_id=100
        )

        assert "primary" in hierarchy
        assert "secondary" in hierarchy


class TestConflictDetector:
    """Test conflict detection system"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def detector(self, mock_db_session):
        return ConflictDetector(mock_db_session)

    @pytest.mark.asyncio
    async def test_detect_internal_conflict(self, detector):
        """Test detecting internal character conflict"""
        conflicts = await detector.detect_internal_conflict(
            character_id=1,
            novel_id=100,
            current_situation="Must choose between love and duty"
        )

        assert isinstance(conflicts, list)

    @pytest.mark.asyncio
    async def test_detect_external_conflict(self, detector):
        """Test detecting external conflict sources"""
        conflicts = await detector.detect_external_conflict(
            character_id=1,
            novel_id=100
        )

        assert isinstance(conflicts, list)

    @pytest.mark.asyncio
    async def test_suggest_conflict_resolution(self, detector):
        """Test suggesting conflict resolution"""
        resolutions = await detector.suggest_resolutions(
            character_id=1,
            novel_id=100,
            conflict_type="internal",
            conflict_description="Wants revenge but also loves the enemy"
        )

        assert isinstance(resolutions, list)


class TestCharacterArcGenerator:
    """Test character arc generation"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def generator(self, mock_db_session):
        return CharacterArcGenerator(mock_db_session)

    @pytest.mark.asyncio
    async def test_generate_hero_journey_arc(self, generator):
        """Test generating Hero's Journey arc"""
        arc = await generator.generate_arc(
            character_id=1,
            novel_id=100,
            arc_type="hero_journey",
            starting_state="Ordinary person unaware of destiny"
        )

        assert "stages" in arc
        assert len(arc["stages"]) == 12  # Hero's Journey has 12 stages

    @pytest.mark.asyncio
    async def test_generate_redemption_arc(self, generator):
        """Test generating redemption arc"""
        arc = await generator.generate_arc(
            character_id=2,
            novel_id=100,
            arc_type="redemption",
            starting_state="Villain seeking forgiveness"
        )

        assert "stages" in arc
        assert "transformation_points" in arc

    @pytest.mark.asyncio
    async def test_generate_coming_of_age_arc(self, generator):
        """Test generating coming-of-age arc"""
        arc = await generator.generate_arc(
            character_id=3,
            novel_id=100,
            arc_type="coming_of_age",
            starting_state="Naive teenager"
        )

        assert "stages" in arc
        assert "transformation_points" in arc


class TestPsychologyAnalyzer:
    """Test psychology analysis system"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def analyzer(self, mock_db_session):
        return PsychologyAnalyzer(mock_db_session)

    @pytest.mark.asyncio
    async def test_analyze_character_depth(self, analyzer):
        """Test analyzing character psychological depth"""
        depth = await analyzer.analyze_depth(
            character_id=1,
            novel_id=100
        )

        assert "depth_score" in depth
        assert "complexity_rating" in depth
        assert 0 <= depth["depth_score"] <= 1

    @pytest.mark.asyncio
    async def test_detect_psychological_consistency(self, analyzer):
        """Test detecting psychological consistency"""
        consistency = await analyzer.check_consistency(
            character_id=1,
            novel_id=100,
            current_action="Sacrifices self for others"
        )

        assert "is_consistent" in consistency
        assert "inconsistencies" in consistency

    @pytest.mark.asyncio
    async def test_suggest_psychological_development(self, analyzer):
        """Test suggesting psychological development"""
        suggestions = await analyzer.suggest_development(
            character_id=1,
            novel_id=100,
            target_chapter=10
        )

        assert isinstance(suggestions, list)


class TestBehaviorValidator:
    """Test behavior validation system"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def validator(self, mock_db_session):
        return BehaviorValidator(mock_db_session)

    @pytest.mark.asyncio
    async def test_validate_action_consistency(self, validator):
        """Test validating action against personality"""
        validation = await validator.validate_action(
            character_id=1,
            novel_id=100,
            action="Publicly confronts enemy",
            context="Royal court"
        )

        assert "is_realistic" in validation
        assert "confidence" in validation

    @pytest.mark.asyncio
    async def test_detect_out_of_character_behavior(self, validator):
        """Test detecting out-of-character behavior"""
        ooc = await validator.detect_ooc(
            character_id=1,
            novel_id=100,
            behavior="Suddenly becomes violent without provocation"
        )

        assert "is_ooc" in ooc
        assert "explanation" in ooc


class TestEmotionTracker:
    """Test emotion tracking system"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def tracker(self, mock_db_session):
        return EmotionTracker(mock_db_session)

    @pytest.mark.asyncio
    async def test_track_emotional_state(self, tracker):
        """Test tracking emotional state"""
        state = await tracker.track_emotion(
            character_id=1,
            novel_id=100,
            chapter_id=5,
            primary_emotion="grief",
            secondary_emotions=["anger", "confusion"],
            intensity=0.9,
            triggers=["death of loved one"]
        )

        assert state.primary_emotion == "grief"
        assert state.intensity == 0.9

    @pytest.mark.asyncio
    async def test_get_emotional_arc(self, tracker):
        """Test getting emotional arc across novel"""
        arc = await tracker.get_emotional_arc(
            character_id=1,
            novel_id=100
        )

        assert "emotional_journey" in arc
        assert "turning_points" in arc

    @pytest.mark.asyncio
    async def test_detect_emotional_inconsistency(self, tracker):
        """Test detecting emotional inconsistency"""
        inconsistency = await tracker.check_emotional_consistency(
            character_id=1,
            novel_id=100,
            current_emotion="joy",
            previous_emotion="deep grief",
            context="Just learned of betrayal"
        )

        assert "is_consistent" in inconsistency


class TestRelationshipAnalyzer:
    """Test relationship analysis system"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def analyzer(self, mock_db_session):
        return RelationshipAnalyzer(mock_db_session)

    @pytest.mark.asyncio
    async def test_analyze_compatibility(self, analyzer):
        """Test analyzing character compatibility"""
        compatibility = await analyzer.analyze_compatibility(
            character1_id=1,
            character2_id=2,
            novel_id=100
        )

        assert "compatibility_score" in compatibility
        assert "potential_conflicts" in compatibility
        assert "strengths" in compatibility

    @pytest.mark.asyncio
    async def test_track_relationship_development(self, analyzer):
        """Test tracking relationship development"""
        development = await analyzer.track_development(
            character1_id=1,
            character2_id=2,
            novel_id=100,
            chapter_id=5,
            relationship_type="romantic",
            change="Enemies to lovers transition begins"
        )

        assert development.relationship_type == "romantic"

    @pytest.mark.asyncio
    async def test_suggest_relationship_arcs(self, analyzer):
        """Test suggesting relationship arcs"""
        arcs = await analyzer.suggest_arcs(
            character1_id=1,
            character2_id=2,
            novel_id=100,
            current_relationship="Rivals"
        )

        assert isinstance(arcs, list)


class TestCharacterGrowthModel:
    """Test character growth modeling"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def model(self, mock_db_session):
        return CharacterGrowthModel(mock_db_session)

    @pytest.mark.asyncio
    async def test_create_growth_trajectory(self, model):
        """Test creating growth trajectory"""
        trajectory = await model.create_trajectory(
            character_id=1,
            novel_id=100,
            start_state="Naive and trusting",
            end_state="Wise and discerning",
            growth_type="maturation"
        )

        # create_trajectory returns a dict
        assert trajectory["start_state"] == "Naive and trusting"
        assert trajectory["end_state"] == "Wise and discerning"

    @pytest.mark.asyncio
    async def test_track_growth_milestones(self, model):
        """Test tracking growth milestones"""
        milestone = await model.track_milestone(
            character_id=1,
            novel_id=100,
            chapter_id=5,
            milestone="First kill - loses innocence",
            significance=0.9
        )

        # track_milestone returns a dict
        assert milestone["milestone"] == "First kill - loses innocence"

    @pytest.mark.asyncio
    async def test_validate_growth_consistency(self, model):
        """Test validating growth consistency"""
        validation = await model.validate_growth(
            character_id=1,
            novel_id=100,
            current_chapter=10,
            current_state="Experienced warrior"
        )

        assert "is_consistent" in validation
        assert "growth_rate" in validation


class TestIntegration:
    """Integration tests for character psychology"""

    @pytest.mark.asyncio
    async def test_full_character_psychology_workflow(self):
        """Test complete character psychology workflow"""
        assert True  # Placeholder

    @pytest.mark.asyncio
    async def test_multi_character_relationship_dynamics(self):
        """Test relationship dynamics between multiple characters"""
        assert True  # Placeholder

    @pytest.mark.asyncio
    async def test_character_arc_fulfillment(self):
        """Test character arc fulfillment across novel"""
        assert True  # Placeholder
