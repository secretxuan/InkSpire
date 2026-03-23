"""
Character Psychology and Emotional Depth Analysis System

This module provides comprehensive character psychology analysis,
emotional trajectory tracking, and relationship mapping for novels.

Key features:
- Character personality consistency analysis
- Emotional trajectory tracking across chapters
- Character relationship mapping and evolution
- Character growth arc analysis
- Psychological depth assessment
- Character voice consistency
- Motivation and goal tracking

Round 186: 角色心理与情感深度分析系统
"""

from typing import Dict, List, Optional, Any, Tuple, Set
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import logging
import re
from collections import Counter, defaultdict

logger = logging.getLogger(__name__)


class PersonalityTrait(str, Enum):
    """Big Five personality traits"""
    OPENNESS = "openness"  # 开放性
    CONSCIENTIOUSNESS = "conscientiousness"  # 尽责性
    EXTRAVERSION = "extraversion"  # 外向性
    AGREEABLENESS = "agreeableness"  # 宜人性
    NEUROTICISM = "neuroticism"  # 神经质


class EmotionType(str, Enum):
    """Basic emotion types"""
    JOY = "joy"  # 喜悦
    SADNESS = "sadness"  # 悲伤
    ANGER = "anger"  # 愤怒
    FEAR = "fear"  # 恐惧
    DISGUST = "disgust"  # 厌恶
    SURPRISE = "surprise"  # 惊讶
    ANTICIPATION = "anticipation"  # 期待
    TRUST = "trust"  # 信任


class CharacterArchetype(str, Enum):
    """Character archetypes"""
    HERO = "hero"  # 英雄
    MENTOR = "mentor"  # 导师
    ALLY = "ally"  # 盟友
    GUARDIAN = "guardian"  # 守护者
    HERALD = "herald"  # 信使
    TRICKSTER = "trickster"  # 捣蛋鬼
    SHAPESHIFTER = "shapeshifter"  # 变形者
    SHADOW = "shadow"  # 阴影
    VILLAIN = "villain"  # 反派


class RelationshipType(str, Enum):
    """Types of character relationships"""
    FRIEND = "friend"  # 朋友
    ENEMY = "enemy"  # 敌人
    ROMANTIC = "romantic"  # 恋人
    FAMILY = "family"  # 家人
    MENTOR = "mentor"  # 师徒
    RIVAL = "rival"  # 竞争者
    ALLY = "ally"  # 盟友
    NEUTRAL = "neutral"  # 中立


@dataclass
class EmotionalState:
    """Character's emotional state at a point in time"""
    chapter_number: int
    primary_emotion: EmotionType
    emotion_intensity: float  # 0.0 to 1.0
    emotional_context: str  # Description of the emotional state

    # Mixed emotions
    secondary_emotions: Dict[EmotionType, float] = field(default_factory=dict)

    # Metadata
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class CharacterPersonality:
    """Character personality profile"""
    character_id: str
    character_name: str

    # Big Five traits (0.0 to 1.0)
    traits: Dict[PersonalityTrait, float] = field(default_factory=dict)

    # Behavioral patterns
    speech_pattern: str = ""  # 说话方式
    decision_style: str = ""  # 决策风格
    conflict_style: str = ""  # 冲突处理方式

    # Core values and motivations
    core_values: List[str] = field(default_factory=list)
    primary_motivation: str = ""
    fears: List[str] = field(default_factory=list)
    desires: List[str] = field(default_factory=list)

    # Archetype
    archetype: Optional[CharacterArchetype] = None

    # Metadata
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)


@dataclass
class CharacterRelationship:
    """Relationship between two characters"""
    relationship_id: str
    character_a_id: str
    character_b_id: str

    # Relationship type
    relationship_type: RelationshipType
    relationship_strength: float  # 0.0 to 1.0

    # Relationship dynamics
    power_balance: float  # -1.0 (A dominates) to 1.0 (B dominates)
    emotional_intensity: float  # 0.0 to 1.0
    trust_level: float  # 0.0 to 1.0

    # Relationship evolution
    relationship_history: List[Dict[str, Any]] = field(default_factory=list)

    # Metadata
    first_encounter_chapter: int = 0
    last_update_chapter: int = 0


