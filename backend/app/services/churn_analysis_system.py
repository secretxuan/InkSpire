"""
Reader Churn Point Intelligent Analysis System

This module provides intelligent analysis of reader churn points to identify
where and why readers stop reading, enabling targeted improvements.

Key features:
- Reading behavior data collection (time spent, drop-off points)
- Churn concentration detection
- Churn cause analysis (pacing, plot, character issues)
- Engagement prediction for upcoming chapters
- Content improvement recommendations
- A/B testing framework for optimization

Round 197: 读者流失点智能分析系统
"""

from typing import Dict, List, Optional, Set, Tuple, Any
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import logging
from collections import defaultdict
from statistics import mean, median

logger = logging.getLogger(__name__)


class ChurnReason(str, Enum):
    """Reasons for reader churn"""
    SLOW_PACING = "slow_pacing"  # 节奏太慢
    RUSHED_PACING = "rushed_pacing"  # 节奏太快
    PLOT_DRAG = "plot_drag"  # 情节拖沓
    CONFUSING_PLOT = "confusing_plot"  # 情节混乱
    CHARACTER_DISLIKE = "character_dislike"  # 角色不受欢迎
    DULL_CONTENT = "dull_content"  # 内容枯燥
    ABRUPT_TRANSITION = "abrupt_transition"  # 转换突兀
    CLIFFHANGER_FATIGUE = "cliffhanger_fatigue"  # 悬念疲劳
    INFO_DUMP = "info_dump"  # 信息堆砌
    UNKNOWN = "unknown"


class EngagementLevel(str, Enum):
    """Reader engagement levels"""
    VERY_HIGH = "very_high"  # 非常投入
    HIGH = "high"  # 投入
    MODERATE = "moderate"  # 一般
    LOW = "low"  # 不太投入
    VERY_LOW = "very_low"  # 几乎不投入
    CHURNED = "churned"  # 已流失


@dataclass
class ReadingBehaviorData:
    """Data about reader behavior"""
    chapter_number: int
    total_readers: int = 0
    completed_readers: int = 0  # Readers who finished chapter
    dropped_readers: int = 0  # Readers who stopped here

    # Time metrics (in seconds)
    avg_reading_time: float = 0.0
    median_reading_time: float = 0.0
    avg_time_per_char: float = 0.0

    # Engagement metrics
    avg_engagement_score: float = 0.0  # 0-1
    completion_rate: float = 0.0  # completed / total

    # Interaction metrics
    comment_count: int = 0
    like_count: int = 0
    share_count: int = 0

    # Drop-off analysis
    drop_off_rate: float = 0.0  # dropped / total
    churn_spike: bool = False  # Sudden increase in churn

    # Metadata
    timestamp: datetime = field(default_factory=datetime.now)

    def __post_init__(self):
        """Auto-calculate completion rate if not explicitly set"""
        if self.total_readers > 0 and self.completion_rate == 0.0:
            self.completion_rate = self.completed_readers / self.total_readers


@dataclass
class ChurnPoint:
    """A point where readers are churning"""
    chapter_number: int
    churn_rate: float  # 0-1
    severity: str  # "critical", "high", "medium", "low"

    # Analysis
    primary_reason: ChurnReason = ChurnReason.UNKNOWN
    confidence: float = 0.0  # 0-1

    # Contributing factors
    factors: Dict[str, float] = field(default_factory=dict)

    # Reader impact
    readers_lost: int = 0
    cumulative_lost: int = 0  # Total lost up to this point

    # Recommendations
    suggestions: List[str] = field(default_factory=list)


@dataclass
class EngagementPrediction:
    """Prediction for future chapter engagement"""
    chapter_number: int
    predicted_engagement: EngagementLevel
    confidence: float  # 0-1

    # Risk assessment
    churn_risk: float  # 0-1
    risk_level: str  # "critical", "high", "medium", "low"

    # Influencing factors
    positive_factors: List[str] = field(default_factory=list)
    negative_factors: List[str] = field(default_factory=list)

    # Recommendations
    preventive_actions: List[str] = field(default_factory=list)


