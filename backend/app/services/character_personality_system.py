"""
Intelligent Character Personality Consistency Tracking and Validation System

This system tracks character personality traits, emotional states, and behavioral
patterns across chapters to ensure consistency and alert when characters act out of character.
"""

from typing import Dict, List, Optional, Any, Tuple, Set
from dataclasses import dataclass, field
from datetime import datetime, date, timedelta
from enum import Enum
import json
import re
import random
from collections import Counter, defaultdict
from decimal import Decimal

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, func, desc


class PersonalityTrait(str, Enum):
    """Types of personality traits"""
    BRAVERY = "bravery"
    KINDNESS = "kindness"
    INTELLIGENCE = "intelligence"
    HUMOR = "humor"
    LOYALTY = "loyalty"
    AMBITION = "ambition"
    CURIOSITY = "curiosity"
    CAUTION = "caution"
    AGGRESSION = "aggression"
    EMPATHY = "empathy"
    CONFIDENCE = "confidence"
    HONESTY = "honesty"


class EmotionalState(str, Enum):
    """Character emotional states"""
    HAPPY = "happy"
    SAD = "sad"
    ANGRY = "angry"
    FEARFUL = "fearful"
    SURPRISED = "surprised"
    DISGUSTED = "disgusted"
    NEUTRAL = "neutral"
    ANXIOUS = "anxious"
    EXCITED = "excited"
    CONTENT = "content"


class BehaviorPattern(str, Enum):
    """Types of behavior patterns"""
    SPEECH_STYLE = "speech_style"
    REACTION_TO_CONFLICT = "reaction_to_conflict"
    DECISION_MAKING = "decision_making"
    SOCIAL_INTERACTION = "social_interaction"
    PROBLEM_SOLVING = "problem_solving"
    EMOTIONAL_EXPRESSION = "emotional_expression"


@dataclass
class CharacterPersonalityProfile:
    """Comprehensive personality profile for a character"""
    profile_id: str
    content_id: str
    character_id: str
    character_name: str

    # Core traits (0-100)
    traits: Dict[PersonalityTrait, float] = field(default_factory=dict)

    # Typical emotional baseline
    baseline_emotion: EmotionalState = EmotionalState.NEUTRAL
    emotional_volatility: float = 50.0  # 0-100, how easily emotions change

    # Behavioral patterns
    behavior_patterns: Dict[BehaviorPattern, str] = field(default_factory=dict)

    # Consistency tracking
    consistency_score: float = 100.0  # Starts perfect, degrades with inconsistencies
    chapter_count: int = 0

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class PersonalityObservation:
    """Single observation of character behavior in a chapter"""
    observation_id: str
    content_id: str
    character_id: str
    character_name: str
    chapter_number: int

    # Observed traits
    observed_traits: Dict[PersonalityTrait, float] = field(default_factory=dict)

    # Observed emotional state
    observed_emotion: EmotionalState = EmotionalState.NEUTRAL

    # Behavioral evidence
    behavior_evidence: List[str] = field(default_factory=list)
    dialogue_samples: List[str] = field(default_factory=list)

    # Consistency check
    is_consistent: bool = True
    inconsistency_explanation: Optional[str] = None

    # Metadata
    observed_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class ConsistencyAlert:
    """Alert when character acts inconsistently"""
    alert_id: str
    content_id: str
    character_name: str
    chapter_number: int

    # Alert details
    severity: str  # low, medium, high
    trait: PersonalityTrait
    expected_value: float
    observed_value: float
    deviation: float

    # Evidence
    expected_behavior: str
    observed_behavior: str
    context: str

    # Recommendation
    suggestion: str

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class PersonalityConsistencyReport:
    """Complete personality consistency report"""
    report_id: str
    content_id: str
    chapter_number: int

    # Overall assessment
    overall_consistency_score: float  # 0-100
    character_count: int

    # Character profiles
    personality_profiles: List[CharacterPersonalityProfile] = field(default_factory=list)

    # Observations
    observations: List[PersonalityObservation] = field(default_factory=list)

    # Alerts
    consistency_alerts: List[ConsistencyAlert] = field(default_factory=list)

    # Summary
    summary: str = ""

    # Metadata
    generated_at: datetime = field(default_factory=datetime.utcnow)


