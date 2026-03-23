"""
Intelligent Character Voice Distinctiveness Analysis and Differentiation System

This system analyzes character voices to ensure each character has a unique,
recognizable speaking and narrative style.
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


class VoiceFeature(str, Enum):
    """Types of voice features"""
    VOCABULARY_COMPLEXITY = "vocabulary_complexity"
    SENTENCE_LENGTH = "sentence_length"
    SENTENCE_STRUCTURE = "sentence_structure"
    USE_OF_SLANG = "use_of_slang"
    FORMALITY = "formality"
    EMOTIONAL_INTENSITY = "emotional_intensity"
    HESITATION_MARKERS = "hesitation_markers"
    INTERRUPTION_FREQUENCY = "interruption_frequency"
    QUESTION_FREQUENCY = "question_frequency"
    EXCLAMATION_FREQUENCY = "exclamation_frequency"
    METAPHOR_USAGE = "metaphor_usage"


class VoiceType(str, Enum):
    """Categories of character voices"""
    FORMAL_EDUCATED = "formal_educated"
    CASUAL_INFORMAL = "casual_informal"
    AGGRESSIVE_DIRECT = "aggressive_direct"
    PASSIVE_POLITE = "passive_polite"
    MYSTERIOUS_VAGUE = "mysterious_vague"
    ENTHUSIASTIC_ENERGETIC = "enthusiastic_energetic"
    SARCASTIC_WITTY = "sarcastic_witty"
    TECHNICAL_PRECISE = "technical_precise"
    POETIC_LYRICAL = "poetic_lyrical"
    MINIMAL_DIRECT = "minimal_direct"


@dataclass
class CharacterVoiceProfile:
    """Profile of a character's voice"""
    profile_id: str
    content_id: str
    character_id: str
    character_name: str

    # Voice type
    voice_type: VoiceType
    confidence: float = 0.0  # 0-100

    # Linguistic features
    avg_word_length: float = 0.0
    avg_sentence_length: float = 0.0
    vocabulary_richness: float = 0.0  # Unique words / total words
    formality_score: float = 0.0  # 0-100

    # Dialogue patterns
    uses_contractions: bool = True
    uses_slang: bool = False
    hesitation_markers: List[str] = field(default_factory=list)  # um, uh, etc.
    catch_phrases: List[str] = field(default_factory=list)  # Repeated phrases

    # Emotional markers
    exclamation_ratio: float = 0.0  # Exclamations per sentence
    question_ratio: float = 0.0
    intensifier_usage: float = 0.0  # very, really, quite

    # Sample dialogue
    sample_lines: List[str] = field(default_factory=list)

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class VoiceSimilarity:
    """Similarity between two character voices"""
    similarity_id: str
    content_id: str

    # Characters being compared
    character_1: str
    character_2: str

    # Similarity metrics
    overall_similarity: float  # 0-100, 100 = identical
    vocabulary_similarity: float
    structure_similarity: float
    tone_similarity: float

    # Concern level
    is_too_similar: bool = False
    concern_level: str = "none"  # none, low, medium, high

    # Recommendations
    differentiation_suggestions: List[str] = field(default_factory=list)

    # Metadata
    analyzed_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class VoiceDistinctivenessReport:
    """Complete voice distinctiveness report"""
    report_id: str
    content_id: str
    chapter_id: int

    # Overall assessment
    distinctiveness_score: float  # 0-100, higher = more distinct
    character_count: int = 0

    # Character profiles
    voice_profiles: List[CharacterVoiceProfile] = field(default_factory=list)

    # Similarity matrix
    similarity_matrix: List[VoiceSimilarity] = field(default_factory=list)

    # Issues
    problematic_pairs: List[Tuple[str, str]] = field(default_factory=list)  # Character pairs that sound too similar
    suggestions: List[str] = field(default_factory=list)

    # Metadata
    analyzed_at: datetime = field(default_factory=datetime.utcnow)


