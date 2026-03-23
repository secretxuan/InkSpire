"""
Intelligent Dialogue Quality Analysis and Optimization System

This system analyzes dialogue for authenticity, functionality, and diversity,
ensuring conversations feel natural, serve purposes, and differentiate characters.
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


class DialoguePurpose(str, Enum):
    """Purposes that dialogue can serve"""
    PLOT_ADVANCEMENT = "plot_advancement"  # Moves story forward
    CHARACTER_REVELATION = "character_revelation"  # Reveals character traits
    INFORMATION_DELIVERY = "information_delivery"  # Conveys information
    EMOTIONAL_EXPRESSION = "emotional_expression"  # Shows feelings
    CONFLICT_GENERATION = "conflict_generation"  # Creates tension
    RELATIONSHIP_BUILDING = "relationship_building"  # Develops relationships
    ATMOSPHERE_SETTING = "atmosphere_setting"  # Establishes mood
    THEMATIC_REINFORCEMENT = "thematic_reinforcement"  # Supports themes


class DialogueQuality(str, Enum):
    """Quality dimensions for dialogue"""
    AUTHENTICITY = "authenticity"  # Sounds natural/realistic
    FUNCTIONALITY = "functionality"  # Serves clear purpose
    DISTINCTIVENESS = "distinctiveness"  # Character-specific voice
    EFFICIENCY = "efficiency"  # No wasted words
    SUBTEXT = "subtext"  # Meaning beneath surface
    TENSION = "tension"  # Dramatic engagement
    REVEAL = "reveal"  # Shows character through speech


@dataclass
class DialogueLine:
    """A single line of dialogue"""
    line_id: str
    speaker: str
    text: str
    chapter_number: int
    content_id: str = ""
    position_in_chapter: float = 0.0

    # Analysis results
    word_count: int = 0
    sentence_count: int = 0
    has_action_beat: bool = False
    has_interruption: bool = False
    emotional_tone: Optional[str] = None

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class DialogueAnalysis:
    """Analysis of dialogue quality"""
    analysis_id: str
    dialogue_line: DialogueLine
    content_id: str = ""

    # Quality scores
    authenticity_score: float = 50.0  # 0-100
    functionality_score: float = 50.0  # 0-100
    distinctiveness_score: float = 50.0  # 0-100
    overall_quality_score: float = 50.0  # 0-100

    # Identified purposes
    purposes: List[DialoguePurpose] = field(default_factory=list)

    # Issues and suggestions
    issues: List[str] = field(default_factory=list)
    suggestions: List[str] = field(default_factory=list)

    # Metadata
    analyzed_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class CharacterDialogueProfile:
    """Profile of a character's dialogue patterns"""
    profile_id: str
    content_id: str
    character_name: str

    # Speech patterns
    avg_words_per_line: float = 0.0
    avg_sentences_per_line: float = 0.0
    contraction_ratio: float = 0.0  # 0-1
    slang_ratio: float = 0.0  # 0-1
    question_ratio: float = 0.0  # 0-1
    exclamation_ratio: float = 0.0  # 0-1

    # Vocabulary
    common_words: List[str] = field(default_factory=list)
    unique_phrases: List[str] = field(default_factory=list)
    catch_phrases: List[str] = field(default_factory=list)

    # Emotional range
    emotional_range: float = 50.0  # 0-100

    # Sample lines
    sample_lines: List[str] = field(default_factory=list)

    # Metadata
    line_count: int = 0
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class DialogueInteraction:
    """Analysis of dialogue between characters"""
    interaction_id: str
    content_id: str
    chapter_number: int

    # Participants
    speakers: List[str] = field(default_factory=list)

    # Interaction metrics
    exchange_count: int = 0
    turn_balance: float = 50.0  # 0-100, how balanced is participation
    tension_level: float = 50.0  # 0-100
    emotional_dynamic: str = ""  # e.g., "confrontational", "supportive"

    # Quality assessment
    authenticity_score: float = 50.0  # 0-100
    engagement_score: float = 50.0  # 0-100

    # Issues
    issues: List[str] = field(default_factory=list)
    suggestions: List[str] = field(default_factory=list)

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class DialogueQualityReport:
    """Complete dialogue quality report"""
    report_id: str
    content_id: str
    chapter_count: int

    # Overall metrics
    total_dialogue_lines: int = 0
    unique_speakers: int = 0
    avg_quality_score: float = 50.0

    # Character profiles
    character_profiles: Dict[str, CharacterDialogueProfile] = field(default_factory=dict)

    # Dialogue analyses
    dialogue_analyses: List[DialogueAnalysis] = field(default_factory=list)

    # Interactions
    interactions: List[DialogueInteraction] = field(default_factory=list)

    # Issues and recommendations
    common_issues: List[str] = field(default_factory=list)
    improvement_recommendations: List[str] = field(default_factory=list)

    # Summary
    summary: str = ""

    # Metadata
    generated_at: datetime = field(default_factory=datetime.utcnow)