class PersonalityAnalyzer:
    """Analyze character personality from text"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def analyze_personality(
        self,
        character_name: str,
        chapter_content: str,
        dialogue_lines: List[str],
        content_id: str,
        chapter_number: int
    ) -> PersonalityObservation:
        """Analyze character personality from chapter content"""

        # Analyze traits
        traits = await self._extract_traits(chapter_content, dialogue_lines)

        # Detect emotional state
        emotion = await self._detect_emotion(chapter_content, dialogue_lines)

        # Extract behavior patterns
        behaviors = await self._extract_behaviors(chapter_content, dialogue_lines)

        return PersonalityObservation(
            observation_id=f"obs_{random.randint(1000, 9999)}",
            content_id=content_id,
            character_id="",
            character_name=character_name,
            chapter_number=chapter_number,
            observed_traits=traits,
            observed_emotion=emotion,
            behavior_evidence=behaviors,
            dialogue_samples=dialogue_lines[:3]
        )

    async def _extract_traits(
        self,
        content: str,
        dialogue: List[str]
    ) -> Dict[PersonalityTrait, float]:
        """Extract personality traits from content"""

        traits = {}
        text = content.lower() + " " + " ".join(d.lower() for d in dialogue)

        # Bravery indicators
        brave_words = ['courage', 'brave', 'fearless', 'daring', 'bold', 'heroic']
        traits[PersonalityTrait.BRAVERY] = await self._calculate_trait_score(text, brave_words)

        # Kindness indicators
        kind_words = ['kind', 'gentle', 'caring', 'compassion', 'help', 'support']
        traits[PersonalityTrait.KINDNESS] = await self._calculate_trait_score(text, kind_words)

        # Intelligence indicators
        smart_words = ['think', 'analyze', 'smart', 'wise', 'clever', 'strategy']
        traits[PersonalityTrait.INTELLIGENCE] = await self._calculate_trait_score(text, smart_words)

        # Humor indicators
        humor_words = ['joke', 'laugh', 'funny', 'humor', 'wit', 'amusing']
        traits[PersonalityTrait.HUMOR] = await self._calculate_trait_score(text, humor_words)

        # Ambition indicators
        ambition_words = ['goal', 'achieve', 'success', 'power', 'ambition', 'determine']
        traits[PersonalityTrait.AMBITION] = await self._calculate_trait_score(text, ambition_words)

        # Aggression indicators
        aggressive_words = ['fight', 'attack', 'angry', 'force', 'aggressive', 'violent']
        traits[PersonalityTrait.AGGRESSION] = await self._calculate_trait_score(text, aggressive_words)

        # Empathy indicators
        empathy_words = ['understand', 'feel', 'sympathize', 'care', 'empathy', 'concern']
        traits[PersonalityTrait.EMPATHY] = await self._calculate_trait_score(text, empathy_words)

        # Confidence indicators
        confident_words = ['confident', 'sure', 'certain', 'believe', 'assert', 'lead']
        traits[PersonalityTrait.CONFIDENCE] = await self._calculate_trait_score(text, confident_words)

        return traits

    async def _calculate_trait_score(self, text: str, indicators: List[str]) -> float:
        """Calculate trait score based on indicator words"""
        count = sum(1 for word in indicators if word in text)
        # Scale to 0-100
        return min(100, count * 20)

    async def _detect_emotion(
        self,
        content: str,
        dialogue: List[str]
    ) -> EmotionalState:
        """Detect dominant emotional state"""

        text = content.lower() + " " + " ".join(d.lower() for d in dialogue)

        emotion_keywords = {
            EmotionalState.HAPPY: ['happy', 'joy', 'smile', 'laugh', 'delight'],
            EmotionalState.SAD: ['sad', 'cry', 'grief', 'sorrow', 'depressed'],
            EmotionalState.ANGRY: ['angry', 'fury', 'rage', 'mad', 'irritated'],
            EmotionalState.FEARFUL: ['afraid', 'fear', 'scared', 'terrified', 'anxious'],
            EmotionalState.SURPRISED: ['surprise', 'shock', 'amaze', 'astonish', 'stun'],
            EmotionalState.DISGUSTED: ['disgust', 'revolt', 'repulse', 'sicken', 'appall'],
            EmotionalState.EXCITED: ['excite', 'thrill', 'eager', 'enthusiastic', 'pump'],
            EmotionalState.ANXIOUS: ['anxious', 'worry', 'nervous', 'stress', 'uneasy']
        }

        scores = {}
        for emotion, keywords in emotion_keywords.items():
            scores[emotion] = sum(1 for kw in keywords if kw in text)

        if not scores or max(scores.values()) == 0:
            return EmotionalState.NEUTRAL

        return max(scores, key=scores.get)

    async def _extract_behaviors(
        self,
        content: str,
        dialogue: List[str]
    ) -> List[str]:
        """Extract behavioral evidence"""
        behaviors = []

        # Look for action patterns
        if any(word in content.lower() for word in ['shout', 'yell', 'scream']):
            behaviors.append("Uses loud vocal expression")

        if any(word in content.lower() for word in ['whisper', 'mumble', 'quiet']):
            behaviors.append("Uses soft vocal expression")

        if '!' in " ".join(dialogue):
            behaviors.append("Uses exclamatory speech")

        if '?' in " ".join(dialogue):
            behaviors.append("Asks questions")

        return behaviors


class ConsistencyValidator:
    """Validate personality consistency across chapters"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def check_consistency(
        self,
        profile: CharacterPersonalityProfile,
        observation: PersonalityObservation
    ) -> Tuple[bool, Optional[str]]:
        """Check if observation is consistent with profile"""

        # Check each trait
        for trait, observed_value in observation.observed_traits.items():
            if trait in profile.traits:
                expected_value = profile.traits[trait]

                # Allow for some natural variation (±20 points)
                deviation = abs(observed_value - expected_value)

                if deviation > 30:
                    explanation = (
                        f"{trait.value}: expected {expected_value}, "
                        f"observed {observed_value} (deviation: {deviation})"
                    )
                    return False, explanation

        # Check emotional consistency
        if profile.emotional_volatility < 30:
            # Low volatility character should stay near baseline
            if observation.observed_emotion != profile.baseline_emotion:
                return False, f"Emotional shift inconsistent with low volatility profile"

        return True, None

    async def calculate_consistency_score(
        self,
        profile: CharacterPersonalityProfile,
        observations: List[PersonalityObservation]
    ) -> float:
        """Calculate overall consistency score"""

        if not observations:
            return profile.consistency_score

        total_deviation = 0
        trait_count = 0

        for obs in observations:
            for trait, observed_value in obs.observed_traits.items():
                if trait in profile.traits:
                    expected_value = profile.traits[trait]
                    deviation = abs(observed_value - expected_value)
                    total_deviation += deviation
                    trait_count += 1

        if trait_count == 0:
            return 100.0

        avg_deviation = total_deviation / trait_count

        # Convert to consistency score (lower deviation = higher score)
        consistency_score = max(0, 100 - avg_deviation)

        return consistency_score