class CharacterVoiceAnalyzer:
    """Analyze character voice patterns"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def analyze_character_voice(
        self,
        character_name: str,
        dialogue_lines: List[str],
        content_id: str
    ) -> CharacterVoiceProfile:
        """Analyze a character's voice from their dialogue"""

        if not dialogue_lines:
            return CharacterVoiceProfile(
                profile_id=f"voice_{random.randint(1000, 9999)}",
                content_id=content_id,
                character_id="",
                character_name=character_name,
                voice_type=VoiceType.CASUAL_INFORMAL,
                confidence=0.0
            )

        # Analyze linguistic features
        all_words = []
        all_sentences = []

        for line in dialogue_lines:
            words = line.split()
            all_words.extend(words)
            sentences = re.split(r'[.!?]+', line)
            all_sentences.extend([s.strip() for s in sentences if s.strip()])

        if not all_words:
            word_lengths = [0]
        else:
            word_lengths = [len(w) for w in all_words]

        avg_word_len = sum(word_lengths) / max(len(word_lengths), 1)

        sentence_lengths = [len(s.split()) for s in all_sentences if s.split()]
        avg_sentence_len = sum(sentence_lengths) / max(len(sentence_lengths), 1) if sentence_lengths else 0

        # Vocabulary richness
        unique_words = len(set(w.lower() for w in all_words))
        vocab_richness = (unique_words / len(all_words)) * 100 if all_words else 0

        # Formality
        formal_indicators = ['cannot', 'do not', 'would not', 'shall', 'thus', 'therefore']
        contractions = ["n't", "'re", "'ll", "'ve", "'m", "'d"]

        formal_count = sum(1 for ind in formal_indicators if ind in ' '.join(all_words).lower())
        contraction_count = sum(1 for c in contractions if c in ' '.join(all_words))

        formality_score = 50 + (formal_count * 10) - (contraction_count * 5)
        formality_score = max(0, min(100, formality_score))

        # Detect patterns
        uses_contractions = contraction_count > 0

        # Slang detection (simplified)
        slang_words = ['gonna', 'wanna', 'kinda', 'sorta', 'yeah', 'nah', 'cool', 'awesome', 'stuff']
        uses_slang = any(word in ' '.join(all_words).lower() for word in slang_words)

        # Hesitation markers
        hesitation_words = ['um', 'uh', 'er', 'ah', 'like', 'you know']
        hesitations_found = [word for word in all_words if word.lower() in hesitation_words]

        # Emotional markers (count from original lines before splitting)
        exclamations = sum(1 for line in dialogue_lines if '!' in line)
        questions = sum(1 for line in dialogue_lines if '?' in line)

        exclamation_ratio = (exclamations / len(all_sentences)) * 100 if all_sentences else 0
        question_ratio = (questions / len(all_sentences)) * 100 if all_sentences else 0

        # Intensifiers
        intensifiers = ['very', 'really', 'quite', 'rather', 'extremely', 'incredibly']
        intensifier_count = sum(1 for word in all_words if word.lower() in intensifiers)
        intensifier_usage = (intensifier_count / len(all_words)) * 100 if all_words else 0

        # Determine voice type
        voice_type = await self._determine_voice_type(
            avg_word_len,
            formality_score,
            exclamation_ratio,
            uses_slang
        )

        return CharacterVoiceProfile(
            profile_id=f"voice_{random.randint(1000, 9999)}",
            content_id=content_id,
            character_id="",
            character_name=character_name,
            voice_type=voice_type,
            confidence=75.0,
            avg_word_length=avg_word_len,
            avg_sentence_length=avg_sentence_len,
            vocabulary_richness=vocab_richness,
            formality_score=formality_score,
            uses_contractions=uses_contractions,
            uses_slang=uses_slang,
            hesitation_markers=hesitations_found,
            sample_lines=dialogue_lines[:5]
        )

    async def _determine_voice_type(
        self,
        avg_word_length: float,
        formality_score: float,
        exclamation_ratio: float,
        uses_slang: bool
    ) -> VoiceType:
        """Determine voice type from features"""

        if formality_score > 70:
            return VoiceType.FORMAL_EDUCATED
        elif exclamation_ratio > 20:
            return VoiceType.ENTHUSIASTIC_ENERGETIC
        elif uses_slang:
            return VoiceType.CASUAL_INFORMAL
        elif avg_word_length > 6:
            return VoiceType.POETIC_LYRICAL
        else:
            return VoiceType.CASUAL_INFORMAL


