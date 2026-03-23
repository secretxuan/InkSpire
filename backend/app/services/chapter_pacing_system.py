"""
Intelligent Chapter Pacing Analysis and Optimization System

This system identifies pacing issues in chapters and provides suggestions
to create more engaging, well-paced narratives.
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


class PacingIssue(str, Enum):
    """Types of pacing issues"""
    TOO_FAST = "too_fast"  # Rushing through important moments
    TOO_SLOW = "too_slow"  # Dragging out unimportant scenes
    UNEVEN = "uneven"  # Inconsistent pacing within chapter
    LACKS_TENSION = "lacks_tension"  # No build-up of conflict
    RUSHED_CLIMAX = "rushed_climax"  # Climax doesn't get enough space
    INFO_DUMP = "info_dump"  # Large blocks of exposition slow things down
    REPETITIVE = "repetitive"  # Same pacing pattern throughout
    NO_PEAKS_VALLEYS = "no_peaks_valleys"  # Flat pacing without variation


class PacingCategory(str, Enum):
    """Pacing speed categories"""
    VERY_FAST = "very_fast"  # Action, climax
    FAST = "fast"  # Rising action
    MODERATE = "moderate"  # Normal progression
    SLOW = "slow"  # Character development, reflection
    VERY_SLOW = "very_slow"  # Introspection, setting the scene


class ImprovementStrategy(str, Enum):
    """Types of pacing improvements"""
    ADD_CONFLICT = "add_conflict"
    EXPAND_SCENE = "expand_scene"
    COMPRESS_SCENE = "compress_scene"
    ADD_PAUSE = "add_pause"
    INCREASE_TENSION = "increase_tension"
    VARY_SENTENCE_LENGTH = "vary_sentence_length"
    ADD_ACTION = "add_action"
    ADD_REFLECTION = "add_reflection"


@dataclass
class PacingSegment:
    """A segment of text with consistent pacing"""
    segment_id: str
    content_id: str
    chapter_id: int

    # Location
    paragraph_start: int
    paragraph_end: int
    text_excerpt: str

    # Pacing analysis
    pacing_category: PacingCategory
    intensity_score: float  # 0-100, higher = more intense

    # Characteristics
    word_count: int
    sentence_count: int
    avg_sentence_length: float
    action_count: int
    dialogue_count: int
    description_count: int

    # Metadata
    detected_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class PacingIssueInstance:
    """Detected pacing issue"""
    issue_id: str
    content_id: str
    chapter_id: int

    # Location
    segment_id: str
    text_excerpt: str
    paragraph_range: Tuple[int, int]

    # Issue details
    issue_type: PacingIssue
    severity: str  # minor, moderate, major
    description: str

    # Analysis
    current_pacing: PacingCategory
    recommended_pacing: PacingCategory

    # Suggestions
    strategies: List[ImprovementStrategy] = field(default_factory=list)
    suggestions: List[str] = field(default_factory=list)

    # Metadata
    detected_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class PacingPattern:
    """Pattern in chapter pacing"""
    pattern_id: str
    content_id: str
    chapter_id: int

    # Pattern type
    pattern_type: str  # "arc", "flat", "spikes", "wave"

    # Analysis
    has_rising_action: bool
    has_climax: bool
    has_falling_action: bool
    has_resolution: bool

    # Quality
    is_well_structured: bool
    variety_score: float  # 0-100, higher = more variety

    # Metadata
    detected_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class ChapterPacingReport:
    """Complete chapter pacing report"""
    report_id: str
    content_id: str
    chapter_id: int

    # Overall assessment
    overall_pacing_score: float  # 0-100
    primary_pacing_category: PacingCategory
    total_words: int
    total_paragraphs: int

    # Segments
    pacing_segments: List[PacingSegment] = field(default_factory=list)

    # Issues
    pacing_issues: List[PacingIssueInstance] = field(default_factory=list)
    issue_counts: Dict[PacingIssue, int] = field(default_factory=dict)

    # Pattern analysis
    pacing_pattern: Optional[PacingPattern] = None

    # Metrics
    pacing_variety: float = 0.0  # How much pacing varies
    tension_buildup: float = 0.0  # How well tension builds
    segment_count: int = 0

    # Recommendations
    top_issues: List[str] = field(default_factory=list)
    recommendations: List[str] = field(default_factory=list)

    # Metadata
    analyzed_at: datetime = field(default_factory=datetime.utcnow)


class TextSegmentAnalyzer:
    """Analyze text segments for pacing"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def analyze_segment_pacing(
        self,
        text: str,
        para_start: int,
        para_end: int,
        content_id: str,
        chapter_id: int
    ) -> PacingSegment:
        """Analyze pacing of a text segment"""
        # Count words and sentences
        words = text.split()
        word_count = len(words)

        sentences = re.split(r'[.!?]+', text)
        sentences = [s.strip() for s in sentences if s.strip()]
        sentence_count = len(sentences)
        avg_sentence_length = word_count / max(sentence_count, 1)

        # Count elements
        action_count = len(re.findall(r'\b(ran|jumped|fought|grabbed|threw|hit|shot|punched|kicked|dashed|rushed)\b', text, re.IGNORECASE))
        dialogue_count = len(re.findall(r'["\'].*?["\']', text))
        description_count = len(re.findall(r'\b(saw|heard|felt|smelled|tasted|watched|noticed|observed)\b', text, re.IGNORECASE))

        # Calculate intensity score
        intensity = self._calculate_intensity(
            word_count,
            avg_sentence_length,
            action_count,
            dialogue_count
        )

        # Determine pacing category
        pacing_category = self._determine_pacing_category(
            intensity,
            avg_sentence_length,
            action_count
        )

        return PacingSegment(
            segment_id=f"seg_{random.randint(1000, 9999)}",
            content_id=content_id,
            chapter_id=chapter_id,
            paragraph_start=para_start,
            paragraph_end=para_end,
            text_excerpt=text[:100],
            pacing_category=pacing_category,
            intensity_score=intensity,
            word_count=word_count,
            sentence_count=sentence_count,
            avg_sentence_length=avg_sentence_length,
            action_count=action_count,
            dialogue_count=dialogue_count,
            description_count=description_count
        )

    def _calculate_intensity(
        self,
        word_count: int,
        avg_sentence_length: float,
        action_count: int,
        dialogue_count: int
    ) -> float:
        """Calculate intensity score (0-100)"""
        intensity = 50.0  # Base score

        # Shorter sentences = higher intensity
        if avg_sentence_length < 10:
            intensity += 20
        elif avg_sentence_length < 15:
            intensity += 10
        elif avg_sentence_length > 25:
            intensity -= 15

        # More action = higher intensity
        if action_count > 5:
            intensity += 20
        elif action_count > 2:
            intensity += 10

        # More dialogue = higher intensity
        if dialogue_count > 3:
            intensity += 10
        elif dialogue_count > 1:
            intensity += 5

        return max(0, min(100, intensity))

    def _determine_pacing_category(
        self,
        intensity: float,
        avg_sentence_length: float,
        action_count: int
    ) -> PacingCategory:
        """Determine pacing category"""
        if intensity >= 80 or (action_count >= 5 and avg_sentence_length < 12):
            return PacingCategory.VERY_FAST
        elif intensity >= 65 or (action_count >= 3 and avg_sentence_length < 15):
            return PacingCategory.FAST
        elif intensity <= 30 or avg_sentence_length > 25:
            return PacingCategory.VERY_SLOW
        elif intensity <= 45 or avg_sentence_length > 20:
            return PacingCategory.SLOW
        else:
            return PacingCategory.MODERATE