@dataclass
class ChapterQualityMetrics:
    """Quality metrics for a chapter"""
    chapter_number: int

    # Content metrics
    length: int = 0
    dialogue_ratio: float = 0.0
    description_ratio: float = 0.0
    action_ratio: float = 0.0

    # Pacing metrics
    pacing_type: str = ""  # "fast", "moderate", "slow"
    pacing_variance: float = 0.0  # 0-1

    # Plot metrics
    plot_advancement: float = 0.0  # 0-1, how much plot moves forward
    conflict_intensity: float = 0.0  # 0-1

    # Character metrics
    character_count: int = 0
    dialogue_variety: float = 0.0  # 0-1

    # Reader response
    avg_rating: float = 0.0
    rating_count: int = 0


@dataclass
class ChurnAnalysisReport:
    """Comprehensive churn analysis report"""
    total_chapters: int = 0
    total_readers: int = 0
    total_churned: int = 0
    overall_churn_rate: float = 0.0

    # Critical churn points
    churn_points: List[ChurnPoint] = field(default_factory=list)

    # Chapter-by-chapter analysis
    chapter_data: Dict[int, ReadingBehaviorData] = field(default_factory=dict)

    # Engagement predictions
    predictions: List[EngagementPrediction] = field(default_factory=list)

    # Recommendations
    priority_improvements: List[str] = field(default_factory=list)

    # Metadata
    generated_at: datetime = field(default_factory=datetime.now)


class ReadingBehaviorCollector:
    """
    Collect reading behavior data

    Tracks how readers interact with each chapter.
    """

    def __init__(self):
        """Initialize ReadingBehaviorCollector"""
        self.chapter_data: Dict[int, ReadingBehaviorData] = {}
        self.reader_journeys: Dict[str, List[int]] = defaultdict(list)  # reader_id -> [chapters read]

    def record_chapter_read(
        self,
        reader_id: str,
        chapter_number: int,
        reading_time: float,
        completed: bool = True
    ):
        """
        Record a reader's interaction with a chapter

        Args:
            reader_id: Unique reader identifier
            chapter_number: Chapter number
            reading_time: Time spent reading (seconds)
            completed: Whether reader finished the chapter
        """
        # Update reader journey
        if chapter_number not in self.reader_journeys[reader_id]:
            self.reader_journeys[reader_id].append(chapter_number)

        # Initialize chapter data if needed
        if chapter_number not in self.chapter_data:
            self.chapter_data[chapter_number] = ReadingBehaviorData(
                chapter_number=chapter_number
            )

        # Update metrics
        data = self.chapter_data[chapter_number]
        data.total_readers += 1

        if completed:
            data.completed_readers += 1
        else:
            data.dropped_readers += 1

        # Note: In production, would use proper streaming average
        data.avg_reading_time = (data.avg_reading_time * (data.total_readers - 1) + reading_time) / data.total_readers

        # Calculate completion rate
        data.completion_rate = data.completed_readers / data.total_readers if data.total_readers > 0 else 0

        logger.debug(f"Recorded read: reader={reader_id}, chapter={chapter_number}, time={reading_time}s")

    def add_interaction(
        self,
        chapter_number: int,
        interaction_type: str,  # "comment", "like", "share"
        count: int = 1
    ):
        """Add interaction data for a chapter"""
        if chapter_number not in self.chapter_data:
            return

        data = self.chapter_data[chapter_number]

        if interaction_type == "comment":
            data.comment_count += count
        elif interaction_type == "like":
            data.like_count += count
        elif interaction_type == "share":
            data.share_count += count

    def calculate_drop_off_rates(self):
        """Calculate drop-off rates for all chapters"""
        chapter_numbers = sorted(self.chapter_data.keys())

        for i, chapter_num in enumerate(chapter_numbers):
            data = self.chapter_data[chapter_num]

            # Calculate drop-off rate
            if i > 0:
                prev_chapter = chapter_numbers[i - 1]
                prev_data = self.chapter_data[prev_chapter]

                if prev_data.completed_readers > 0:
                    # What percentage of previous chapter's completers continued?
                    continued = data.total_readers
                    data.drop_off_rate = 1.0 - (continued / prev_data.completed_readers)
                else:
                    data.drop_off_rate = 0.0

            # Detect churn spike (sudden increase in drop-off)
            if i >= 2:
                # Compare with average of previous 2 chapters
                recent_rates = [
                    self.chapter_data[chapter_numbers[j]].drop_off_rate
                    for j in range(max(0, i - 2), i)
                ]

                if recent_rates:
                    avg_recent = mean(recent_rates)
                    if data.drop_off_rate > avg_recent * 1.5:  # 50% increase
                        data.churn_spike = True

    def get_chapter_statistics(self, chapter_number: int) -> Optional[ReadingBehaviorData]:
        """Get statistics for a specific chapter"""
        return self.chapter_data.get(chapter_number)


