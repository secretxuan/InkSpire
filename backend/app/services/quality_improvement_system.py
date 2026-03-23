"""
Intelligent Content Quality Scoring and Improvement Suggestion System

This system provides comprehensive quality assessment, multi-dimensional scoring,
and actionable improvement suggestions for authors.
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


class QualityDimension(str, Enum):
    """Dimensions of content quality"""
    PLOT = "plot"  # Story structure and pacing
    CHARACTER = "character"  # Character development
    DIALOGUE = "dialogue"  # Dialogue quality
    WRITING_STYLE = "writing_style"  # Writing technique
    CREATIVITY = "creativity"  # Originality and innovation
    EMOTIONAL_IMPACT = "emotional_impact"  # Reader engagement
    WORLD_BUILDING = "world_building"  # Setting and consistency
    PACING = "pacing"  # Story rhythm and flow
    READABILITY = "readability"  # Ease of reading
    GENRE_CONVENTIONS = "genre_conventions"  # Genre appropriateness


class ScoreLevel(str, Enum):
    """Levels of quality scores"""
    EXCELLENT = "excellent"  # 90-100
    GOOD = "good"  # 75-89
    SATISFACTORY = "satisfactory"  # 60-74
    NEEDS_IMPROVEMENT = "needs_improvement"  # 40-59
    POOR = "poor"  # 0-39


class SuggestionPriority(str, Enum):
    """Priority of improvement suggestions"""
    CRITICAL = "critical"  # Must fix
    HIGH = "high"  # Should fix
    MEDIUM = "medium"  # Consider fixing
    LOW = "low"  # Nice to have
    SUGGESTION = "suggestion"  # Optional improvement


@dataclass
class QualityScore:
    """Quality score for content"""
    score_id: str
    content_id: str
    content_type: str  # "chapter", "novel", "scene"

    # Overall score
    overall_score: float = 0.0  # 0-100
    score_level: ScoreLevel = ScoreLevel.SATISFACTORY

    # Dimension scores
    dimension_scores: Dict[QualityDimension, float] = field(default_factory=dict)

    # Percentiles
    percentile_rank: float = 0.0  # 0-100, vs similar works

    # Confidence
    confidence: float = 0.5  # 0-1

    # Metadata
    assessed_at: datetime = field(default_factory=datetime.utcnow)
    word_count: int = 0


@dataclass
class QualityAnalysis:
    """Detailed quality analysis"""
    analysis_id: str
    content_id: str

    # Strengths
    strengths: List[str] = field(default_factory=list)

    # Weaknesses
    weaknesses: List[str] = field(default_factory=list)

    # Comparison
    similar_works_comparison: Dict[str, float] = field(default_factory=dict)

    # Metrics
    metrics: Dict[str, float] = field(default_factory=dict)

    # Metadata
    analyzed_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class ImprovementSuggestion:
    """Suggestion for improving content"""
    suggestion_id: str
    content_id: str
    dimension: QualityDimension

    # Suggestion details
    title: str
    description: str
    priority: SuggestionPriority

    # Location
    location_type: str = ""
    location_reference: str = ""

    # Specific advice
    current_issue: str = ""
    suggested_fix: str = ""
    examples: List[str] = field(default_factory=list)

    # Expected impact
    expected_improvement: float = 0.0  # 0-100

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class BenchmarkComparison:
    """Comparison with benchmark works"""
    comparison_id: str
    content_id: str
    genre: str

    # Benchmark data
    benchmark_scores: Dict[str, float] = field(default_factory=dict)

    # Comparison
    content_percentile: float = 0.0
    above_average_dimensions: List[str] = field(default_factory=list)
    below_average_dimensions: List[str] = field(default_factory=list)

    # Top works
    top_works: List[Dict[str, Any]] = field(default_factory=list)

    # Metadata
    compared_at: datetime = field(default_factory=datetime.utcnow)


class QualityScorer:
    """
    Score content quality across dimensions

    Features:
    - Multi-dimensional scoring
    - Genre-aware evaluation
    - Comparative analysis
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def score_content(
        self,
        content_id: str,
        content: str,
        content_type: str,
        genre: str,
        benchmark_data: Optional[Dict[str, float]] = None
    ) -> QualityScore:
        """Score content quality"""
        score = QualityScore(
            score_id=f"score_{random.randint(1000, 9999)}",
            content_id=content_id,
            content_type=content_type,
            word_count=len(content.split())
        )

        # Score each dimension
        dimension_scores = {}

        dimension_scores[QualityDimension.PLOT] = await self._score_plot(content, genre)
        dimension_scores[QualityDimension.CHARACTER] = await self._score_characters(content, genre)
        dimension_scores[QualityDimension.DIALOGUE] = await self._score_dialogue(content)
        dimension_scores[QualityDimension.WRITING_STYLE] = await self._score_writing_style(content)
        dimension_scores[QualityDimension.CREATIVITY] = await self._score_creativity(content, genre)
        dimension_scores[QualityDimension.EMOTIONAL_IMPACT] = await self._score_emotional_impact(content)
        dimension_scores[QualityDimension.WORLD_BUILDING] = await self._score_world_building(content, genre)
        dimension_scores[QualityDimension.PACING] = await self._score_pacing(content)
        dimension_scores[QualityDimension.READABILITY] = await self._score_readability(content)
        dimension_scores[QualityDimension.GENRE_CONVENTIONS] = await self._score_genre_conventions(content, genre)

        score.dimension_scores = dimension_scores

        # Calculate overall score
        weights = {
            QualityDimension.PLOT: 0.20,
            QualityDimension.CHARACTER: 0.15,
            QualityDimension.DIALOGUE: 0.10,
            QualityDimension.WRITING_STYLE: 0.15,
            QualityDimension.CREATIVITY: 0.10,
            QualityDimension.EMOTIONAL_IMPACT: 0.10,
            QualityDimension.WORLD_BUILDING: 0.10,
            QualityDimension.PACING: 0.05,
            QualityDimension.READABILITY: 0.03,
            QualityDimension.GENRE_CONVENTIONS: 0.02
        }

        overall = sum(dimension_scores[dim] * weights[dim] for dim in dimension_scores)
        score.overall_score = overall
        score.score_level = await self._get_score_level(overall)

        if benchmark_data:
            score.percentile_rank = await self._calculate_percentile(overall, benchmark_data)
        else:
            score.percentile_rank = 50.0

        return score

    async def _score_plot(self, content: str, genre: str) -> float:
        """Score plot quality (0-100)"""
        score = 50.0
        words = content.split()

        if not words:
            return score

        plot_indicators = ['conflict', 'resolution', 'climax', 'twist', 'beginning', 'middle', 'end', 'arc']
        content_lower = content.lower()
        found_indicators = sum(1 for ind in plot_indicators if ind in content_lower)

        if found_indicators >= 3:
            score += 15
        elif found_indicators >= 2:
            score += 10
        elif found_indicators >= 1:
            score += 5

        if 50000 <= len(words) <= 150000:
            score += 10
        elif len(words) > 150000:
            score += 5

        theme_words = ['magic', 'love', 'war', 'friendship', 'betrayal']
        theme_count = sum(1 for word in theme_words if word in content_lower)
        if theme_count >= 2:
            score += 10

        return min(100.0, score)

    async def _score_characters(self, content: str, genre: str) -> float:
        """Score character development (0-100)"""
        score = 50.0
        content_lower = content.lower()

        character_indicators = ['character', 'protagonist', 'antagonist', 'motivation', 'goal', 'growth', 'change', 'backstory', 'personality', 'emotion']
        found_indicators = sum(1 for ind in character_indicators if ind in content_lower)

        if found_indicators >= 5:
            score += 20
        elif found_indicators >= 3:
            score += 15
        elif found_indicators >= 1:
            score += 10

        if 'said' in content_lower or 'asked' in content_lower:
            score += 10

        emotions = ['happy', 'sad', 'angry', 'fear', 'love', 'hate']
        emotion_count = sum(1 for emo in emotions if emo in content_lower)
        if emotion_count >= 3:
            score += 10

        return min(100.0, score)

    async def _score_dialogue(self, content: str) -> float:
        """Score dialogue quality (0-100)"""
        score = 50.0
        dialogue_pattern = r'"[^"]*"'
        dialogue_matches = re.findall(dialogue_pattern, content)

        if not dialogue_matches:
            return score - 20

        dialogue_count = len(dialogue_matches)
        word_count = len(content.split())

        dialogue_ratio = (sum(len(d.split()) for d in dialogue_matches) / word_count * 100) if word_count > 0 else 0

        if 20 <= dialogue_ratio <= 40:
            score += 20
        elif 10 <= dialogue_ratio < 20 or 40 < dialogue_ratio <= 50:
            score += 10

        tags = re.findall(r'\b(said|asked|replied|exclaimed|whispered|shouted|murmured)\b', content, re.IGNORECASE)
        unique_tags = len(set(tag.lower() for tag in tags))

        if unique_tags >= 3:
            score += 15
        elif unique_tags >= 2:
            score += 10
        elif unique_tags == 1:
            score += 5

        return min(100.0, score)

    async def _score_writing_style(self, content: str) -> float:
        """Score writing style (0-100)"""
        score = 50.0
        words = content.split()

        if not words:
            return score

        sentences = re.split(r'[.!?]+', content)
        sentence_lengths = [len(s.split()) for s in sentences if s.strip()]

        if sentence_lengths:
            avg_length = sum(sentence_lengths) / len(sentence_lengths)
            length_variance = sum((l - avg_length) ** 2 for l in sentence_lengths) / len(sentence_lengths)

            if length_variance > 10:
                score += 15
            elif length_variance > 5:
                score += 10

        unique_words = len(set(word.lower() for word in words))
        vocabulary_ratio = unique_words / len(words)

        if vocabulary_ratio > 0.6:
            score += 20
        elif vocabulary_ratio > 0.4:
            score += 15
        elif vocabulary_ratio > 0.2:
            score += 10

        adverbs = re.findall(r'\b\w+ly\b', content)
        adverb_ratio = len(adverbs) / len(words) if words else 0

        if adverb_ratio < 0.05:
            score += 15
        elif adverb_ratio < 0.10:
            score += 10

        return min(100.0, score)

    async def _score_creativity(self, content: str, genre: str) -> float:
        """Score creativity (0-100)"""
        score = 50.0
        words = content.lower().split()

        unique_phrases = ['never before seen', 'invented', 'created', 'unique', 'original', 'innovative']
        found_unique = sum(1 for phrase in unique_phrases if phrase in words)
        score += found_unique * 5

        rare_words = ['magnificent', 'extraordinary', 'breathtaking', 'astonishing']
        found_rare = sum(1 for word in rare_words if word in words)
        score += found_rare * 3

        figurative = re.findall(r'\b(?:like|as|metaphor|symbolizes?)\b', content)
        if len(figurative) > 3:
            score += 10
        elif len(figurative) > 1:
            score += 5

        return min(100.0, score)

    async def _score_emotional_impact(self, content: str) -> float:
        """Score emotional impact (0-100)"""
        score = 50.0
        content_lower = content.lower()

        emotions = ['joy', 'sorrow', 'anger', 'fear', 'hope', 'despair', 'love', 'hate', 'triumph', 'defeat', 'courage', 'cowardice']
        emotional_density = sum(1 for emo in emotions if emo in content_lower)
        word_count = len(content.split())

        if word_count > 0:
            emotion_ratio = emotional_density / word_count * 100
            if emotion_ratio > 5:
                score += 20
            elif emotion_ratio > 3:
                score += 15
            elif emotion_ratio > 1:
                score += 10

        intensity_words = ['overwhelming', 'devastating', 'exhilarating', 'heartbreaking']
        found_intensity = sum(1 for word in intensity_words if word in content_lower)
        score += found_intensity * 5

        return min(100.0, score)

    async def _score_world_building(self, content: str, genre: str) -> float:
        """Score world building (0-100)"""
        score = 50.0
        content_lower = content.lower()

        setting_indicators = ['world', 'setting', 'kingdom', 'city', 'landscape', 'environment', 'atmosphere', 'surroundings']
        found_setting = sum(1 for ind in setting_indicators if ind in content_lower)

        if found_setting >= 5:
            score += 20
        elif found_setting >= 3:
            score += 15
        elif found_setting >= 1:
            score += 10

        consistency_indicators = ['remembered', 'recalled', 'mentioned', 'returned']
        found_consistency = sum(1 for ind in consistency_indicators if ind in content_lower)
        score += found_consistency * 3

        if 'fantasy' in genre.lower():
            fantasy_elements = ['magic', 'spell', 'creature', 'realm', 'power']
            found_fantasy = sum(1 for elem in fantasy_elements if elem in content_lower)
            score += found_fantasy * 2

        return min(100.0, score)

    async def _score_pacing(self, content: str) -> float:
        """Score pacing (0-100)"""
        score = 50.0
        sentences = re.split(r'[.!?]+', content)

        if not sentences:
            return score

        sentence_lengths = [len(s.split()) for s in sentences if s.strip()]

        if sentence_lengths:
            avg_length = sum(sentence_lengths) / len(sentence_lengths)
            variance = sum((l - avg_length) ** 2 for l in sentence_lengths) / len(sentence_lengths)

            if 5 <= variance <= 30:
                score += 20
            elif variance > 30:
                score += 10

        paragraphs = content.split('\n\n')
        if len(paragraphs) > 5:
            score += 10

        return min(100.0, score)

    async def _score_readability(self, content: str) -> float:
        """Score readability (0-100)"""
        score = 50.0
        words = content.split()

        if not words:
            return score

        avg_word_length = sum(len(word) for word in words) / len(words)

        if 4 <= avg_word_length <= 5:
            score += 20
        elif 5 < avg_word_length <= 6:
            score += 15
        elif avg_word_length < 4:
            score += 10

        sentences = re.split(r'[.!?]+', content)
        sentence_lengths = [len(s.split()) for s in sentences if s.strip()]

        if sentence_lengths:
            avg_sentence_length = sum(sentence_lengths) / len(sentence_lengths)

            if 15 <= avg_sentence_length <= 20:
                score += 20
            elif 20 < avg_sentence_length <= 25:
                score += 15
            elif avg_sentence_length < 15:
                score += 10

        long_sentences = sum(1 for length in sentence_lengths if length > 40)
        if long_sentences == 0:
            score += 10
        elif long_sentences <= len(sentence_lengths) * 0.1:
            score += 5

        return min(100.0, score)

    async def _score_genre_conventions(self, content: str, genre: str) -> float:
        """Score genre conventions (0-100)"""
        score = 50.0
        content_lower = content.lower()

        if 'fantasy' in genre.lower():
            fantasy_elements = ['magic', 'dragon', 'spell', 'wizard', 'sword', 'quest']
            found = sum(1 for elem in fantasy_elements if elem in content_lower)
            score += min(50, found * 8)

        elif 'romance' in genre.lower():
            romance_elements = ['love', 'heart', 'romance', 'relationship', 'kiss', 'embrace']
            found = sum(1 for elem in romance_elements if elem in content_lower)
            score += min(50, found * 8)

        elif 'mystery' in genre.lower():
            mystery_elements = ['clue', 'mystery', 'detective', 'suspect', 'evidence', 'solve']
            found = sum(1 for elem in mystery_elements if elem in content_lower)
            score += min(50, found * 8)

        elif 'sci-fi' in genre.lower() or 'science fiction' in genre.lower():
            scifi_elements = ['technology', 'future', 'space', 'robot', 'alien', 'science']
            found = sum(1 for elem in scifi_elements if elem in content_lower)
            score += min(50, found * 8)

        return min(100.0, score)

    async def _get_score_level(self, score: float) -> ScoreLevel:
        """Get score level"""
        if score >= 90:
            return ScoreLevel.EXCELLENT
        elif score >= 75:
            return ScoreLevel.GOOD
        elif score >= 60:
            return ScoreLevel.SATISFACTORY
        elif score >= 40:
            return ScoreLevel.NEEDS_IMPROVEMENT
        else:
            return ScoreLevel.POOR

    async def _calculate_percentile(self, score: float, benchmark_data: Dict[str, float]) -> float:
        """Calculate percentile rank"""
        if not benchmark_data:
            return 50.0

        values = list(benchmark_data.values())
        better = sum(1 for v in values if v < score)
        percentile = (better / len(values)) * 100
        return percentile


