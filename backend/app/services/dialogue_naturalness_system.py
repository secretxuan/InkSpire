"""
Intelligent Dialogue Naturalness Analysis and Improvement System

This system identifies unnatural dialogue patterns and provides suggestions
to make conversations sound more realistic and engaging.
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


class DialogueIssue(str, Enum):
    """Types of dialogue issues"""
    EXPOSITION_DUMP = "exposition_dump"  # Characters explaining things they both know
    FORMAL_SPEECH = "formal_speech"  # Too formal, not conversational
    INFO_DUMP = "info_dump"  # Unnatural information delivery
    REPETITIVE = "repetitive"  # Same phrases repeated
    ON_THE_NOSE = "on_the_nose"  # Saying exactly what they mean without subtext
    LACK_OF_INTERRUPTIONS = "lack_of_interruptions"  # Too polite, no overlapping
    PERFECT_GRAMMAR = "perfect_grammar"  # Real people use fragments, pauses
    SPEECH_VERBS = "speech_verbs"  # Overuse of fancy speech verbs
    TAG_HEAVY = "tag_heavy"  # Too many dialogue tags
    UNREALISTIC_STUTTER = "unrealistic_stutter"  # Artificial-sounding stutters


class NaturalnessScore(str, Enum):
    """Naturalness score levels"""
    EXCELLENT = "excellent"  # 90-100
    GOOD = "good"  # 75-89
    SATISFACTORY = "satisfactory"  # 60-74
    NEEDS_IMPROVEMENT = "needs_improvement"  # 40-59
    POOR = "poor"  # 0-39


class ImprovementSuggestion(str, Enum):
    """Types of improvements"""
    ADD_SUBTEXT = "add_subtext"
    USE_CONTRACTIONS = "use_contractions"
    ADD_INTERRUPTIONS = "add_interruptions"
    SIMPLIFY_TAGS = "simplify_tags"
    ADD_FRAGMENTATION = "add_fragmentation"
    ADD_PHYSICAL_ACTION = "add_physical_action"
    USE_IMPLICIT_CONTEXT = "use_implicit_context"
    VARY_SENTENCE_LENGTH = "vary_sentence_length"


@dataclass
class DialogueLine:
    """Individual dialogue line"""
    line_id: str
    content_id: str
    chapter_id: int

    # Location
    paragraph_index: int
    speaker: Optional[str] = None

    # Content
    text: str = ""
    dialogue_tag: Optional[str] = None  # "said", "asked", etc.

    # Analysis
    word_count: int = 0
    has_contractions: bool = False
    has_fragments: bool = False
    has_fillers: bool = False
    has_interruption: bool = False

    # Naturalness
    naturalness_score: float = 50.0  # 0-100

    # Metadata
    detected_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class DialogueIssueInstance:
    """Detected dialogue issue"""
    issue_id: str
    content_id: str
    chapter_id: int

    # Location
    dialogue_line_id: str
    text_excerpt: str

    # Issue details
    issue_type: DialogueIssue
    severity: str  # minor, moderate, major
    description: str

    # Suggestions
    suggestions: List[str] = field(default_factory=list)
    improvement_types: List[ImprovementSuggestion] = field(default_factory=list)

    # Metadata
    detected_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class DialogueExchange:
    """Exchange between characters"""
    exchange_id: str
    content_id: str
    chapter_id: int

    # Participants
    speakers: List[str] = field(default_factory=list)

    # Lines
    dialogue_lines: List[DialogueLine] = field(default_factory=list)

    # Analysis
    line_count: int = 0
    total_words: int = 0
    avg_words_per_line: float = 0.0
    has_interruptions: bool = False
    has_subtext: bool = False

    # Naturalness
    naturalness_score: float = 50.0

    # Metadata
    detected_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class DialogueNaturalnessReport:
    """Complete dialogue naturalness report"""
    report_id: str
    content_id: str
    chapter_id: int

    # Overall assessment
    overall_score: float  # 0-100
    score_level: NaturalnessScore
    total_lines: int
    total_words: int

    # Breakdown
    dialogue_exchanges: List[DialogueExchange] = field(default_factory=list)
    issues_found: List[DialogueIssueInstance] = field(default_factory=list)

    # Issue distribution
    issue_counts: Dict[DialogueIssue, int] = field(default_factory=dict)

    # Metrics
    contraction_usage: float = 0.0  # Percentage of lines with contractions
    fragmentation_rate: float = 0.0  # Percentage of fragmented lines
    tag_variety: int = 0  # Number of different dialogue tags used

    # Recommendations
    top_issues: List[str] = field(default_factory=list)
    recommendations: List[str] = field(default_factory=list)

    # Metadata
    analyzed_at: datetime = field(default_factory=datetime.utcnow)


class DialogueExtractor:
    """Extract dialogue from text"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def extract_dialogue_lines(
        self,
        text: str,
        content_id: str,
        chapter_id: int
    ) -> List[DialogueLine]:
        """Extract individual dialogue lines"""
        lines = []

        # Pattern for dialogue: "quote" [tag] or 'quote' [tag]
        dialogue_pattern = r'["\']([^"\']+)["\'](?:\s*(?:said|asked|replied|answered|shouted|whispered|muttered|exclaimed|declared|remarked|responded)\s+(?:[^.]+\.))?'

        paragraphs = text.split('\n')
        for para_idx, paragraph in enumerate(paragraphs):
            matches = re.finditer(dialogue_pattern, paragraph)

            for match in matches:
                dialogue_text = match.group(1)
                full_match = match.group(0)

                # Extract speaker/tag if present
                speaker = None
                dialogue_tag = None

                tag_pattern = r'(said|asked|replied|answered|shouted|whispered|muttered|exclaimed|declared|remarked|responded)\s+([A-Z][a-z]+)'
                tag_match = re.search(tag_pattern, full_match)
                if tag_match:
                    dialogue_tag = tag_match.group(1)
                    speaker = tag_match.group(2)

                # Analyze line
                word_count = len(dialogue_text.split())
                has_contractions = bool(re.search(r'\b\w+[\'’][ts|ve|ll|d|m|re]\b', dialogue_text))
                has_fragments = dialogue_text.count('...') > 0 or dialogue_text.count('--') > 0
                has_fillers = bool(re.search(r'\b(um|uh|er|ah)\b', dialogue_text, re.IGNORECASE))

                line = DialogueLine(
                    line_id=f"line_{random.randint(1000, 9999)}",
                    content_id=content_id,
                    chapter_id=chapter_id,
                    paragraph_index=para_idx,
                    speaker=speaker,
                    text=dialogue_text,
                    dialogue_tag=dialogue_tag,
                    word_count=word_count,
                    has_contractions=has_contractions,
                    has_fragments=has_fragments,
                    has_fillers=has_fillers
                )

                lines.append(line)

        return lines


