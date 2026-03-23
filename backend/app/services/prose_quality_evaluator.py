"""
Prose Quality Evaluator

This module provides intelligent prose quality evaluation to improve
the writing quality of AI-generated content.

Key features:
- Sentence structure analysis (variety, complexity, rhythm)
- Vocabulary richness evaluation
- Repetitive pattern detection
- Imagery quality scoring
- Prose rhythm measurement
- Stylistic analysis and recommendations

Round 201: 散文质量评估器
"""

from typing import Dict, List, Optional, Set, Tuple
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import logging
import re
from collections import Counter, defaultdict
from statistics import mean

logger = logging.getLogger(__name__)


class QualityIssueType(str, Enum):
    """Types of prose quality issues"""
    REPETITIVE_STRUCTURE = "repetitive_structure"  # Repeated sentence patterns
    POOR_VOCABULARY = "poor_vocabulary"  # Limited word choice
    WEAK_IMAGERY = "weak_imagery"  # Lacking vivid descriptions
    MONOTONOUS_RHYTHM = "monotonous_rhythm"  # Boring sentence flow
    AWKWARD_PHASING = "awkward_phrasing"  # Unnatural expressions
    PASSIVE_VOICE = "passive_voice"  # Overuse of passive voice
    WORDINESS = "wordiness"  # Too many unnecessary words
    VAGUE_DESCRIPTION = "vague_description"  # Lacks specificity


class QualityLevel(str, Enum):
    """Overall quality levels"""
    EXCELLENT = "excellent"  # 90-100%
    GOOD = "good"  # 75-89%
    SATISFACTORY = "satisfactory"  # 60-74%
    NEEDS_IMPROVEMENT = "needs_improvement"  # 40-59%
    POOR = "poor"  # 0-39%


@dataclass
class SentenceAnalysis:
    """Analysis of a single sentence"""
    sentence: str
    word_count: int = 0
    char_count: int = 0
    
    # Structure
    has_complex_structure: bool = False
    clause_count: int = 1
    
    # Quality metrics
    vocabulary_richness: float = 0.0  # 0-1
    imagery_score: float = 0.0  # 0-1
    passive_voice: bool = False
    
    # Issues
    issues: List[QualityIssueType] = field(default_factory=list)


@dataclass
class ProseQualityMetrics:
    """Overall prose quality metrics"""
    total_sentences: int = 0
    total_words: int = 0
    avg_sentence_length: float = 0.0
    
    # Structure variety
    structure_variety: float = 0.0  # 0-1, higher is better
    sentence_length_variance: float = 0.0
    
    # Vocabulary
    unique_words: int = 0
    vocabulary_richness: float = 0.0  # unique / total
    avg_word_length: float = 0.0
    
    # Rhythm
    rhythm_score: float = 0.0  # 0-1
    
    # Issues
    issue_counts: Dict[QualityIssueType, int] = field(default_factory=dict)
    
    # Overall scores
    overall_quality_score: float = 0.0  # 0-100
    quality_level: QualityLevel = QualityLevel.SATISFACTORY


@dataclass
class QualityIssue:
    """Detected quality issue"""
    issue_type: QualityIssueType
    severity: str  # "critical", "high", "medium", "low"
    location: str  # Description of where issue occurs
    text_sample: str = ""  # Example of problematic text
    
    # Analysis
    description: str = ""
    suggestion: str = ""


@dataclass
class ProseQualityReport:
    """Comprehensive prose quality report"""
    chapter_number: int = 0
    word_count: int = 0
    sentence_count: int = 0
    
    # Metrics
    metrics: ProseQualityMetrics = field(default_factory=ProseQualityMetrics)
    
    # Issues
    issues: List[QualityIssue] = field(default_factory=list)
    
    # Overall assessment
    quality_level: QualityLevel = QualityLevel.SATISFACTORY
    quality_score: float = 0.0  # 0-100
    
    # Recommendations
    strengths: List[str] = field(default_factory=list)
    improvements: List[str] = field(default_factory=list)
    
    generated_at: datetime = field(default_factory=datetime.now)