class AuthenticityAnalyzer:
    """Analyze dialogue authenticity (naturalness)"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def analyze_authenticity(
        self,
        dialogue_line: DialogueLine
    ) -> Tuple[float, List[str]]:
        """Analyze how natural and realistic dialogue sounds"""

        score = 50.0
        issues = []
        suggestions = []

        text = dialogue_line.text

        # Check for natural speech patterns
        contractions = ["n't", "'re", "'ll", "'ve", "'m", "'d"]
        has_contractions = any(c in text for c in contractions)

        if has_contractions:
            score += 10
        else:
            suggestions.append("Consider using contractions for more natural speech")
            issues.append("No contractions - speech sounds formal")

        # Check for filler words (natural in moderation)
        fillers = ['um', 'uh', 'er', 'like', 'you know', 'well']
        filler_count = sum(1 for f in fillers if f in text.lower())

        if 1 <= filler_count <= 2:
            score += 5  # Some fillers are natural
        elif filler_count > 3:
            score -= 10
            issues.append("Too many filler words")
            suggestions.append("Reduce filler words for clearer speech")

        # Check for sentence fragments (common in speech)
        sentences = re.split(r'[.!?]+', text)
        fragment_count = sum(1 for s in sentences if s.strip() and len(s.split()) < 3)

        if fragment_count > 0:
            score += 5  # Fragments are natural in dialogue

        # Check for repetition (unnatural)
        words = text.lower().split()
        word_counts = Counter(words)
        repeated = [word for word, count in word_counts.items() if count > 2 and len(word) > 2]

        if repeated:
            score -= 15
            issues.append(f"Repetitive words: {', '.join(repeated[:3])}")
            suggestions.append("Vary vocabulary to avoid repetition")

        # Check for info-dumping (unnatural exposition)
        if len(text) > 200 and ',' in text:
            complex_sentence_count = text.count(',')
            if complex_sentence_count > 5:
                score -= 10
                issues.append("Overly complex sentence structure")
                suggestions.append("Break up long explanations for more natural speech")

        # Check for formal language (unnatural in dialogue)
        formal_indicators = ['furthermore', 'moreover', 'therefore', 'thus', 'hence']
        if any(ind in text.lower() for ind in formal_indicators):
            score -= 15
            issues.append("Too formal for spoken dialogue")
            suggestions.append("Use more conversational language")

        # Check for questions (natural in dialogue)
        if '?' in text:
            score += 5

        # Check for interruptions or self-corrections
        if '--' in text or '...' in text or '-' in text:
            score += 5  # Shows natural speech patterns

        return max(0, min(100, score)), issues


class FunctionalityAnalyzer:
    """Analyze dialogue functionality (purpose)"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def analyze_functionality(
        self,
        dialogue_line: DialogueLine,
        context: str
    ) -> Tuple[float, List[DialoguePurpose], List[str]]:
        """Analyze what purpose dialogue serves"""

        score = 50.0
        purposes = []
        suggestions = []

        text = dialogue_line.text.lower()

        # Plot advancement
        plot_indicators = ['go', 'come', 'do', 'will', 'must', 'have to', 'need to']
        if any(ind in text for ind in plot_indicators):
            purposes.append(DialoguePurpose.PLOT_ADVANCEMENT)
            score += 10

        # Character revelation
        character_indicators = ['i think', 'i feel', 'i believe', 'i want', 'i love', 'i hate']
        if any(ind in text for ind in character_indicators):
            purposes.append(DialoguePurpose.CHARACTER_REVELATION)
            score += 10

        # Information delivery
        info_indicators = ['said that', 'told me', 'explained', 'showed', 'revealed']
        if any(ind in text for ind in info_indicators):
            purposes.append(DialoguePurpose.INFORMATION_DELIVERY)
            score += 5

        # Emotional expression
        emotion_indicators = ['angry', 'happy', 'sad', 'scared', 'excited', 'love', 'hate']
        if any(ind in text for ind in emotion_indicators):
            purposes.append(DialoguePurpose.EMOTIONAL_EXPRESSION)
            score += 10

        # Conflict generation
        conflict_indicators = ['no', 'not', "can't", "won't", 'stop', 'wrong', 'stupid']
        if any(ind in text for ind in conflict_indicators):
            purposes.append(DialoguePurpose.CONFLICT_GENERATION)
            score += 10

        # Relationship building
        relationship_indicators = ['friend', 'help', 'together', 'trust', 'we', 'us']
        if any(ind in text for ind in relationship_indicators):
            purposes.append(DialoguePurpose.RELATIONSHIP_BUILDING)
            score += 5

        # Check if dialogue has clear purpose
        if not purposes:
            suggestions.append("Dialogue should serve a clear purpose - advance plot, reveal character, or build tension")
            score -= 20
        elif len(purposes) >= 2:
            score += 10  # Bonus for serving multiple purposes

        # Check for meaningless small talk (low functionality)
        small_talk = ['hi', 'hello', 'how are you', 'fine', 'good', 'okay']
        if text.strip() in small_talk or text.strip() + '.' in small_talk:
            if len(purposes) == 0:
                suggestions.append("Pure small talk - add meaningful content or cut for pacing")
                score -= 10

        return max(0, min(100, score)), purposes, suggestions


