"""
Multi-Dimensional Quality Scoring System

This module provides comprehensive quality scoring by integrating
all analysis systems into a unified scoring framework.

Key features:
- Multi-dimensional score aggregation (churn, character, emotion, scene, prose)
- Weighted scoring with configurable importance
- Quality trend tracking across chapters
- Comparative analysis between chapters
- Priority ranking of improvement areas
- Improvement potential assessment
- Visual score breakdown and recommendations

Round 202: 多维度质量评分系统
"""

from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import logging
from collections import defaultdict
from statistics import mean, stdev

logger = logging.getLogger(__name__)


class ScoreDimension(str, Enum):
    """Dimensions of quality scoring"""
    CHURN_RETENTION = "churn_retention"  # Reader retention (from Round 197)
    CHARACTER_CONSISTENCY = "character_consistency"  # Character consistency (Round 198)
    EMOTIONAL_ARC = "emotional_arc"  # Emotional arc quality (Round 199)
    SCENE_CONTINUITY = "scene_continuity"  # Scene continuity (Round 200)
    PROSE_QUALITY = "prose_quality"  # Prose writing quality (Round 201)
    PLOT_COHERENCE = "plot_coherence"  # Plot coherence (Round 194)
    DIALOGUE_QUALITY = "dialogue_quality"  # Dialogue quality (Round 196)
    CHAPTER_LENGTH = "chapter_length"  # Chapter length appropriateness (Round 195)


class QualityTier(str, Enum):
    """Overall quality tiers"""
    EXCEPTIONAL = "exceptional"  # 95-100: 杰作级别
    EXCELLENT = "excellent"  # 85-94: 优秀
    GOOD = "good"  # 75-84: 良好
    SATISFACTORY = "satisfactory"  # 65-74: 合格
    NEEDS_WORK = "needs_work"  # 50-64: 需要改进
    POOR = "poor"  # 0-49: 较差


@dataclass
class DimensionScore:
    """Score for a single dimension"""
    dimension: ScoreDimension
    score: float  # 0-100
    weight: float = 1.0  # Importance weight (0-1)

    # Details
    chapter_scores: Dict[int, float] = field(default_factory=dict)  # chapter -> score
    issues: List[str] = field(default_factory=list)
    strengths: List[str] = field(default_factory=list)

    # Trend
    trend: str = "stable"  # "improving", "declining", "stable"
    trend_strength: float = 0.0  # 0-1, how strong the trend is


@dataclass
class ChapterScore:
    """Comprehensive score for a single chapter"""
    chapter_number: int

    # Dimension scores
    dimension_scores: Dict[ScoreDimension, float] = field(default_factory=dict)

    # Overall
    overall_score: float = 0.0  # 0-100
    percentile: float = 0.0  # 0-100, vs other chapters

    # Classification
    tier: QualityTier = QualityTier.SATISFACTORY

    # Analysis
    strengths: List[ScoreDimension] = field(default_factory=list)
    weaknesses: List[ScoreDimension] = field(default_factory=list)

    # Comparison
    vs_average: float = 0.0  # Points above/below average
    vs_previous: float = 0.0  # Change from previous chapter
    vs_next: float = 0.0  # Change to next chapter


@dataclass
class OverallQualityReport:
    """Overall quality report for the entire novel"""
    total_chapters: int = 0

    # Overall scores
    overall_score: float = 0.0  # 0-100
    weighted_score: float = 0.0  # Weighted by dimension importance
    tier: QualityTier = QualityTier.SATISFACTORY

    # Dimension breakdown
    dimension_scores: Dict[ScoreDimension, DimensionScore] = field(default_factory=dict)

    # Chapter scores
    chapter_scores: Dict[int, ChapterScore] = field(default_factory=dict)

    # Rankings
    best_chapters: List[int] = field(default_factory=list)  # Top 3 chapters
    worst_chapters: List[int] = field(default_factory=list)  # Bottom 3 chapters

    # Trends
    quality_trend: str = "stable"  # "improving", "declining", "stable", "variable"
    trend_strength: float = 0.0

    # Priority improvements
    priority_improvements: List[Tuple[ScoreDimension, str]] = field(default_factory=list)  # (dimension, reason)

    # Potential
    improvement_potential: float = 0.0  # 0-100, how much can be improved

    # Recommendations
    top_recommendations: List[str] = field(default_factory=list)
    quick_wins: List[str] = field(default_factory=list)
    long_term_goals: List[str] = field(default_factory=list)

    # Metadata
    generated_at: datetime = field(default_factory=datetime.now)