class SentenceAnalyzer:
    """
    Analyze individual sentences
    
    Evaluates structure, vocabulary, and quality.
    """
    
    def __init__(self):
        """Initialize SentenceAnalyzer"""
        # Common weak words
        self.weak_words = {"很", "非常", "十分", "特别", "挺", "有点"}
        
        # Passive voice indicators
        self.passive_indicators = {"被", "受到", "遭到", "为...所"}
        
        # Imagery words (simplified)
        self.imagery_patterns = {
            "visual": ["看", "望", "瞧", "注视", "观察", "看见"],
            "auditory": ["听", "闻", "声音", "响", "叫"],
            "tactile": ["摸", "触", "感觉", "冷", "热", "软", "硬"],
            "emotional": ["感到", "觉得", "心情", "情绪"],
        }
    
    def analyze_sentence(self, sentence: str) -> SentenceAnalysis:
        """Analyze a single sentence"""
        analysis = SentenceAnalysis(sentence=sentence)
        
        # Basic counts
        analysis.word_count = len(sentence.split())
        analysis.char_count = len(sentence)
        
        # Structure analysis
        analysis.has_complex_structure = self._detect_complex_structure(sentence)
        analysis.clause_count = self._count_clauses(sentence)
        
        # Vocabulary richness
        analysis.vocabulary_richness = self._assess_vocabulary_richness(sentence)
        
        # Imagery
        analysis.imagery_score = self._assess_imagery(sentence)
        
        # Passive voice
        analysis.passive_voice = self._detect_passive_voice(sentence)
        
        # Detect issues
        analysis.issues = self._detect_sentence_issues(analysis)
        
        return analysis
    
    def _detect_complex_structure(self, sentence: str) -> bool:
        """Detect if sentence has complex structure"""
        # Check for subordinate clauses
        complex_markers = ["因为", "所以", "虽然", "但是", "如果", "那么", "当", "时"]
        return any(marker in sentence for marker in complex_markers)
    
    def _count_clauses(self, sentence: str) -> int:
        """Count number of clauses"""
        # Simplified: count commas and clause markers
        comma_count = sentence.count("，")
        clause_markers = sum(1 for marker in ["因为", "所以", "虽然", "但是", "如果"] if marker in sentence)
        return 1 + comma_count + clause_markers
    
    def _assess_vocabulary_richness(self, sentence: str) -> float:
        """Assess vocabulary richness (0-1)"""
        words = sentence.split()
        if not words:
            return 0.0
        
        # Check for weak words
        weak_count = sum(1 for word in words if word in self.weak_words)
        
        # Check for repetition
        word_counts = Counter(words)
        repeated = sum(1 for word, count in word_counts.items() if count > 1)
        
        # Calculate richness
        base_score = 1.0
        base_score -= (weak_count / len(words)) * 0.3
        base_score -= (repeated / len(words)) * 0.2
        
        return max(0.0, min(1.0, base_score))
    
    def _assess_imagery(self, sentence: str) -> float:
        """Assess imagery quality (0-1)"""
        # Count imagery words
        imagery_count = 0
        for pattern_words in self.imagery_patterns.values():
            for word in pattern_words:
                imagery_count += sentence.count(word)
        
        # More imagery words = higher score
        return min(1.0, imagery_count / 5.0)
    
    def _detect_passive_voice(self, sentence: str) -> bool:
        """Detect passive voice"""
        return any(indicator in sentence for indicator in self.passive_indicators)
    
    def _detect_sentence_issues(self, analysis: SentenceAnalysis) -> List[QualityIssueType]:
        """Detect issues in sentence"""
        issues = []
        
        # Check for weak vocabulary
        if analysis.vocabulary_richness < 0.5:
            issues.append(QualityIssueType.POOR_VOCABULARY)
        
        # Check for weak imagery
        if analysis.imagery_score < 0.3:
            issues.append(QualityIssueType.WEAK_IMAGERY)
        
        # Check for passive voice
        if analysis.passive_voice:
            issues.append(QualityIssueType.PASSIVE_VOICE)
        
        return issues


