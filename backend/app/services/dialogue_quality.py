"""
Dialogue Quality and Naturalness System

This system provides comprehensive dialogue analysis to help authors
write natural, character-consistent dialogue.
"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import re

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, func, desc


class DialogueIssue(str, Enum):
    """Common dialogue issues"""
    STILTED = "stilted"
    REPETITIVE = "repetitive"
    EXPOSITION = "exposition"
    ON_THE_NOSE = "on_the_nose"
    LACKS_SUBTEXT = "lacks_subtext"
    OUT_OF_CHARACTER = "out_of_character"
    FILLER_WORDS = "filler_words"


@dataclass
class DialogueQuality:
    """Dialogue quality assessment"""
    dialogue_id: int
    naturalness_score: float  # 0-1
    character_consistency: float  # 0-1
    subtext_depth: float  # 0-1
    exposition_level: float  # 0-1 (lower is better)
    overall_quality: float  # 0-1
    issues: List[str] = field(default_factory=list)
    strengths: List[str] = field(default_factory=list)


@dataclass
class CharacterVoice:
    """Character voice profile"""
    character_id: int
    character_name: str
    novel_id: int
    speech_patterns: List[str] = field(default_factory=list)
    vocabulary_level: str = "average"  # simple, average, advanced
    sentence_structure: str = "average"  # simple, average, complex
    catchphrases: List[str] = field(default_factory=list)
    quirks: List[str] = field(default_factory=list)
    formality: float = 0.5  # 0-1 (casual to formal)
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: Optional[datetime] = None


@dataclass
class VoiceProfile:
    """Extended voice profile with analysis"""
    character_id: int
    character_name: str
    novel_id: int
    profile_data: Dict[str, Any] = field(default_factory=dict)
    sample_dialogue: List[str] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class DialogueSuggestion:
    """Suggested dialogue improvement"""
    original: str
    improved: str
    reason: str
    confidence: float  # 0-1


@dataclass
class DialoguePattern:
    """Detected dialogue pattern"""
    pattern_type: str
    description: str
    examples: List[str] = field(default_factory=list)
    frequency: float = 0.0  # 0-1
    is_problematic: bool = False

    def calculate_impact(self) -> float:
        """Calculate impact on dialogue quality"""
        if not self.is_problematic:
            return 0.0
        return self.frequency


class NaturalnessScore:
    """Calculate naturalness scores"""

    @staticmethod
    def calculate_overall(factors: Dict[str, float]) -> float:
        """
        Calculate overall naturalness score

        Args:
            factors: Dictionary of factor names to scores (0-1)

        Returns:
            Overall score (0-1)
        """
        if not factors:
            return 0.5

        # Weighted average
        weights = {
            "sentence_length_variety": 0.2,
            "vocabulary_naturalness": 0.2,
            "contraction_usage": 0.15,
            "fragment_usage": 0.15,
            "interruption_naturalness": 0.15,
            "filler_appropriateness": 0.15
        }

        total_weight = 0.0
        weighted_sum = 0.0

        for factor, score in factors.items():
            weight = weights.get(factor, 0.1)
            weighted_sum += score * weight
            total_weight += weight

        return weighted_sum / total_weight if total_weight > 0 else 0.5

    @staticmethod
    def weight_by_character(
        base_score: float,
        character_appropriateness: float
    ) -> float:
        """
        Weight score by character appropriateness

        Args:
            base_score: Base naturalness score
            character_appropriateness: How well it fits the character (0-1)

        Returns:
            Adjusted score
        """
        # Blend base score with character appropriateness
        return (base_score * 0.7) + (character_appropriateness * 0.3)


class DialogueAnalyzer:
    """
    Analyze dialogue quality

    Features:
    - Naturalness analysis
    - Stilted dialogue detection
    - Voice consistency checking
    - Repetition detection
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def analyze_naturalness(
        self,
        dialogue: str
    ) -> Dict[str, Any]:
        """
        Analyze dialogue naturalness

        Args:
            dialogue: Dialogue text

        Returns:
            Naturalness analysis
        """
        factors = self._calculate_naturalness_factors(dialogue)
        score = NaturalnessScore.calculate_overall(factors)

        issues = self._identify_naturalness_issues(dialogue, factors)

        return {
            "score": score,
            "factors": factors,
            "issues": issues
        }

    async def detect_stilted(
        self,
        dialogue: str
    ) -> Dict[str, Any]:
        """
        Detect stilted/unnatural dialogue

        Args:
            dialogue: Dialogue text

        Returns:
            Stilted detection result
        """
        # Signs of stilted dialogue
        indicators = {
            "very_formal": self._has_very_formal_language(dialogue),
            "complete_sentences": self._has_only_complete_sentences(dialogue),
            "no_contractions": not self._has_contractions(dialogue),
            "complex_vocabulary": self._has_overly_complex_vocabulary(dialogue),
            "perfect_grammar": self._has_perfectly_formal_grammar(dialogue)
        }

        stilted_score = sum(indicators.values()) / len(indicators)
        is_stilted = stilted_score > 0.6

        suggestions = []
        if is_stilted:
            suggestions = self._generate_stilted_suggestions(indicators)

        return {
            "is_stilted": is_stilted,
            "score": stilted_score,
            "indicators": indicators,
            "suggestions": suggestions
        }

    async def check_voice_consistency(
        self,
        dialogue: str,
        character_id: int,
        novel_id: int
    ) -> Dict[str, Any]:
        """
        Check dialogue matches character voice

        Args:
            dialogue: Dialogue text
            character_id: Character ID
            novel_id: Novel ID

        Returns:
            Voice consistency result
        """
        # Get character voice profile
        voice_profile = await self._get_voice_profile(character_id, novel_id)

        if not voice_profile:
            return {
                "is_consistent": True,
                "confidence": 0.5,
                "reason": "No voice profile established yet"
            }

        # Analyze match
        consistency_score = self._analyze_voice_match(dialogue, voice_profile)

        return {
            "is_consistent": consistency_score > 0.6,
            "confidence": consistency_score,
            "mismatches": self._identify_voice_mismatches(dialogue, voice_profile)
        }

    async def detect_repetitions(
        self,
        dialogue_lines: List[str]
    ) -> Dict[str, Any]:
        """
        Detect repetitive dialogue patterns

        Args:
            dialogue_lines: List of dialogue lines

        Returns:
            Repetition detection result
        """
        patterns = self._find_repetitive_patterns(dialogue_lines)
        has_repetitions = len(patterns) > 0

        return {
            "has_repetitions": has_repetitions,
            "patterns": patterns,
            "severity": "high" if len(patterns) > 3 else "low"
        }

    def _calculate_naturalness_factors(
        self,
        dialogue: str
    ) -> Dict[str, float]:
        """Calculate naturalness factors"""
        return {
            "sentence_length_variety": self._analyze_sentence_variety(dialogue),
            "vocabulary_naturalness": self._analyze_vocabulary(dialogue),
            "contraction_usage": 1.0 if self._has_contractions(dialogue) else 0.3,
            "fragment_usage": 1.0 if self._has_fragments(dialogue) else 0.5,
            "interruption_naturalness": 0.8,  # Would need context
            "filler_appropriateness": self._analyze_filler_appropriateness(dialogue)
        }

    def _identify_naturalness_issues(
        self,
        dialogue: str,
        factors: Dict[str, float]
    ) -> List[str]:
        """Identify naturalness issues"""
        issues = []

        if factors["contraction_usage"] < 0.5:
            issues.append("Lacks contractions - sounds too formal")

        if factors["sentence_length_variety"] < 0.5:
            issues.append("Monotonous sentence structure")

        if factors["vocabulary_naturalness"] < 0.5:
            issues.append("Unnatural vocabulary choices")

        return issues

    def _has_very_formal_language(self, dialogue: str) -> bool:
        """Check for very formal language"""
        formal_words = ["shall", "forthwith", "hitherto", "heretofore"]
        return any(word in dialogue.lower() for word in formal_words)

    def _has_only_complete_sentences(self, dialogue: str) -> bool:
        """Check if dialogue has only complete sentences"""
        # Simple heuristic: ends with proper punctuation
        sentences = dialogue.split('.')
        return all(s.strip().endswith(('.', '!', '?')) for s in sentences if s.strip())

    def _has_contractions(self, dialogue: str) -> bool:
        """Check for contractions"""
        contractions = ["can't", "won't", "don't", "I'm", "you're", "we're", "they're"]
        return any(cont in dialogue for cont in contractions)

    def _has_overly_complex_vocabulary(self, dialogue: str) -> bool:
        """Check for overly complex vocabulary"""
        complex_words = ["consequently", "nevertheless", "furthermore", "moreover"]
        return sum(1 for word in complex_words if word in dialogue.lower()) >= 2

    def _has_perfectly_formal_grammar(self, dialogue: str) -> bool:
        """Check for perfectly formal grammar"""
        # No fragments, no starting with conjunctions, etc.
        return not self._has_fragments(dialogue)

    def _has_fragments(self, dialogue: str) -> bool:
        """Check for sentence fragments (natural in dialogue)"""
        # Fragments often start with lowercase or don't end with punctuation
        lines = dialogue.split('.')
        return any(line.strip()[0].islower() if line.strip() else False for line in lines)

    def _generate_stilted_suggestions(
        self,
        indicators: Dict[str, bool]
    ) -> List[str]:
        """Generate suggestions for stilted dialogue"""
        suggestions = []

        if indicators["no_contractions"]:
            suggestions.append("Add contractions to sound more natural")

        if indicators["very_formal"]:
            suggestions.append("Use more casual, everyday language")

        if indicators["complete_sentences"]:
            suggestions.append("Use sentence fragments or interruptions")

        return suggestions

    async def _get_voice_profile(
        self,
        character_id: int,
        novel_id: int
    ) -> Optional[CharacterVoice]:
        """Get character voice profile"""
        # In real system, query database
        return None

    def _analyze_voice_match(
        self,
        dialogue: str,
        voice_profile: CharacterVoice
    ) -> float:
        """Analyze how well dialogue matches voice profile"""
        # In real system, analyze against profile
        return 0.7

    def _identify_voice_mismatches(
        self,
        dialogue: str,
        voice_profile: CharacterVoice
    ) -> List[str]:
        """Identify voice mismatches"""
        # In real system, analyze mismatches
        return []

    def _analyze_sentence_variety(self, dialogue: str) -> float:
        """Analyze sentence length variety"""
        sentences = dialogue.split('.')
        if len(sentences) < 2:
            return 0.5

        lengths = [len(s.split()) for s in sentences if s.strip()]
        if len(lengths) < 2:
            return 0.5

        # Calculate variance
        avg_length = sum(lengths) / len(lengths)
        variance = sum((l - avg_length) ** 2 for l in lengths) / len(lengths)

        # Normalize to 0-1
        return min(variance / 10.0, 1.0)

    def _analyze_vocabulary(self, dialogue: str) -> float:
        """Analyze vocabulary naturalness"""
        words = dialogue.split()
        if not words:
            return 0.5

        # Count complex words
        complex_count = sum(1 for word in words if len(word) > 12)

        # Lower complex word ratio = more natural
        complex_ratio = complex_count / len(words)
        return max(0.0, 1.0 - (complex_ratio * 5))

    def _analyze_filler_appropriateness(self, dialogue: str) -> float:
        """Analyze if filler words are used appropriately"""
        fillers = ["um", "uh", "like", "you know"]
        filler_count = sum(1 for filler in fillers if filler in dialogue.lower())

        words = dialogue.split()
        if not words:
            return 0.5

        filler_ratio = filler_count / len(words)

        # Some fillers are natural, too many are bad
        if filler_ratio <= 0.05:
            return 1.0
        elif filler_ratio <= 0.1:
            return 0.7
        else:
            return 0.4

    def _find_repetitive_patterns(
        self,
        dialogue_lines: List[str]
    ) -> List[Dict[str, Any]]:
        """Find repetitive patterns"""
        patterns = []

        # Check for repeated phrases
        phrase_counts = {}
        for line in dialogue_lines:
            words = line.lower().split()
            for i in range(len(words) - 2):
                phrase = " ".join(words[i:i+3])
                phrase_counts[phrase] = phrase_counts.get(phrase, 0) + 1

        # Find phrases that appear multiple times
        for phrase, count in phrase_counts.items():
            if count >= 2:
                patterns.append({
                    "phrase": phrase,
                    "count": count,
                    "type": "repeated_phrase"
                })

        return patterns