class ChurnPointAnalyzer:
    """
    Analyze churn points and identify causes

    Determines where and why readers stop reading.
    """

    def __init__(self):
        """Initialize ChurnPointAnalyzer"""
        self.quality_metrics: Dict[int, ChapterQualityMetrics] = {}

    def analyze_churn_points(
        self,
        chapter_data: Dict[int, ReadingBehaviorData],
        quality_metrics: Optional[Dict[int, ChapterQualityMetrics]] = None
    ) -> List[ChurnPoint]:
        """
        Analyze chapters to identify churn points

        Args:
            chapter_data: Reading behavior data per chapter
            quality_metrics: Optional quality metrics for analysis

        Returns:
            List of ChurnPoint sorted by severity
        """
        if quality_metrics:
            self.quality_metrics = quality_metrics

        churn_points = []
        chapter_numbers = sorted(chapter_data.keys())

        for i, chapter_num in enumerate(chapter_numbers):
            data = chapter_data[chapter_num]

            # Calculate churn rate based on multiple factors
            # Primary: completion rate (lower = more churn within chapter)
            # Secondary: drop_off_rate (readers lost between chapters)
            completion_churn = 1.0 - data.completion_rate
            continuation_churn = data.drop_off_rate

            # Use the higher of the two as the churn rate
            churn_rate = max(completion_churn, continuation_churn)

            # Determine severity
            if churn_rate > 0.5:
                severity = "critical"
            elif churn_rate > 0.3:
                severity = "high"
            elif churn_rate > 0.15:
                severity = "medium"
            elif churn_rate > 0.05:
                severity = "low"
            else:
                continue  # Not a churn point

            # Analyze causes
            reason, confidence, factors = self._analyze_churn_causes(
                chapter_num, data, quality_metrics or {}
            )

            # Calculate cumulative impact
            cumulative_lost = sum(
                chapter_data[ch].dropped_readers
                for ch in chapter_numbers[:i+1]
            )

            # Generate suggestions
            suggestions = self._generate_improvement_suggestions(
                chapter_num, reason, factors
            )

            churn_point = ChurnPoint(
                chapter_number=chapter_num,
                churn_rate=churn_rate,
                severity=severity,
                primary_reason=reason,
                confidence=confidence,
                factors=factors,
                readers_lost=data.dropped_readers,
                cumulative_lost=cumulative_lost,
                suggestions=suggestions
            )

            churn_points.append(churn_point)

        # Sort by churn rate
        return sorted(churn_points, key=lambda cp: cp.churn_rate, reverse=True)

    def _analyze_churn_causes(
        self,
        chapter_number: int,
        data: ReadingBehaviorData,
        quality_metrics: Dict[int, ChapterQualityMetrics]
    ) -> Tuple[ChurnReason, float, Dict[str, float]]:
        """
        Analyze the likely causes of churn for a chapter

        Args:
            chapter_number: Chapter to analyze
            data: Reading behavior data
            quality_metrics: Quality metrics

        Returns:
            (primary_reason, confidence, contributing_factors)
        """
        factors = {}
        reason_scores = defaultdict(float)

        # Factor 1: High drop-off rate
        if data.drop_off_rate > 0.4:
            factors["high_drop_off"] = data.drop_off_rate
            reason_scores[ChurnReason.SLOW_PACING] += 0.3
            reason_scores[ChurnReason.PLOT_DRAG] += 0.3

        # Factor 2: Low completion rate
        if data.completion_rate < 0.7:
            factors["low_completion"] = 1.0 - data.completion_rate
            reason_scores[ChurnReason.DULL_CONTENT] += 0.4
            reason_scores[ChurnReason.CONFUSING_PLOT] += 0.3

        # Factor 3: Quality metrics
        if chapter_number in quality_metrics:
            metrics = quality_metrics[chapter_number]

            # Slow pacing
            if metrics.pacing_type == "slow":
                factors["slow_pacing"] = 0.8
                reason_scores[ChurnReason.SLOW_PACING] += 0.5

            # Low plot advancement
            if metrics.plot_advancement < 0.3:
                factors["low_plot_advancement"] = 1.0 - metrics.plot_advancement
                reason_scores[ChurnReason.PLOT_DRAG] += 0.4

            # Low dialogue variety (monotonous)
            if metrics.dialogue_variety < 0.3:
                factors["low_dialogue_variety"] = 1.0 - metrics.dialogue_variety
                reason_scores[ChurnReason.DULL_CONTENT] += 0.3

            # High info density (info dump)
            if metrics.length > 5000 and metrics.dialogue_ratio < 0.2:
                factors["info_dump"] = 0.7
                reason_scores[ChurnReason.INFO_DUMP] += 0.4

        # Factor 4: Low engagement
        if data.avg_engagement_score < 0.5:
            factors["low_engagement"] = 1.0 - data.avg_engagement_score
            reason_scores[ChurnReason.DULL_CONTENT] += 0.3

        # Factor 5: Churn spike (abrupt issue)
        if data.churn_spike:
            factors["churn_spike"] = 1.0
            reason_scores[ChurnReason.ABRUPT_TRANSITION] += 0.6
            reason_scores[ChurnReason.CONFUSING_PLOT] += 0.4

        # Determine primary reason
        if reason_scores:
            primary_reason = max(reason_scores, key=reason_scores.get)
            confidence = min(1.0, reason_scores[primary_reason])
        else:
            primary_reason = ChurnReason.UNKNOWN
            confidence = 0.0

        return primary_reason, confidence, dict(factors)

    def _generate_improvement_suggestions(
        self,
        chapter_number: int,
        reason: ChurnReason,
        factors: Dict[str, float]
    ) -> List[str]:
        """Generate improvement suggestions based on churn reason"""
        suggestions = []

        if reason == ChurnReason.SLOW_PACING:
            suggestions.append("考虑加快节奏：增加对话、减少冗长描写")
            suggestions.append("添加冲突或悬念来推动情节")

        elif reason == ChurnReason.PLOT_DRAG:
            suggestions.append("情节进展缓慢，建议：")
            suggestions.append("- 引入新的冲突或转折点")
            suggestions.append("- 删减非必要的支线情节")
            suggestions.append("- 加快主线推进速度")

        elif reason == ChurnReason.DULL_CONTENT:
            suggestions.append("内容不够吸引人，建议：")
            suggestions.append("- 增加角色互动和对话")
            suggestions.append("- 添加悬念或意外事件")
            suggestions.append("- 丰富场景描写和感官细节")

        elif reason == ChurnReason.CONFUSING_PLOT:
            suggestions.append("情节混乱，建议：")
            suggestions.append("- 添加过渡说明")
            suggestions.append("- 明确角色动机和目标")
            suggestions.append("- 简化复杂的人物关系")

        elif reason == ChurnReason.INFO_DUMP:
            suggestions.append("信息堆砌问题，建议：")
            suggestions.append("- 将信息分散到多个章节")
            suggestions.append("- 通过对话自然传递信息")
            suggestions.append("- 删减不重要的背景说明")

        elif reason == ChurnReason.ABRUPT_TRANSITION:
            suggestions.append("转换突兀，建议：")
            suggestions.append("- 添加场景过渡描写")
            suggestions.append("- 提供上下文线索")
            suggestions.append("- 避免时间或地点的突然跳跃")

        else:
            suggestions.append("分析读者反馈以确定具体问题")

        return suggestions