class ProseQualityEvaluator:
    """
    Evaluate prose quality of text
    
    Analyzes overall quality and provides recommendations.
    """
    
    def __init__(self):
        """Initialize ProseQualityEvaluator"""
        self.sentence_analyzer = SentenceAnalyzer()
    
    def evaluate_chapter(
        self,
        chapter_number: int,
        content: str
    ) -> ProseQualityReport:
        """
        Evaluate prose quality of a chapter
        
        Args:
            chapter_number: Chapter number
            content: Chapter text content
        
        Returns:
            ProseQualityReport
        """
        # Split into sentences
        sentences = self._split_sentences(content)
        
        # Analyze each sentence
        sentence_analyses = []
        for sentence in sentences:
            if sentence.strip():
                analysis = self.sentence_analyzer.analyze_sentence(sentence)
                sentence_analyses.append(analysis)
        
        # Calculate metrics
        metrics = self._calculate_metrics(sentence_analyses)
        
        # Collect issues
        issues = self._collect_issues(sentence_analyses)
        
        # Determine quality level
        quality_score = metrics.overall_quality_score
        quality_level = self._determine_quality_level(quality_score)
        
        # Generate recommendations
        strengths, improvements = self._generate_recommendations(metrics, issues)
        
        return ProseQualityReport(
            chapter_number=chapter_number,
            word_count=metrics.total_words,
            sentence_count=metrics.total_sentences,
            metrics=metrics,
            issues=issues,
            quality_level=quality_level,
            quality_score=quality_score,
            strengths=strengths,
            improvements=improvements
        )
    
    def _split_sentences(self, content: str) -> List[str]:
        """Split content into sentences"""
        # Simple sentence splitting
        sentences = re.split(r'[。！？]', content)
        return [s.strip() for s in sentences if s.strip()]
    
    def _calculate_metrics(self, analyses: List[SentenceAnalysis]) -> ProseQualityMetrics:
        """Calculate overall metrics"""
        if not analyses:
            return ProseQualityMetrics()
        
        metrics = ProseQualityMetrics()
        
        # Basic counts
        metrics.total_sentences = len(analyses)
        metrics.total_words = sum(a.word_count for a in analyses)
        
        if metrics.total_sentences > 0:
            metrics.avg_sentence_length = metrics.total_words / metrics.total_sentences
        
        # Structure variety
        complex_count = sum(1 for a in analyses if a.has_complex_structure)
        metrics.structure_variety = complex_count / len(analyses)
        
        # Sentence length variance
        lengths = [a.word_count for a in analyses]
        if lengths:
            metrics.sentence_length_variance = (
                max(lengths) - min(lengths)
            ) if len(lengths) > 1 else 0.0
        
        # Vocabulary
        all_words = []
        for a in analyses:
            all_words.extend(a.sentence.split())
        
        if all_words:
            metrics.unique_words = len(set(all_words))
            metrics.vocabulary_richness = metrics.unique_words / len(all_words)
            metrics.avg_word_length = mean(len(w) for w in all_words)
        
        # Rhythm score (based on length variation)
        if metrics.sentence_length_variance > 0:
            metrics.rhythm_score = min(1.0, metrics.sentence_length_variance / 20.0)
        
        # Count issues
        issue_counts = defaultdict(int)
        for a in analyses:
            for issue in a.issues:
                issue_counts[issue] += 1
        metrics.issue_counts = dict(issue_counts)
        
        # Calculate overall quality score
        base_score = 100.0
        
        # Penalize issues
        for issue, count in issue_counts.items():
            if issue == QualityIssueType.POOR_VOCABULARY:
                base_score -= count * 3
            elif issue == QualityIssueType.WEAK_IMAGERY:
                base_score -= count * 2
            elif issue == QualityIssueType.PASSIVE_VOICE:
                base_score -= count * 2
        
        # Bonus for variety
        base_score += metrics.structure_variety * 10
        base_score += metrics.vocabulary_richness * 10
        
        metrics.overall_quality_score = max(0.0, min(100.0, base_score))
        
        return metrics
    
    def _collect_issues(self, analyses: List[SentenceAnalysis]) -> List[QualityIssue]:
        """Collect and categorize issues"""
        issues = []
        
        for i, analysis in enumerate(analyses):
            for issue_type in analysis.issues:
                # Determine severity
                if issue_type == QualityIssueType.POOR_VOCABULARY:
                    severity = "medium"
                elif issue_type == QualityIssueType.WEAK_IMAGERY:
                    severity = "low"
                elif issue_type == QualityIssueType.PASSIVE_VOICE:
                    severity = "low"
                else:
                    severity = "low"
                
                issue = QualityIssue(
                    issue_type=issue_type,
                    severity=severity,
                    location=f"句子 {i+1}",
                    text_sample=analysis.sentence[:50]
                )
                issues.append(issue)
        
        return issues
    
    def _determine_quality_level(self, score: float) -> QualityLevel:
        """Determine quality level from score"""
        if score >= 90:
            return QualityLevel.EXCELLENT
        elif score >= 75:
            return QualityLevel.GOOD
        elif score >= 60:
            return QualityLevel.SATISFACTORY
        elif score >= 40:
            return QualityLevel.NEEDS_IMPROVEMENT
        else:
            return QualityLevel.POOR
    
    def _generate_recommendations(
        self,
        metrics: ProseQualityMetrics,
        issues: List[QualityIssue]
    ) -> Tuple[List[str], List[str]]:
        """Generate recommendations"""
        strengths = []
        improvements = []
        
        # Strengths
        if metrics.structure_variety > 0.6:
            strengths.append("句式结构丰富多样")
        
        if metrics.vocabulary_richness > 0.7:
            strengths.append("词汇使用丰富")
        
        if metrics.rhythm_score > 0.6:
            strengths.append("文章节奏感好")
        
        if not strengths:
            strengths.append("基础写作完整")
        
        # Improvements
        if metrics.structure_variety < 0.4:
            improvements.append("增加句式变化，使用更多复杂句式")
        
        if metrics.vocabulary_richness < 0.5:
            improvements.append("丰富词汇使用，避免重复")
        
        weak_imagery_count = metrics.issue_counts.get(QualityIssueType.WEAK_IMAGERY, 0)
        if weak_imagery_count > 3:
            improvements.append("增强描写，使用更多感官细节")
        
        passive_count = metrics.issue_counts.get(QualityIssueType.PASSIVE_VOICE, 0)
        if passive_count > len(issues) * 0.3:
            improvements.append("减少被动语态使用，增加主动表达")
        
        if not improvements:
            improvements.append("继续保持当前写作水平")
        
        return strengths, improvements


# This is a simplified implementation
# In production, would use NLP/LLM for more sophisticated analysis