class SubtextAnalyzer:
    """
    Analyze subtext in dialogue

    Features:
    - Subtext detection
    - Emotional undertone analysis
    - Improvement suggestions
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def analyze_subtext(
        self,
        dialogue: str
    ) -> Dict[str, Any]:
        """
        Analyze subtext in dialogue

        Args:
            dialogue: Dialogue text

        Returns:
            Subtext analysis
        """
        has_subtext = self._has_subtext(dialogue)

        if has_subtext:
            implied_emotions = self._infer_implied_emotions(dialogue)
            meaning_beneath = self._interpret_meaning_beneath(dialogue)
        else:
            implied_emotions = []
            meaning_beneath = "Dialogue is literal"

        return {
            "has_subtext": has_subtext,
            "implied_emotions": implied_emotions,
            "meaning_beneath": meaning_beneath,
            "subtext_depth": 0.8 if has_subtext else 0.2
        }

    async def analyze_undertones(
        self,
        dialogue: str
    ) -> Dict[str, Any]:
        """
        Analyze emotional undertones

        Args:
            dialogue: Dialogue text

        Returns:
            Undertone analysis
        """
        primary = self._detect_primary_emotion(dialogue)
        hidden = self._detect_hidden_emotions(dialogue)

        return {
            "primary_emotion": primary,
            "hidden_emotions": hidden,
            "tension_level": self._calculate_tension(dialogue)
        }

    async def suggest_improvements(
        self,
        dialogue: str
    ) -> List[Dict[str, Any]]:
        """
        Suggest subtext improvements

        Args:
            dialogue: Dialogue text

        Returns:
            Improvement suggestions
        """
        if self._is_on_the_nose(dialogue):
            return [
                {
                    "improved_dialogue": self._add_subtext(dialogue),
                    "explanation": "Added subtext by making dialogue more indirect"
                }
            ]

        return []

    def _has_subtext(self, dialogue: str) -> bool:
        """Check if dialogue has subtext"""
        # Signs of subtext: indirectness, contradiction, understatement
        return (
            self._has_understatement(dialogue) or
            self._has_contradiction(dialogue) or
            self._has_indirectness(dialogue)
        )

    def _infer_implied_emotions(self, dialogue: str) -> List[str]:
        """Infer implied emotions"""
        emotions = []

        dialogue_lower = dialogue.lower()

        if "fine" in dialogue_lower and "!" in dialogue:
            emotions.append("suppressed anger")

        if "whatever" in dialogue_lower:
            emotions.append("disinterest or dismissal")

        if "sure" in dialogue_lower and "?" not in dialogue and "!" not in dialogue:
            emotions.append("reluctance")

        return emotions

    def _interpret_meaning_beneath(self, dialogue: str) -> str:
        """Interpret meaning beneath dialogue"""
        # Simple heuristic-based interpretation
        if "fine" in dialogue.lower():
            return "Not actually fine - likely upset"
        elif "whatever" in dialogue.lower():
            return "Giving up or doesn't care"
        else:
            return "Needs more context to interpret"

    def _detect_primary_emotion(self, dialogue: str) -> str:
        """Detect primary emotion"""
        dialogue_lower = dialogue.lower()

        if any(word in dialogue_lower for word in ["hate", "angry", "furious"]):
            return "anger"
        elif any(word in dialogue_lower for word in ["sad", "upset", "hurt"]):
            return "sadness"
        elif any(word in dialogue_lower for word in ["happy", "great", "wonderful"]):
            return "happiness"
        else:
            return "neutral"

    def _detect_hidden_emotions(self, dialogue: str) -> List[str]:
        """Detect hidden emotions"""
        hidden = []

        if "really" in dialogue.lower() and "!" in dialogue:
            hidden.append("sarcasm")

        if "fine" in dialogue.lower():
            hidden.append("suppressed emotion")

        return hidden

    def _calculate_tension(self, dialogue: str) -> float:
        """Calculate tension level (0-1)"""
        tension_indicators = ["...", "—", "but", "however", "although"]
        tension = sum(1 for indicator in tension_indicators if indicator in dialogue.lower())

        return min(tension / 3.0, 1.0)

    def _is_on_the_nose(self, dialogue: str) -> bool:
        """Check if dialogue is too direct/on-the-nose"""
        # On-the-nose dialogue states emotions directly
        emotion_words = ["i am angry", "i'm sad", "i feel", "i am happy"]
        return any(emotion in dialogue.lower() for emotion in emotion_words)

    def _add_subtext(self, dialogue: str) -> str:
        """Add subtext to on-the-nose dialogue"""
        # Simple transformation
        if "i am angry" in dialogue.lower():
            return "Oh, that's just great."
        elif "i'm sad" in dialogue.lower():
            return "I'll be fine."
        else:
            return dialogue

    def _has_understatement(self, dialogue: str) -> bool:
        """Check for understatement"""
        understatements = ["not bad", "could be worse", "it's fine"]
        return any(ustmt in dialogue.lower() for ustmt in understatements)

    def _has_contradiction(self, dialogue: str) -> bool:
        """Check for contradiction (words vs meaning)"""
        contradictions = ["fine.", "great.", "sure."]
        return (
            any(cont in dialogue.lower() for cont in contradictions) and
            ("!" in dialogue or "..." in dialogue)
        )

    def _has_indirectness(self, dialogue: str) -> bool:
        """Check for indirectness"""
        indirect_markers = ["i guess", "maybe", "sort of", "kind of"]
        return any(marker in dialogue.lower() for marker in indirect_markers)


class ExpositionDetector:
    """
    Detect exposition in dialogue

    Features:
    - Exposition detection
    - "As You Know, Bob" detection
    - Alternative suggestions
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def detect_exposition(
        self,
        dialogue: str
    ) -> Dict[str, Any]:
        """
        Detect exposition in dialogue

        Args:
            dialogue: Dialogue text

        Returns:
            Exposition detection result
        """
        is_exposition = self._is_exposition(dialogue)
        confidence = self._calculate_exposition_confidence(dialogue)

        return {
            "is_exposition": is_exposition,
            "confidence": confidence,
            "type": self._classify_exposition_type(dialogue)
        }

    async def detect_as_you_know_bob(
        self,
        dialogue: str
    ) -> Dict[str, Any]:
        """
        Detect 'As You Know, Bob' exposition

        Args:
            dialogue: Dialogue text

        Returns:
            AYKB detection result
        """
        aykb_phrases = [
            "as you know",
            "remember",
            "as we discussed",
            "you'll recall",
            "needless to say"
        ]

        has_aykb = any(phrase in dialogue.lower() for phrase in aykb_phrases)

        suggestions = []
        if has_aykb:
            suggestions = [
                "Remove the exposition and show it through action",
                "Have characters discover information together",
                "Use internal monologue or narration instead"
            ]

        return {
            "is_aykb": has_aykb,
            "suggestions": suggestions
        }

    async def suggest_alternatives(
        self,
        exposition_dialogue: str
    ) -> List[Dict[str, Any]]:
        """
        Suggest alternatives to exposition

        Args:
            exposition_dialogue: Exposition-heavy dialogue

        Returns:
            Alternative suggestions
        """
        return [
            {
                "alternative": "Show through action",
                "example": "Instead of explaining, have characters experience it"
            },
            {
                "alternative": "Use narration",
                "example": "Move background info to narrative description"
            },
            {
                "alternative": "Reveal gradually",
                "example": "Drip-feed information through conflict"
            }
        ]

    def _is_exposition(self, dialogue: str) -> bool:
        """Check if dialogue is exposition"""
        # Signs of exposition
        exposition_signs = [
            self._has_background_info(dialogue),
            self._explains_known_facts(dialogue),
            self._is_info_dump(dialogue)
        ]

        return any(exposition_signs)

    def _calculate_exposition_confidence(self, dialogue: str) -> float:
        """Calculate confidence that dialogue is exposition"""
        # Count exposition indicators
        indicators = 0

        if "as you know" in dialogue.lower():
            indicators += 1
        if "remember" in dialogue.lower():
            indicators += 1
        if self._has_complex_explanation(dialogue):
            indicators += 1

        return min(indicators / 3.0, 1.0)

    def _classify_exposition_type(self, dialogue: str) -> str:
        """Classify type of exposition"""
        if "as you know" in dialogue.lower():
            return "as_you_know_bob"
        elif "remember" in dialogue.lower():
            return "reminder_exposition"
        elif self._has_background_info(dialogue):
            return "background_exposition"
        else:
            return "unknown"

    def _has_background_info(self, dialogue: str) -> bool:
        """Check for background information"""
        background_markers = ["years ago", "when we were", "back in", "before"]
        return any(marker in dialogue.lower() for marker in background_markers)

    def _explains_known_facts(self, dialogue: str) -> bool:
        """Check if dialogue explains facts characters already know"""
        # Simple heuristic: long sentences with explanatory words
        return (
            len(dialogue) > 100 and
            ("because" in dialogue.lower() or "since" in dialogue.lower())
        )

    def _is_info_dump(self, dialogue: str) -> bool:
        """Check if dialogue is an info dump"""
        # Very long dialogue with multiple clauses
        return len(dialogue) > 150

    def _has_complex_explanation(self, dialogue: str) -> bool:
        """Check for complex explanation"""
        # Multiple sentences with connecting words
        connecting_words = ["because", "therefore", "however", "although"]
        return sum(1 for word in connecting_words if word in dialogue.lower()) >= 2


