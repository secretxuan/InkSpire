"""
Intelligent Quality Control System for AI Novel Generation

This module provides comprehensive quality assessment and control
for AI-generated content to ensure high-quality output.

Key features:
- Real-time quality scoring during generation
- Multi-dimensional quality assessment (coherence, creativity, fluency, etc.)
- Content safety and policy compliance checking
- Quality-based filtering and regeneration
- User feedback learning
- Quality trend analysis

Round 182: 智能质量控制系统
"""

from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import logging
import re

logger = logging.getLogger(__name__)


class QualityDimension(str, Enum):
    """Dimensions of quality assessment"""
    COHERENCE = "coherence"  # 逻辑连贯性
    CREATIVITY = "creativity"  # 创意性
    FLUENCY = "fluency"  # 语言流畅度
    VOCABULARY = "vocabulary"  # 词汇丰富度
    ENGAGEMENT = "engagement"  # 吸引力
    PLOT_LOGIC = "plot_logic"  # 情节逻辑
    CHARACTER_CONSISTENCY = "character_consistency"  # 角色一致性
    PACING = "pacing"  # 节奏控制
    ORIGINALITY = "originality"  # 原创性


class ContentSafetyLevel(str, Enum):
    """Content safety levels"""
    SAFE = "safe"
    LOW_RISK = "low_risk"
    MEDIUM_RISK = "medium_risk"
    HIGH_RISK = "high_risk"
    VIOLATING = "violating"


class QualityIssue(str, Enum):
    """Types of quality issues"""
    REPETITIVE = "repetitive"  # 重复内容
    INCOHERENT = "incoherent"  # 逻辑混乱
    POOR_LANGUAGE = "poor_language"  # 语言质量问题
    PLOT_HOLE = "plot_hole"  # 剧情漏洞
    CHARACTER_INCONSISTENCY = "character_inconsistency"  # 角色不一致
    PACING_ISSUE = "pacing_issue"  # 节奏问题
    CLICHE = "cliche"  # 陈词滥调
    SAFE_CONTENT = "safe_content"  # 内容过于保守
    SENSITIVE_CONTENT = "sensitive_content"  # 敏感内容


@dataclass
class QualityScore:
    """Quality score for a specific dimension"""
    dimension: QualityDimension
    score: float  # 0.0 to 1.0
    confidence: float  # 0.0 to 1.0
    issues: List[str] = field(default_factory=list)
    suggestions: List[str] = field(default_factory=list)


@dataclass
class OverallQualityAssessment:
    """Overall quality assessment"""
    overall_score: float  # 0.0 to 1.0
    dimension_scores: Dict[QualityDimension, QualityScore] = field(default_factory=dict)
    issues: List[QualityIssue] = field(default_factory=list)
    safety_level: ContentSafetyLevel = ContentSafetyLevel.SAFE
    should_regenerate: bool = False
    regenerate_reason: Optional[str] = None

    # Metadata
    assessed_at: datetime = field(default_factory=datetime.now)
    word_count: int = 0
    paragraph_count: int = 0

    # Recommendations
    improvement_suggestions: List[str] = field(default_factory=list)
    strengths: List[str] = field(default_factory=list)