class PacingIssueDetector:
    """Detect pacing issues"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def detect_too_fast(
        self,
        segment: PacingSegment,
        context: str
    ) -> Optional[PacingIssueInstance]:
        """Detect pacing that's too fast"""
        if segment.pacing_category in [PacingCategory.VERY_FAST, PacingCategory.FAST]:
            # Check if this might be rushing through important content
            if segment.word_count < 100 and segment.intensity_score > 70:
                return PacingIssueInstance(
                    issue_id=f"issue_{random.randint(1000, 9999)}",
                    content_id=segment.content_id,
                    chapter_id=segment.chapter_id,
                    segment_id=segment.segment_id,
                    text_excerpt=segment.text_excerpt,
                    paragraph_range=(segment.paragraph_start, segment.paragraph_end),
                    issue_type=PacingIssue.TOO_FAST,
                    severity="moderate",
                    description="This section rushes through important moments",
                    current_pacing=segment.pacing_category,
                    recommended_pacing=PacingCategory.MODERATE,
                    strategies=[ImprovementStrategy.EXPAND_SCENE, ImprovementStrategy.ADD_REFLECTION],
                    suggestions=[
                        "Expand this scene to give important moments more weight",
                        "Add character reactions and internal thoughts",
                        "Include sensory details and description",
                        "Slow down the action to let it breathe"
                    ]
                )

        return None

    async def detect_too_slow(
        self,
        segment: PacingSegment,
        context: str
    ) -> Optional[PacingIssueInstance]:
        """Detect pacing that's too slow"""
        if segment.pacing_category in [PacingCategory.VERY_SLOW, PacingCategory.SLOW]:
            # Check if this is dragging without purpose
            if segment.word_count > 200 and segment.action_count == 0:
                return PacingIssueInstance(
                    issue_id=f"issue_{random.randint(1000, 9999)}",
                    content_id=segment.content_id,
                    chapter_id=segment.chapter_id,
                    segment_id=segment.segment_id,
                    text_excerpt=segment.text_excerpt,
                    paragraph_range=(segment.paragraph_start, segment.paragraph_end),
                    issue_type=PacingIssue.TOO_SLOW,
                    severity="moderate",
                    description="This section drags without advancing the plot",
                    current_pacing=segment.pacing_category,
                    recommended_pacing=PacingCategory.MODERATE,
                    strategies=[ImprovementStrategy.COMPRESS_SCENE, ImprovementStrategy.ADD_ACTION],
                    suggestions=[
                        "Compress or cut unnecessary description",
                        "Add conflict or action to move things along",
                        "Merge with another scene",
                        "Cut repetition and focus on what's essential"
                    ]
                )

        return None

    async def detect_uneven_pacing(
        self,
        segments: List[PacingSegment]
    ) -> Optional[PacingIssueInstance]:
        """Detect uneven pacing within chapter"""
        if len(segments) < 3:
            return None

        # Check for extreme variations
        categories = [s.pacing_category for s in segments]
        has_very_fast = PacingCategory.VERY_FAST in categories
        has_very_slow = PacingCategory.VERY_SLOW in categories

        if has_very_fast and has_very_slow:
            # Find the transition point
            for i in range(len(segments) - 1):
                if (segments[i].pacing_category == PacingCategory.VERY_FAST and
                    segments[i + 1].pacing_category == PacingCategory.VERY_SLOW):

                    return PacingIssueInstance(
                        issue_id=f"issue_{random.randint(1000, 9999)}",
                        content_id=segments[0].content_id,
                        chapter_id=segments[0].chapter_id,
                        segment_id=segments[i].segment_id,
                        text_excerpt=f"Transition from {segments[i].pacing_category.value} to {segments[i+1].pacing_category.value}",
                        paragraph_range=(segments[i].paragraph_start, segments[i + 1].paragraph_end),
                        issue_type=PacingIssue.UNEVEN,
                        severity="minor",
                        description="Abrupt pacing change creates jarring transition",
                        current_pacing=segments[i].pacing_category,
                        recommended_pacing=PacingCategory.MODERATE,
                        strategies=[ImprovementStrategy.ADD_PAUSE, ImprovementStrategy.VARY_SENTENCE_LENGTH],
                        suggestions=[
                            "Add a bridge paragraph to smooth the transition",
                            "Gradually slow down or speed up",
                            "Use sentence length to create gradual change"
                        ]
                    )

        return None

    async def detect_lacks_tension(
        self,
        segments: List[PacingSegment]
    ) -> Optional[PacingIssueInstance]:
        """Detect lack of tension buildup"""
        if len(segments) < 3:
            return None

        # Check if all segments are moderate/slow without variation
        all_slow_moderate = all(
            s.pacing_category in [PacingCategory.SLOW, PacingCategory.MODERATE, PacingCategory.VERY_SLOW]
            for s in segments
        )

        if all_slow_moderate:
            avg_intensity = sum(s.intensity_score for s in segments) / len(segments)

            if avg_intensity < 50:
                return PacingIssueInstance(
                    issue_id=f"issue_{random.randint(1000, 9999)}",
                    content_id=segments[0].content_id,
                    chapter_id=segments[0].chapter_id,
                    segment_id=segments[0].segment_id,
                    text_excerpt="Chapter lacks tension variation",
                    paragraph_range=(segments[0].paragraph_start, segments[-1].paragraph_end),
                    issue_type=PacingIssue.LACKS_TENSION,
                    severity="moderate",
                    description="Chapter lacks tension and conflict buildup",
                    current_pacing=PacingCategory.MODERATE,
                    recommended_pacing=PacingCategory.FAST,
                    strategies=[ImprovementStrategy.ADD_CONFLICT, ImprovementStrategy.INCREASE_TENSION],
                    suggestions=[
                        "Add rising action to build toward climax",
                        "Introduce complications or obstacles",
                        "Increase stakes for characters",
                        "Add conflict between characters"
                    ]
                )

        return None

    async def detect_flat_pacing(
        self,
        segments: List[PacingSegment]
    ) -> Optional[PacingIssueInstance]:
        """Detect flat pacing without variation"""
        if len(segments) < 3:
            return None

        # Check if all segments have same category
        categories = [s.pacing_category for s in segments]
        if len(set(categories)) == 1:
            return PacingIssueInstance(
                issue_id=f"issue_{random.randint(1000, 9999)}",
                content_id=segments[0].content_id,
                chapter_id=segments[0].chapter_id,
                segment_id=segments[0].segment_id,
                text_excerpt=f"All segments are {categories[0].value}",
                paragraph_range=(segments[0].paragraph_start, segments[-1].paragraph_end),
                issue_type=PacingIssue.NO_PEAKS_VALLEYS,
                severity="major",
                description="Chapter has flat pacing with no variation",
                current_pacing=categories[0],
                recommended_pacing=PacingCategory.MODERATE,
                strategies=[ImprovementStrategy.ADD_ACTION, ImprovementStrategy.ADD_REFLECTION],
                suggestions=[
                    "Vary pacing to create peaks and valleys",
                    "Add faster-paced action scenes",
                    "Include slower reflective moments",
                    "Build toward climactic moments"
                ]
            )

        return None