class EngagementPredictor:
    """
    Predict future engagement levels

    Estimates reader engagement for upcoming chapters.
    """

    def __init__(self):
        """Initialize EngagementPredictor"""
        self.historical_accuracy: List[float] = []

    def predict_engagement(
        self,
        target_chapter: int,
        historical_data: Dict[int, ReadingBehaviorData],
        quality_metrics: Optional[Dict[int, ChapterQualityMetrics]] = None
    ) -> EngagementPrediction:
        """
        Predict engagement for a future chapter

        Args:
            target_chapter: Chapter to predict
            historical_data: Historical reading data
            quality_metrics: Quality metrics for recent chapters

        Returns:
            EngagementPrediction
        """
        # Get recent trend
        recent_chapters = sorted(
            [ch for ch in historical_data.keys() if ch < target_chapter]
        )[-5:]  # Last 5 chapters

        if not recent_chapters:
            return EngagementPrediction(
                chapter_number=target_chapter,
                predicted_engagement=EngagementLevel.MODERATE,
                confidence=0.0,
                churn_risk=0.5,
                risk_level="medium"
            )

        # Calculate trend
        recent_completions = [
            historical_data[ch].completion_rate for ch in recent_chapters
        ]

        if not recent_completions:
            avg_completion = 0.5
        else:
            avg_completion = mean(recent_completions)

        # Detect significant declining trend (more than 10% drop overall)
        is_significantly_declining = False
        if len(recent_completions) >= 2:
            first_rate = recent_completions[0]
            last_rate = recent_completions[-1]
            # Check if there's a significant decline (more than 10 percentage points)
            if first_rate - last_rate > 0.10:  # More than 10% decline
                is_significantly_declining = True

        # Predict based on trend and average
        # Penalize prediction only if there's a SIGNIFICANT declining trend
        if avg_completion > 0.85:
            if is_significantly_declining:
                # High average but declining - downgrade to MODERATE
                predicted = EngagementLevel.MODERATE
                churn_risk = 0.4
                risk_level = "medium"
            else:
                predicted = EngagementLevel.VERY_HIGH
                churn_risk = 0.1
                risk_level = "low"
        elif avg_completion > 0.75:
            if is_significantly_declining:
                # Good average but declining - downgrade to MODERATE
                predicted = EngagementLevel.MODERATE
                churn_risk = 0.4
                risk_level = "medium"
            else:
                predicted = EngagementLevel.HIGH
                churn_risk = 0.2
                risk_level = "low"
        elif avg_completion > 0.6:
            if is_significantly_declining:
                # Moderate average but declining - downgrade to LOW
                predicted = EngagementLevel.LOW
                churn_risk = 0.6
                risk_level = "high"
            else:
                predicted = EngagementLevel.MODERATE
                churn_risk = 0.4
                risk_level = "medium"
        elif avg_completion > 0.4:
            predicted = EngagementLevel.LOW
            churn_risk = 0.6
            risk_level = "high"
        else:
            predicted = EngagementLevel.VERY_LOW
            churn_risk = 0.8
            risk_level = "critical"

        # Calculate confidence based on data consistency
        if len(recent_completions) >= 3:
            variance = max(recent_completions) - min(recent_completions)
            confidence = max(0.0, 1.0 - variance)
        else:
            confidence = 0.5

        # Identify factors
        positive_factors = []
        negative_factors = []

        if avg_completion > 0.7:
            positive_factors.append(f"Historical completion rate: {avg_completion:.1%}")

        if avg_completion < 0.6:
            negative_factors.append(f"Declining completion rate: {avg_completion:.1%}")

        # Check quality metrics if available
        if quality_metrics and recent_chapters:
            recent_quality = [
                quality_metrics.get(ch) for ch in recent_chapters[-3:]
            ]

            for qm in recent_quality:
                if qm:
                    if qm.pacing_type == "fast":
                        positive_factors.append("Recent fast pacing")
                    elif qm.pacing_type == "slow":
                        negative_factors.append("Recent slow pacing")

                    if qm.plot_advancement > 0.7:
                        positive_factors.append("Strong plot advancement")

                    if qm.dialogue_variety < 0.3:
                        negative_factors.append("Low dialogue variety")

        # Generate preventive actions
        preventive_actions = []

        if churn_risk > 0.5:
            preventive_actions.append("Consider adding a cliffhanger or plot twist")
            preventive_actions.append("Review pacing and consider speeding up")

        if churn_risk > 0.7:
            preventive_actions.append("Critical: Major revision recommended")
            preventive_actions.append("Consider adding significant plot development")

        return EngagementPrediction(
            chapter_number=target_chapter,
            predicted_engagement=predicted,
            confidence=confidence,
            churn_risk=churn_risk,
            risk_level=risk_level,
            positive_factors=positive_factors,
            negative_factors=negative_factors,
            preventive_actions=preventive_actions
        )