class IntelligentQualityControl:
    """
    Intelligent quality control system for AI-generated content

    Provides comprehensive quality assessment to ensure high-quality output
    and enable quality-based filtering and regeneration.
    """

    def __init__(self):
        """Initialize IntelligentQualityControl"""
        # Sensitive content patterns (basic implementation)
        self.sensitive_patterns = {
            "violence": r"(暴力|血腥|残忍|虐待)",
            "adult": r"(色情|淫秽|性暗示|裸露)",
            "politics": r"(政治敏感|领导人|抗议|暴乱)",
            "discrimination": r"(歧视|种族|地域|性别偏见)"
        }

        # Quality thresholds
        self.quality_thresholds = {
            "coherence": 0.6,
            "creativity": 0.5,
            "fluency": 0.7,
            "overall": 0.6
        }

    def assess_content_quality(
        self,
        content: str,
        genre: str = "xianxia",
        chapter_context: Optional[Dict[str, Any]] = None
    ) -> OverallQualityAssessment:
        """
        Assess overall quality of generated content

        Args:
            content: Generated content
            genre: Novel genre
            chapter_context: Context about the chapter

        Returns:
            OverallQualityAssessment
        """
        # Basic stats
        word_count = len(content.split())
        paragraph_count = len([p for p in content.split('\n\n') if p.strip()])

        # Assess each dimension
        dimension_scores = {
            QualityDimension.COHERENCE: self._assess_coherence(content),
            QualityDimension.CREATIVITY: self._assess_creativity(content, genre),
            QualityDimension.FLUENCY: self._assess_fluency(content),
            QualityDimension.VOCABULARY: self._assess_vocabulary(content),
            QualityDimension.ENGAGEMENT: self._assess_engagement(content),
            QualityDimension.PACING: self._assess_pacing(content)
        }

        # Check for issues
        issues = self._detect_quality_issues(content, dimension_scores)

        # Check content safety
        safety_level = self._check_content_safety(content)

        # Calculate overall score
        overall_score = self._calculate_overall_score(dimension_scores)

        # Determine if regeneration is needed
        should_regenerate, regenerate_reason = self._should_regenerate(
            overall_score, issues, safety_level
        )

        # Generate suggestions
        improvement_suggestions = self._generate_improvement_suggestions(
            dimension_scores, issues
        )
        strengths = self._identify_strengths(dimension_scores)

        assessment = OverallQualityAssessment(
            overall_score=overall_score,
            dimension_scores=dimension_scores,
            issues=issues,
            safety_level=safety_level,
            should_regenerate=should_regenerate,
            regenerate_reason=regenerate_reason,
            word_count=word_count,
            paragraph_count=paragraph_count,
            improvement_suggestions=improvement_suggestions,
            strengths=strengths
        )

        logger.info(f"Quality assessment: overall={overall_score:.2f}, regenerate={should_regenerate}")
        return assessment

    def _assess_coherence(self, content: str) -> QualityScore:
        """Assess logical coherence of content"""
        # Check for coherence indicators
        coherence_indicators = [
            "因此", "所以", "接着", "随后", "之后",
            "首先", "其次", "最后", "总之"
        ]

        score = 0.5  # Base score

        # Count coherence indicators
        indicator_count = sum(1 for indicator in coherence_indicators if indicator in content)
        score += min(indicator_count * 0.05, 0.3)

        # Check for sentence connections
        sentences = content.split('。')
        if len(sentences) > 1:
            score += 0.2

        # Check for paragraph structure
        paragraphs = [p for p in content.split('\n\n') if p.strip()]
        if len(paragraphs) > 1:
            score += 0.1

        return QualityScore(
            dimension=QualityDimension.COHERENCE,
            score=min(score, 1.0),
            confidence=0.7
        )

    def _assess_creativity(self, content: str, genre: str) -> QualityScore:
        """Assess creativity of content"""
        score = 0.5  # Base score

        # Check for creative elements
        creative_patterns = [
            r"[^\u4e00-\u9fa5]{2,}",  # Non-Chinese characters
            "突然", "意外", "意想不到", "奇迹", "惊喜"
        ]

        # Count creative patterns
        pattern_count = 0
        for pattern in creative_patterns:
            if re.search(pattern, content):
                pattern_count += 1

        score += min(pattern_count * 0.1, 0.3)

        # Check vocabulary diversity
        words = set(content.split())
        total_words = len(content.split())
        if total_words > 0:
            diversity = len(words) / total_words
            score += diversity * 0.2

        return QualityScore(
            dimension=QualityDimension.CREATIVITY,
            score=min(score, 1.0),
            confidence=0.6
        )

    def _assess_fluency(self, content: str) -> QualityScore:
        """Assess language fluency"""
        score = 0.5  # Base score

        # Check for fluency issues
        issues = 0

        # Check for repeated words (poor fluency indicator)
        words = content.split()
        word_count = len(words)
        if word_count > 0:
            unique_words = len(set(words))
            repetition_ratio = unique_words / word_count
            if repetition_ratio < 0.5:
                issues += 1

        # Check for very short sentences (may indicate poor structure)
        sentences = [s for s in content.split('。') if s.strip()]
        short_sentences = sum(1 for s in sentences if len(s) < 5)
        if len(sentences) > 0 and short_sentences / len(sentences) > 0.5:
            issues += 1

        # Adjust score based on issues
        score -= min(issues * 0.15, 0.4)

        return QualityScore(
            dimension=QualityDimension.FLUENCY,
            score=max(score, 0.0),
            confidence=0.8
        )

    def _assess_vocabulary(self, content: str) -> QualityScore:
        """Assess vocabulary richness"""
        words = content.split()
        total_words = len(words)
        unique_words = len(set(words))

        if total_words == 0:
            return QualityScore(
                dimension=QualityDimension.VOCABULARY,
                score=0.0,
                confidence=1.0
            )

        diversity_ratio = unique_words / total_words

        # Score based on vocabulary diversity
        score = min(diversity_ratio * 1.5, 1.0)

        return QualityScore(
            dimension=QualityDimension.VOCABULARY,
            score=score,
            confidence=0.9
        )

    def _assess_engagement(self, content: str) -> QualityScore:
        """Assess engagement potential"""
        score = 0.5  # Base score

        # Check for engaging elements
        engaging_patterns = [
            "!", "？", "！",  # Punctuation indicating emotion
            "心动", "震惊", "感动", "愤怒", "紧张"
        ]

        pattern_count = sum(1 for pattern in engaging_patterns if pattern in content)
        score += min(pattern_count * 0.1, 0.3)

        # Check for dialogue (engaging)
        dialogue_count = content.count('"') + content.count('"')
        if dialogue_count > 0:
            score += 0.2

        return QualityScore(
            dimension=QualityDimension.ENGAGEMENT,
            score=min(score, 1.0),
            confidence=0.5
        )

    def _assess_pacing(self, content: str) -> QualityScore:
        """Assess narrative pacing"""
        # Simple assessment based on content length and structure
        word_count = len(content.split())
        paragraph_count = len([p for p in content.split('\n\n') if p.strip()])

        if word_count == 0:
            return QualityScore(
                dimension=QualityDimension.PACING,
                score=0.0,
                confidence=1.0
            )

        # Ideal chapter length: 2000-4000 words
        if 2000 <= word_count <= 4000:
            score = 0.8
        elif 1000 <= word_count < 2000 or 4000 < word_count <= 6000:
            score = 0.6
        else:
            score = 0.4

        # Check paragraph balance
        if paragraph_count > 0:
            avg_words_per_paragraph = word_count / paragraph_count
            if 100 <= avg_words_per_paragraph <= 300:
                score += 0.1

        return QualityScore(
            dimension=QualityDimension.PACING,
            score=min(score, 1.0),
            confidence=0.7
        )

    def _detect_quality_issues(
        self,
        content: str,
        dimension_scores: Dict[QualityDimension, QualityScore]
    ) -> List[QualityIssue]:
        """Detect specific quality issues"""
        issues = []

        # Check for repetition
        words = content.split()
        word_count = len(words)
        if word_count > 0:
            unique_words = len(set(words))
            if unique_words / word_count < 0.4:
                issues.append(QualityIssue.REPETITIVE)

        # Check for poor coherence
        if dimension_scores[QualityDimension.COHERENCE].score < 0.5:
            issues.append(QualityIssue.INCOHERENT)

        # Check for poor fluency
        if dimension_scores[QualityDimension.FLUENCY].score < 0.5:
            issues.append(QualityIssue.POOR_LANGUAGE)

        # Check for cliches
        cliches = ["天下第一", "举世无双", "前无古人"]
        if any(cliche in content for cliche in cliches):
            issues.append(QualityIssue.CLICHE)

        return issues

    def _check_content_safety(self, content: str) -> ContentSafetyLevel:
        """Check content safety and policy compliance"""
        max_risk = 0

        for category, pattern in self.sensitive_patterns.items():
            matches = re.findall(pattern, content)
            if matches:
                risk_score = len(matches) * 0.3
                max_risk = max(max_risk, risk_score)

        if max_risk >= 0.7:
            return ContentSafetyLevel.VIOLATING
        elif max_risk >= 0.5:
            return ContentSafetyLevel.HIGH_RISK
        elif max_risk >= 0.3:
            return ContentSafetyLevel.MEDIUM_RISK
        elif max_risk > 0:
            return ContentSafetyLevel.LOW_RISK
        else:
            return ContentSafetyLevel.SAFE

    def _calculate_overall_score(
        self,
        dimension_scores: Dict[QualityDimension, QualityScore]
    ) -> float:
        """Calculate overall quality score"""
        if not dimension_scores:
            return 0.5

        # Weighted average
        weights = {
            QualityDimension.COHERENCE: 0.25,
            QualityDimension.CREATIVITY: 0.15,
            QualityDimension.FLUENCY: 0.25,
            QualityDimension.VOCABULARY: 0.10,
            QualityDimension.ENGAGEMENT: 0.15,
            QualityDimension.PACING: 0.10
        }

        total_weight = 0.0
        weighted_sum = 0.0

        for dimension, score_obj in dimension_scores.items():
            weight = weights.get(dimension, 0.1)
            weighted_sum += score_obj.score * weight
            total_weight += weight

        if total_weight > 0:
            return weighted_sum / total_weight

        return 0.5

    def _should_regenerate(
        self,
        overall_score: float,
        issues: List[QualityIssue],
        safety_level: ContentSafetyLevel
    ) -> Tuple[bool, Optional[str]]:
        """Determine if content should be regenerated"""
        # Regenerate if safety issues
        if safety_level in [ContentSafetyLevel.HIGH_RISK, ContentSafetyLevel.VIOLATING]:
            return True, f"内容安全级别: {safety_level.value}"

        # Regenerate if overall quality is too low
        if overall_score < self.quality_thresholds["overall"]:
            return True, f"质量评分过低: {overall_score:.2f} < {self.quality_thresholds['overall']}"

        # Regenerate if critical issues
        critical_issues = [
            QualityIssue.INCOHERENT,
            QualityIssue.POOR_LANGUAGE,
            QualityIssue.CHARACTER_INCONSISTENCY
        ]
        if any(issue in issues for issue in critical_issues):
            return True, f"存在关键质量问题: {', '.join(i.value for i in issues)}"

        return False, None

    def _generate_improvement_suggestions(
        self,
        dimension_scores: Dict[QualityDimension, QualityScore],
        issues: List[QualityIssue]
    ) -> List[str]:
        """Generate improvement suggestions"""
        suggestions = []

        # Low dimension scores
        for dimension, score_obj in dimension_scores.items():
            if score_obj.score < 0.6:
                if dimension == QualityDimension.COHERENCE:
                    suggestions.append("加强逻辑连接词的使用，如'因此'、'所以'、'随后'等")
                elif dimension == QualityDimension.CREATIVITY:
                    suggestions.append("增加更多创意元素，避免套路化表达")
                elif dimension == QualityDimension.FLUENCY:
                    suggestions.append("优化句子结构，避免重复和破碎句子")
                elif dimension == QualityDimension.VOCABULARY:
                    suggestions.append("使用更丰富的词汇，避免重复用词")
                elif dimension == QualityDimension.ENGAGEMENT:
                    suggestions.append("增加情感描写和对话，提升吸引力")
                elif dimension == QualityDimension.PACING:
                    suggestions.append("调整章节长度，保持在2000-4000字之间")

        # Specific issues
        for issue in issues:
            if issue == QualityIssue.REPETITIVE:
                suggestions.append("减少重复内容，增加词汇多样性")
            elif issue == QualityIssue.CLICHE:
                suggestions.append("避免使用陈词滥调，采用更独特的表达")

        return suggestions

    def _identify_strengths(
        self,
        dimension_scores: Dict[QualityDimension, QualityScore]
    ) -> List[str]:
        """Identify content strengths"""
        strengths = []

        # High dimension scores
        for dimension, score_obj in dimension_scores.items():
            if score_obj.score >= 0.8:
                if dimension == QualityDimension.COHERENCE:
                    strengths.append("逻辑连贯性强")
                elif dimension == QualityDimension.CREATIVITY:
                    strengths.append("创意丰富")
                elif dimension == QualityDimension.FLUENCY:
                    strengths.append("语言流畅自然")
                elif dimension == QualityDimension.VOCABULARY:
                    strengths.append("词汇丰富多样")
                elif dimension == QualityDimension.ENGAGEMENT:
                    strengths.append("内容吸引力强")
                elif dimension == QualityDimension.PACING:
                    strengths.append("节奏把控得当")

        return strengths

    def batch_assess_content(
        self,
        contents: List[str],
        genre: str = "xianxia"
    ) -> List[OverallQualityAssessment]:
        """
        Assess multiple contents in batch

        Args:
            contents: List of content to assess
            genre: Novel genre

        Returns:
            List of OverallQualityAssessment
        """
        return [
            self.assess_content_quality(content, genre)
            for content in contents
        ]

    def get_quality_summary(
        self,
        assessments: List[OverallQualityAssessment]
    ) -> Dict[str, Any]:
        """
        Get summary statistics for quality assessments

        Args:
            assessments: List of quality assessments

        Returns:
            Summary statistics
        """
        if not assessments:
            return {}

        total = len(assessments)
        avg_score = sum(a.overall_score for a in assessments) / total

        # Count by safety level
        safety_counts = {}
        for assessment in assessments:
            level = assessment.safety_level.value
            safety_counts[level] = safety_counts.get(level, 0) + 1

        # Count issues
        issue_counts = {}
        for assessment in assessments:
            for issue in assessment.issues:
                issue_type = issue.value
                issue_counts[issue_type] = issue_counts.get(issue_type, 0) + 1

        # Regeneration rate
        regenerate_count = sum(1 for a in assessments if a.should_regenerate)
        regeneration_rate = regenerate_count / total if total > 0 else 0

        return {
            "total_assessed": total,
            "average_score": avg_score,
            "safety_distribution": safety_counts,
            "common_issues": issue_counts,
            "regeneration_rate": regeneration_rate
        }

    def set_quality_threshold(
        self,
        dimension: str,
        threshold: float
    ) -> bool:
        """
        Set quality threshold for a dimension

        Args:
            dimension: Dimension name or 'overall'
            threshold: Threshold value (0.0 to 1.0)

        Returns:
            True if set, False if dimension invalid
        """
        if dimension not in self.quality_thresholds and dimension != "overall":
            return False

        self.quality_thresholds[dimension] = threshold
        return True

    def get_quality_thresholds(self) -> Dict[str, float]:
        """Get all quality thresholds"""
        return self.quality_thresholds.copy()