@dataclass
class CharacterGrowthArc:
    """Character's growth trajectory throughout the story"""
    character_id: str

    # Arc type
    arc_type: str  # "growth", "fall", "flat", "corruption", "redemption"

    # Key milestones
    starting_point: str = ""  # Character's state at the beginning
    midpoint_change: str = ""  # Major change at midpoint
    ending_point: str = ""  # Character's state at the end

    # Growth metrics
    growth_score: float = 0.0  # 0.0 to 1.0
    consistency_score: float = 0.0  # How consistent is the growth

    # Challenges and lessons
    challenges_faced: List[str] = field(default_factory=list)
    lessons_learned: List[str] = field(default_factory=list)


@dataclass
class CharacterConsistencyReport:
    """Report on character consistency analysis"""
    character_id: str
    character_name: str

    # Consistency scores
    personality_consistency: float  # 0.0 to 1.0
    voice_consistency: float  # 0.0 to 1.0
    behavior_consistency: float  # 0.0 to 1.0
    overall_consistency: float  # 0.0 to 1.0

    # Issues detected
    inconsistencies: List[str] = field(default_factory=list)
    suggestions: List[str] = field(default_factory=list)

    # Chapter-by-chapter analysis
    chapter_scores: Dict[int, float] = field(default_factory=dict)

    # Metadata
    analyzed_at: datetime = field(default_factory=datetime.now)


@dataclass
class EmotionalTrajectoryAnalysis:
    """Analysis of character's emotional journey"""
    character_id: str
    character_name: str

    # Emotional journey
    emotional_states: List[EmotionalState] = field(default_factory=list)

    # Emotional patterns
    dominant_emotions: Dict[EmotionType, float] = field(default_factory=dict)
    emotional_range: float = 0.0  # Variety of emotions experienced
    emotional_volatility: float = 0.0  # How quickly emotions change

    # Key emotional moments
    peak_emotional_moments: List[Dict[str, Any]] = field(default_factory=list)
    emotional_turning_points: List[Dict[str, Any]] = field(default_factory=list)

    # Analysis
    emotional_depth_score: float = 0.0  # 0.0 to 1.0
    emotional_complexity_score: float = 0.0  # 0.0 to 1.0