class DialogueNaturalnessAnalyzer:
    """Analyze dialogue naturalness"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def analyze_line_naturalness(
        self,
        line: DialogueLine
    ) -> float:
        """Analyze naturalness of a dialogue line"""
        score = 50.0  # Base score

        # Contractions make dialogue more natural
        if line.has_contractions:
            score += 15

        # Fragments and pauses add realism
        if line.has_fragments:
            score += 10

        # Fillers add authenticity
        if line.has_fillers:
            score += 5

        # Very long lines can be unnatural
        if line.word_count > 30:
            score -= 10
        elif line.word_count > 20:
            score -= 5

        # Perfect grammar check (no contractions + complete sentences)
        if not line.has_contractions and not line.has_fragments:
            # Check if it looks like a complete, formal sentence
            if re.match(r'^[A-Z][a-z]+,.*\.$', line.text):
                score -= 15

        # Formal language indicators
        formal_indicators = ['therefore', 'however', 'consequently', 'furthermore', 'nevertheless']
        if any(ind in line.text.lower() for ind in formal_indicators):
            score -= 10

        return max(0, min(100, score))

    async def detect_exposition_dump(
        self,
        line: DialogueLine,
        context: str
    ) -> Optional[DialogueIssueInstance]:
        """Detect exposition dumps (characters explaining things they both know)"""
        # Long speeches with explaining/as you know patterns
        if line.word_count > 25:
            exposition_patterns = [
                r'as you know',
                r'as we all know',
                r'you remember',
                r'needless to say',
                r'as I mentioned',
                r'as I said',
                r'for those who don\'t know'
            ]

            for pattern in exposition_patterns:
                if re.search(pattern, line.text, re.IGNORECASE):
                    return DialogueIssueInstance(
                        issue_id=f"issue_{random.randint(1000, 9999)}",
                        content_id=line.content_id,
                        chapter_id=line.chapter_id,
                        dialogue_line_id=line.line_id,
                        text_excerpt=line.text[:100],
                        issue_type=DialogueIssue.EXPOSITION_DUMP,
                        severity="major",
                        description="Character is explaining something they both already know",
                        suggestions=[
                            "Cut the explanation - show instead",
                            "Deliver information through action/conflict",
                            "Have characters discover information together"
                        ],
                        improvement_types=[ImprovementSuggestion.USE_IMPLICIT_CONTEXT]
                    )

        return None

    async def detect_formal_speech(
        self,
        line: DialogueLine
    ) -> Optional[DialogueIssueInstance]:
        """Detect overly formal speech"""
        formal_indicators = [
            'I am', 'I am not', 'you are', 'he is', 'she is', 'they are',  # Instead of contractions
            'cannot', 'do not', 'did not', 'will not', 'would not', 'should not',
            'I would like', 'I would appreciate', 'it would be',
            'therefore', 'however', 'consequently', 'furthermore',
            'permit me', 'allow me', 'I shall',
            'inquire', 'assistance', 'possibility', 'regarding', 'concerning'
        ]

        if not line.has_contractions and line.word_count > 5:
            # Check for formal indicators
            formal_count = sum(1 for ind in formal_indicators if ind in line.text.lower())

            if formal_count >= 1:
                return DialogueIssueInstance(
                    issue_id=f"issue_{random.randint(1000, 9999)}",
                    content_id=line.content_id,
                    chapter_id=line.chapter_id,
                    dialogue_line_id=line.line_id,
                    text_excerpt=line.text[:100],
                    issue_type=DialogueIssue.FORMAL_SPEECH,
                    severity="moderate",
                    description="Speech sounds too formal and written",
                    suggestions=[
                        "Use contractions (I'm, don't, can't)",
                        "Shorten sentences",
                        "Use simpler language",
                        "Add conversational markers"
                    ],
                    improvement_types=[ImprovementSuggestion.USE_CONTRACTIONS]
                )

        return None

    async def detect_speech_verb_overuse(
        self,
        line: DialogueLine
    ) -> Optional[DialogueIssueInstance]:
        """Detect overuse of fancy speech verbs"""
        fancy_verbs = ['exclaimed', 'declared', 'proclaimed', 'announced', 'stated',
                      'remarked', 'responded', 'replied', 'retorted', 'countered']

        if line.dialogue_tag and line.dialogue_tag in fancy_verbs:
            return DialogueIssueInstance(
                issue_id=f"issue_{random.randint(1000, 9999)}",
                content_id=line.content_id,
                chapter_id=line.chapter_id,
                dialogue_line_id=line.line_id,
                text_excerpt=line.text[:100],
                issue_type=DialogueIssue.SPEECH_VERBS,
                severity="minor",
                description=f"Fancy dialogue tag '{line.dialogue_tag}' draws attention",
                suggestions=[
                    "Use 'said' - it's invisible to readers",
                    "Use action beats instead of tags",
                    "Let the dialogue speak for itself"
                ],
                improvement_types=[ImprovementSuggestion.SIMPLIFY_TAGS]
            )

        return None

    async def detect_lack_of_interruptions(
        self,
        exchange: DialogueExchange
    ) -> Optional[DialogueIssueInstance]:
        """Detect lack of interruptions in dialogue exchange"""
        if exchange.line_count > 4:
            # Check if any lines have interruption markers
            has_interruptions = any(line.has_interruption for line in exchange.dialogue_lines)

            if not has_interruptions:
                return DialogueIssueInstance(
                    issue_id=f"issue_{random.randint(1000, 9999)}",
                    content_id=exchange.content_id,
                    chapter_id=exchange.chapter_id,
                    dialogue_line_id=exchange.exchange_id,
                    text_excerpt=f"Exchange with {exchange.line_count} lines",
                    issue_type=DialogueIssue.LACK_OF_INTERRUPTIONS,
                    severity="minor",
                    description="Dialogue exchange is too polite and orderly",
                    suggestions=[
                        "Add interruptions and overlaps",
                        "Have characters talk over each other",
                        "Include incomplete sentences",
                        "Add dashes for cut-off speech"
                    ],
                    improvement_types=[ImprovementSuggestion.ADD_INTERRUPTIONS]
                )

        return None


class DialogueImprovementGenerator:
    """Generate improvement suggestions"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def generate_improvement(
        self,
        issue: DialogueIssueInstance
    ) -> List[str]:
        """Generate specific improvement suggestions"""

        if issue.issue_type == DialogueIssue.EXPOSITION_DUMP:
            return [
                "Remove the exposition entirely - show the information through action",
                "Have characters discover the information together",
                "Deliver information in small pieces through conflict",
                "Use dialogue to reveal character, not just information"
            ]

        elif issue.issue_type == DialogueIssue.FORMAL_SPEECH:
            return [
                "Replace formal phrases with contractions (I'm → I am)",
                "Break long sentences into shorter ones",
                "Add casual language and slang appropriate to the character",
                "Include conversational fillers (um, uh, like)"
            ]

        elif issue.issue_type == DialogueIssue.SPEECH_VERBS:
            return [
                "Replace fancy tags with 'said' or nothing at all",
                "Use action beats: 'He slammed his fist.' instead of 'He shouted.'",
                "Let the dialogue convey the emotion",
                "Use paragraph breaks to indicate speaker changes"
            ]

        elif issue.issue_type == DialogueIssue.LACK_OF_INTERRUPTIONS:
            return [
                "Add em dashes for cut-off speech: 'But I—'",
                "Have characters interrupt each other",
                "Include trailing sentences: 'I just thought...'",
                "Use overlapping dialogue where appropriate"
            ]

        else:
            return issue.suggestions

    async def generate_example_rewrite(
        self,
        original_text: str,
        issue_type: DialogueIssue
    ) -> str:
        """Generate example rewrite"""

        if issue_type == DialogueIssue.FORMAL_SPEECH:
            # Example: "I would like to inquire about the situation." → "Hey, what's going on?"
            return "[Suggested: Use contractions, shorten sentences, add casual tone]"

        elif issue_type == DialogueIssue.EXPOSITION_DUMP:
            # Example: Long exposition → Show through action
            return "[Suggested: Cut explanation, show through discovery/conflict]"

        elif issue_type == DialogueIssue.SPEECH_VERBS:
            # Example: "I can't believe it!" he exclaimed. → "I can't believe it!"
            return "[Suggested: Remove fancy tag or replace with action beat]"

        else:
            return "[Consider the suggestions above for improvement]"