class DistinctivenessAnalyzer:
    """Analyze dialogue distinctiveness between characters"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def build_character_profile(
        self,
        character_name: str,
        dialogue_lines: List[DialogueLine]
    ) -> CharacterDialogueProfile:
        """Build profile of character's dialogue patterns"""

        if not dialogue_lines:
            return CharacterDialogueProfile(
                profile_id=f"profile_{random.randint(1000, 9999)}",
                content_id="",
                character_name=character_name
            )

        # Calculate averages
        word_counts = [len(line.text.split()) for line in dialogue_lines]
        avg_words = sum(word_counts) / len(word_counts)

        sentence_counts = []
        for line in dialogue_lines:
            sentences = re.split(r'[.!?]+', line.text)
            sentence_counts.append(len([s for s in sentences if s.strip()]))
        avg_sentences = sum(sentence_counts) / len(sentence_counts)

        # Contractions ratio
        lines_with_contractions = sum(
            1 for line in dialogue_lines
            if any(c in line.text for c in ["n't", "'re", "'ll", "'ve"])
        )
        contraction_ratio = lines_with_contractions / len(dialogue_lines)

        # Slang ratio
        slang_words = ['gonna', 'wanna', 'kinda', 'sorta', 'yeah', 'nah', 'cuz']
        lines_with_slang = sum(
            1 for line in dialogue_lines
            if any(s in line.text.lower() for s in slang_words)
        )
        slang_ratio = lines_with_slang / len(dialogue_lines)

        # Question ratio
        questions = sum(1 for line in dialogue_lines if '?' in line.text)
        question_ratio = questions / len(dialogue_lines)

        # Exclamation ratio
        exclamations = sum(1 for line in dialogue_lines if '!' in line.text)
        exclamation_ratio = exclamations / len(dialogue_lines)

        # Common words
        all_words = []
        for line in dialogue_lines:
            all_words.extend(line.text.lower().split())
        common_words = [word for word, count in Counter(all_words).most_common(10)]

        # Sample lines
        sample_lines = [line.text for line in dialogue_lines[:5]]

        return CharacterDialogueProfile(
            profile_id=f"profile_{random.randint(1000, 9999)}",
            content_id=dialogue_lines[0].content_id if dialogue_lines else "",
            character_name=character_name,
            avg_words_per_line=avg_words,
            avg_sentences_per_line=avg_sentences,
            contraction_ratio=contraction_ratio,
            slang_ratio=slang_ratio,
            question_ratio=question_ratio,
            exclamation_ratio=exclamation_ratio,
            common_words=common_words,
            sample_lines=sample_lines,
            line_count=len(dialogue_lines)
        )

    async def compare_character_voices(
        self,
        profile1: CharacterDialogueProfile,
        profile2: CharacterDialogueProfile
    ) -> Tuple[float, List[str]]:
        """Compare two characters' dialogue patterns"""

        # Calculate distinctiveness (higher = more different)
        differences = 0

        # Word length difference
        word_length_diff = abs(profile1.avg_words_per_line - profile2.avg_words_per_line)
        if word_length_diff > 5:
            differences += 1

        # Contraction difference
        contraction_diff = abs(profile1.contraction_ratio - profile2.contraction_ratio)
        if contraction_diff > 0.3:
            differences += 1

        # Slang difference
        slang_diff = abs(profile1.slang_ratio - profile2.slang_ratio)
        if slang_diff > 0.3:
            differences += 1

        # Question ratio difference
        question_diff = abs(profile1.question_ratio - profile2.question_ratio)
        if question_diff > 0.3:
            differences += 1

        # Exclamation ratio difference
        exclamation_diff = abs(profile1.exclamation_ratio - profile2.exclamation_ratio)
        if exclamation_diff > 0.3:
            differences += 1

        # Vocabulary overlap
        words1 = set(profile1.common_words)
        words2 = set(profile2.common_words)
        overlap = len(words1 & words2)
        total = len(words1 | words2)
        if total > 0:
            overlap_ratio = overlap / total
            if overlap_ratio > 0.7:
                differences -= 1  # Penalty for too much overlap

        # Convert to score
        distinctiveness = max(0, min(100, differences * 15))

        # Generate suggestions
        suggestions = []
        if distinctiveness < 40:
            suggestions.append(f"Give {profile1.character_name} and {profile2.character_name} more distinct speech patterns")
            if word_length_diff < 3:
                suggestions.append("Vary average sentence length between characters")
            if overlap_ratio > 0.6:
                suggestions.append("Use different vocabulary for each character")

        return distinctiveness, suggestions