class ImprovementGenerator:
    """Generate improvement suggestions"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def generate_suggestions(
        self,
        content_id: str,
        content: str,
        quality_score: QualityScore
    ) -> List[ImprovementSuggestion]:
        """Generate improvement suggestions"""
        suggestions = []

        for dimension, score in quality_score.dimension_scores.items():
            if score < 70:
                dimension_suggestions = await self._generate_dimension_suggestions(
                    dimension=dimension,
                    score=score,
                    content=content,
                    content_id=content_id
                )
                suggestions.extend(dimension_suggestions)

        suggestions.sort(key=lambda s: (-s.expected_improvement, {'critical': 4, 'high': 3, 'medium': 2, 'low': 1, 'suggestion': 0}[s.priority.value]))

        return suggestions[:10]

    async def _generate_dimension_suggestions(
        self,
        dimension: QualityDimension,
        score: float,
        content: str,
        content_id: str
    ) -> List[ImprovementSuggestion]:
        """Generate suggestions for specific dimension"""
        suggestions = []

        if dimension == QualityDimension.DIALOGUE and score < 70:
            suggestion = ImprovementSuggestion(
                suggestion_id=f"sugg_{random.randint(1000, 9999)}",
                content_id=content_id,
                dimension=dimension,
                title="Enhance dialogue variety",
                description="Your dialogue could benefit from more variety in speech tags and expressions.",
                priority=SuggestionPriority.MEDIUM,
                current_issue="Limited dialogue variety",
                suggested_fix="Use more varied speech tags and character-specific expressions",
                examples=[
                    'Instead of: "said"\\nTry: "whispered", "exclaimed", "murmured"',
                    'Make each character sound unique'
                ],
                expected_improvement=10.0
            )
            suggestions.append(suggestion)

        elif dimension == QualityDimension.WRITING_STYLE and score < 70:
            suggestion = ImprovementSuggestion(
                suggestion_id=f"sugg_{random.randint(1000, 9999)}",
                content_id=content_id,
                dimension=dimension,
                title="Improve writing style",
                description="Consider reducing adverb usage and varying sentence structure.",
                priority=SuggestionPriority.HIGH,
                current_issue="Overuse of adverbs or repetitive structure",
                suggested_fix="Replace adverbs with stronger verbs and vary sentence lengths",
                examples=[
                    'Instead of: "ran quickly"\\nTry: "sprinted", "rushed", "dashed"',
                    'Mix short and long sentences for rhythm'
                ],
                expected_improvement=15.0
            )
            suggestions.append(suggestion)

        elif dimension == QualityDimension.PLOT and score < 70:
            suggestion = ImprovementSuggestion(
                suggestion_id=f"sugg_{random.randint(1000, 9999)}",
                content_id=content_id,
                dimension=dimension,
                title="Strengthen plot structure",
                description="Your plot could benefit from clearer conflict and resolution.",
                priority=SuggestionPriority.CRITICAL,
                current_issue="Weak plot development",
                suggested_fix="Add clear conflict, rising action, climax, and resolution",
                examples=[
                    'Introduce central conflict early',
                    'Build tension through obstacles',
                    'Create satisfying climax and resolution'
                ],
                expected_improvement=20.0
            )
            suggestions.append(suggestion)

        return suggestions


class BenchmarkComparator:
    """Compare with benchmark works"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def compare_with_benchmarks(
        self,
        content_id: str,
        genre: str,
        quality_score: QualityScore,
        benchmark_scores: Dict[str, Dict[str, float]]
    ) -> BenchmarkComparison:
        """Compare with benchmarks"""
        comparison = BenchmarkComparison(
            comparison_id=f"comp_{random.randint(1000, 9999)}",
            content_id=content_id,
            genre=genre
        )

        for dimension in QualityDimension:
            scores = [work.get(dimension.value, 50.0) for work in benchmark_scores.values()]
            if scores:
                avg_score = sum(scores) / len(scores)
                comparison.benchmark_scores[dimension.value] = avg_score

        overall_scores = [sum(work.values()) / len(work) for work in benchmark_scores.values()]
        if overall_scores:
            better_count = sum(1 for s in overall_scores if s < quality_score.overall_score)
            comparison.content_percentile = (better_count / len(overall_scores)) * 100

        for dimension, score in quality_score.dimension_scores.items():
            benchmark_avg = comparison.benchmark_scores.get(dimension.value, 50.0)
            if score > benchmark_avg + 10:
                comparison.above_average_dimensions.append(dimension.value)
            elif score < benchmark_avg - 10:
                comparison.below_average_dimensions.append(dimension.value)

        comparison.top_works = await self._get_top_works(benchmark_scores, limit=5)

        return comparison

    async def _get_top_works(
        self,
        benchmark_scores: Dict[str, Dict[str, float]],
        limit: int = 5
    ) -> List[Dict[str, Any]]:
        """Get top performing works"""
        works_with_scores = []
        for work_id, scores in benchmark_scores.items():
            overall = sum(scores.values()) / len(scores) if scores else 50.0
            works_with_scores.append({
                'work_id': work_id,
                'overall_score': overall,
                'scores': scores
            })

        works_with_scores.sort(key=lambda w: w['overall_score'], reverse=True)
        return works_with_scores[:limit]


