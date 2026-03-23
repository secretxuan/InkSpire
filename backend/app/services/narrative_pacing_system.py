"""
Intelligent Narrative Pacing Analysis and Optimization System

This system analyzes the speed and rhythm of storytelling across chapters,
identifies pacing issues, and provides suggestions for optimization.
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


class PacingType(str, Enum):
    """Types of pacing patterns"""
    FAST = "fast"
    MODERATE = "moderate"
    SLOW = "slow"
    VARIABLE = "variable"


class PacingIssue(str, Enum):
    """Types of pacing issues"""
    TOO_FAST = "too_fast"
    TOO_SLOW = "too_slow"
    INCONSISTENT = "inconsistent"
    RUSHED_CLIMAX = "rushed_climax"
    DRAGGING_SETUP = "dragging_setup"
    LACKING_TENSION = "lacking_tension"
    MONOTONOUS = "monotonous"


class ScenePacing(str, Enum):
    """Scene-level pacing indicators"""
    HIGH_TENSION = "high_tension"
    MEDIUM_TENSION = "medium_tension"
    LOW_TENSION = "low_tension"
    REFLECTIVE = "reflective"
    TRANSITIONAL = "transitional"


@dataclass
class ChapterPacingMetrics:
    """Pacing metrics for a single chapter"""
    chapter_number: int

    # Speed metrics
    words_per_scene: float = 0.0
    scenes_per_thousand_words: float = 0.0
    avg_sentence_length: float = 0.0

    # Content metrics
    dialogue_ratio: float = 0.0  # 0-100
    action_ratio: float = 0.0  # 0-100
    description_ratio: float = 0.0  # 0-100

    # Emotional metrics
    tension_level: float = 50.0  # 0-100
    emotional_intensity: float = 50.0  # 0-100

    # Time metrics
    time_coverage: float = 0.0  # How much story time passes
    event_density: float = 0.0  # Events per thousand words

    # Pacing classification
    overall_pacing: PacingType = PacingType.MODERATE
    pacing_score: float = 50.0  # 0-100

    # Issues
    issues: List[PacingIssue] = field(default_factory=list)

    # Metadata
    analyzed_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class PacingAlert:
    """Alert for pacing issues"""
    alert_id: str
    chapter_number: int
    issue_type: PacingIssue

    # Details
    severity: str  # low, medium, high
    description: str
    evidence: str

    # Recommendation
    suggestion: str
    priority: int  # 1-10

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class PacingRecommendation:
    """Recommendation for improving pacing"""
    recommendation_id: str
    chapter_number: int

    # Recommendation details
    category: str  # structure, content, timing
    title: str
    description: str

    # Specific actions
    actions: List[str] = field(default_factory=list)

    # Expected impact
    impact: str = ""

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class NarrativePacingReport:
    """Complete narrative pacing report"""
    report_id: str
    content_id: str
    chapter_count: int

    # Chapter metrics
    chapter_metrics: List[ChapterPacingMetrics] = field(default_factory=list)

    # Overall assessment
    overall_pacing_score: float = 50.0  # 0-100
    pacing_consistency: float = 50.0  # 0-100
    pacing_arc_quality: float = 50.0  # 0-100

    # Issues and recommendations
    pacing_alerts: List[PacingAlert] = field(default_factory=list)
    recommendations: List[PacingRecommendation] = field(default_factory=list)

    # Summary
    summary: str = ""

    # Metadata
    generated_at: datetime = field(default_factory=datetime.utcnow)


class PacingAnalyzer:
    """Analyze pacing in chapters"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def analyze_chapter_pacing(
        self,
        chapter_number: int,
        chapter_content: str,
        word_count: int
    ) -> ChapterPacingMetrics:
        """Analyze pacing for a single chapter"""

        # Calculate metrics
        words_per_scene = await self._calculate_words_per_scene(chapter_content)
        scenes_per_1k = await self._calculate_scenes_per_1k_words(chapter_content, word_count)
        avg_sent_len = await self._calculate_avg_sentence_length(chapter_content)

        # Content ratios
        dialogue_ratio = await self._calculate_dialogue_ratio(chapter_content)
        action_ratio = await self._calculate_action_ratio(chapter_content)
        description_ratio = await self._calculate_description_ratio(chapter_content)

        # Emotional metrics
        tension = await self._calculate_tension_level(chapter_content)
        intensity = await self._calculate_emotional_intensity(chapter_content)

        # Time and event metrics
        time_coverage = await self._estimate_time_coverage(chapter_content)
        event_density = await self._calculate_event_density(chapter_content, word_count)

        # Determine pacing type
        pacing_type = await self._classify_pacing(
            words_per_scene,
            dialogue_ratio,
            action_ratio,
            tension
        )

        # Calculate pacing score
        pacing_score = await self._calculate_pacing_score(
            words_per_scene,
            scenes_per_1k,
            tension,
            intensity
        )

        # Identify issues
        issues = await self._identify_pacing_issues(
            pacing_type,
            pacing_score,
            dialogue_ratio,
            action_ratio,
            tension
        )

        return ChapterPacingMetrics(
            chapter_number=chapter_number,
            words_per_scene=words_per_scene,
            scenes_per_thousand_words=scenes_per_1k,
            avg_sentence_length=avg_sent_len,
            dialogue_ratio=dialogue_ratio,
            action_ratio=action_ratio,
            description_ratio=description_ratio,
            tension_level=tension,
            emotional_intensity=intensity,
            time_coverage=time_coverage,
            event_density=event_density,
            overall_pacing=pacing_type,
            pacing_score=pacing_score,
            issues=issues
        )

    async def _calculate_words_per_scene(self, content: str) -> float:
        """Estimate average words per scene"""
        # Count scene breaks (simple heuristic)
        scene_markers = ['\n\n', '***', '---', '###']
        scene_count = 1

        for marker in scene_markers:
            scene_count += content.count(marker)

        word_count = len(content.split())
        return word_count / max(scene_count, 1)

    async def _calculate_scenes_per_1k_words(self, content: str, word_count: int) -> float:
        """Calculate scenes per thousand words"""
        scene_markers = ['\n\n', '***', '---', '###']
        scene_count = 1

        for marker in scene_markers:
            scene_count += content.count(marker)

        return (scene_count / word_count) * 1000 if word_count > 0 else 0

    async def _calculate_avg_sentence_length(self, content: str) -> float:
        """Calculate average sentence length in words"""
        sentences = re.split(r'[.!?]+', content)
        sentences = [s.strip() for s in sentences if s.strip()]

        if not sentences:
            return 0

        total_words = sum(len(s.split()) for s in sentences)
        return total_words / len(sentences)

    async def _calculate_dialogue_ratio(self, content: str) -> float:
        """Calculate percentage of content that is dialogue"""
        # Extract dialogue
        dialogue_matches = re.findall(r'"[^"]*"', content)
        dialogue_chars = sum(len(m) for m in dialogue_matches)
        total_chars = len(content)

        return (dialogue_chars / total_chars * 100) if total_chars > 0 else 0

    async def _calculate_action_ratio(self, content: str) -> float:
        """Calculate percentage of action content"""
        action_words = ['ran', 'jumped', 'fought', 'attacked', 'moved', 'struck', 'dodged',
                       'chased', 'fled', 'hit', 'kicked', 'punched', 'grabbed', 'threw']

        words = content.lower().split()
        action_count = sum(1 for word in words if word in action_words)

        return (action_count / len(words) * 100) if words else 0

    async def _calculate_description_ratio(self, content: str) -> float:
        """Calculate percentage of descriptive content"""
        desc_words = ['beautiful', 'dark', 'bright', 'large', 'small', 'colorful',
                     'elegant', 'rough', 'smooth', 'cold', 'warm', 'mysterious']

        words = content.lower().split()
        desc_count = sum(1 for word in words if word in desc_words)

        return (desc_count / len(words) * 100) if words else 0

    async def _calculate_tension_level(self, content: str) -> float:
        """Calculate tension level (0-100)"""
        tension_words = ['danger', 'threat', 'risk', 'urgent', 'critical', 'peril',
                        'crisis', 'emergency', 'struggle', 'conflict', 'fight']

        words = content.lower().split()
        tension_count = sum(1 for word in words if word in tension_words)

        # Also check for exclamation marks
        exclamations = content.count('!')

        score = (tension_count * 10) + (exclamations * 5)
        return min(100, score)

    async def _calculate_emotional_intensity(self, content: str) -> float:
        """Calculate emotional intensity (0-100)"""
        emotion_words = ['love', 'hate', 'fear', 'joy', 'anger', 'sadness', 'hope',
                        'despair', 'passion', 'rage', 'terror', 'ecstatic']

        words = content.lower().split()
        emotion_count = sum(1 for word in words if word in emotion_words)

        return min(100, emotion_count * 15)

    async def _estimate_time_coverage(self, content: str) -> float:
        """Estimate how much story time passes (in hours)"""
        time_words = ['hour', 'hours', 'day', 'days', 'week', 'weeks', 'month', 'months']

        words = content.lower().split()
        time_count = sum(1 for word in words if word in time_words)

        # Rough estimation: each mention ~1 hour
        return time_count * 1.0

    async def _calculate_event_density(self, content: str, word_count: int) -> float:
        """Calculate events per thousand words"""
        event_words = ['arrived', 'departed', 'discovered', 'revealed', 'died', 'born',
                      'married', 'escaped', 'captured', 'transformed', 'decided']

        words = content.lower().split()
        event_count = sum(1 for word in words if word in event_words)

        return (event_count / word_count * 1000) if word_count > 0 else 0

    async def _classify_pacing(
        self,
        words_per_scene: float,
        dialogue_ratio: float,
        action_ratio: float,
        tension: float
    ) -> PacingType:
        """Classify overall pacing type"""

        if action_ratio > 5 or tension > 60 or words_per_scene < 300:
            return PacingType.FAST
        elif words_per_scene > 800 or dialogue_ratio < 10:
            return PacingType.SLOW
        else:
            return PacingType.MODERATE

    async def _calculate_pacing_score(
        self,
        words_per_scene: float,
        scenes_per_1k: float,
        tension: float,
        intensity: float
    ) -> float:
        """Calculate overall pacing score (0-100)"""

        # Optimal range: 400-600 words per scene
        if 400 <= words_per_scene <= 600:
            scene_score = 100
        else:
            deviation = abs(words_per_scene - 500)
            scene_score = max(0, 100 - deviation / 5)

        # Balance tension and intensity
        emotion_score = (tension + intensity) / 2

        # Overall score
        return (scene_score * 0.6 + emotion_score * 0.4)

    async def _identify_pacing_issues(
        self,
        pacing_type: PacingType,
        pacing_score: float,
        dialogue_ratio: float,
        action_ratio: float,
        tension: float
    ) -> List[PacingIssue]:
        """Identify pacing issues"""

        issues = []

        if pacing_score < 40:
            if pacing_type == PacingType.FAST:
                issues.append(PacingIssue.TOO_FAST)
            elif pacing_type == PacingType.SLOW:
                issues.append(PacingIssue.TOO_SLOW)

        if dialogue_ratio < 10 and action_ratio < 2:
            issues.append(PacingIssue.LACKING_TENSION)

        if tension < 20:
            issues.append(PacingIssue.LACKING_TENSION)

        if dialogue_ratio > 60:
            issues.append(PacingIssue.MONOTONOUS)

        return issues


