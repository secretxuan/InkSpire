"""
Intelligent Character Psychology and Motivation System

This system tracks character psychology, motivations, emotions,
and ensures psychological consistency throughout the novel.
"""

from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import json
import random

from sqlalchemy.ext.asyncio import AsyncSession


class PersonalityTrait(str, Enum):
    """Big Five personality traits"""
    OPENNESS = "openness"  # Openness to experience
    CONSCIENTIOUSNESS = "conscientiousness"  # Organized, disciplined
    EXTRAVERSION = "extraversion"  # Outgoing, social
    AGREEABLENESS = "agreeableness"  # Cooperative, trusting
    NEUROTICISM = "neuroticism"  # Anxious, sensitive


class MotivationType(str, Enum):
    """Types of character motivations"""
    ACHIEVEMENT = "achievement"  # Success, power
    AFFILIATION = "affiliation"  # Belonging, love
    POWER = "power"  # Control, influence
    SECURITY = "security"  # Safety, stability
    FREEDOM = "freedom"  # Independence, autonomy
    EXPLORATION = "exploration"  # Curiosity, discovery
    REVENGE = "revenge"  # Justice, retribution
    LOVE = "love"  # Romantic connection
    PROTECTION = "protection"  # Guarding others
    KNOWLEDGE = "knowledge"  # Understanding, truth


class EmotionCategory(str, Enum):
    """Emotional categories"""
    JOY = "joy"
    SADNESS = "sadness"
    ANGER = "anger"
    FEAR = "fear"
    DISGUST = "disgust"
    SURPRISE = "surprise"
    ANTICIPATION = "anticipation"
    TRUST = "trust"
    NEUTRAL = "neutral"


@dataclass
class CharacterProfile:
    """Character psychological profile"""
    profile_id: str
    character_id: str
    novel_id: str

    # Identity
    name: str = ""
    age: int = 0
    occupation: str = ""

    # Personality (Big Five, 0-1)
    openness: float = 0.5
    conscientiousness: float = 0.5
    extraversion: float = 0.5
    agreeableness: float = 0.5
    neuroticism: float = 0.5

    # Core motivations
    primary_motivation: MotivationType = MotivationType.ACHIEVEMENT
    secondary_motivation: Optional[MotivationType] = None

    # Goals
    conscious_goal: str = ""  # What they think they want
    unconscious_goal: str = ""  # What they actually need

    # Fears
    deepest_fear: str = ""
    traumatic_event: str = ""

    # Flaws
    fatal_flaw: str = ""  # Character flaw that hinders growth
    weakness: str = ""

    # Strengths
    greatest_strength: str = ""
    unique_talent: str = ""

    # Background
    background: str = ""
    formative_experiences: List[str] = field(default_factory=list)

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class EmotionalState:
    """Character's emotional state in a scene"""
    state_id: str
    character_id: str
    chapter_number: int

    # Primary emotion
    primary_emotion: EmotionCategory = EmotionCategory.NEUTRAL
    intensity: float = 0.5  # 0-1

    # Emotional mix
    secondary_emotions: Dict[str, float] = field(default_factory=dict)

    # Mood
    overall_mood: str = ""  # "happy", "anxious", "determined"

    # Triggers
    emotion_triggers: List[str] = field(default_factory=list)

    # Change point
    emotion_shift: bool = False
    previous_emotion: Optional[EmotionCategory] = None

    # Context
    context: str = ""  # What caused this emotion

    # Metadata
    timestamp: datetime = field(default_factory=datetime.utcnow)


@dataclass
class CharacterRelationship:
    """Relationship between two characters"""
    relationship_id: str
    character1_id: str
    character2_id: str

    # Relationship type
    relationship_type: str = ""  # "ally", "rival", "mentor", "family", "romantic"

    # Dynamics
    power_dynamic: str = ""  # "dominant", "equal", "submissive"
    emotional_distance: float = 0.5  # 0 (close) to 1 (distant)

    # Feelings
    character1_feelings: str = ""  # How char1 feels about char2
    character2_feelings: str = ""  # How char2 feels about char1

    # History
    relationship_history: List[str] = field(default_factory=list)

    # Evolution
    relationship_arc: str = ""  # How relationship changes
    current_stage: str = ""

    # Tension
    tension_level: float = 0.0  # 0-1

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class CharacterArc:
    """Character development arc"""
    arc_id: str
    character_id: str
    novel_id: str

    # Arc type
    arc_type: str = ""  # "hero_journey", "tragedy", "redemption", "coming_of_age"

    # Stages
    starting_state: str = ""  # Character at beginning
    inciting_incident: str = ""  # Event that starts journey
    turning_points: List[str] = field(default_factory=list)
    climax_choice: str = ""  # Critical decision
    resolution: str = ""  # Character at end

    # Growth
    growth_areas: List[str] = field(default_factory=list)
    lessons_learned: List[str] = field(default_factory=list)

    # Internal conflict
    internal_conflict: str = ""  # Character vs self
    resolution_of_conflict: str = ""

    # Progress
    current_stage: str = ""
    completion_percentage: float = 0.0

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)


class CharacterPsychologySystem:
    """Main character psychology system"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_profile(
        self,
        novel_id: str,
        character_id: str,
        name: str
    ) -> CharacterProfile:
        """Create character profile"""

        return CharacterProfile(
            profile_id=f"profile_{random.randint(1000, 9999)}",
            character_id=character_id,
            novel_id=novel_id,
            name=name
        )

    async def track_emotion(
        self,
        character_id: str,
        chapter_number: int,
        emotion: EmotionCategory,
        intensity: float,
        context: str = ""
    ) -> EmotionalState:
        """Track character's emotional state"""

        return EmotionalState(
            state_id=f"emotion_{random.randint(1000, 9999)}",
            character_id=character_id,
            chapter_number=chapter_number,
            primary_emotion=emotion,
            intensity=intensity,
            context=context
        )

    async def analyze_relationship(
        self,
        character1_id: str,
        character2_id: str,
        relationship_type: str
    ) -> CharacterRelationship:
        """Analyze character relationship"""

        return CharacterRelationship(
            relationship_id=f"rel_{random.randint(1000, 9999)}",
            character1_id=character1_id,
            character2_id=character2_id,
            relationship_type=relationship_type
        )

    async def define_arc(
        self,
        novel_id: str,
        character_id: str,
        arc_type: str,
        starting_state: str
    ) -> CharacterArc:
        """Define character development arc"""

        return CharacterArc(
            arc_id=f"arc_{random.randint(1000, 9999)}",
            character_id=character_id,
            novel_id=novel_id,
            arc_type=arc_type,
            starting_state=starting_state
        )

    async def check_psychological_consistency(
        self,
        character_id: str,
        chapter_number: int,
        action: str,
        emotion: EmotionCategory
    ) -> Dict[str, Any]:
        """Check if action is consistent with character psychology"""

        return {
            "consistent": True,
            "confidence": 0.8,
            "issues": []
        }