class DialogueImprover:
    """
    Improve dialogue quality

    Features:
    - Naturalness improvement
    - Character voice addition
    - Alternative suggestions
    """

    def __init__(self, db: AsyncSession):
        self.db = db
        self.analyzer = DialogueAnalyzer(db)

    async def improve_naturalness(
        self,
        dialogue: str,
        character_id: int,
        novel_id: int
    ) -> Dict[str, Any]:
        """
        Improve dialogue naturalness

        Args:
            dialogue: Original dialogue
            character_id: Character ID
            novel_id: Novel ID

        Returns:
            Improvement result
        """
        # Analyze current naturalness
        analysis = await self.analyzer.analyze_naturalness(dialogue)

        if analysis["score"] > 0.7:
            return {
                "improved_dialogue": dialogue,
                "explanation": "Dialogue is already natural"
            }

        # Apply improvements
        improved = dialogue

        # Add contractions
        improved = self._add_contractions(improved)

        # Simplify overly formal language
        improved = self._simplify_language(improved)

        # Add sentence fragments
        improved = self._add_fragments(improved)

        return {
            "improved_dialogue": improved,
            "explanation": "Added contractions, simplified language, added natural flow"
        }

    async def add_character_voice(
        self,
        dialogue: str,
        character_id: int,
        novel_id: int
    ) -> Dict[str, Any]:
        """
        Add character voice to dialogue

        Args:
            dialogue: Generic dialogue
            character_id: Character ID
            novel_id: Novel ID

        Returns:
            Voiced dialogue
        """
        # Get character voice profile
        voice_profile = await self.analyzer._get_voice_profile(character_id, novel_id)

        if not voice_profile:
            return {
                "voiced_dialogue": dialogue,
                "explanation": "No voice profile available"
            }

        voiced = dialogue

        # Apply voice characteristics
        if voice_profile.formality > 0.7:
            voiced = self._make_formal(voiced)
        elif voice_profile.formality < 0.3:
            voiced = self._make_casual(voiced)

        # Add catchphrases if appropriate
        if voice_profile.catchphrases:
            voiced = self._maybe_add_catchphrase(voiced, voice_profile.catchphrases[0])

        return {
            "voiced_dialogue": voiced,
            "explanation": "Applied character voice profile"
        }

    async def suggest_alternatives(
        self,
        dialogue: str,
        character_id: int,
        emotion: str,
        intensity: float
    ) -> List[Dict[str, Any]]:
        """
        Suggest dialogue alternatives

        Args:
            dialogue: Original dialogue
            character_id: Character ID
            emotion: Target emotion
            intensity: Emotion intensity (0-1)

        Returns:
            Alternative suggestions
        """
        alternatives = []

        # Generate alternatives based on emotion
        if emotion == "anger":
            if intensity > 0.7:
                alternatives.append({
                    "dialogue": self._intensify_anger(dialogue),
                    "tone": "intense anger"
                })
            else:
                alternatives.append({
                    "dialogue": self._add_cold_anger(dialogue),
                    "tone": "cold anger"
                })
        elif emotion == "sadness":
            alternatives.append({
                "dialogue": self._add_sadness(dialogue),
                "tone": "sad"
            })

        return alternatives

    def _add_contractions(self, dialogue: str) -> str:
        """Add contractions to dialogue"""
        replacements = {
            "I am": "I'm",
            "you are": "you're",
            "do not": "don't",
            "cannot": "can't",
            "will not": "won't",
            "is not": "isn't"
        }

        for formal, contraction in replacements.items():
            dialogue = dialogue.replace(formal, contraction)

        return dialogue

    def _simplify_language(self, dialogue: str) -> str:
        """Simplify overly formal language"""
        simplifications = {
            "shall": "will",
            "forthwith": "right away",
            "hitherto": "until now",
            "nevertheless": "still",
            "furthermore": "also"
        }

        words = dialogue.split()
        simplified = []

        for word in words:
            lower_word = word.lower()
            if lower_word in simplifications:
                # Preserve capitalization
                if word[0].isupper():
                    simplified.append(simplifications[lower_word].capitalize())
                else:
                    simplified.append(simplifications[lower_word])
            else:
                simplified.append(word)

        return " ".join(simplified)

    def _add_fragments(self, dialogue: str) -> str:
        """Add sentence fragments for naturalness"""
        # Add a trailing fragment
        if "." in dialogue:
            sentences = dialogue.split(".")
            if len(sentences) > 1:
                # Make last sentence a fragment
                sentences[-1] = sentences[-1].strip()
                if sentences[-1] and sentences[-1][-1] in ".!?":
                    sentences[-1] = sentences[-1][:-1]

                return ". ".join(sentences[:-1]) + "... " + sentences[-1]

        return dialogue

    def _make_formal(self, dialogue: str) -> str:
        """Make dialogue more formal"""
        # Remove contractions
        formal = dialogue.replace("n't", " not").replace("'m", " am").replace("'re", " are")
        return formal

    def _make_casual(self, dialogue: str) -> str:
        """Make dialogue more casual"""
        # Add contractions, slang, fillers
        casual = self._add_contractions(dialogue)
        casual = casual.replace("very", "pretty")
        return casual

    def _maybe_add_catchphrase(self, dialogue: str, catchphrase: str) -> str:
        """Maybe add character catchphrase"""
        # 30% chance to add catchphrase
        import random
        if random.random() < 0.3:
            return dialogue + f" {catchphrase}"
        return dialogue

    def _intensify_anger(self, dialogue: str) -> str:
        """Intensify angry dialogue"""
        # Add intensifiers and exclamation marks
        if not dialogue.endswith("!"):
            dialogue = dialogue + "!"

        intensifiers = ["damn", "hell", "really"]
        intensifier = intensifiers[0]  # Pick one

        words = dialogue.split()
        if len(words) > 2:
            words.insert(1, intensifier)
            return " ".join(words)

        return dialogue

    def _add_cold_anger(self, dialogue: str) -> str:
        """Add cold anger to dialogue"""
        # Short, terse
        words = dialogue.split()
        return " ".join(words[:min(6, len(words))])

    def _add_sadness(self, dialogue: str) -> str:
        """Add sadness to dialogue"""
        # Add hesitation, trailing off
        if dialogue[-1] not in ".!?":
            dialogue = dialogue + "..."

        return dialogue