class PacingOptimizer:
    """Generate pacing optimization recommendations"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def generate_recommendations(
        self,
        metrics: List[ChapterPacingMetrics]
    ) -> List[PacingRecommendation]:
        """Generate recommendations for improving pacing"""

        recommendations = []

        for metric in metrics:
            # Fast pacing issues
            if PacingIssue.TOO_FAST in metric.issues:
                rec = PacingRecommendation(
                    recommendation_id=f"rec_{random.randint(1000, 9999)}",
                    chapter_number=metric.chapter_number,
                    category="content",
                    title="Slow down the pacing",
                    description="This chapter moves too quickly for readers to fully engage with events.",
                    actions=[
                        "Add descriptive details to scenes",
                        "Expand dialogue exchanges",
                        "Include character internal thoughts",
                        "Add transitional moments between actions"
                    ],
                    impact="Will improve reader comprehension and emotional connection"
                )
                recommendations.append(rec)

            # Slow pacing issues
            if PacingIssue.TOO_SLOW in metric.issues:
                rec = PacingRecommendation(
                    recommendation_id=f"rec_{random.randint(1000, 9999)}",
                    chapter_number=metric.chapter_number,
                    category="structure",
                    title="Increase pacing momentum",
                    description="This chapter drags and may lose reader interest.",
                    actions=[
                        "Combine or remove less important scenes",
                        "Increase dialogue-to-narration ratio",
                        "Add tension or conflict",
                        "Cut unnecessary descriptions"
                    ],
                    impact="Will maintain reader engagement and forward momentum"
                )
                recommendations.append(rec)

            # Lacking tension
            if PacingIssue.LACKING_TENSION in metric.issues:
                rec = PacingRecommendation(
                    recommendation_id=f"rec_{random.randint(1000, 9999)}",
                    chapter_number=metric.chapter_number,
                    category="content",
                    title="Build narrative tension",
                    description="This chapter lacks sufficient tension to drive reader interest.",
                    actions=[
                        "Add stakes or consequences",
                        "Introduce obstacles or complications",
                        "Create uncertainty about outcomes",
                        "Add emotional conflict"
                    ],
                    impact="Will increase reader engagement and emotional investment"
                )
                recommendations.append(rec)

        return recommendations


class NarrativePacingSystem:
    """Main narrative pacing analysis system"""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.analyzer = PacingAnalyzer(db)
        self.optimizer = PacingOptimizer(db)

    async def analyze_narrative_pacing(
        self,
        content_id: str,
        chapter_data: List[Dict[str, Any]]  # [{"chapter_number": 1, "content": "...", "word_count": 2000}, ...]
    ) -> NarrativePacingReport:
        """Analyze pacing across entire narrative"""

        # Analyze each chapter
        metrics = []
        for chapter in chapter_data:
            metric = await self.analyzer.analyze_chapter_pacing(
                chapter["chapter_number"],
                chapter["content"],
                chapter.get("word_count", len(chapter["content"].split()))
            )
            metrics.append(metric)

        # Calculate overall metrics
        overall_score = await self._calculate_overall_pacing_score(metrics)
        consistency = await self._calculate_pacing_consistency(metrics)
        arc_quality = await self._evaluate_pacing_arc(metrics)

        # Generate alerts
        alerts = await self._generate_pacing_alerts(metrics)

        # Generate recommendations
        recommendations = await self.optimizer.generate_recommendations(metrics)

        # Generate summary
        summary = await self._generate_summary(metrics, alerts, overall_score, consistency)

        return NarrativePacingReport(
            report_id=f"report_{random.randint(1000, 9999)}",
            content_id=content_id,
            chapter_count=len(metrics),
            chapter_metrics=metrics,
            overall_pacing_score=overall_score,
            pacing_consistency=consistency,
            pacing_arc_quality=arc_quality,
            pacing_alerts=alerts,
            recommendations=recommendations,
            summary=summary
        )

    async def _calculate_overall_pacing_score(
        self,
        metrics: List[ChapterPacingMetrics]
    ) -> float:
        """Calculate overall pacing score"""

        if not metrics:
            return 50.0

        return sum(m.pacing_score for m in metrics) / len(metrics)

    async def _calculate_pacing_consistency(
        self,
        metrics: List[ChapterPacingMetrics]
    ) -> float:
        """Calculate pacing consistency across chapters"""

        if len(metrics) < 2:
            return 100.0

        scores = [m.pacing_score for m in metrics]
        mean = sum(scores) / len(scores)
        variance = sum((s - mean) ** 2 for s in scores) / len(scores)

        # Lower variance = higher consistency
        consistency = max(0, 100 - variance)
        return consistency

    async def _evaluate_pacing_arc(
        self,
        metrics: List[ChapterPacingMetrics]
    ) -> float:
        """Evaluate quality of pacing arc (rise and fall of tension)"""

        if len(metrics) < 3:
            return 50.0

        tensions = [m.tension_level for m in metrics]

        # Check for variety (not monotonous)
        tension_variance = max(tensions) - min(tensions)

        # Check for arc structure (build toward climax)
        has_buildup = tensions[len(tensions)//3] < tensions[2*len(tensions)//3]

        score = 50.0
        if tension_variance > 30:
            score += 20
        if has_buildup:
            score += 30

        return min(100, score)

    async def _generate_pacing_alerts(
        self,
        metrics: List[ChapterPacingMetrics]
    ) -> List[PacingAlert]:
        """Generate pacing alerts"""

        alerts = []

        for metric in metrics:
            for issue in metric.issues:
                alert = PacingAlert(
                    alert_id=f"alert_{random.randint(1000, 9999)}",
                    chapter_number=metric.chapter_number,
                    issue_type=issue,
                    severity="high" if metric.pacing_score < 30 else "medium" if metric.pacing_score < 50 else "low",
                    description=f"Pacing issue detected in chapter {metric.chapter_number}",
                    evidence=f"Overall pacing score: {metric.pacing_score:.0f}/100",
                    suggestion=f"Review chapter {metric.chapter_number} pacing",
                    priority=10 - int(metric.pacing_score / 10)
                )
                alerts.append(alert)

        return alerts

    async def _generate_summary(
        self,
        metrics: List[ChapterPacingMetrics],
        alerts: List[PacingAlert],
        overall_score: float,
        consistency: float
    ) -> str:
        """Generate report summary"""

        lines = [
            f"Narrative Pacing Analysis Report",
            f"Chapters analyzed: {len(metrics)}",
            f"Overall pacing score: {overall_score:.1f}/100",
            f"Pacing consistency: {consistency:.1f}/100",
            f"Alerts generated: {len(alerts)}",
            ""
        ]

        if alerts:
            lines.append("⚠️  Pacing Issues Detected:")
            for alert in alerts[:5]:
                lines.append(f"  - Chapter {alert.chapter_number}: {alert.issue_type.value}")
            lines.append("")

        lines.append("Chapter-by-Chapter Breakdown:")
        for metric in metrics:
            lines.append(f"\nChapter {metric.chapter_number}:")
            lines.append(f"  Pacing: {metric.overall_pacing.value}")
            lines.append(f"  Score: {metric.pacing_score:.0f}/100")
            lines.append(f"  Tension: {metric.tension_level:.0f}/100")
            lines.append(f"  Words per scene: {metric.words_per_scene:.0f}")

        return "\n".join(lines)