class QualityImprovementSystem:
    """Main quality improvement system"""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.scorer = QualityScorer(db)
        self.suggestion_generator = ImprovementGenerator(db)
        self.benchmark_comparator = BenchmarkComparator(db)

    async def assess_quality(
        self,
        content_id: str,
        content: str,
        content_type: str,
        genre: str,
        benchmark_data: Optional[Dict[str, float]] = None
    ) -> QualityScore:
        """Assess content quality"""
        return await self.scorer.score_content(
            content_id=content_id,
            content=content,
            content_type=content_type,
            genre=genre,
            benchmark_data=benchmark_data
        )

    async def generate_improvements(
        self,
        content_id: str,
        content: str,
        quality_score: QualityScore
    ) -> List[ImprovementSuggestion]:
        """Generate improvement suggestions"""
        return await self.suggestion_generator.generate_suggestions(
            content_id=content_id,
            content=content,
            quality_score=quality_score
        )

    async def compare_with_benchmarks(
        self,
        content_id: str,
        genre: str,
        quality_score: QualityScore,
        benchmark_scores: Dict[str, Dict[str, float]]
    ) -> BenchmarkComparison:
        """Compare with benchmarks"""
        return await self.benchmark_comparator.compare_with_benchmarks(
            content_id=content_id,
            genre=genre,
            quality_score=quality_score,
            benchmark_scores=benchmark_scores
        )

    async def get_comprehensive_report(
        self,
        content_id: str,
        content: str,
        genre: str,
        benchmark_scores: Optional[Dict[str, Dict[str, float]]] = None
    ) -> Dict[str, Any]:
        """Get comprehensive quality report"""
        quality_score = await self.assess_quality(
            content_id=content_id,
            content=content,
            content_type="chapter",
            genre=genre,
            benchmark_data=benchmark_scores
        )

        suggestions = await self.generate_improvements(
            content_id=content_id,
            content=content,
            quality_score=quality_score
        )

        benchmark_comparison = None
        if benchmark_scores:
            benchmark_comparison = await self.compare_with_benchmarks(
                content_id=content_id,
                genre=genre,
                quality_score=quality_score,
                benchmark_scores=benchmark_scores
            )

        return {
            'quality_score': quality_score,
            'suggestions': suggestions,
            'benchmark_comparison': benchmark_comparison,
            'summary': await self._generate_summary(quality_score, suggestions)
        }

    async def _generate_summary(
        self,
        quality_score: QualityScore,
        suggestions: List[ImprovementSuggestion]
    ) -> str:
        """Generate summary of assessment"""
        score = quality_score.overall_score
        level = quality_score.score_level.value

        summary = f"Quality Score: {score:.1f}/100 ({level.title()})\n\n"

        strengths = [dim for dim, score in quality_score.dimension_scores.items() if score >= 75]
        if strengths:
            summary += "Strengths:\n"
            for strength in strengths[:3]:
                summary += f"- {strength.value.title()}: {quality_score.dimension_scores[strength]:.1f}/100\n"

        summary += "\n"

        if suggestions:
            summary += f"Top {min(3, len(suggestions))} Areas for Improvement:\n"
            for suggestion in suggestions[:3]:
                summary += f"- {suggestion.title}: {suggestion.description}\n"

        return summary
