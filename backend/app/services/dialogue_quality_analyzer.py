"""
Intelligent Dialogue Quality Analysis System

This module provides comprehensive analysis of dialogue quality in novels,
ensuring natural-sounding conversations that advance plot and reveal character.

Key features:
- Naturalness detection (speech patterns, contractions, interruptions)
- Character voice consistency tracking
- Purpose analysis (plot advancement, character revelation)
- Exposition detection (info-dumping)
- Subtext analysis (what's unsaid)
- Dialogue tag quality assessment
- Emotional depth in conversation
- Pacing and rhythm of dialogue

Round 189: 智能对话质量分析系统
"""

from typing import Dict, List, Optional, Any, Tuple, Set
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import logging
import re
from collections import defaultdict, Counter

logger = logging.getLogger(__name__)


class DialogueIssueType(str, Enum):
    """Types of dialogue issues"""
    UNNATURAL = "unnatural"  # 不自然的对话
    INCONSISTENT_VOICE = "inconsistent_voice"  # 角色声音不一致
    NO_PURPOSE = "no_purpose"  # 对话无目的
    INFO_DUMP = "info_dump"  # 信息堆砌
    LACK_SUBTEXT = "lack_subtext"  # 缺乏潜台词
    REPETITIVE = "repetitive"  # 重复的对话
    TAG_ISSUE = "tag_issue"  # 对话标签问题
    EMOTIONAL_FLAT = "emotional_flat"  # 情感平淡


class DialogueQuality(str, Enum):
    """Dialogue quality levels"""
    EXCELLENT = "excellent"
    GOOD = "good"
    FAIR = "fair"
    POOR = "poor"


@dataclass
class DialogueLine:
    """A single line of dialogue"""
    character_name: str
    text: str
    line_number: int  # Position in content

    # Metadata
    dialogue_tag: str = ""  # e.g., "said", "whispered"
    has_action_beat: bool = False  # e.g., "she smiled"
    has_interruption: bool = False
    has_trailing_off: bool = False

    # Analysis
    word_count: int = field(default_factory=lambda: 0)
    sentence_count: int = field(default_factory=lambda: 0)
    has_contractions: bool = False
    has_formal_language: bool = False


@dataclass
class DialogueExchange:
    """A back-and-forth dialogue exchange between characters"""
    exchange_id: str
    chapter_number: int
    participants: List[str]
    lines: List[DialogueLine]

    # Analysis
    line_count: int = 0
    turn_count: int = 0  # Number of back-and-forth exchanges
    purpose_score: float = 0.0  # Does it advance plot/reveal character?
    naturalness_score: float = 0.0
    subtext_score: float = 0.0


@dataclass
class CharacterVoiceProfile:
    """Character's dialogue voice profile"""
    character_id: str
    character_name: str

    # Speech patterns
    avg_words_per_line: float = 0.0
    avg_sentences_per_line: float = 0.0
    common_words: List[str] = field(default_factory=list)
    common_phrases: List[str] = field(default_factory=list)

    # Stylistic markers
    contraction_frequency: float = 0.0  # 0-1
    formality_level: float = 0.0  # 0-1 (0=casual, 1=formal)
    question_frequency: float = 0.0
    exclamation_frequency: float = 0.0

    # Content patterns
    topics_discussed: List[str] = field(default_factory=list)
    emotional_range: float = 0.0

    # Tracking
    first_appearance: int = 0
    last_appearance: int = 0
    total_lines: int = 0


@dataclass
class DialogueIssue:
    """A dialogue quality issue"""
    issue_id: str
    issue_type: DialogueIssueType
    severity: str  # "critical", "high", "medium", "low"

    # Issue details
    description: str
    location_chapter: int
    character_name: str = ""
    dialogue_text: str = ""

    # Context
    suggested_fix: str = ""
    examples: List[str] = field(default_factory=list)