class DialogueQualitySystem:
    """Main dialogue quality analysis system"""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.authenticity_analyzer = AuthenticityAnalyzer(db)
        self.functionality_analyzer = FunctionalityAnalyzer(db)
        self.distinctiveness_analyzer = DistinctivenessAnalyzer(db)

    async def analyze_dialogue_line(
        self,
        dialogue_line: DialogueLine,
        context: str = ""
    ) -> DialogueAnalysis:
        """Analyze a single line of dialogue"""

        # Analyze authenticity
        authenticity_score, authenticity_issues = await self.authenticity_analyzer.analyze_authenticity(dialogue_line)

        # Analyze functionality
        functionality_score, purposes, functionality_suggestions = await self.functionality_analyzer.analyze_functionality(
            dialogue_line,
            context
        )

        # For now, distinctiveness requires comparison - set to baseline
        distinctiveness_score = 50.0

        # Calculate overall quality
        overall_quality = (
            authenticity_score * 0.4 +
            functionality_score * 0.4 +
            distinctiveness_score * 0.2
        )

        # Combine issues and suggestions
        all_issues = authenticity_issues.copy()
        all_suggestions = functionality_suggestions.copy()

        return DialogueAnalysis(
            analysis_id=f"analysis_{random.randint(1000, 9999)}",
            dialogue_line=dialogue_line,
            content_id=dialogue_line.content_id,
            authenticity_score=authenticity_score,
            functionality_score=functionality_score,
            distinctiveness_score=distinctiveness_score,
            overall_quality_score=overall_quality,
            purposes=purposes,
            issues=all_issues,
            suggestions=all_suggestions
        )

    async def analyze_chapter_dialogue(
        self,
        content_id: str,
        chapter_number: int,
        chapter_content: str
    ) -> DialogueQualityReport:
        """Analyze all dialogue in a chapter"""

        # Extract dialogue lines
        dialogue_lines = await self._extract_dialogue(chapter_content, content_id, chapter_number)

        if not dialogue_lines:
            return DialogueQualityReport(
                report_id=f"report_{random.randint(1000, 9999)}",
                content_id=content_id,
                chapter_count=1
            )

        # Analyze each line
        analyses = []
        for line in dialogue_lines:
            analysis = await self.analyze_dialogue_line(line)
            analyses.append(analysis)

        # Build character profiles
        character_dialogue = defaultdict(list)
        for line in dialogue_lines:
            character_dialogue[line.speaker].append(line)

        character_profiles = {}
        for character, lines in character_dialogue.items():
            profile = await self.distinctiveness_analyzer.build_character_profile(character, lines)
            character_profiles[character] = profile

        # Calculate overall metrics
        total_quality = sum(a.overall_quality_score for a in analyses)
        avg_quality = total_quality / len(analyses) if analyses else 50.0

        # Identify common issues
        common_issues = await self._identify_common_issues(analyses)

        # Generate recommendations
        recommendations = await self._generate_recommendations(analyses, character_profiles)

        # Generate summary
        summary = await self._generate_summary(dialogue_lines, analyses, character_profiles, avg_quality)

        return DialogueQualityReport(
            report_id=f"report_{random.randint(1000, 9999)}",
            content_id=content_id,
            chapter_count=1,
            total_dialogue_lines=len(dialogue_lines),
            unique_speakers=len(character_dialogue),
            avg_quality_score=avg_quality,
            character_profiles=character_profiles,
            dialogue_analyses=analyses,
            common_issues=common_issues,
            improvement_recommendations=recommendations,
            summary=summary
        )

    async def _extract_dialogue(
        self,
        content: str,
        content_id: str,
        chapter_number: int
    ) -> List[DialogueLine]:
        """Extract dialogue lines from content"""

        dialogue_lines = []

        # Pattern for dialogue: "Speaker: dialogue" or 'Speaker: dialogue'
        dialogue_pattern = r'(\w+)\s*:\s*"([^"]+)"'

        matches = re.finditer(dialogue_pattern, content)
        for i, match in enumerate(matches):
            speaker = match.group(1)
            text = match.group(2)

            # Find position in content
            position = content.find(match.group(0))
            position_ratio = (position / len(content)) * 100 if content else 0

            line = DialogueLine(
                line_id=f"line_{random.randint(1000, 9999)}",
                speaker=speaker,
                text=text,
                chapter_number=chapter_number,
                position_in_chapter=position_ratio,
                word_count=len(text.split()),
                sentence_count=len(re.split(r'[.!?]+', text))
            )
            dialogue_lines.append(line)

        # If no structured dialogue found, try simple quoted dialogue
        if not dialogue_lines:
            quoted_pattern = r'"([^"]+)"'
            quotes = re.finditer(quoted_pattern, content)

            # Need to infer speakers - for now, use "Unknown"
            for i, match in enumerate(quotes):
                text = match.group(1)
                if len(text.split()) > 2:  # Only substantial dialogue
                    position = content.find(match.group(0))
                    position_ratio = (position / len(content)) * 100 if content else 0

                    line = DialogueLine(
                        line_id=f"line_{random.randint(1000, 9999)}",
                        speaker=f"Speaker{i+1}",
                        text=text,
                        chapter_number=chapter_number,
                        position_in_chapter=position_ratio,
                        word_count=len(text.split()),
                        sentence_count=len(re.split(r'[.!?]+', text))
                    )
                    dialogue_lines.append(line)

        return dialogue_lines

    async def _identify_common_issues(
        self,
        analyses: List[DialogueAnalysis]
    ) -> List[str]:
        """Identify common issues across dialogue"""

        issue_counts = Counter()

        for analysis in analyses:
            for issue in analysis.issues:
                issue_counts[issue] += 1

        # Return issues that appear in multiple dialogues
        common = [issue for issue, count in issue_counts.items() if count >= 2]
        return common[:5]  # Top 5

    async def _generate_recommendations(
        self,
        analyses: List[DialogueAnalysis],
        character_profiles: Dict[str, CharacterDialogueProfile]
    ) -> List[str]:
        """Generate improvement recommendations"""

        recommendations = []

        # Check overall quality
        avg_quality = sum(a.overall_quality_score for a in analyses) / len(analyses) if analyses else 0

        if avg_quality < 50:
            recommendations.append("Overall dialogue quality needs improvement - focus on authenticity and functionality")

        # Check character distinctiveness
        if len(character_profiles) >= 2:
            profiles_list = list(character_profiles.values())
            for i in range(len(profiles_list)):
                for j in range(i + 1, len(profiles_list)):
                    distinctiveness, suggestions = await self.distinctiveness_analyzer.compare_character_voices(
                        profiles_list[i],
                        profiles_list[j]
                    )
                    if distinctiveness < 40:
                        recommendations.extend(suggestions)

        # Check for lack of purpose
        no_purpose_count = sum(1 for a in analyses if not a.purposes)
        if no_purpose_count > len(analyses) * 0.3:
            recommendations.append("Many dialogue lines lack clear purpose - ensure each line advances plot, reveals character, or builds tension")

        return list(set(recommendations))[:10]  # Top 10 unique

    async def _generate_summary(
        self,
        dialogue_lines: List[DialogueLine],
        analyses: List[DialogueAnalysis],
        character_profiles: Dict[str, CharacterDialogueProfile],
        avg_quality: float
    ) -> str:
        """Generate report summary"""

        lines = [
            f"Dialogue Quality Analysis Report",
            f"Dialogue lines analyzed: {len(dialogue_lines)}",
            f"Unique speakers: {len(character_profiles)}",
            f"Average quality score: {avg_quality:.1f}/100",
            ""
        ]

        if character_profiles:
            lines.append("Character Dialogue Profiles:")
            for name, profile in character_profiles.items():
                lines.append(f"\n{name}:")
                lines.append(f"  Avg words per line: {profile.avg_words_per_line:.1f}")
                lines.append(f"  Contraction ratio: {profile.contraction_ratio:.2f}")
                lines.append(f"  Lines spoken: {profile.line_count}")

        if analyses:
            lines.append("\nQuality Breakdown:")
            avg_authenticity = sum(a.authenticity_score for a in analyses) / len(analyses)
            avg_functionality = sum(a.functionality_score for a in analyses) / len(analyses)
            lines.append(f"  Avg authenticity: {avg_authenticity:.1f}/100")
            lines.append(f"  Avg functionality: {avg_functionality:.1f}/100")

        return "\n".join(lines)