class PacingPatternAnalyzer:
    """Analyze pacing patterns"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def analyze_pacing_pattern(
        self,
        segments: List[PacingSegment],
        content_id: str,
        chapter_id: int
    ) -> PacingPattern:
        """Analyze the overall pacing pattern"""

        # Check for narrative arc elements
        has_rising_action = any(s.pacing_category in [PacingCategory.FAST, PacingCategory.MODERATE] for s in segments[:len(segments)//2])
        has_climax = any(s.pacing_category == PacingCategory.VERY_FAST for s in segments)
        has_falling_action = any(s.pacing_category in [PacingCategory.SLOW, PacingCategory.MODERATE] for s in segments[len(segments)//2:])
        has_resolution = any(s.pacing_category in [PacingCategory.VERY_SLOW, PacingCategory.SLOW] for s in segments[-3:])

        # Determine pattern type
        if has_rising_action and has_climax and has_falling_action:
            pattern_type = "arc"
            is_well_structured = True
        elif has_climax:
            pattern_type = "spikes"
            is_well_structured = False
        elif len(set(s.pacing_category for s in segments)) == 1:
            pattern_type = "flat"
            is_well_structured = False
        else:
            pattern_type = "wave"
            is_well_structured = True

        # Calculate variety score
        category_variety = len(set(s.pacing_category for s in segments))
        variety_score = (category_variety / 5) * 100  # 5 possible categories

        return PacingPattern(
            pattern_id=f"pattern_{random.randint(1000, 9999)}",
            content_id=content_id,
            chapter_id=chapter_id,
            pattern_type=pattern_type,
            has_rising_action=has_rising_action,
            has_climax=has_climax,
            has_falling_action=has_falling_action,
            has_resolution=has_resolution,
            is_well_structured=is_well_structured,
            variety_score=variety_score
        )


class ChapterPacingSystem:
    """Main chapter pacing analysis system"""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.segment_analyzer = TextSegmentAnalyzer(db)
        self.issue_detector = PacingIssueDetector(db)
        self.pattern_analyzer = PacingPatternAnalyzer(db)

    async def analyze_chapter_pacing(
        self,
        content_id: str,
        chapter_id: int,
        text: str
    ) -> ChapterPacingReport:
        """Analyze pacing of an entire chapter"""

        # Split into paragraphs
        paragraphs = [p.strip() for p in text.split('\n\n') if p.strip()]

        if not paragraphs:
            return ChapterPacingReport(
                report_id=f"report_{random.randint(1000, 9999)}",
                content_id=content_id,
                chapter_id=chapter_id,
                overall_pacing_score=100,
                primary_pacing_category=PacingCategory.MODERATE,
                total_words=0,
                total_paragraphs=0
            )

        # Group paragraphs into segments (3-5 paragraphs per segment)
        segment_size = 4
        segments = []

        for i in range(0, len(paragraphs), segment_size):
            para_end = min(i + segment_size, len(paragraphs))
            segment_text = '\n\n'.join(paragraphs[i:para_end])

            segment = await self.segment_analyzer.analyze_segment_pacing(
                segment_text,
                i,
                para_end - 1,
                content_id,
                chapter_id
            )

            segments.append(segment)

        # Detect issues
        all_issues = []

        # Check individual segments
        for segment in segments:
            too_fast = await self.issue_detector.detect_too_fast(segment, text)
            if too_fast:
                all_issues.append(too_fast)

            too_slow = await self.issue_detector.detect_too_slow(segment, text)
            if too_slow:
                all_issues.append(too_slow)

        # Check overall issues
        uneven = await self.issue_detector.detect_uneven_pacing(segments)
        if uneven:
            all_issues.append(uneven)

        no_tension = await self.issue_detector.detect_lacks_tension(segments)
        if no_tension:
            all_issues.append(no_tension)

        flat = await self.issue_detector.detect_flat_pacing(segments)
        if flat:
            all_issues.append(flat)

        # Analyze pacing pattern
        pacing_pattern = await self.pattern_analyzer.analyze_pacing_pattern(
            segments,
            content_id,
            chapter_id
        )

        # Calculate overall score
        if segments:
            avg_intensity = sum(s.intensity_score for s in segments) / len(segments)
            variety_bonus = pacing_pattern.variety_score / 2
            structure_bonus = 20 if pacing_pattern.is_well_structured else 0

            overall_score = avg_intensity * 0.5 + variety_bonus + structure_bonus
            overall_score = max(0, min(100, overall_score))
        else:
            overall_score = 100

        # Determine primary pacing category
        if segments:
            category_counts = Counter(s.pacing_category for s in segments)
            primary_pacing_category = category_counts.most_common(1)[0][0]
        else:
            primary_pacing_category = PacingCategory.MODERATE

        # Count issues by type
        issue_counts = {}
        for issue in all_issues:
            issue_counts[issue.issue_type] = issue_counts.get(issue.issue_type, 0) + 1

        # Top issues
        sorted_issues = sorted(issue_counts.items(), key=lambda x: x[1], reverse=True)
        top_issues = [f"{issue_type.value}: {count}" for issue_type, count in sorted_issues[:5]]

        # Generate recommendations
        recommendations = []
        if not pacing_pattern.has_rising_action:
            recommendations.append("Add rising action to build toward climax")

        if not pacing_pattern.has_climax:
            recommendations.append("Consider adding a climactic moment")

        if pacing_pattern.pattern_type == "flat":
            recommendations.append("Vary pacing to create more engagement")

        if issue_counts.get(PacingIssue.TOO_FAST, 0) > 0:
            recommendations.append("Slow down important moments for better impact")

        if issue_counts.get(PacingIssue.TOO_SLOW, 0) > 0:
            recommendations.append("Speed up or cut slow sections that don't advance the plot")

        return ChapterPacingReport(
            report_id=f"report_{random.randint(1000, 9999)}",
            content_id=content_id,
            chapter_id=chapter_id,
            overall_pacing_score=overall_score,
            primary_pacing_category=primary_pacing_category,
            total_words=sum(len(p.split()) for p in paragraphs),
            total_paragraphs=len(paragraphs),
            pacing_segments=segments,
            pacing_issues=all_issues,
            issue_counts=issue_counts,
            pacing_pattern=pacing_pattern,
            pacing_variety=pacing_pattern.variety_score,
            tension_buildup=50.0,  # Simplified for now
            segment_count=len(segments),
            top_issues=top_issues,
            recommendations=recommendations
        )

    async def get_pacing_suggestions(
        self,
        report: ChapterPacingReport
    ) -> List[Dict[str, Any]]:
        """Get detailed pacing suggestions"""
        suggestions = []

        for issue in report.pacing_issues[:10]:
            suggestion = {
                "issue_type": issue.issue_type.value,
                "severity": issue.severity,
                "description": issue.description,
                "location": f"Paragraphs {issue.paragraph_range[0]}-{issue.paragraph_range[1]}",
                "current_pacing": issue.current_pacing.value,
                "recommended_pacing": issue.recommended_pacing.value,
                "strategies": [s.value for s in issue.strategies],
                "suggestions": issue.suggestions
            }
            suggestions.append(suggestion)

        return suggestions

    async def generate_summary(
        self,
        report: ChapterPacingReport
    ) -> str:
        """Generate human-readable summary"""
        lines = [
            f"Chapter Pacing Analysis - Score: {report.overall_pacing_score:.1f}/100",
            f"Primary Pacing: {report.primary_pacing_category.value}",
            f"Total Words: {report.total_words} | Paragraphs: {report.total_paragraphs} | Segments: {report.segment_count}",
            f"Pacing Variety: {report.pacing_variety:.1f}%",
            "",
        ]

        if report.pacing_pattern:
            lines.append(f"Pattern Type: {report.pacing_pattern.pattern_type}")
            if report.pacing_pattern.is_well_structured:
                lines.append("✓ Well-structured narrative arc")
            else:
                lines.append("✗ Could benefit from better structure")
            lines.append("")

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