@dataclass
class DialogueQualityReport:
    """Comprehensive dialogue quality report for a chapter"""
    chapter_number: int
    total_lines: int
    total_exchanges: int

    # Quality metrics
    overall_quality: DialogueQuality
    naturalness_score: float
    voice_consistency_score: float
    purpose_score: float
    subtext_score: float

    # Issues found
    issues: List[DialogueIssue] = field(default_factory=list)

    # Statistics
    characters_active: List[str] = field(default_factory=list)
    avg_words_per_line: float = 0.0
    dialogue_ratio: float = 0.0  # Dialogue vs narrative

    # Recommendations
    recommendations: List[str] = field(default_factory=list)


class DialogueQualityAnalyzer:
    """
    Dialogue quality analyzer

    Analyzes dialogue for naturalness, character voice consistency,
    and effectiveness in advancing plot and revealing character.
    """

    def __init__(self):
        """Initialize DialogueQualityAnalyzer"""
        # Storage
        self.character_voices: Dict[str, CharacterVoiceProfile] = {}
        self.chapter_reports: Dict[int, DialogueQualityReport] = {}
        self.issues: List[DialogueIssue] = []

        # Dialogue patterns
        self.dialogue_pattern = r'["「『](.+?)["」』]'  # Match dialogue in quotes
        self.dialogue_tag_pattern = r'([说问道喊叫呼笑哭叹怒低])(?:道|曰|着|了)?|whispered|shouted|murmured|said|asked|exclaimed'

        # Natural speech indicators
        self.contraction_patterns = [
            r"\w+'d", r"\w+'s", r"\w+'re", r"\w+'ve", r"\w+'ll",
            r"n't", "cannot", "gonna", "wanna", "gotta"
        ]

        # Formal language indicators
        self.formal_patterns = [
            "因此", "然而", "此外", "综上所述", "鉴于",
            "therefore", "however", "furthermore", "consequently"
        ]

        # Exposition indicators
        self.exposition_keywords = [
            "其实", "事实上", "原来", "你知道", "告诉你",
            "as you know", "actually", "basically", "basically"
        ]

        # Subtext indicators (emotional words, hesitations)
        self.subtext_indicators = [
            "...", "——", "嗯", "啊", "呃", "那个",
            "well", "um", "uh", "hmm"
        ]

        # Purpose indicators
        self.plot_advancement_keywords = [
            "计划", "决定", "必须", "应该", "马上",
            "plan", "decide", "must", "should", "immediately"
        ]

        self.character_revelation_keywords = [
            "感觉", "觉得", "认为", "以为", "相信",
            "feel", "think", "believe", "wonder"
        ]

    def extract_dialogue_lines(
        self,
        content: str,
        chapter_number: int
    ) -> List[DialogueLine]:
        """
        Extract dialogue lines from content

        Args:
            content: Chapter content
            chapter_number: Chapter number

        Returns:
            List of DialogueLine objects
        """
        lines = []
        line_number = 0

        # Split content into segments
        segments = re.split(r'([「『".*?"」』])', content)

        current_character = ""
        current_dialogue = ""

        for i, segment in enumerate(segments):
            # Check if segment is a dialogue opening
            if segment in ['「', '『', '"', '"']:
                current_dialogue = ""
                # Try to find character name before this
                if i > 0:
                    prev_text = segments[i - 1]
                    char_match = re.search(r'([\u4e00-\u9fa5]{2,4})(?=["「『])', prev_text)
                    if char_match:
                        current_character = char_match.group(1)

            # Check if segment is dialogue closing
            elif segment in ['」', '』', '"', '"']:
                if current_dialogue and current_character:
                    line = DialogueLine(
                        character_name=current_character,
                        text=current_dialogue,
                        line_number=line_number
                    )
                    line.word_count = len(current_dialogue)
                    line.sentence_count = len(re.split(r'[。！？]', current_dialogue))
                    lines.append(line)
                    line_number += 1

                current_dialogue = ""
                current_character = ""

            # Otherwise, accumulate dialogue
            elif current_dialogue is not None:
                current_dialogue += segment

        return lines

    def analyze_dialogue_naturalness(
        self,
        dialogue_line: DialogueLine
    ) -> float:
        """
        Analyze how natural a dialogue line sounds

        Args:
            dialogue_line: DialogueLine to analyze

        Returns:
            Naturalness score (0-1)
        """
        score = 0.5  # Base score

        text = dialogue_line.text

        # Check for contractions (natural speech)
        has_contractions = any(
            re.search(pattern, text, re.IGNORECASE)
            for pattern in self.contraction_patterns
        )
        if has_contractions:
            score += 0.15
            dialogue_line.has_contractions = True

        # Check for formal language (unnatural in dialogue)
        has_formal = any(keyword in text for keyword in self.formal_patterns)
        if has_formal:
            score -= 0.2
            dialogue_line.has_formal_language = True

        # Check for interruptions, trailing off (natural)
        if "..." in text or "——" in text:
            score += 0.1
            dialogue_line.has_trailing_off = True

        # Check for appropriate length (not too long, not too short)
        word_count = dialogue_line.word_count
        if 5 <= word_count <= 30:
            score += 0.1
        elif word_count > 50:
            score -= 0.15  # Too long, probably monologue

        # Check for repetition (unnatural)
        words = text.split()
        word_freq = Counter(words)
        if word_freq and max(word_freq.values()) > 3:
            score -= 0.1

        return max(0.0, min(1.0, score))

    def analyze_character_voice_consistency(
        self,
        character_name: str,
        character_id: str,
        dialogue_lines: List[DialogueLine],
        chapter_number: int
    ) -> Tuple[float, List[DialogueIssue]]:
        """
        Analyze character voice consistency

        Args:
            character_name: Character name
            character_id: Character ID
            dialogue_lines: List of dialogue lines
            chapter_number: Current chapter

        Returns:
            Tuple of (consistency_score, list of issues)
        """
        issues = []

        # Get or create voice profile
        if character_id not in self.character_voices:
            profile = CharacterVoiceProfile(
                character_id=character_id,
                character_name=character_name,
                first_appearance=chapter_number
            )
            self.character_voices[character_id] = profile
        else:
            profile = self.character_voices[character_id]

        # Calculate current chapter stats
        if dialogue_lines:
            avg_words = sum(line.word_count for line in dialogue_lines) / len(dialogue_lines)
            avg_sentences = sum(line.sentence_count for line in dialogue_lines) / len(dialogue_lines)

            # Extract common words
            all_words = []
            for line in dialogue_lines:
                all_words.extend(line.text.split())

            common_words = [word for word, count in Counter(all_words).most_common(10)]

            # Check consistency with previous profile
            consistency_score = 1.0

            if profile.total_lines > 0:  # Not first appearance
                # Check if average words per line is consistent
                if abs(avg_words - profile.avg_words_per_line) > 15:
                    consistency_score -= 0.2
                    issues.append(DialogueIssue(
                        issue_id=f"voice_inconsistency_{character_id}_{chapter_number}",
                        issue_type=DialogueIssueType.INCONSISTENT_VOICE,
                        severity="medium",
                        description=f"{character_name}的平均对话长度与之前不一致（之前：{profile.avg_words_per_line:.1f}字，现在：{avg_words:.1f}字）",
                        location_chapter=chapter_number,
                        character_name=character_name,
                        suggested_fix="保持角色对话长度的一致性，反映其说话风格"
                    ))

            # Update profile
            profile.avg_words_per_line = avg_words
            profile.avg_sentences_per_line = avg_sentences
            profile.common_words = common_words
            profile.last_appearance = chapter_number
            profile.total_lines += len(dialogue_lines)

            # Calculate contraction frequency
            contraction_count = sum(1 for line in dialogue_lines if line.has_contractions)
            profile.contraction_frequency = contraction_count / len(dialogue_lines)

        else:
            consistency_score = 1.0

        return max(0.0, consistency_score), issues

    def analyze_dialogue_purpose(
        self,
        dialogue_exchange: DialogueExchange
    ) -> float:
        """
        Analyze if dialogue serves a purpose (advances plot or reveals character)

        Args:
            dialogue_exchange: Dialogue exchange to analyze

        Returns:
            Purpose score (0-1)
        """
        if not dialogue_exchange.lines:
            return 0.0

        combined_text = " ".join(line.text for line in dialogue_exchange.lines)
        score = 0.0

        # Check for plot advancement
        plot_keywords = sum(1 for keyword in self.plot_advancement_keywords if keyword in combined_text)
        if plot_keywords > 0:
            score += 0.3

        # Check for character revelation
        character_keywords = sum(1 for keyword in self.character_revelation_keywords if keyword in combined_text)
        if character_keywords > 0:
            score += 0.3

        # Check for conflict/tension
        conflict_indicators = ["但是", "不", "不行", "无法", "矛盾", "冲突"]
        if any(indicator in combined_text for indicator in conflict_indicators):
            score += 0.2

        # Check for new information
        if len(dialogue_exchange.lines) >= 2:
            # If characters are exchanging information, that's purposeful
            score += 0.2

        return min(1.0, score)

    def detect_exposition_dump(
        self,
        dialogue_line: DialogueLine
    ) -> bool:
        """
        Detect if dialogue is an exposition dump

        Args:
            dialogue_line: Dialogue line to check

        Returns:
            True if likely exposition dump
        """
        text = dialogue_line.text

        # Check for exposition keywords
        has_exposition_keywords = any(keyword in text for keyword in self.exposition_keywords)

        # Check if line is very long (likely explanation)
        is_very_long = dialogue_line.word_count > 40

        # Check for formal/explanatory language
        has_formal = any(pattern in text for pattern in self.formal_patterns)

        return has_exposition_keywords and (is_very_long or has_formal)

    def analyze_subtext_depth(
        self,
        dialogue_exchange: DialogueExchange
    ) -> float:
        """
        Analyze subtext depth in dialogue

        Args:
            dialogue_exchange: Dialogue exchange to analyze

        Returns:
            Subtext score (0-1)
        """
        if not dialogue_exchange.lines:
            return 0.0

        combined_text = " ".join(line.text for line in dialogue_exchange.lines)
        score = 0.0

        # Check for hesitations (subtext indicators)
        hesitation_count = sum(1 for indicator in self.subtext_indicators if indicator in combined_text)
        if hesitation_count > 0:
            score += 0.3

        # Check for emotional words
        emotional_words = ["想", "感觉", "心里", "其实", "隐瞒", "怀疑"]
        emotional_count = sum(1 for word in emotional_words if word in combined_text)
        if emotional_count > 0:
            score += 0.3

        # Check for questions (often imply subtext)
        question_count = sum(1 for line in dialogue_exchange.lines if "？" in line.text or "?" in line.text)
        if question_count > 0:
            score += 0.2

        # Check for interruptions (character hiding something)
        interruption_count = sum(1 for line in dialogue_exchange.lines if line.has_interruption)
        if interruption_count > 0:
            score += 0.2

        return min(1.0, score)

    def analyze_dialogue_tags(
        self,
        content: str,
        chapter_number: int
    ) -> List[DialogueIssue]:
        """
        Analyze dialogue tag quality

        Args:
            content: Chapter content
            chapter_number: Chapter number

        Returns:
            List of issues
        """
        issues = []

        # Find all dialogue tags
        tag_matches = re.findall(self.dialogue_tag_pattern, content)

        # Count tag frequency
        tag_counter = Counter(tag_matches)

        # Check for overuse of "said" (说)
        if tag_counter.get("说", 0) > len(tag_matches) * 0.8:
            issues.append(DialogueIssue(
                issue_id=f"tag_overuse_{chapter_number}",
                issue_type=DialogueIssueType.TAG_ISSUE,
                severity="low",
                description=f"过度使用'说'作为对话标签（使用了{tag_counter.get('说', 0)}次）",
                location_chapter=chapter_number,
                suggested_fix="使用动作描写代替部分'说'标签，或使用更多样的对话动词"
            ))

        # Check for unusual/creative tags (can be good or bad)
        creative_tags = ["低语", "咆哮", "尖叫", "喃喃自语"]
        for tag in creative_tags:
            if tag_counter.get(tag, 0) > 3:
                issues.append(DialogueIssue(
                    issue_id=f"creative_tag_overuse_{tag}_{chapter_number}",
                    issue_type=DialogueIssueType.TAG_ISSUE,
                    severity="low",
                    description=f"'{tag}'标签使用了{tag_counter.get(tag, 0)}次，可能过多",
                    location_chapter=chapter_number,
                    suggested_fix=f"减少'{tag}'的使用频率，避免重复"
                ))

        return issues

    def generate_chapter_report(
        self,
        content: str,
        chapter_number: int
    ) -> DialogueQualityReport:
        """
        Generate comprehensive dialogue quality report for a chapter

        Args:
            content: Chapter content
            chapter_number: Chapter number

        Returns:
            DialogueQualityReport
        """
        # Extract dialogue
        dialogue_lines = self.extract_dialogue_lines(content, chapter_number)

        if not dialogue_lines:
            return DialogueQualityReport(
                chapter_number=chapter_number,
                total_lines=0,
                total_exchanges=0,
                overall_quality=DialogueQuality.GOOD,
                naturalness_score=1.0,
                voice_consistency_score=1.0,
                purpose_score=1.0,
                subtext_score=1.0
            )

        # Group by character
        character_lines: Dict[str, List[DialogueLine]] = defaultdict(list)
        for line in dialogue_lines:
            character_lines[line.character_name].append(line)

        # Analyze each character
        voice_issues = []
        voice_scores = []
        characters_active = []

        for character_name, lines in character_lines.items():
            character_id = f"char_{character_name}"
            consistency_score, issues = self.analyze_character_voice_consistency(
                character_name, character_id, lines, chapter_number
            )
            voice_scores.append(consistency_score)
            voice_issues.extend(issues)
            characters_active.append(character_name)

        # Analyze naturalness
        naturalness_scores = [
            self.analyze_dialogue_naturalness(line)
            for line in dialogue_lines
        ]
        avg_naturalness = sum(naturalness_scores) / len(naturalness_scores) if naturalness_scores else 0.5

        # Detect exposition dumps
        exposition_issues = []
        for line in dialogue_lines:
            if self.detect_exposition_dump(line):
                exposition_issues.append(DialogueIssue(
                    issue_id=f"exposition_{chapter_number}_{line.line_number}",
                    issue_type=DialogueIssueType.INFO_DUMP,
                    severity="medium",
                    description=f"对话可能包含信息堆砌：'{line.text[:30]}...'",
                    location_chapter=chapter_number,
                    character_name=line.character_name,
                    dialogue_text=line.text,
                    suggested_fix="将信息通过行动或场景展示，而非通过对话直接讲述"
                ))

        # Analyze dialogue tags
        tag_issues = self.analyze_dialogue_tags(content, chapter_number)

        # Create dialogue exchanges (simplified: consecutive lines)
        exchanges = []
        current_exchange_lines = []
        current_speaker = None

        for line in dialogue_lines:
            if line.character_name != current_speaker:
                if current_exchange_lines:
                    exchange = DialogueExchange(
                        exchange_id=f"exchange_{len(exchanges)}",
                        chapter_number=chapter_number,
                        participants=list(set(l.character_name for l in current_exchange_lines)),
                        lines=current_exchange_lines
                    )
                    exchanges.append(exchange)
                current_exchange_lines = [line]
                current_speaker = line.character_name
            else:
                current_exchange_lines.append(line)

        # Analyze purpose and subtext
        purpose_scores = [self.analyze_dialogue_purpose(exchange) for exchange in exchanges]
        avg_purpose = sum(purpose_scores) / len(purpose_scores) if purpose_scores else 0.5

        subtext_scores = [self.analyze_subtext_depth(exchange) for exchange in exchanges]
        avg_subtext = sum(subtext_scores) / len(subtext_scores) if subtext_scores else 0.5

        # Calculate overall quality
        overall_score = (
            avg_naturalness * 0.3 +
            sum(voice_scores) / len(voice_scores) * 0.3 +
            avg_purpose * 0.2 +
            avg_subtext * 0.2
        ) if voice_scores else avg_naturalness

        if overall_score >= 0.8:
            quality = DialogueQuality.EXCELLENT
        elif overall_score >= 0.6:
            quality = DialogueQuality.GOOD
        elif overall_score >= 0.4:
            quality = DialogueQuality.FAIR
        else:
            quality = DialogueQuality.POOR

        # Collect all issues
        all_issues = voice_issues + exposition_issues + tag_issues

        # Calculate dialogue ratio
        dialogue_chars = sum(len(line.text) for line in dialogue_lines)
        total_chars = len(content)
        dialogue_ratio = dialogue_chars / total_chars if total_chars > 0 else 0

        # Generate recommendations
        recommendations = self._generate_recommendations(
            avg_naturalness,
            sum(voice_scores) / len(voice_scores) if voice_scores else 0.5,
            avg_purpose,
            avg_subtext,
            all_issues
        )

        report = DialogueQualityReport(
            chapter_number=chapter_number,
            total_lines=len(dialogue_lines),
            total_exchanges=len(exchanges),
            overall_quality=quality,
            naturalness_score=avg_naturalness,
            voice_consistency_score=sum(voice_scores) / len(voice_scores) if voice_scores else 0.5,
            purpose_score=avg_purpose,
            subtext_score=avg_subtext,
            issues=all_issues,
            characters_active=characters_active,
            avg_words_per_line=sum(line.word_count for line in dialogue_lines) / len(dialogue_lines) if dialogue_lines else 0,
            dialogue_ratio=dialogue_ratio,
            recommendations=recommendations
        )

        self.chapter_reports[chapter_number] = report
        return report

    def _generate_recommendations(
        self,
        naturalness: float,
        voice_consistency: float,
        purpose: float,
        subtext: float,
        issues: List[DialogueIssue]
    ) -> List[str]:
        """Generate improvement recommendations"""
        recommendations = []

        if naturalness < 0.5:
            recommendations.append("对话自然度较低，建议增加口语化表达、使用缩略形式、添加打断或犹豫")

        if voice_consistency < 0.6:
            recommendations.append("角色声音不够一致，建议为每个角色建立明确的说话风格特征")

        if purpose < 0.5:
            recommendations.append("部分对话缺乏明确目的，建议确保每段对话都能推动情节或展示角色")

        if subtext < 0.4:
            recommendations.append("对话缺乏潜台词，建议增加角色未明说的情感和意图")

        issue_types = Counter(issue.issue_type for issue in issues)
        if issue_types[DialogueIssueType.INFO_DUMP] > 2:
            recommendations.append("发现多处信息堆砌，建议将背景信息融入情节而非通过对话讲述")

        if issue_types[DialogueIssueType.INCONSISTENT_VOICE] > 1:
            recommendations.append("角色声音不一致问题较多，建议统一角色的用词、句式和说话习惯")

        if not recommendations:
            recommendations.append("对话质量整体良好")

        return recommendations

    def get_character_voice_profile(
        self,
        character_id: str
    ) -> Optional[CharacterVoiceProfile]:
        """
        Get character's voice profile

        Args:
            character_id: Character ID

        Returns:
            CharacterVoiceProfile or None
        """
        return self.character_voices.get(character_id)

    def compare_character_voices(
        self,
        character_id_1: str,
        character_id_2: str
    ) -> Dict[str, Any]:
        """
        Compare two characters' voice profiles

        Args:
            character_id_1: First character ID
            character_id_2: Second character ID

        Returns:
            Comparison results
        """
        profile1 = self.character_voices.get(character_id_1)
        profile2 = self.character_voices.get(character_id_2)

        if not profile1 or not profile2:
            return {"error": "One or both characters not found"}

        # Calculate similarity
        words1 = set(profile1.common_words)
        words2 = set(profile2.common_words)

        overlap = len(words1 & words2) / len(words1 | words2) if (words1 | words2) else 0

        return {
            "character_1": profile1.character_name,
            "character_2": profile2.character_name,
            "word_overlap": overlap,
            "avg_words_diff": abs(profile1.avg_words_per_line - profile2.avg_words_per_line),
            "formality_diff": abs(profile1.formality_level - profile2.formality_level),
            "distinct": overlap < 0.3  # Characters have distinct voices
        }