class ConversationFlow:
    """
    Analyze conversation flow

    Features:
    - Pacing analysis
    - Interruption detection
    - Turn-taking analysis
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def analyze_pacing(
        self,
        conversation: List[Dict[str, str]]
    ) -> Dict[str, Any]:
        """
        Analyze conversation pacing

        Args:
            conversation: List of dialogue turns

        Returns:
            Pacing analysis
        """
        # Calculate dialogue lengths
        lengths = [len(turn["dialogue"].split()) for turn in conversation]

        if not lengths:
            return {
                "pacing_score": 0.5,
                "rhythm_issues": []
            }

        # Calculate variety
        avg_length = sum(lengths) / len(lengths)
        variety = sum(abs(l - avg_length) for l in lengths) / len(lengths)

        pacing_score = min(variety / 20.0, 1.0)

        rhythm_issues = []
        if variety < 5:
            rhythm_issues.append("Monotonous dialogue length")

        return {
            "pacing_score": pacing_score,
            "rhythm_issues": rhythm_issues,
            "avg_length": avg_length
        }

    async def detect_interruptions(
        self,
        conversation: List[Dict[str, str]]
    ) -> Dict[str, Any]:
        """
        Detect interruptions in conversation

        Args:
            conversation: List of dialogue turns

        Returns:
            Interruption detection result
        """
        interruptions = []

        for i, turn in enumerate(conversation):
            dialogue = turn["dialogue"]

            # Signs of interruption
            if dialogue.endswith("—"):
                interruptions.append({
                    "position": i,
                    "speaker": turn["speaker"],
                    "type": "cut_off"
                })

            if "..." in dialogue and len(dialogue) < 50:
                interruptions.append({
                    "position": i,
                    "speaker": turn["speaker"],
                    "type": "trailing_off"
                })

        return {
            "has_interruptions": len(interruptions) > 0,
            "interruption_points": interruptions
        }

    async def analyze_turn_taking(
        self,
        conversation: List[Dict[str, str]]
    ) -> Dict[str, Any]:
        """
        Analyze turn-taking patterns

        Args:
            conversation: List of dialogue turns

        Returns:
            Turn-taking analysis
        """
        # Count turns per speaker
        speaker_counts = {}
        for turn in conversation:
            speaker = turn["speaker"]
            speaker_counts[speaker] = speaker_counts.get(speaker, 0) + 1

        total_turns = len(conversation)

        # Calculate balance
        if len(speaker_counts) <= 1:
            balance = 1.0
        else:
            counts = list(speaker_counts.values())
            balance = 1.0 - (max(counts) - min(counts)) / total_turns

        # Find dominant speaker
        dominant = max(speaker_counts, key=speaker_counts.get) if speaker_counts else None

        return {
            "balance": balance,
            "dominance": dominant,
            "speaker_counts": speaker_counts
        }


class VoiceProfile:
    """
    Manage character voice profiles

    Features:
    - Create profile from samples
    - Update profile
    - Check dialogue match
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_profile(
        self,
        character_id: int,
        character_name: str,
        novel_id: int,
        sample_dialogue: List[str]
    ) -> CharacterVoice:
        """
        Create voice profile from samples

        Args:
            character_id: Character ID
            character_name: Character name
            novel_id: Novel ID
            sample_dialogue: Sample dialogue lines

        Returns:
            Character voice profile
        """
        # Analyze samples
        profile_data = self._analyze_samples(sample_dialogue)

        voice = CharacterVoice(
            character_id=character_id,
            character_name=character_name,
            novel_id=novel_id,
            **profile_data
        )

        # In real system, save to database
        return voice

    async def update_profile(
        self,
        character_id: int,
        novel_id: int,
        new_dialogue: List[str]
    ) -> bool:
        """
        Update voice profile with new dialogue

        Args:
            character_id: Character ID
            novel_id: Novel ID
            new_dialogue: New dialogue samples

        Returns:
            True if updated
        """
        # In real system, update database
        return True

    async def check_match(
        self,
        character_id: int,
        dialogue: str,
        novel_id: int
    ) -> Dict[str, Any]:
        """
        Check if dialogue matches voice profile

        Args:
            character_id: Character ID
            dialogue: Dialogue to check
            novel_id: Novel ID

        Returns:
            Match result
        """
        # Get profile
        profile = await self._get_profile(character_id, novel_id)

        if not profile:
            return {
                "similarity_score": 0.5,
                "is_match": False,
                "reason": "No profile exists"
            }

        # Calculate similarity
        similarity = self._calculate_similarity(dialogue, profile)

        return {
            "similarity_score": similarity,
            "is_match": similarity > 0.6,
            "mismatches": []
        }

    def _analyze_samples(self, samples: List[str]) -> Dict[str, Any]:
        """Analyze dialogue samples"""
        # Calculate statistics
        all_text = " ".join(samples)
        words = all_text.split()

        avg_word_length = sum(len(w) for w in words) / len(words) if words else 0

        # Determine vocabulary level
        if avg_word_length > 5:
            vocabulary_level = "advanced"
        elif avg_word_length > 4:
            vocabulary_level = "average"
        else:
            vocabulary_level = "simple"

        # Check for contractions
        has_contractions = any("'" in s for s in samples)

        return {
            "vocabulary_level": vocabulary_level,
            "sentence_structure": "complex" if has_contractions else "simple",
            "formality": 0.5,
            "speech_patterns": [],
            "catchphrases": [],
            "quirks": []
        }

    async def _get_profile(
        self,
        character_id: int,
        novel_id: int
    ) -> Optional[CharacterVoice]:
        """Get voice profile"""
        # In real system, query database
        return None

    def _calculate_similarity(
        self,
        dialogue: str,
        profile: CharacterVoice
    ) -> float:
        """Calculate dialogue similarity to profile"""
        # In real system, calculate similarity
        return 0.7
