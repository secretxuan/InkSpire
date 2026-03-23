"""
Quality Scorer Service

This module provides quality assessment for AI-generated content
to ensure high-quality novel generation.
"""

from typing import Dict, List
import re
import logging

logger = logging.getLogger(__name__)


class QualityScorer:
    """
    Quality scoring service for generated content

    Assesses:
    - Coherence and consistency
    - Creativity and originality
    - Language fluency
    - Emotional resonance
    """

    def __init__(self):
        """Initialize QualityScorer"""
        self.chinese_stopwords = self._load_chinese_stopwords()

    def score_all(self, text: str) -> Dict[str, float]:
        """
        Calculate all quality scores

        Args:
            text: Text to score

        Returns:
            Dictionary with all scores
        """
        return {
            "coherence": self.score_coherence(text),
            "creativity": self.score_creativity(text),
            "chinese_fluency": self.score_chinese_fluency(text),
            "vocabulary_richness": self._score_vocabulary_richness(text),
            "sentence_variety": self._score_sentence_variety(text),
            "overall": 0.0  # Will be calculated
        }

    def score_coherence(self, text: str) -> float:
        """
        Score text coherence (0-1)

        Measures:
        - Logical flow
        - Consistency
        - Connection between ideas

        Args:
            text: Text to score

        Returns:
            Coherence score 0-1
        """
        if not text:
            return 0.0

        score = 0.5  # Base score

        # Check for coherence markers
        coherence_markers = [
            "因此", "所以", "于是", "接着", "随后",  # Logical connections
            "但是", "然而", "不过", "相反",      # Transitions
            "首先", "其次", "最后", "总之"      # Structure
        ]

        marker_count = sum(1 for marker in coherence_markers if marker in text)
        max_expected = len(text) / 100  # Expect 1 marker per 100 chars

        if max_expected > 0:
            score += min(marker_count / max_expected, 0.3)

        return min(score, 1.0)

    def score_creativity(self, text: str) -> float:
        """
        Score creativity (0-1)

        Measures:
        - Originality of expression
        - Vivid imagery
        - Unique metaphors

        Args:
            text: Text to score

        Returns:
            Creativity score 0-1
        """
        if not text:
            return 0.0

        score = 0.5  # Base score

        # Check for creative expressions
        creative_patterns = [
            r'[犹如|宛如|仿佛]([^\s，。]{2,8})',  # Metaphors
            r'["「『]([^\n"]+)["」」]',  # Unique dialogue
            r'([一二三四五六七八九十百千万]+)[^\s]{0,4}([，。；：])',  # Idiomatic expressions
        ]

        pattern_count = 0
        for pattern in creative_patterns:
            matches = re.findall(pattern, text)
            pattern_count += len(matches)

        # Normalize
        if len(text) > 0:
            score += min(pattern_count / (len(text) / 50), 0.3)

        return min(score, 1.0)

    def score_chinese_fluency(self, text: str) -> float:
        """
        Score Chinese language fluency (0-1)

        Measures:
        - Natural phrasing
        - Correct grammar
        - Idiomatic usage

        Args:
            text: Text to score

        Returns:
            Fluency score 0-1
        """
        if not text:
            return 0.0

        score = 0.5  # Base score

        # Check for common phrases
        natural_phrases = [
            "心有所感", "若有所思", "恍然大悟", "不禁",
            "不由得", "情不自禁", "刹那间", "瞬间"
        ]

        phrase_count = sum(1 for phrase in natural_phrases if phrase in text)
        max_expected = len(text) / 50

        if max_expected > 0:
            score += min(phrase_count / max_expected, 0.3)

        # Check for sentence length variety
        sentences = re.split(r'[。！？]', text)
        if len(sentences) > 1:
            lengths = [len(s) for s in sentences if s.strip()]
            if lengths:
                variety = max(lengths) - min(lengths)
                score += min(variety / 100, 0.2)

        return min(score, 1.0)

    def _score_vocabulary_richness(self, text: str) -> float:
        """Score vocabulary richness (0-1)"""
        if not text:
            return 0.0

        words = text.split()
        unique_words = set(words)

        if len(words) == 0:
            return 0.0

        return min(len(unique_words) / len(words), 1.0)

    def _score_sentence_variety(self, text: str) -> float:
        """Score sentence length variety (0-1)"""
        sentences = re.split(r'[。！？]', text)
        if not sentences:
            return 0.5

        lengths = [len(s) for s in sentences if s.strip()]
        if not lengths:
            return 0.5

        avg_length = sum(lengths) / len(lengths)
        variance = sum(abs(l - avg_length) for l in lengths) / len(lengths)

        # Some variety is good, but too much is bad
        ideal_variance = 15
        if variance <= ideal_variance:
            return variance / ideal_variance
        else:
            return max(0, 1 - (variance - ideal_variance) / 50)

    def _load_chinese_stopwords(self) -> List[str]:
        """Load Chinese stopwords for analysis"""
        return [
            "的", "了", "是", "在", "有", "和", "就", "不", "人",
            "都", "一", "一个", "上", "也", "很", "到", "说", "要", "去",
            "你", "会", "着", "没有", "看", "好", "自己", "这"
        ]


class QualityMetrics:
    """Additional quality metrics"""

    @staticmethod
    def calculate_ai_content_ratio(original_text: str, edited_text: str) -> float:
        """Calculate how much content was AI-generated (0-1)"""
        if not original_text or not edited_text:
            return 0.0

        # Simple Levenshtein-based approximation
        original_words = set(original_text.split())
        edited_words = set(edited_text.split())

        if not original_words:
            return 0.0

        overlap = len(original_words & edited_words)
        return overlap / len(original_words)

    @staticmethod
    def calculate_edit_intensity(original_text: str, edited_text: str) -> float:
        """Calculate how intensive the edit was (0-1)"""
        if not original_text or not edited_text:
            return 0.0

        length_diff = abs(len(edited_text) - len(original_text))
        return min(length_diff / len(original_text), 1.0)
