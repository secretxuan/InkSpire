"""
Real-time Content Quality Assessment System

This system evaluates AI-generated content quality in real-time
during the generation process to ensure consistent output quality.
"""

from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
import logging
import re
from collections import Counter

logger = logging.getLogger(__name__)


@dataclass
class QualityMetrics:
    """Quality metrics for generated content"""
    overall_score: float  # 0.0 to 1.0

    # Dimension scores
    coherence: float = 0.0  # Coherence and logic
    creativity: float = 0.0  # Creativity and originality
    fluency: float = 0.0  # Language fluency
    vocabulary: float = 0.0  # Vocabulary richness
    engagement: float = 0.0  # Reader engagement potential

    # Detailed metrics
    sentence_count: int = 0
    word_count: int = 0
    avg_sentence_length: float = 0.0
    unique_words_ratio: float = 0.0

    # Issues found
    issues: List[str] = field(default_factory=list)

    # Suggestions
    suggestions: List[str] = field(default_factory=list)

    # Timestamp
    evaluated_at: str = field(default_factory=lambda: datetime.now().isoformat())


class RealTimeQualityAssessor:
    """
    Real-time quality assessor for AI-generated content

    Evaluates:
    - Content coherence and logic
    - Creativity and originality
    - Language fluency and readability
    - Vocabulary richness
    - Reader engagement potential
    """

    def __init__(self, db: AsyncSession):
        """
        Initialize RealTimeQualityAssessor

        Args:
            db: Database session
        """
        self.db = db
        self.baseline_scores = {
            "coherence": 0.7,
            "creativity": 0.6,
            "fluency": 0.8,
            "vocabulary": 0.7,
            "engagement": 0.6
        }

    async def assess_prompt_quality(
        self,
        prompt: str,
        genre: str,
        chapter_number: int
    ) -> QualityMetrics:
        """
        Assess prompt quality before generation

        Args:
            prompt: Generation prompt
            genre: Novel genre
            chapter_number: Chapter number

        Returns:
            Quality metrics for prompt
        """
        metrics = QualityMetrics(overall_score=0.0)

        # Check prompt clarity
        clarity = self._assess_prompt_clarity(prompt)
        metrics.suggestions.extend(clarity["suggestions"])

        # Check prompt specificity
        specificity = self._assess_prompt_specificity(prompt, genre)
        metrics.suggestions.extend(specificity["suggestions"])

        # Check prompt completeness
        completeness = self._assess_prompt_completeness(prompt, chapter_number)
        metrics.suggestions.extend(completeness["suggestions"])

        # Calculate overall score
        scores = [clarity["score"], specificity["score"], completeness["score"]]
        metrics.overall_score = sum(scores) / len(scores)

        # Add issues
        if metrics.overall_score < 0.6:
            metrics.issues.append("Prompt质量偏低，可能影响生成质量")

        return metrics

    async def assess_streaming_content(
        self,
        content_chunk: str,
        chunk_index: int,
        total_chunks: int
    ) -> QualityMetrics:
        """
        Assess content quality during streaming generation

        Args:
            content_chunk: Generated content chunk
            chunk_index: Current chunk index
            total_chunks: Total number of chunks

        Returns:
            Quality metrics for this chunk
        """
        metrics = QualityMetrics(overall_score=0.0)

        # Basic text analysis
        metrics.word_count = len(content_chunk)
        metrics.sentence_count = len(re.split(r'[。！？]', content_chunk))

        if metrics.sentence_count > 0:
            metrics.avg_sentence_length = metrics.word_count / metrics.sentence_count

        # Coherence check (for this chunk)
        coherence_score = await self._assess_chunk_coherence(content_chunk)
        metrics.coherence = coherence_score
        metrics.issues.extend(coherence_score.get("issues", []))

        # Fluency check
        fluency_score = await self._assess_chunk_fluency(content_chunk)
        metrics.fluency = fluency_score["score"]
        metrics.issues.extend(fluency_score.get("issues", []))

        # Calculate overall
        metrics.overall_score = (coherence_score["score"] + fluency_score["score"]) / 2

        # Check if quality is below threshold
        if metrics.overall_score < 0.5:
            metrics.issues.append(f"第{chunk_index+1}块内容质量低于阈值")
            metrics.suggestions.append("建议重新生成此部分内容")

        return metrics

    async def assess_final_content(
        self,
        content: str,
        genre: str,
        chapter_number: int
    ) -> QualityMetrics:
        """
        Comprehensive assessment of final generated content

        Args:
            content: Complete generated content
            genre: Novel genre
            chapter_number: Chapter number

        Returns:
            Comprehensive quality metrics
        """
        metrics = QualityMetrics(overall_score=0.0)

        # Basic statistics
        metrics.word_count = len(content)
        metrics.sentence_count = len(re.split(r'[。！？]', content))

        if metrics.sentence_count > 0:
            metrics.avg_sentence_length = metrics.word_count / metrics.sentence_count

        # Assess each dimension
        metrics.coherence = await self._assess_coherence(content)
        metrics.creativity = await self._assess_creativity(content, genre)
        metrics.fluency = await self._assess_fluency(content)
        metrics.vocabulary = await self._assess_vocabulary_richness(content)
        metrics.engagement = await self._assess_engagement_potential(content, genre)

        # Calculate overall score
        metrics.overall_score = (
            metrics.coherence * 0.25 +
            metrics.creativity * 0.20 +
            metrics.fluency * 0.25 +
            metrics.vocabulary * 0.15 +
            metrics.engagement * 0.15
        )

        # Collect issues
        metrics.issues = (
            self._get_coherence_issues(content, metrics.coherence) +
            self._get_creativity_issues(content, metrics.creativity) +
            self._get_fluency_issues(content, metrics.fluency) +
            self._get_vocabulary_issues(content, metrics.vocabulary)
        )

        # Generate suggestions
        metrics.suggestions = await self._generate_improvement_suggestions(metrics, genre)

        return metrics

    def _assess_prompt_clarity(self, prompt: str) -> Dict[str, Any]:
        """Assess prompt clarity"""
        score = 1.0
        suggestions = []

        # Check for vague instructions
        vague_phrases = ["一些", "一些内容", "写一些", "生成一些"]
        for phrase in vague_phrases:
            if phrase in prompt:
                score -= 0.2
                suggestions.append(f"避免使用'{phrase}'等模糊表达")

        # Check for specific requirements
        if not any(keyword in prompt for keyword in ["字", "章", "情节", "角色"]):
            score -= 0.3
            suggestions.append("明确字数、章节要求、情节要点")

        return {"score": max(score, 0.0), "suggestions": suggestions}

    def _assess_prompt_specificity(self, prompt: str, genre: str) -> Dict[str, Any]:
        """Assess prompt specificity for genre"""
        score = 1.0
        suggestions = []

        # Genre-specific requirements
        genre_requirements = {
            "xianxia": ["修炼", "境界", "功法", "灵力"],
            "fantasy": ["魔法", "世界", "种族", "力量"],
            "romance": ["感情", "恋爱", "关系", "情感"],
            "scifi": ["科技", "未来", "系统", "探索"]
        }

        if genre.lower() in genre_requirements:
            required = genre_requirements[genre.lower()]
            found = sum(1 for req in required if req in prompt)

            if found == 0:
                score -= 0.4
                suggestions.append(f"增加{genre}题材相关的关键元素")
            elif found < len(required) / 2:
                score -= 0.2
                suggestions.append(f"增加更多{genre}题材元素")

        return {"score": max(score, 0.0), "suggestions": suggestions}

    def _assess_prompt_completeness(self, prompt: str, chapter_number: int) -> Dict[str, Any]:
        """Assess prompt completeness"""
        score = 1.0
        suggestions = []

        # Check for context information
        if chapter_number > 1:
            if "上一章" not in prompt and "前文" not in prompt:
                score -= 0.2
                suggestions.append("缺少与前文的衔接说明")

        # Check for length requirement
        if "字" not in prompt:
            score -= 0.1
            suggestions.append("未明确字数要求")

        return {"score": max(score, 0.0), "suggestions": suggestions}

    async def _assess_chunk_coherence(self, chunk: str) -> Dict[str, Any]:
        """Assess coherence of content chunk"""
        score = 0.8  # Base score
        issues = []

        # Check for coherence markers
        coherence_markers = ["因此", "所以", "然后", "接着", "首先", "最后"]
        marker_count = sum(1 for marker in coherence_markers if marker in chunk)

        if marker_count >= 3:
            score = 1.0
        elif marker_count == 0:
            score = 0.5
            issues.append("缺乏逻辑连接词")

        # Check for sentence fragments
        sentences = re.split(r'[。！？]', chunk)
        short_sentences = sum(1 for s in sentences if len(s.strip()) < 5)
        if short_sentences > len(sentences) * 0.5:
            score -= 0.2
            issues.append("过多短句，影响连贯性")

        return {"score": score, "issues": issues}

    async def _assess_chunk_fluency(self, chunk: str) -> Dict[str, Any]:
        """Assess language fluency of content chunk"""
        score = 0.8
        issues = []

        # Check for repetitive patterns
        words = chunk.split()
        word_freq = Counter(words)
        if word_freq:
            most_common = word_freq.most_common(1)[0]
            if most_common[1] > len(words) * 0.3:
                score -= 0.3
                issues.append(f"'{most_common[0]}'重复率过高")

        # Check for mechanical patterns
        if chunk.count("，") == 0 and chunk.count("。") == 0:
            score -= 0.2
            issues.append("缺乏标点符号")

        return {"score": max(score, 0.0), "issues": issues}

    async def _assess_coherence(self, content: str) -> float:
        """Assess overall content coherence"""
        score = 0.7  # Base score

        # Count coherence markers
        markers = ["因此", "所以", "但是", "然而", "接着", "然后", "首先", "最后"]
        marker_count = sum(1 for marker in markers if marker in content)

        sentences = len(re.split(r'[。！？]', content))
        if sentences > 0:
            marker_ratio = marker_count / sentences
            if marker_ratio > 0.3:
                score = 1.0
            elif marker_ratio > 0.1:
                score = 0.8
            else:
                score = 0.5

        return score

    async def _assess_creativity(self, content: str, genre: str) -> float:
        """Assess content creativity"""
        score = 0.6  # Base score

        # Check for creative elements
        creative_indicators = [
            "仿佛", "犹如", "宛如",  # Metaphors
            "突然", "猛然", "刹那",  # Plot twists
            "心中", "暗自", "暗道"  # Inner thoughts
        ]

        creative_count = sum(1 for indicator in creative_indicators if indicator in content)
        if creative_count >= 5:
            score = 0.9
        elif creative_count >= 3:
            score = 0.75
        elif creative_count >= 1:
            score = 0.7

        # Bonus for unique vocabulary
        words = content.split()
        if words:
            unique_ratio = len(set(words)) / len(words)
            score *= (0.5 + unique_ratio / 2)

        return min(score, 1.0)

    async def _assess_fluency(self, content: str) -> float:
        """Assess language fluency"""
        score = 0.7  # Base score

        # Check for natural language patterns
        natural_patterns = [
            "心头一跳", "不由得", "猛然间",
            "若有所思", "恍然大悟", "刹那间"
        ]

        pattern_count = sum(1 for pattern in natural_patterns if pattern in content)
        if pattern_count >= 3:
            score = 0.95
        elif pattern_count >= 1:
            score = 0.85

        # Penalty for mechanical patterns
        mechanical_patterns = ["测试", "示例", "举例"]
        for pattern in mechanical_patterns:
            if pattern in content:
                score -= 0.2

        return max(score, 0.0)

    async def _assess_vocabulary_richness(self, content: str) -> float:
        """Assess vocabulary richness"""
        words = content.split()
        if not words:
            return 0.0

        unique_words = set(words)
        richness = len(unique_words) / len(words)

        # Bonus for longer average word length (Chinese context)
        avg_word_len = sum(len(w) for w in words) / len(words)
        richness *= min(avg_word_len / 3, 1.0)

        return min(richness, 1.0)

    async def _assess_engagement_potential(self, content: str, genre: str) -> float:
        """Assess reader engagement potential"""
        score = 0.6  # Base score

        # Check for engagement hooks
        engagement_hooks = [
            "悬念", "疑问", "困惑", "不解", "好奇",
            "震惊", "惊讶", "意外", "突然"
        ]

        hook_count = sum(1 for hook in engagement_hooks if hook in content)
        if hook_count >= 3:
            score = 0.9
        elif hook_count >= 1:
            score = 0.75

        # Check for dialogue (increases engagement)
        dialogue_count = content.count('"') + content.count('"')
        if dialogue_count > 0:
            score += 0.1

        # Check for action scenes
        action_verbs = ["冲", "跳", "跑", "打", "击", "杀", "战"]
        action_count = sum(1 for verb in action_verbs if verb in content)
        if action_count >= 3:
            score += 0.1

        return min(score, 1.0)

    def _get_coherence_issues(self, content: str, score: float) -> List[str]:
        """Get coherence-related issues"""
        issues = []

        if score < 0.6:
            issues.append("内容连贯性不足，建议增加逻辑连接词")

        return issues

    def _get_creativity_issues(self, content: str, score: float) -> List[str]:
        """Get creativity-related issues"""
        issues = []

        if score < 0.5:
            issues.append("内容缺乏创意，建议增加比喻、心理描写等")

        return issues

    def _get_fluency_issues(self, content: str, score: float) -> List[str]:
        """Get fluency-related issues"""
        issues = []

        if score < 0.6:
            issues.append("语言流畅度不足，建议增加自然表达")

        return issues

    def _get_vocabulary_issues(self, content: str, score: float) -> List[str]:
        """Get vocabulary-related issues"""
        issues = []

        if score < 0.5:
            issues.append("词汇丰富度不足，建议避免重复用词")

        return issues

    async def _generate_improvement_suggestions(
        self,
        metrics: QualityMetrics,
        genre: str
    ) -> List[str]:
        """Generate improvement suggestions based on metrics"""
        suggestions = []

        if metrics.coherence < 0.6:
            suggestions.append("增加逻辑连接词（因此、所以、然后等）")

        if metrics.creativity < 0.6:
            suggestions.append("增加比喻、心理描写、环境渲染")

        if metrics.fluency < 0.6:
            suggestions.append("使用更自然的表达方式")

        if metrics.vocabulary < 0.6:
            suggestions.append("丰富词汇，避免重复")

        if metrics.engagement < 0.6:
            suggestions.append("增加悬念、对话、动作场景")

        return suggestions

    async def should_regenerate(
        self,
        metrics: QualityMetrics,
        threshold: float = 0.6
    ) -> bool:
        """
        Decide if content should be regenerated

        Args:
            metrics: Quality metrics
            threshold: Minimum acceptable score

        Returns:
            True if should regenerate
        """
        return metrics.overall_score < threshold

    async def get_quality_trend(
        self,
        novel_id: int,
        recent_chapters: int = 10
    ) -> Dict[str, Any]:
        """
        Get quality trend across recent chapters

        Args:
            novel_id: The novel ID
            recent_chapters: Number of recent chapters to analyze

        Returns:
            Quality trend data
        """
        # This would load historical quality data from database
        # For now, return mock data
        return {
            "novel_id": novel_id,
            "trend": "improving",  # improving, declining, stable
            "average_score": 0.75,
            "best_chapter": 15,
            "worst_chapter": 12,
            "scores_by_chapter": {}
        }