class DialogueNaturalnessSystem:
    """Main dialogue naturalness analysis system"""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.extractor = DialogueExtractor(db)
        self.analyzer = DialogueNaturalnessAnalyzer(db)
        self.improver = DialogueImprovementGenerator(db)

    async def analyze_dialogue_naturalness(
        self,
        content_id: str,
        chapter_id: int,
        text: str
    ) -> DialogueNaturalnessReport:
        """Analyze dialogue naturalness in text"""

        # Extract dialogue lines
        dialogue_lines = await self.extractor.extract_dialogue_lines(text, content_id, chapter_id)

        if not dialogue_lines:
            return DialogueNaturalnessReport(
                report_id=f"report_{random.randint(1000, 9999)}",
                content_id=content_id,
                chapter_id=chapter_id,
                overall_score=100,
                score_level=NaturalnessScore.EXCELLENT,
                total_lines=0,
                total_words=0
            )

        # Analyze each line
        all_issues = []
        total_score = 0
        contraction_count = 0
        fragmentation_count = 0
        dialogue_tags = set()

        for line in dialogue_lines:
            # Analyze naturalness
            line_score = await self.analyzer.analyze_line_naturalness(line)
            line.naturalness_score = line_score
            total_score += line_score

            # Track metrics
            if line.has_contractions:
                contraction_count += 1
            if line.has_fragments:
                fragmentation_count += 1
            if line.dialogue_tag:
                dialogue_tags.add(line.dialogue_tag)

            # Detect issues
            exposition_issue = await self.analyzer.detect_exposition_dump(line, text)
            if exposition_issue:
                all_issues.append(exposition_issue)

            formal_issue = await self.analyzer.detect_formal_speech(line)
            if formal_issue:
                all_issues.append(formal_issue)

            verb_issue = await self.analyzer.detect_speech_verb_overuse(line)
            if verb_issue:
                all_issues.append(verb_issue)

        # Create exchanges (group consecutive dialogue)
        exchanges = []
        current_exchange_lines = []
        current_speakers = set()

        for line in dialogue_lines:
            current_exchange_lines.append(line)
            if line.speaker:
                current_speakers.add(line.speaker)

            # Start new exchange if gap or new speaker
            if len(current_exchange_lines) >= 1:
                if len(current_exchange_lines) == 1:
                    continue

                # Check if we should end the exchange
                if len(current_exchange_lines) >= 4:
                    exchange = DialogueExchange(
                        exchange_id=f"exch_{random.randint(1000, 9999)}",
                        content_id=content_id,
                        chapter_id=chapter_id,
                        speakers=list(current_speakers),
                        dialogue_lines=current_exchange_lines.copy(),
                        line_count=len(current_exchange_lines),
                        total_words=sum(l.word_count for l in current_exchange_lines),
                        avg_words_per_line=sum(l.word_count for l in current_exchange_lines) / len(current_exchange_lines)
                    )
                    exchanges.append(exchange)
                    current_exchange_lines = []
                    current_speakers = set()

        # Calculate overall score
        overall_score = total_score / len(dialogue_lines) if dialogue_lines else 100

        # Determine score level
        if overall_score >= 90:
            score_level = NaturalnessScore.EXCELLENT
        elif overall_score >= 75:
            score_level = NaturalnessScore.GOOD
        elif overall_score >= 60:
            score_level = NaturalnessScore.SATISFACTORY
        elif overall_score >= 40:
            score_level = NaturalnessScore.NEEDS_IMPROVEMENT
        else:
            score_level = NaturalnessScore.POOR

        # Count issues by type
        issue_counts = {}
        for issue in all_issues:
            issue_counts[issue.issue_type] = issue_counts.get(issue.issue_type, 0) + 1

        # Top issues
        sorted_issues = sorted(issue_counts.items(), key=lambda x: x[1], reverse=True)
        top_issues = [f"{issue_type.value}: {count}" for issue_type, count in sorted_issues[:5]]

        # Generate recommendations
        recommendations = []
        if contraction_count / len(dialogue_lines) < 0.3:
            recommendations.append("Increase use of contractions for more natural dialogue")

        if fragmentation_count / len(dialogue_lines) < 0.1:
            recommendations.append("Add pauses and fragments for realism")

        if len(dialogue_tags) > 5:
            recommendations.append("Simplify dialogue tags - use 'said' or action beats")

        if issue_counts.get(DialogueIssue.EXPOSITION_DUMP, 0) > 0:
            recommendations.append("Remove exposition dumps - show information through action")

        if issue_counts.get(DialogueIssue.FORMAL_SPEECH, 0) > 2:
            recommendations.append("Make dialogue more conversational and less formal")

        return DialogueNaturalnessReport(
            report_id=f"report_{random.randint(1000, 9999)}",
            content_id=content_id,
            chapter_id=chapter_id,
            overall_score=overall_score,
            score_level=score_level,
            total_lines=len(dialogue_lines),
            total_words=sum(l.word_count for l in dialogue_lines),
            dialogue_exchanges=exchanges,
            issues_found=all_issues,
            issue_counts=issue_counts,
            contraction_usage=(contraction_count / len(dialogue_lines)) * 100 if dialogue_lines else 0,
            fragmentation_rate=(fragmentation_count / len(dialogue_lines)) * 100 if dialogue_lines else 0,
            tag_variety=len(dialogue_tags),
            top_issues=top_issues,
            recommendations=recommendations
        )

    async def get_improvement_suggestions(
        self,
        report: DialogueNaturalnessReport
    ) -> List[Dict[str, Any]]:
        """Get prioritized improvement suggestions"""
        suggestions = []

        for issue in report.issues_found[:10]:
            improvements = await self.improver.generate_improvement(issue)
            example = await self.improver.generate_example_rewrite(
                issue.text_excerpt,
                issue.issue_type
            )

            suggestions.append({
                "issue_type": issue.issue_type.value,
                "severity": issue.severity,
                "description": issue.description,
                "excerpt": issue.text_excerpt,
                "suggestions": improvements,
                "example_rewrite": example
            })

        return suggestions

    async def generate_summary(
        self,
        report: DialogueNaturalnessReport
    ) -> str:
        """Generate human-readable summary"""
        lines = [
            f"Dialogue Naturalness Analysis - Score: {report.overall_score:.1f}/100 ({report.score_level.value})",
            f"Total Lines: {report.total_lines} | Total Words: {report.total_words}",
            f"Contraction Usage: {report.contraction_usage:.1f}% | Fragmentation Rate: {report.fragmentation_rate:.1f}%",
            "",
        ]

        if report.top_issues:
            lines.append("Top Issues:")
            for issue in report.top_issues:
                lines.append(f"  - {issue}")
            lines.append("")

        if report.recommendations:
            lines.append("Recommendations:")
            for rec in report.recommendations:
                lines.append(f"  - {rec}")
            lines.append("")

        return "\n".join(lines)