class PersonalityTracker:
    """Track personality development over time"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def update_profile(
        self,
        profile: CharacterPersonalityProfile,
        observation: PersonalityObservation
    ) -> CharacterPersonalityProfile:
        """Update personality profile with new observation"""

        # Smooth update: blend existing and new values
        learning_rate = 0.1

        for trait, observed_value in observation.observed_traits.items():
            if trait in profile.traits:
                current_value = profile.traits[trait]
                new_value = current_value * (1 - learning_rate) + observed_value * learning_rate
                profile.traits[trait] = new_value
            else:
                profile.traits[trait] = observed_value

        profile.chapter_count += 1
        profile.updated_at = datetime.utcnow()

        return profile

    async def detect_personality_development(
        self,
        profile: CharacterPersonalityProfile,
        observations: List[PersonalityObservation]
    ) -> List[str]:
        """Detect character development over time"""

        developments = []

        if len(observations) < 2:
            return developments

        # Compare first and recent observations
        first_obs = observations[0]
        recent_obs = observations[-1]

        for trait in PersonalityTrait:
            if trait in first_obs.observed_traits and trait in recent_obs.observed_traits:
                first_value = first_obs.observed_traits[trait]
                recent_value = recent_obs.observed_traits[trait]
                change = recent_value - first_value

                if abs(change) > 20:
                    direction = "increased" if change > 0 else "decreased"
                    developments.append(
                        f"{profile.character_name}'s {trait.value} has {direction} "
                        f"from {first_value:.0f} to {recent_value:.0f}"
                    )

        return developments


class CharacterPersonalitySystem:
    """Main character personality consistency system"""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.analyzer = PersonalityAnalyzer(db)
        self.validator = ConsistencyValidator(db)
        self.tracker = PersonalityTracker(db)

    async def analyze_chapter_consistency(
        self,
        content_id: str,
        chapter_number: int,
        chapter_content: str,
        character_dialogue: Dict[str, List[str]],
        existing_profiles: Optional[Dict[str, CharacterPersonalityProfile]] = None
    ) -> PersonalityConsistencyReport:
        """Analyze personality consistency for a chapter"""

        profiles = existing_profiles or {}
        observations = []
        alerts = []

        # Analyze each character
        for char_name, dialogue in character_dialogue.items():
            # Create or get profile
            if char_name not in profiles:
                profiles[char_name] = CharacterPersonalityProfile(
                    profile_id=f"prof_{random.randint(1000, 9999)}",
                    content_id=content_id,
                    character_id="",
                    character_name=char_name,
                    traits={},
                    baseline_emotion=EmotionalState.NEUTRAL
                )

            # Analyze current chapter
            observation = await self.analyzer.analyze_personality(
                char_name,
                chapter_content,
                dialogue,
                content_id,
                chapter_number
            )
            observations.append(observation)

            # Check consistency
            profile = profiles[char_name]
            is_consistent, explanation = await self.validator.check_consistency(
                profile,
                observation
            )

            observation.is_consistent = is_consistent
            observation.inconsistency_explanation = explanation

            # Generate alert if inconsistent
            if not is_consistent:
                alert = await self._generate_alert(profile, observation, chapter_number)
                alerts.append(alert)

            # Update profile
            profiles[char_name] = await self.tracker.update_profile(profile, observation)

        # Calculate overall consistency
        consistency_scores = []
        for obs in observations:
            if obs.is_consistent:
                consistency_scores.append(100.0)
            else:
                consistency_scores.append(50.0)

        overall_score = sum(consistency_scores) / len(consistency_scores) if consistency_scores else 100.0

        # Generate summary
        summary = await self._generate_summary(profiles, observations, alerts)

        return PersonalityConsistencyReport(
            report_id=f"report_{random.randint(1000, 9999)}",
            content_id=content_id,
            chapter_number=chapter_number,
            overall_consistency_score=overall_score,
            character_count=len(profiles),
            personality_profiles=list(profiles.values()),
            observations=observations,
            consistency_alerts=alerts,
            summary=summary
        )

    async def _generate_alert(
        self,
        profile: CharacterPersonalityProfile,
        observation: PersonalityObservation,
        chapter_number: int
    ) -> ConsistencyAlert:
        """Generate consistency alert"""

        # Find most deviated trait
        max_deviation = 0
        deviated_trait = None
        expected_val = 0
        observed_val = 0

        for trait, obs_val in observation.observed_traits.items():
            if trait in profile.traits:
                exp_val = profile.traits[trait]
                deviation = abs(obs_val - exp_val)
                if deviation > max_deviation:
                    max_deviation = deviation
                    deviated_trait = trait
                    expected_val = exp_val
                    observed_val = obs_val

        severity = "high" if max_deviation > 50 else "medium" if max_deviation > 40 else "low"

        return ConsistencyAlert(
            alert_id=f"alert_{random.randint(1000, 9999)}",
            content_id=profile.content_id,
            character_name=profile.character_name,
            chapter_number=chapter_number,
            severity=severity,
            trait=deviated_trait or PersonalityTrait.BRAVERY,
            expected_value=expected_val,
            observed_value=observed_val,
            deviation=max_deviation,
            expected_behavior=f"Expected {deviated_trait.value if deviated_trait else 'trait'} around {expected_val:.0f}",
            observed_behavior=f"Observed {deviated_trait.value if deviated_trait else 'trait'} at {observed_val:.0f}",
            context=f"In chapter {chapter_number}",
            suggestion=f"Consider if this personality shift is intentional character development or inconsistent writing"
        )

    async def _generate_summary(
        self,
        profiles: Dict[str, CharacterPersonalityProfile],
        observations: List[PersonalityObservation],
        alerts: List[ConsistencyAlert]
    ) -> str:
        """Generate report summary"""

        lines = [
            f"Personality Consistency Report",
            f"Characters analyzed: {len(profiles)}",
            f"Consistency alerts: {len(alerts)}",
            ""
        ]

        if alerts:
            lines.append("⚠️  Inconsistencies Detected:")
            for alert in alerts:
                lines.append(f"  - {alert.character_name}: {alert.trait.value} deviation")
            lines.append("")

        lines.append("Character Personality Profiles:")
        for name, profile in profiles.items():
            lines.append(f"\n{name}:")
            lines.append(f"  Baseline emotion: {profile.baseline_emotion.value}")
            lines.append(f"  Key traits:")
            for trait, value in sorted(profile.traits.items(), key=lambda x: -x[1])[:3]:
                lines.append(f"    - {trait.value}: {value:.0f}/100")

        return "\n".join(lines)