class MultiDimensionalScorer:
    """
    Aggregate scores from multiple analysis systems

    Combines all quality dimensions into unified scoring.
    """

    def __init__(self):
        """Initialize MultiDimensionalScorer"""
        # Default weights for each dimension (can be configured)
        self.dimension_weights: Dict[ScoreDimension, float] = {
            ScoreDimension.CHURN_RETENTION: 0.20,  # Most important - reader engagement
            ScoreDimension.CHARACTER_CONSISTENCY: 0.15,  # Character consistency
            ScoreDimension.EMOTIONAL_ARC: 0.15,  # Emotional engagement
            ScoreDimension.PLOT_COHERENCE: 0.15,  # Story logic
            ScoreDimension.SCENE_CONTINUITY: 0.10,  # Scene flow
            ScoreDimension.PROSE_QUALITY: 0.10,  # Writing quality
            ScoreDimension.DIALOGUE_QUALITY: 0.10,  # Dialogue quality
            ScoreDimension.CHAPTER_LENGTH: 0.05,  # Pacing
        }

        # Score adapters (convert system-specific scores to 0-100)
        self.score_adapters = {
            ScoreDimension.CHURN_RETENTION: self._adapt_churn_score,
            ScoreDimension.CHARACTER_CONSISTENCY: self._adapt_character_score,
            ScoreDimension.EMOTIONAL_ARC: self._adapt_emotion_score,
            ScoreDimension.SCENE_CONTINUITY: self._adapt_scene_score,
            ScoreDimension.PROSE_QUALITY: self._adapt_prose_score,
            ScoreDimension.PLOT_COHERENCE: self._adapt_plot_score,
            ScoreDimension.DIALOGUE_QUALITY: self._adapt_dialogue_score,
            ScoreDimension.CHAPTER_LENGTH: self._adapt_length_score,
        }

    def score_novel(
        self,
        analysis_results: Dict[str, Any]
    ) -> OverallQualityReport:
        """
        Generate comprehensive quality score for novel

        Args:
            analysis_results: Dictionary containing results from all analysis systems
                Expected keys:
                - "churn_analysis": ChurnAnalysisReport
                - "character_consistency": ConsistencyReport
                - "emotional_arc": EmotionalArcReport
                - "scene_continuity": ContinuityReport
                - "prose_quality": Dict[chapter, ProseQualityReport]
                - (others optional)

        Returns:
            OverallQualityReport
        """
        # Extract chapter count
        total_chapters = self._extract_chapter_count(analysis_results)

        # Calculate dimension scores
        dimension_scores = self._calculate_dimension_scores(analysis_results, total_chapters)

        # Calculate chapter scores
        chapter_scores = self._calculate_chapter_scores(dimension_scores, total_chapters)

        # Calculate overall score
        overall_score = self._calculate_overall_score(dimension_scores)
        weighted_score = self._calculate_weighted_score(dimension_scores)

        # Determine tier
        tier = self._determine_tier(weighted_score)

        # Identify best/worst chapters
        best_chapters, worst_chapters = self._rank_chapters(chapter_scores)

        # Analyze trends
        quality_trend, trend_strength = self._analyze_quality_trend(chapter_scores)

        # Generate priority improvements
        priority_improvements = self._prioritize_improvements(dimension_scores)

        # Calculate improvement potential
        improvement_potential = self._calculate_improvement_potential(dimension_scores)

        # Generate recommendations
        recommendations = self._generate_recommendations(
            dimension_scores,
            chapter_scores,
            priority_improvements
        )

        return OverallQualityReport(
            total_chapters=total_chapters,
            overall_score=overall_score,
            weighted_score=weighted_score,
            tier=tier,
            dimension_scores=dimension_scores,
            chapter_scores=chapter_scores,
            best_chapters=best_chapters,
            worst_chapters=worst_chapters,
            quality_trend=quality_trend,
            trend_strength=trend_strength,
            priority_improvements=priority_improvements,
            improvement_potential=improvement_potential,
            top_recommendations=recommendations["top"],
            quick_wins=recommendations["quick_wins"],
            long_term_goals=recommendations["long_term"]
        )

    def _extract_chapter_count(self, analysis_results: Dict[str, Any]) -> int:
        """Extract total chapter count from analysis results"""
        # Try to get from various sources
        if "churn_analysis" in analysis_results:
            return analysis_results["churn_analysis"].total_chapters
        elif "scene_continuity" in analysis_results:
            return analysis_results["scene_continuity"].total_chapters

        # Fallback: count from prose quality
        if "prose_quality" in analysis_results:
            return len(analysis_results["prose_quality"])

        return 0

    def _calculate_dimension_scores(
        self,
        analysis_results: Dict[str, Any],
        total_chapters: int
    ) -> Dict[ScoreDimension, DimensionScore]:
        """Calculate scores for each dimension"""
        dimension_scores = {}

        for dimension in ScoreDimension:
            weight = self.dimension_weights.get(dimension, 0.1)

            # Get adapter and calculate score
            adapter = self.score_adapters.get(dimension)
            if adapter:
                score_data = adapter(analysis_results)

                dimension_score = DimensionScore(
                    dimension=dimension,
                    score=score_data["score"],
                    weight=weight,
                    chapter_scores=score_data.get("chapter_scores", {}),
                    issues=score_data.get("issues", []),
                    strengths=score_data.get("strengths", []),
                    trend=score_data.get("trend", "stable"),
                    trend_strength=score_data.get("trend_strength", 0.0)
                )

                dimension_scores[dimension] = dimension_score

        return dimension_scores

    def _calculate_chapter_scores(
        self,
        dimension_scores: Dict[ScoreDimension, DimensionScore],
        total_chapters: int
    ) -> Dict[int, ChapterScore]:
        """Calculate scores for each chapter"""
        chapter_scores = {}

        # Collect all chapter numbers
        all_chapters = set()
        for dim_score in dimension_scores.values():
            all_chapters.update(dim_score.chapter_scores.keys())

        # Score each chapter
        for chapter_num in sorted(all_chapters):
            # Collect dimension scores for this chapter
            dim_scores = {}
            for dimension, dim_score in dimension_scores.items():
                if chapter_num in dim_score.chapter_scores:
                    dim_scores[dimension] = dim_score.chapter_scores[chapter_num]

            if not dim_scores:
                continue

            # Calculate weighted score
            weighted_sum = 0.0
            weight_sum = 0.0
            for dimension, score in dim_scores.items():
                weight = self.dimension_weights.get(dimension, 0.1)
                weighted_sum += score * weight
                weight_sum += weight

            overall = weighted_sum / weight_sum if weight_sum > 0 else 50.0

            # Determine strengths and weaknesses
            strengths = [d for d, s in dim_scores.items() if s >= 70]
            weaknesses = [d for d, s in dim_scores.items() if s < 60]

            chapter_score = ChapterScore(
                chapter_number=chapter_num,
                dimension_scores=dim_scores,
                overall_score=overall,
                tier=self._determine_tier(overall),
                strengths=strengths,
                weaknesses=weaknesses
            )

            chapter_scores[chapter_num] = chapter_score

        # Calculate percentiles and comparisons
        if chapter_scores:
            scores = [cs.overall_score for cs in chapter_scores.values()]
            avg_score = mean(scores)

            for chapter_num, cs in chapter_scores.items():
                # Percentile
                better = sum(1 for s in scores if s < cs.overall_score)
                cs.percentile = (better / len(scores)) * 100

                # vs average
                cs.vs_average = cs.overall_score - avg_score

                # vs previous/next
                if chapter_num > 1 and chapter_num - 1 in chapter_scores:
                    prev_score = chapter_scores[chapter_num - 1].overall_score
                    cs.vs_previous = cs.overall_score - prev_score

                if chapter_num + 1 in chapter_scores:
                    next_score = chapter_scores[chapter_num + 1].overall_score
                    cs.vs_next = cs.overall_score - next_score

        return chapter_scores

    def _calculate_overall_score(
        self,
        dimension_scores: Dict[ScoreDimension, DimensionScore]
    ) -> float:
        """Calculate simple average score"""
        if not dimension_scores:
            return 50.0

        scores = [ds.score for ds in dimension_scores.values()]
        return mean(scores)

    def _calculate_weighted_score(
        self,
        dimension_scores: Dict[ScoreDimension, DimensionScore]
    ) -> float:
        """Calculate weighted average score"""
        if not dimension_scores:
            return 50.0

        weighted_sum = 0.0
        weight_sum = 0.0

        for dim_score in dimension_scores.values():
            weighted_sum += dim_score.score * dim_score.weight
            weight_sum += dim_score.weight

        return weighted_sum / weight_sum if weight_sum > 0 else 50.0

    def _determine_tier(self, score: float) -> QualityTier:
        """Determine quality tier from score"""
        if score >= 95:
            return QualityTier.EXCEPTIONAL
        elif score >= 85:
            return QualityTier.EXCELLENT
        elif score >= 75:
            return QualityTier.GOOD
        elif score >= 65:
            return QualityTier.SATISFACTORY
        elif score >= 50:
            return QualityTier.NEEDS_WORK
        else:
            return QualityTier.POOR

    def _rank_chapters(
        self,
        chapter_scores: Dict[int, ChapterScore]
    ) -> Tuple[List[int], List[int]]:
        """Rank chapters by quality"""
        sorted_chapters = sorted(
            chapter_scores.items(),
            key=lambda x: x[1].overall_score,
            reverse=True
        )

        best = [ch for ch, _ in sorted_chapters[:3]]
        worst = [ch for ch, _ in sorted_chapters[-3:]]

        return best, worst

    def _analyze_quality_trend(
        self,
        chapter_scores: Dict[int, ChapterScore]
    ) -> Tuple[str, float]:
        """Analyze quality trend across chapters"""
        if len(chapter_scores) < 3:
            return "stable", 0.0

        # Get scores in order
        scores = [chapter_scores[ch].overall_score for ch in sorted(chapter_scores.keys())]

        # Simple linear regression to detect trend
        n = len(scores)
        x = list(range(n))

        # Calculate slope
        sum_x = sum(x)
        sum_y = sum(scores)
        sum_xy = sum(x[i] * scores[i] for i in range(n))
        sum_xx = sum(xi * xi for xi in x)

        slope = (n * sum_xy - sum_x * sum_y) / (n * sum_xx - sum_x * sum_x) if n > 1 else 0

        # Determine trend
        if slope > 1.0:
            trend = "improving"
            strength = min(1.0, slope / 5.0)
        elif slope < -1.0:
            trend = "declining"
            strength = min(1.0, abs(slope) / 5.0)
        else:
            trend = "stable"
            strength = 0.0

        # Check for variability
        if len(scores) >= 5:
            try:
                std = stdev(scores)
                if std > 15:  # High variability
                    trend = "variable"
                    strength = min(1.0, std / 30.0)
            except:
                pass

        return trend, strength

    def _prioritize_improvements(
        self,
        dimension_scores: Dict[ScoreDimension, DimensionScore]
    ) -> List[Tuple[ScoreDimension, str]]:
        """Prioritize improvement areas"""
        priorities = []

        # Sort by score (ascending) and weight (descending)
        # Low score + high weight = high priority
        scored_dims = []
        for dimension, dim_score in dimension_scores.items():
            priority_score = (100 - dim_score.score) * dim_score.weight
            scored_dims.append((dimension, priority_score, dim_score))

        # Sort by priority score
        scored_dims.sort(key=lambda x: x[1], reverse=True)

        # Generate recommendations
        for dimension, priority_score, dim_score in scored_dims[:5]:
            if dim_score.score < 70:
                reason = f"得分{dim_score.score:.1f}/100，权重{dim_score.weight:.2f}"
                priorities.append((dimension, reason))

        return priorities

    def _calculate_improvement_potential(
        self,
        dimension_scores: Dict[ScoreDimension, DimensionScore]
    ) -> float:
        """Calculate overall improvement potential"""
        if not dimension_scores:
            return 0.0

        # Potential = 100 - current_score, weighted by importance
        potential_sum = 0.0
        weight_sum = 0.0

        for dim_score in dimension_scores.values():
            gap = 100 - dim_score.score
            potential_sum += gap * dim_score.weight
            weight_sum += dim_score.weight

        return potential_sum / weight_sum if weight_sum > 0 else 0.0

    def _generate_recommendations(
        self,
        dimension_scores: Dict[ScoreDimension, DimensionScore],
        chapter_scores: Dict[int, ChapterScore],
        priorities: List[Tuple[ScoreDimension, str]]
    ) -> Dict[str, List[str]]:
        """Generate recommendations"""
        recommendations = {
            "top": [],
            "quick_wins": [],
            "long_term": []
        }

        # Top priorities
        if priorities:
            top_dim, top_reason = priorities[0]
            recommendations["top"].append(
                f"优先改进：{top_dim.value}（{top_reason}）"
            )

            if len(priorities) >= 2:
                second_dim, second_reason = priorities[1]
                recommendations["top"].append(
                    f"次要优先：{second_dim.value}（{second_reason}）"
                )

        # Quick wins (dimensions with easy improvements)
        quick_win_dims = [
            ScoreDimension.SCENE_CONTINUITY,
            ScoreDimension.CHAPTER_LENGTH,
            ScoreDimension.PROSE_QUALITY
        ]

        for dim in quick_win_dims:
            if dim in dimension_scores and dimension_scores[dim].score < 75:
                recommendations["quick_wins"].append(
                    f"提升{dim.value}（当前{dimension_scores[dim].score:.1f}分）"
                )

        # Long-term goals (complex dimensions)
        long_term_dims = [
            ScoreDimension.CHURN_RETENTION,
            ScoreDimension.CHARACTER_CONSISTENCY,
            ScoreDimension.EMOTIONAL_ARC
        ]

        for dim in long_term_dims:
            if dim in dimension_scores and dimension_scores[dim].score < 85:
                recommendations["long_term"].append(
                    f"持续优化{dim.value}（目标：>85分）"
                )

        return recommendations

    # Score adapters (convert system-specific scores to 0-100)

    def _adapt_churn_score(self, results: Dict[str, Any]) -> Dict[str, Any]:
        """Adapt churn analysis score to 0-100"""
        if "churn_analysis" not in results:
            return {"score": 50.0}

        report = results["churn_analysis"]

        # Use consistency score or calculate from churn rate
        if hasattr(report, 'consistency_score'):
            score = report.consistency_score * 100
        elif hasattr(report, 'overall_churn_rate'):
            # Lower churn = higher score
            score = (1.0 - report.overall_churn_rate) * 100
        else:
            score = 70.0  # Default

        return {
            "score": score,
            "issues": [f"读者流失率{report.overall_churn_rate:.1%}"] if hasattr(report, 'overall_churn_rate') else [],
            "strengths": ["读者保持率良好"] if score > 80 else [],
        }

    def _adapt_character_score(self, results: Dict[str, Any]) -> Dict[str, Any]:
        """Adapt character consistency score to 0-100"""
        if "character_consistency" not in results:
            return {"score": 50.0}

        report = results["character_consistency"]

        # Use consistency score if available
        if hasattr(report, 'consistency_score'):
            score = report.consistency_score * 100
        else:
            score = 70.0

        return {
            "score": score,
            "issues": [f"发现{report.total_inconsistencies}个一致性问题"] if hasattr(report, 'total_inconsistencies') else [],
            "strengths": ["角色一致性良好"] if score > 80 else [],
        }

    def _adapt_emotion_score(self, results: Dict[str, Any]) -> Dict[str, Any]:
        """Adapt emotional arc score to 0-100"""
        if "emotional_arc" not in results:
            return {"score": 50.0}

        report = results["emotional_arc"]

        # Use arc quality score if available
        if hasattr(report, 'arc_quality_score'):
            score = report.arc_quality_score * 100
        else:
            score = 70.0

        return {
            "score": score,
            "issues": [f"情感弧线类型：{report.arc_type}"] if hasattr(report, 'arc_type') else [],
            "strengths": ["情感弧线设计优秀"] if score > 80 else [],
        }

    def _adapt_scene_score(self, results: Dict[str, Any]) -> Dict[str, Any]:
        """Adapt scene continuity score to 0-100"""
        if "scene_continuity" not in results:
            return {"score": 50.0}

        report = results["scene_continuity"]

        # Use continuity score if available
        if hasattr(report, 'continuity_score'):
            score = report.continuity_score * 100
        else:
            score = 70.0

        return {
            "score": score,
            "issues": [f"发现{report.total_issues}个连续性问题"] if hasattr(report, 'total_issues') else [],
            "strengths": ["场景转换流畅"] if score > 80 else [],
        }

    def _adapt_prose_score(self, results: Dict[str, Any]) -> Dict[str, Any]:
        """Adapt prose quality score to 0-100"""
        if "prose_quality" not in results:
            return {"score": 50.0}

        prose_reports = results["prose_quality"]

        # Average across all chapters
        if isinstance(prose_reports, dict):
            scores = []
            for report in prose_reports.values():
                if hasattr(report, 'quality_score'):
                    scores.append(report.quality_score)

            if scores:
                score = mean(scores)
            else:
                score = 70.0
        else:
            score = 70.0

        return {
            "score": score,
            "chapter_scores": {ch: rep.quality_score for ch, rep in prose_reports.items() if hasattr(rep, 'quality_score')} if isinstance(prose_reports, dict) else {},
        }

    def _adapt_plot_score(self, results: Dict[str, Any]) -> Dict[str, Any]:
        """Adapt plot coherence score to 0-100"""
        # Placeholder for future plot coherence system
        return {"score": 70.0}

    def _adapt_dialogue_score(self, results: Dict[str, Any]) -> Dict[str, Any]:
        """Adapt dialogue quality score to 0-100"""
        # Placeholder for future dialogue quality system
        return {"score": 70.0}

    def _adapt_length_score(self, results: Dict[str, Any]) -> Dict[str, Any]:
        """Adapt chapter length appropriateness score to 0-100"""
        # Placeholder for future chapter length system
        return {"score": 70.0}