class VoiceDistinctnessAnalyzer:
    """Analyze distinctiveness between character voices"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def compare_voices(
        self,
        profile1: CharacterVoiceProfile,
        profile2: CharacterVoiceProfile
    ) -> VoiceSimilarity:
        """Compare two character voice profiles"""

        # Calculate similarity in various dimensions
        vocab_diff = abs(profile1.vocabulary_richness - profile2.vocabulary_richness)
        vocab_similarity = max(0, 100 - vocab_diff * 2)

        structure_diff = abs(profile1.avg_sentence_length - profile2.avg_sentence_length)
        structure_similarity = max(0, 100 - structure_diff * 5)

        tone_diff = abs(profile1.formality_score - profile2.formality_score)
        tone_similarity = max(0, 100 - tone_diff)

        # Overall similarity (weighted average)
        overall_similarity = (
            vocab_similarity * 0.3 +
            structure_similarity * 0.3 +
            tone_similarity * 0.4
        )

        # Determine if too similar
        is_too_similar = overall_similarity > 85
        concern_level = "none"
        if overall_similarity > 90:
            concern_level = "high"
        elif overall_similarity > 85:
            concern_level = "medium"
        elif overall_similarity > 75:
            concern_level = "low"

        # Generate suggestions
        suggestions = []
        if is_too_similar:
            if profile1.voice_type == profile2.voice_type:
                suggestions.append(f"Give {profile2.character_name} a different voice type than {profile1.character_name}")

            if abs(profile1.avg_sentence_length - profile2.avg_sentence_length) < 3:
                suggestions.append(f"Vary sentence lengths - make {profile1.character_name} use shorter/longer sentences than {profile2.character_name}")

            if abs(profile1.formality_score - profile2.formality_score) < 15:
                suggestions.append(f"Adjust formality - make one character more formal and the other more casual")

        return VoiceSimilarity(
            similarity_id=f"sim_{random.randint(1000, 9999)}",
            content_id=profile1.content_id,
            character_1=profile1.character_name,
            character_2=profile2.character_name,
            overall_similarity=overall_similarity,
            vocabulary_similarity=vocab_similarity,
            structure_similarity=structure_similarity,
            tone_similarity=tone_similarity,
            is_too_similar=is_too_similar,
            concern_level=concern_level,
            differentiation_suggestions=suggestions
        )


class VoiceSuggestionGenerator:
    """Generate suggestions for differentiating character voices"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def generate_voice_suggestions(
        self,
        profile: CharacterVoiceProfile
    ) -> Dict[str, Any]:
        """Generate suggestions to enhance character voice"""

        suggestions = {
            "character_name": profile.character_name,
            "current_voice_type": profile.voice_type.value,
            "suggestions": []
        }

        # Vocabulary suggestions
        if profile.vocabulary_richness < 40:
            suggestions["suggestions"].append({
                "area": "vocabulary",
                "suggestion": "Use a wider variety of words",
                "examples": [
                    f"Instead of repeating common words, use synonyms that fit {profile.character_name}'s personality",
                    f"Give {profile.character_name} specific catchphrases or expressions"
                ]
            })

        # Sentence structure suggestions
        if profile.avg_sentence_length < 8:
            suggestions["suggestions"].append({
                "area": "sentence_structure",
                "suggestion": "Use longer, more complex sentences",
                "examples": [
                    f"Combine short sentences to create flow",
                    f"Use subordinate clauses to show relationships between ideas"
                ]
            })
        elif profile.avg_sentence_length > 20:
            suggestions["suggestions"].append({
                "area": "sentence_structure",
                "suggestion": "Use shorter, punchier sentences",
                "examples": [
                    f"Break up long thoughts for impact",
                    f"Use fragments for emphasis"
                ]
            })

        # Tone suggestions
        if profile.formality_score > 70:
            suggestions["suggestions"].append({
                "area": "tone",
                "suggestion": "Consider making the voice more accessible",
                "examples": [
                    "Use contractions (I'm, don't, won't)",
                    "Simplify vocabulary",
                    "Add personal opinions and reactions"
                ]
            })

        return suggestions