class CharacterPsychologyAnalyzer:
    """
    Character psychology and emotional depth analyzer

    Provides comprehensive analysis of character personalities,
    emotional trajectories, and relationships.
    """

    def __init__(self):
        """Initialize CharacterPsychologyAnalyzer"""
        # Storage
        self.character_personalities: Dict[str, CharacterPersonality] = {}
        self.character_relationships: Dict[str, CharacterRelationship] = {}
        self.emotional_trajectories: Dict[str, EmotionalTrajectoryAnalysis] = {}
        self.growth_arcs: Dict[str, CharacterGrowthArc] = {}

        # Character appearances tracking
        self.character_appearances: Dict[str, Set[int]] = {}  # character_id -> {chapter_numbers}
        self.character_dialogue: Dict[str, Dict[int, List[str]]] = {}  # character_id -> {chapter: [dialogues]}

        # Emotion keywords for detection
        self.emotion_keywords = {
            EmotionType.JOY: ["开心", "快乐", "喜悦", "高兴", "幸福", "愉快", "欢乐", "激动"],
            EmotionType.SADNESS: ["悲伤", "难过", "痛苦", "哀伤", "伤心", "沮丧", "失落", "忧愁"],
            EmotionType.ANGER: ["愤怒", "生气", "恼火", "暴怒", "愤慨", "怒火", "气愤"],
            EmotionType.FEAR: ["恐惧", "害怕", "担心", "忧虑", "惊恐", "不安", "紧张"],
            EmotionType.DISGUST: ["厌恶", "恶心", "反感", "讨厌"],
            EmotionType.SURPRISE: ["惊讶", "震惊", "意外", "吃惊", "诧异"],
            EmotionType.ANTICIPATION: ["期待", "盼望", "憧憬", "企盼"],
            EmotionType.TRUST: ["信任", "相信", "信赖", "确信"]
        }

    def create_character_personality(
        self,
        character_id: str,
        character_name: str,
        traits: Dict[PersonalityTrait, float],
        **kwargs
    ) -> CharacterPersonality:
        """
        Create or update a character personality profile

        Args:
            character_id: Unique character identifier
            character_name: Character's name
            traits: Big Five personality traits
            **kwargs: Additional personality attributes

        Returns:
            CharacterPersonality
        """
        personality = CharacterPersonality(
            character_id=character_id,
            character_name=character_name,
            traits=traits,
            speech_pattern=kwargs.get("speech_pattern", ""),
            decision_style=kwargs.get("decision_style", ""),
            conflict_style=kwargs.get("conflict_style", ""),
            core_values=kwargs.get("core_values", []),
            primary_motivation=kwargs.get("primary_motivation", ""),
            fears=kwargs.get("fears", []),
            desires=kwargs.get("desires", []),
            archetype=kwargs.get("archetype")
        )

        self.character_personalities[character_id] = personality
        logger.info(f"Created personality profile for {character_name}")

        return personality

    def analyze_character_consistency(
        self,
        character_id: str,
        chapters: Dict[int, str]
    ) -> CharacterConsistencyReport:
        """
        Analyze character consistency across chapters

        Args:
            character_id: Character ID
            chapters: Dictionary of chapter_number -> content

        Returns:
            CharacterConsistencyReport
        """
        personality = self.character_personalities.get(character_id)
        if not personality:
            return CharacterConsistencyReport(
                character_id=character_id,
                character_name="Unknown",
                personality_consistency=0.0,
                voice_consistency=0.0,
                behavior_consistency=0.0,
                overall_consistency=0.0,
                inconsistencies=["Character personality profile not found"]
            )

        inconsistencies = []
        suggestions = []
        chapter_scores = {}

        # Analyze each chapter
        for chapter_num, content in chapters.items():
            score = 0.0
            chapter_issues = []

            # Check for character presence
            if personality.character_name not in content:
                chapter_scores[chapter_num] = 1.0  # No consistency issues if not present
                continue

            # Analyze speech patterns
            if personality.speech_pattern:
                speech_consistency = self._analyze_speech_consistency(
                    content, personality.character_name, personality.speech_pattern
                )
                score += speech_consistency * 0.4
                if speech_consistency < 0.6:
                    chapter_issues.append("Speech pattern inconsistency detected")

            # Analyze behavior patterns
            if personality.decision_style or personality.conflict_style:
                behavior_consistency = self._analyze_behavior_consistency(
                    content, personality, chapter_num
                )
                score += behavior_consistency * 0.6
                if behavior_consistency < 0.6:
                    chapter_issues.append("Behavior inconsistency detected")

            chapter_scores[chapter_num] = score

            if chapter_issues:
                inconsistencies.extend([
                    f"Chapter {chapter_num}: {issue}" for issue in chapter_issues
                ])

        # Calculate overall scores
        if chapter_scores:
            personality_consistency = sum(chapter_scores.values()) / len(chapter_scores)
        else:
            personality_consistency = 0.5

        # Voice consistency (simplified)
        voice_consistency = self._calculate_voice_consistency(character_id, chapters)

        # Overall consistency
        overall_consistency = (personality_consistency * 0.7 + voice_consistency * 0.3)

        # Generate suggestions
        if overall_consistency < 0.7:
            suggestions.append("Review character dialogue for consistency in speech patterns")
            suggestions.append("Ensure character's decision-making style remains consistent")
            suggestions.append("Check that character's core values are reflected in actions")

        return CharacterConsistencyReport(
            character_id=character_id,
            character_name=personality.character_name,
            personality_consistency=personality_consistency,
            voice_consistency=voice_consistency,
            behavior_consistency=personality_consistency,
            overall_consistency=overall_consistency,
            inconsistencies=inconsistencies,
            suggestions=suggestions,
            chapter_scores=chapter_scores
        )

    def _analyze_speech_consistency(
        self,
        content: str,
        character_name: str,
        expected_pattern: str
    ) -> float:
        """Analyze speech pattern consistency"""
        # Extract dialogue for this character
        dialogues = self._extract_character_dialogue(content, character_name)

        if not dialogues:
            return 1.0  # No dialogue to check

        # Simple pattern matching
        consistency_score = 0.5  # Base score

        # Check for characteristic phrases
        if "说" in expected_pattern or "道" in expected_pattern:
            # Count dialogue tags
            dialogue_count = len(dialogues)
            consistency_score += min(dialogue_count * 0.1, 0.3)

        # Check sentence patterns in dialogue
        if dialogues:
            avg_length = sum(len(d) for d in dialogues) / len(dialogues)
            if "简洁" in expected_pattern and avg_length < 20:
                consistency_score += 0.2
            elif "详细" in expected_pattern and avg_length > 30:
                consistency_score += 0.2

        return min(consistency_score, 1.0)

    def _analyze_behavior_consistency(
        self,
        content: str,
        personality: CharacterPersonality,
        chapter_num: int
    ) -> float:
        """Analyze behavior consistency"""
        consistency_score = 0.5  # Base score

        # Check for actions aligned with personality traits
        actions = self._extract_character_actions(content, personality.character_name)

        # High conscientiousness -> careful, planned actions
        if PersonalityTrait.CONSCIENTIOUSNESS in personality.traits:
            trait_score = personality.traits[PersonalityTrait.CONSCIENTIOUSNESS]
            if trait_score > 0.7:
                # Look for planning words
                planning_words = ["思考", "计划", "准备", "考虑"]
                if any(word in content for word in planning_words):
                    consistency_score += 0.2

        # High extraversion -> social interactions
        if PersonalityTrait.EXTRAVERSION in personality.traits:
            trait_score = personality.traits[PersonalityTrait.EXTRAVERSION]
            if trait_score > 0.7:
                # Look for interaction words
                interaction_words = ["对话", "交谈", "告诉", "讨论"]
                if any(word in content for word in interaction_words):
                    consistency_score += 0.2

        # Check if actions align with core values
        if personality.core_values:
            for value in personality.core_values:
                if value in content:
                    consistency_score += 0.1

        return min(consistency_score, 1.0)

    def _calculate_voice_consistency(
        self,
        character_id: str,
        chapters: Dict[int, str]
    ) -> float:
        """Calculate voice consistency across chapters"""
        if character_id not in self.character_dialogue:
            return 0.5

        dialogue_by_chapter = self.character_dialogue[character_id]

        if len(dialogue_by_chapter) < 2:
            return 1.0  # Not enough data

        # Calculate average dialogue length per chapter
        avg_lengths = {}
        for chapter, dialogues in dialogue_by_chapter.items():
            if dialogues:
                avg_lengths[chapter] = sum(len(d) for d in dialogues) / len(dialogues)

        if not avg_lengths:
            return 0.5

        # Calculate variance
        lengths = list(avg_lengths.values())
        mean_length = sum(lengths) / len(lengths)
        variance = sum((l - mean_length) ** 2 for l in lengths) / len(lengths)

        # Lower variance = higher consistency
        consistency = 1.0 - min(variance / 100.0, 1.0)

        return consistency

    def _extract_character_dialogue(self, content: str, character_name: str) -> List[str]:
        """Extract dialogue spoken by character"""
        dialogues = []

        # Pattern: "Character name," said "...", or similar
        patterns = [
            f'{character_name}"([^"]+)"',
            f'{character_name}"([^\"]+)\"',
            f'{character_name}说[："]([^"]+)"',
            f'{character_name}道[："]([^"]+)"',
            f'{character_name}说："([^"]+)"',
            f'{character_name}道："([^"]+)"',
            f'"{character_name}说[："]([^"]+)"',
        ]

        for pattern in patterns:
            matches = re.findall(pattern, content)
            dialogues.extend(matches)

        return dialogues

    def _extract_character_actions(self, content: str, character_name: str) -> List[str]:
        """Extract actions performed by character"""
        actions = []

        # Simple extraction: sentences containing character name
        sentences = content.split('。')
        for sentence in sentences:
            if character_name in sentence:
                actions.append(sentence.strip())

        return actions

    def track_emotional_state(
        self,
        character_id: str,
        character_name: str,
        chapter_number: int,
        content: str
    ) -> EmotionalState:
        """
        Track character's emotional state in a chapter

        Args:
            character_id: Character ID
            character_name: Character's name
            chapter_number: Chapter number
            content: Chapter content

        Returns:
            EmotionalState
        """
        # Detect emotions from text
        emotion_scores = {}

        for emotion_type, keywords in self.emotion_keywords.items():
            score = 0
            for keyword in keywords:
                score += content.count(keyword)
            emotion_scores[emotion_type] = score

        # Find primary emotion
        if emotion_scores:
            primary_emotion = max(emotion_scores, key=emotion_scores.get)
            primary_score = emotion_scores[primary_emotion]

            # Normalize intensity
            max_score = max(emotion_scores.values()) if emotion_scores else 1
            intensity = min(primary_score / max(10.0, max_score), 1.0)
        else:
            primary_emotion = EmotionType.NEUTRAL if hasattr(EmotionType, 'NEUTRAL') else EmotionType.JOY
            intensity = 0.5

        # Create emotional state
        emotional_state = EmotionalState(
            chapter_number=chapter_number,
            primary_emotion=primary_emotion,
            emotion_intensity=intensity,
            emotional_context=self._generate_emotional_context(content, character_name)
        )

        # Store in trajectory
        if character_id not in self.emotional_trajectories:
            self.emotional_trajectories[character_id] = EmotionalTrajectoryAnalysis(
                character_id=character_id,
                character_name=character_name
            )

        self.emotional_trajectories[character_id].emotional_states.append(emotional_state)

        return emotional_state

    def _generate_emotional_context(self, content: str, character_name: str) -> str:
        """Generate description of emotional context"""
        # Extract sentences around character mentions
        sentences = content.split('。')
        emotional_sentences = []

        for sentence in sentences:
            if character_name in sentence:
                emotional_sentences.append(sentence.strip())
                if len(emotional_sentences) >= 3:
                    break

        return ' '.join(emotional_sentences) if emotional_sentences else "未检测到明显情感"

    def create_relationship(
        self,
        character_a_id: str,
        character_b_id: str,
        relationship_type: RelationshipType,
        strength: float = 0.5,
        **kwargs
    ) -> CharacterRelationship:
        """
        Create or update a character relationship

        Args:
            character_a_id: First character ID
            character_b_id: Second character ID
            relationship_type: Type of relationship
            strength: Relationship strength (0.0 to 1.0)
            **kwargs: Additional relationship attributes

        Returns:
            CharacterRelationship
        """
        relationship_id = f"{character_a_id}_{character_b_id}"

        relationship = CharacterRelationship(
            relationship_id=relationship_id,
            character_a_id=character_a_id,
            character_b_id=character_b_id,
            relationship_type=relationship_type,
            relationship_strength=strength,
            power_balance=kwargs.get("power_balance", 0.0),
            emotional_intensity=kwargs.get("emotional_intensity", 0.5),
            trust_level=kwargs.get("trust_level", 0.5),
            first_encounter_chapter=kwargs.get("first_encounter_chapter", 0),
            last_update_chapter=kwargs.get("last_update_chapter", 0)
        )

        self.character_relationships[relationship_id] = relationship

        logger.info(f"Created relationship between {character_a_id} and {character_b_id}")
        return relationship

    def get_relationship_network(
        self,
        character_id: str
    ) -> Dict[str, CharacterRelationship]:
        """
        Get all relationships for a character

        Args:
            character_id: Character ID

        Returns:
            Dictionary of relationship_id -> CharacterRelationship
        """
        network = {}

        for rel_id, relationship in self.character_relationships.items():
            if relationship.character_a_id == character_id or relationship.character_b_id == character_id:
                network[rel_id] = relationship

        return network

    def analyze_emotional_trajectory(
        self,
        character_id: str
    ) -> EmotionalTrajectoryAnalysis:
        """
        Analyze character's complete emotional trajectory

        Args:
            character_id: Character ID

        Returns:
            EmotionalTrajectoryAnalysis
        """
        if character_id not in self.emotional_trajectories:
            return EmotionalTrajectoryAnalysis(
                character_id=character_id,
                character_name="Unknown"
            )

        trajectory = self.emotional_trajectories[character_id]

        if not trajectory.emotional_states:
            return trajectory

        # Calculate dominant emotions
        emotion_counts = Counter(state.primary_emotion for state in trajectory.emotional_states)
        total_states = len(trajectory.emotional_states)

        trajectory.dominant_emotions = {
            emotion: count / total_states
            for emotion, count in emotion_counts.items()
        }

        # Calculate emotional range (variety of emotions)
        trajectory.emotional_range = len(emotion_counts) / len(EmotionType)

        # Calculate emotional volatility
        if len(trajectory.emotional_states) > 1:
            intensity_changes = []
            for i in range(1, len(trajectory.emotional_states)):
                change = abs(trajectory.emotional_states[i].emotion_intensity -
                           trajectory.emotional_states[i-1].emotion_intensity)
                intensity_changes.append(change)

            trajectory.emotional_volatility = sum(intensity_changes) / len(intensity_changes)
        else:
            trajectory.emotional_volatility = 0.0

        # Identify peak emotional moments
        sorted_by_intensity = sorted(
            trajectory.emotional_states,
            key=lambda s: s.emotion_intensity,
            reverse=True
        )
        trajectory.peak_emotional_moments = [
            {
                "chapter": state.chapter_number,
                "emotion": state.primary_emotion.value,
                "intensity": state.emotion_intensity,
                "context": state.emotional_context
            }
            for state in sorted_by_intensity[:3]
        ]

        # Calculate depth and complexity scores
        trajectory.emotional_depth_score = min(
            trajectory.emotional_range * 0.5 +
            sum(state.emotion_intensity for state in trajectory.emotional_states) / total_states * 0.5,
            1.0
        )

        trajectory.emotional_complexity_score = min(
            len(trajectory.dominant_emotions) / 5.0 * 0.6 +
            trajectory.emotional_volatility * 0.4,
            1.0
        )

        return trajectory

    def generate_character_report(
        self,
        character_id: str,
        chapters: Dict[int, str]
    ) -> Dict[str, Any]:
        """
        Generate comprehensive character analysis report

        Args:
            character_id: Character ID
            chapters: Dictionary of chapter_number -> content

        Returns:
            Comprehensive analysis report
        """
        # Get personality
        personality = self.character_personalities.get(character_id)

        # Analyze consistency
        consistency_report = self.analyze_character_consistency(character_id, chapters)

        # Analyze emotional trajectory
        emotional_analysis = self.analyze_emotional_trajectory(character_id)

        # Get relationships
        relationships = self.get_relationship_network(character_id)

        # Compile report
        report = {
            "character_id": character_id,
            "character_name": personality.character_name if personality else "Unknown",
            "personality": {
                "traits": personality.traits if personality else {},
                "archetype": personality.archetype.value if personality and personality.archetype else None,
                "motivation": personality.primary_motivation if personality else ""
            },
            "consistency": {
                "overall_score": consistency_report.overall_consistency,
                "personality_consistency": consistency_report.personality_consistency,
                "voice_consistency": consistency_report.voice_consistency,
                "issues": consistency_report.inconsistencies,
                "suggestions": consistency_report.suggestions
            },
            "emotional_journey": {
                "dominant_emotions": {k.value: v for k, v in emotional_analysis.dominant_emotions.items()},
                "emotional_range": emotional_analysis.emotional_range,
                "emotional_volatility": emotional_analysis.emotional_volatility,
                "depth_score": emotional_analysis.emotional_depth_score,
                "complexity_score": emotional_analysis.emotional_complexity_score,
                "peak_moments": emotional_analysis.peak_emotional_moments
            },
            "relationships": {
                "count": len(relationships),
                "details": {
                    rel_id: {
                        "type": rel.relationship_type.value,
                        "strength": rel.relationship_strength,
                        "trust": rel.trust_level
                    }
                    for rel_id, rel in relationships.items()
                }
            }
        }

        return report