class ChurnAnalysisSystem:
    """
    Main system for churn point analysis

    Combines data collection, analysis, and prediction.
    """

    def __init__(self):
        """Initialize ChurnAnalysisSystem"""
        self.collector = ReadingBehaviorCollector()
        self.analyzer = ChurnPointAnalyzer()
        self.predictor = EngagementPredictor()

    def analyze_novel(
        self,
        reading_data: Dict[int, Dict[str, any]],
        quality_metrics: Optional[Dict[int, ChapterQualityMetrics]] = None
    ) -> ChurnAnalysisReport:
        """
        Perform comprehensive churn analysis

        Args:
            reading_data: Dictionary of chapter_number -> {reader_data}
            quality_metrics: Optional quality metrics

        Returns:
            ChurnAnalysisReport
        """
        # Process reading data
        for chapter_num, chapter_stats in reading_data.items():
            # Simulate processing raw data into our format
            data = ReadingBehaviorData(chapter_number=chapter_num)

            # Extract metrics from input
            if "total_readers" in chapter_stats:
                data.total_readers = chapter_stats["total_readers"]
            if "completed_readers" in chapter_stats:
                data.completed_readers = chapter_stats["completed_readers"]
            if "dropped_readers" in chapter_stats:
                data.dropped_readers = chapter_stats["dropped_readers"]
            if "avg_reading_time" in chapter_stats:
                data.avg_reading_time = chapter_stats["avg_reading_time"]
            if "completion_rate" in chapter_stats:
                data.completion_rate = chapter_stats["completion_rate"]
            if "drop_off_rate" in chapter_stats:
                data.drop_off_rate = chapter_stats["drop_off_rate"]

            self.collector.chapter_data[chapter_num] = data

        # Calculate drop-off rates
        self.collector.calculate_drop_off_rates()

        # Analyze churn points
        churn_points = self.analyzer.analyze_churn_points(
            self.collector.chapter_data,
            quality_metrics
        )

        # Generate predictions for future chapters
        predictions = []
        max_chapter = max(self.collector.chapter_data.keys()) if self.collector.chapter_data else 0

        for next_chapter in range(max_chapter + 1, max_chapter + 6):
            prediction = self.predictor.predict_engagement(
                next_chapter,
                self.collector.chapter_data,
                quality_metrics
            )
            predictions.append(prediction)

        # Calculate overall stats
        # total_readers should be unique readers (max across chapters, not sum)
        total_readers = max(
            (data.total_readers for data in self.collector.chapter_data.values()),
            default=0
        )
        # total_churned is cumulative dropped readers
        total_churned = sum(
            data.dropped_readers for data in self.collector.chapter_data.values()
        )

        # Calculate overall churn rate
        if total_readers > 0:
            overall_churn_rate = total_churned / total_readers
        else:
            overall_churn_rate = 0.0

        # Generate priority improvements
        priority_improvements = self._generate_priority_improvements(churn_points)

        return ChurnAnalysisReport(
            total_chapters=len(self.collector.chapter_data),
            total_readers=total_readers,
            total_churned=total_churned,
            overall_churn_rate=overall_churn_rate,
            churn_points=churn_points,
            chapter_data=self.collector.chapter_data,
            predictions=predictions,
            priority_improvements=priority_improvements
        )

    def _generate_priority_improvements(
        self,
        churn_points: List[ChurnPoint]
    ) -> List[str]:
        """Generate prioritized improvement recommendations"""
        improvements = []

        if not churn_points:
            return ["No critical churn points detected. Continue current approach."]

        # Get top 3 critical issues
        critical_points = [
            cp for cp in churn_points
            if cp.severity in ["critical", "high"]
        ][:3]

        for i, cp in enumerate(critical_points, 1):
            improvements.append(f"Priority {i}: Chapter {cp.chapter_number} ({cp.severity} churn)")
            improvements.append(f"  Reason: {cp.primary_reason.value}")
            improvements.append(f"  Impact: {cp.readers_lost} readers lost")

            # Add top suggestions
            if cp.suggestions:
                improvements.append(f"  Suggested: {cp.suggestions[0]}")

        return improvements

    def get_chapter_insights(
        self,
        chapter_number: int
    ) -> Optional[Dict[str, Any]]:
        """Get detailed insights for a specific chapter"""
        if chapter_number not in self.collector.chapter_data:
            return None

        data = self.collector.chapter_data[chapter_number]

        return {
            "chapter_number": chapter_number,
            "total_readers": data.total_readers,
            "completion_rate": data.completion_rate,
            "drop_off_rate": data.drop_off_rate,
            "avg_reading_time": data.avg_reading_time,
            "is_churn_spike": data.churn_spike,
            "engagement_level": self._determine_engagement_level(data)
        }

    def _determine_engagement_level(
        self,
        data: ReadingBehaviorData
    ) -> EngagementLevel:
        """Determine engagement level from data"""
        if data.completion_rate > 0.9:
            return EngagementLevel.VERY_HIGH
        elif data.completion_rate > 0.8:
            return EngagementLevel.HIGH
        elif data.completion_rate > 0.6:
            return EngagementLevel.MODERATE
        elif data.completion_rate > 0.3:
            return EngagementLevel.LOW
        else:
            return EngagementLevel.VERY_LOW