class CharacterVoiceSystem:
    """Main character voice analysis system"""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.voice_analyzer = CharacterVoiceAnalyzer(db)
        self.distinctness_analyzer = VoiceDistinctnessAnalyzer(db)
        self.suggestion_generator = VoiceSuggestionGenerator(db)

    async def analyze_character_voices(
        self,
        content_id: str,
        chapter_id: int,
        character_dialogue: Dict[str, List[str]]  # character_name -> dialogue_lines
    ) -> VoiceDistinctivenessReport:
        """Analyze all character voices in chapter"""

        # Analyze each character
        profiles = []
        for char_name, dialogue_lines in character_dialogue.items():
            profile = await self.voice_analyzer.analyze_character_voice(
                char_name,
                dialogue_lines,
                content_id
            )
            profiles.append(profile)

        # Compare all pairs
        similarities = []
        problematic_pairs = []

        for i in range(len(profiles)):
            for j in range(i + 1, len(profiles)):
                similarity = await self.distinctness_analyzer.compare_voices(
                    profiles[i],
                    profiles[j]
                )
                similarities.append(similarity)

                if similarity.is_too_similar:
                    problematic_pairs.append((profiles[i].character_name, profiles[j].character_name))

        # Calculate overall distinctiveness score
        if similarities:
            avg_similarity = sum(s.overall_similarity for s in similarities) / len(similarities)
            distinctiveness_score = 100 - avg_similarity
        else:
            distinctiveness_score = 100

        # Generate suggestions
        suggestions = []
        if problematic_pairs:
            suggestions.append(f"The following character pairs sound too similar: {', '.join([f'{p[0]}-{p[1]}' for p in problematic_pairs])}")

        if distinctiveness_score < 70:
            suggestions.append("Overall voice distinctiveness is low - consider giving each character a more unique voice")

        # Generate specific suggestions for problematic characters
        for char1, char2 in problematic_pairs:
            char1_profile = next(p for p in profiles if p.character_name == char1)
            char1_suggestions = await self.suggestion_generator.generate_voice_suggestions(char1_profile)

            if char1_suggestions["suggestions"]:
                suggestions.append(f"\nSuggestions for {char1}:")
                for suggestion in char1_suggestions["suggestions"]:
                    suggestions.append(f"  - {suggestion['area']}: {suggestion['suggestion']}")

        return VoiceDistinctivenessReport(
            report_id=f"report_{random.randint(1000, 9999)}",
            content_id=content_id,
            chapter_id=chapter_id,
            distinctiveness_score=distinctiveness_score,
            character_count=len(profiles),
            voice_profiles=profiles,
            similarity_matrix=similarities,
            problematic_pairs=problematic_pairs,
            suggestions=suggestions
        )

    async def generate_summary(
        self,
        report: VoiceDistinctivenessReport
    ) -> str:
        """Generate human-readable summary"""

        lines = [
            f"Character Voice Distinctiveness Report",
            f"Overall Score: {report.distinctiveness_score:.1f}/100",
            f"Characters Analyzed: {report.character_count}",
            "",
        ]

        if report.problematic_pairs:
            lines.append("⚠️  Problematic Voice Similarities:")
            for char1, char2 in report.problematic_pairs:
                lines.append(f"  - {char1} and {char2} sound too similar")
            lines.append("")

        lines.append("Character Voice Profiles:")
        for profile in report.voice_profiles:
            lines.append(f"\n{profile.character_name}:")
            lines.append(f"  Voice Type: {profile.voice_type.value}")
            lines.append(f"  Avg Word Length: {profile.avg_word_length:.1f}")
            lines.append(f"  Avg Sentence Length: {profile.avg_sentence_length:.1f}")
            lines.append(f"  Vocabulary Richness: {profile.vocabulary_richness:.1f}%")
            lines.append(f"  Formality: {profile.formality_score:.0f}/100")

        lines.append("\n" + "="*60 + "\n")
        lines.append("Recommendations:")
        for suggestion in report.suggestions:
            lines.append(f"  {suggestion}")

        return "\n".join(lines)
