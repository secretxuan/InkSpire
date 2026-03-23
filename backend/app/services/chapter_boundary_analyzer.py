"""
Intelligent Chapter Opening/Closing Quality Analysis System

This module provides comprehensive analysis of chapter boundaries (openings and closings),
ensuring strong hooks, continuity, and effective cliffhangers.

Key features:
- Opening hook strength analysis (curiosity, tension, novelty)
- Closing cliffhanger effectiveness (suspense, emotional impact)
- Continuity checking between chapters
- Pacing consistency at boundaries
- Hook/callback pattern tracking
- Transition quality assessment
- Reader engagement prediction

Round 191: 章节开头结尾质量分析系统
"""

from typing import Dict, List, Optional, Any, Tuple, Set
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import logging
import re
from collections import defaultdict, Counter

logger = logging.getLogger(__name__)


class HookType(str, Enum):
    """Types of opening hooks"""
    QUESTION = "question"  # 问句式开头
    ACTION = "action"  # 动作式开头
    DIALOGUE = "dialogue"  # 对话式开头
    SURPRISE = "surprise"  # 惊奇式开头
    ATMOSPHERE = "atmosphere"  # 氛围式开头
    SUMMARY = "summary"  # 总结式开头
    WEAK = "weak"  # 弱开头（平淡、无吸引力）


class CliffhangerType(str, Enum):
    """Types of closing cliffhangers"""
    REVELATION = "revelation"  # 揭示式悬念
    DANGER = "danger"  # 危险式悬念
    QUESTION = "question"  # 疑问式悬念
    EMOTIONAL = "emotional"  # 情感式悬念
    UNRESOLVED = "unresolved"  # 未解决式悬念
    WEAK = "weak"  # 弹结尾（平淡、无悬念）


@dataclass
class OpeningAnalysis:
    """Analysis of chapter opening"""
    chapter_number: int
    opening_text: str
    hook_type: HookType
    hook_strength: float  # 0-1

    # Metrics
    curiosity_score: float  # 0-1
    tension_score: float  # 0-1
    novelty_score: float  # 0-1
    engagement_prediction: float  # 0-1

    # Features
    has_question: bool = False
    has_action: bool = False
    has_dialogue: bool = False
    has_surprise: bool = False

    # Context
    word_count: int = 0
    sentence_count: int = 0

    # Suggestions
    suggestions: List[str] = field(default_factory=list)


@dataclass
class ClosingAnalysis:
    """Analysis of chapter closing"""
    chapter_number: int
    closing_text: str
    cliffhanger_type: CliffhangerType
    cliffhanger_strength: float  # 0-1

    # Metrics
    suspense_score: float  # 0-1
    emotional_impact: float  # 0-1
    curiosity_created: float  # 0-1

    # Features
    has_revelation: bool = False
    has_danger: bool = False
    has_question: bool = False
    has_emotional_peak: bool = False

    # Context
    word_count: int = 0
    sentence_count: int = 0

    # Suggestions
    suggestions: List[str] = field(default_factory=list)


@dataclass
class ContinuityAnalysis:
    """Analysis of continuity between chapters"""
    from_chapter: int
    to_chapter: int

    # Continuity metrics
    continuity_score: float  # 0-1
    reference_score: float  # 0-1  # References previous chapter
    transition_quality: float  # 0-1

    # Issues
    has_jarring_transition: bool = False
    missing_callback: bool = False
    timeline_gap: bool = False

    # Suggestions
    suggestions: List[str] = field(default_factory=list)


@dataclass
class ChapterBoundaryReport:
    """Comprehensive chapter boundary analysis report"""
    chapter_number: int
    overall_quality: str  # "excellent", "good", "fair", "poor"
    reader_engagement_prediction: float  # 0-1

    # Opening analysis
    opening: OpeningAnalysis

    # Closing analysis
    closing: ClosingAnalysis

    # Continuity (if applicable)
    continuity: Optional[ContinuityAnalysis] = None

    # Recommendations
    recommendations: List[str] = field(default_factory=list)


class ChapterBoundaryAnalyzer:
    """
    Chapter boundary analyzer

    Analyzes chapter openings and closings for hook strength,
    cliffhanger effectiveness, and continuity.
    """

    def __init__(self):
        """Initialize ChapterBoundaryAnalyzer"""
        # Hook patterns
        self.question_patterns = [
            r"[?？]",  # Question marks
            r"(谁|什么|哪里|为什么|怎么|如何)"  # Question words
        ]

        self.action_patterns = [
            r"(冲|跑|跳|打|杀|逃|追|攻击)",  # Action verbs
            r"突然|忽然|瞬间|立刻"  # Sudden action indicators
        ]

        self.dialogue_patterns = [
            r'["「『]',  # Quote marks
            r"(说|道|问|喊|叫|呼|笑|哭|叹|怒)"  # Dialogue tags
        ]

        self.surprise_patterns = [
            r"(竟然|居然|意想不到|没想到|震惊)",
            r"(不可思议|难以置信)"
        ]

        # Cliffhanger patterns
        self.revelation_keywords = [
            "真相", "秘密", "发现", "原来", "没想到",
            "truth", "secret", "discovery", "reveal"
        ]

        self.danger_keywords = [
            "危险", "生死", "威胁", "危机", "紧迫",
            "danger", "life and death", "threat", "crisis"
        ]

        # Weak opening/closing indicators
        self.weak_opening_patterns = [
            r"^(这是一个|那是|这是一个|关于)",  # Generic starts
            r"^(那天|那天晚上|那天早晨)"  # Vague time references
        ]

        self.weak_closing_patterns = [
            r"(就这样|一切|就这样结束了|终于)",
            r"(于是|然后|后来)"  # Weak transitions
        ]

        # Continuity indicators
        self.continuity_markers = [
            "原来", "此时", "与此同时", "就在这时",
            "meanwhile", "at that moment", "as it turned out"
        ]

    def extract_opening(
        self,
        content: str,
        max_sentences: int = 3
    ) -> str:
        """
        Extract opening from chapter content

        Args:
            content: Chapter content
            max_sentences: Maximum sentences to extract

        Returns:
            Opening text
        """
        sentences = re.split(r'[。！？.!?]', content)
        sentences = [s.strip() for s in sentences if s.strip()]

        opening_sentences = sentences[:max_sentences]
        return '。'.join(opening_sentences)

    def extract_closing(
        self,
        content: str,
        max_sentences: int = 3
    ) -> str:
        """
        Extract closing from chapter content

        Args:
            content: Chapter content
            max_sentences: Maximum sentences to extract

        Returns:
            Closing text
        """
        sentences = re.split(r'[。！？.!?]', content)
        sentences = [s.strip() for s in sentences if s.strip()]

        closing_sentences = sentences[-max_sentences:]
        return '。'.join(closing_sentences)

    def analyze_opening(
        self,
        opening_text: str,
        chapter_number: int
    ) -> OpeningAnalysis:
        """
        Analyze chapter opening

        Args:
            opening_text: Opening text
            chapter_number: Chapter number

        Returns:
            OpeningAnalysis
        """
        # Detect features
        has_question = any(
            re.search(pattern, opening_text) for pattern in self.question_patterns
        )
        has_action = any(
            re.search(pattern, opening_text) for pattern in self.action_patterns
        )
        has_dialogue = any(
            re.search(pattern, opening_text) for pattern in self.dialogue_patterns
        )
        has_surprise = any(
            re.search(pattern, opening_text) for pattern in self.surprise_patterns
        )

        # Determine hook type
        hook_type = self._determine_hook_type(
            has_question, has_action, has_dialogue, has_surprise, opening_text
        )

        # Calculate scores
        curiosity_score = self._calculate_curiosity_score(opening_text)
        tension_score = self._calculate_tension_score(opening_text)
        novelty_score = self._calculate_novelty_score(opening_text)

        hook_strength = (curiosity_score + tension_score + novelty_score) / 3

        engagement_prediction = hook_strength * 0.7 + novelty_score * 0.3

        # Count words and sentences
        word_count = len(opening_text)
        sentence_count = len(re.split(r'[。！？.!?]', opening_text))

        # Generate suggestions
        suggestions = self._generate_opening_suggestions(
            hook_type, hook_strength, curiosity_score, tension_score
        )

        return OpeningAnalysis(
            chapter_number=chapter_number,
            opening_text=opening_text,
            hook_type=hook_type,
            hook_strength=hook_strength,
            curiosity_score=curiosity_score,
            tension_score=tension_score,
            novelty_score=novelty_score,
            engagement_prediction=engagement_prediction,
            has_question=has_question,
            has_action=has_action,
            has_dialogue=has_dialogue,
            has_surprise=has_surprise,
            word_count=word_count,
            sentence_count=sentence_count,
            suggestions=suggestions
        )

    def analyze_closing(
        self,
        closing_text: str,
        chapter_number: int
    ) -> ClosingAnalysis:
        """
        Analyze chapter closing

        Args:
            closing_text: Closing text
            chapter_number: Chapter number

        Returns:
            ClosingAnalysis
        """
        # Detect features
        has_revelation = any(keyword in closing_text for keyword in self.revelation_keywords)
        has_danger = any(keyword in closing_text for keyword in self.danger_keywords)
        has_question = any(re.search(pattern, closing_text) for pattern in self.question_patterns)
        has_emotional_peak = self._has_emotional_peak(closing_text)

        # Determine cliffhanger type
        cliffhanger_type = self._determine_cliffhanger_type(
            has_revelation, has_danger, has_question, has_emotional_peak, closing_text
        )

        # Calculate scores
        suspense_score = self._calculate_suspense_score(closing_text)
        emotional_impact = self._calculate_emotional_impact(closing_text)
        curiosity_created = self._calculate_curiosity_created(closing_text)

        cliffhanger_strength = (suspense_score + emotional_impact + curiosity_created) / 3

        # Count words and sentences
        word_count = len(closing_text)
        sentence_count = len(re.split(r'[。！？.!?]', closing_text))

        # Generate suggestions
        suggestions = self._generate_closing_suggestions(
            cliffhanger_type, cliffhanger_strength, suspense_score
        )

        return ClosingAnalysis(
            chapter_number=chapter_number,
            closing_text=closing_text,
            cliffhanger_type=cliffhanger_type,
            cliffhanger_strength=cliffhanger_strength,
            suspense_score=suspense_score,
            emotional_impact=emotional_impact,
            curiosity_created=curiosity_created,
            has_revelation=has_revelation,
            has_danger=has_danger,
            has_question=has_question,
            has_emotional_peak=has_emotional_peak,
            word_count=word_count,
            sentence_count=sentence_count,
            suggestions=suggestions
        )

    def analyze_continuity(
        self,
        previous_closing: str,
        current_opening: str,
        from_chapter: int,
        to_chapter: int
    ) -> ContinuityAnalysis:
        """
        Analyze continuity between chapters

        Args:
            previous_closing: Previous chapter closing
            current_opening: Current chapter opening
            from_chapter: Previous chapter number
            to_chapter: Current chapter number

        Returns:
            ContinuityAnalysis
        """
        # Check for continuity markers
        has_markers = any(marker in current_opening for marker in self.continuity_markers)

        # Check for jarring transition (sudden topic/setting change)
        has_jarring = self._has_jarring_transition(previous_closing, current_opening)

        # Calculate scores
        reference_score = 0.5  # Base score
        if has_markers:
            reference_score += 0.3
        if not has_jarring:
            reference_score += 0.2

        transition_quality = reference_score
        continuity_score = transition_quality

        # Generate suggestions
        suggestions = []
        if has_jarring:
            suggestions.append("章节间过渡突兀，建议添加过渡句或场景衔接")
        if not has_markers:
            suggestions.append("缺少与前章的联系，可以添加承接性语句")

        return ContinuityAnalysis(
            from_chapter=from_chapter,
            to_chapter=to_chapter,
            continuity_score=continuity_score,
            reference_score=reference_score,
            transition_quality=transition_quality,
            has_jarring_transition=has_jarring,
            missing_callback=not has_markers,
            suggestions=suggestions
        )

    def generate_chapter_report(
        self,
        content: str,
        chapter_number: int,
        previous_closing: Optional[str] = None,
        from_chapter: Optional[int] = None
    ) -> ChapterBoundaryReport:
        """
        Generate comprehensive chapter boundary report

        Args:
            content: Chapter content
            chapter_number: Chapter number
            previous_closing: Previous chapter's closing (optional)
            from_chapter: Previous chapter number (optional)

        Returns:
            ChapterBoundaryReport
        """
        # Extract and analyze opening
        opening_text = self.extract_opening(content)
        opening = self.analyze_opening(opening_text, chapter_number)

        # Extract and analyze closing
        closing_text = self.extract_closing(content)
        closing = self.analyze_closing(closing_text, chapter_number)

        # Analyze continuity if previous closing provided
        continuity = None
        if previous_closing and from_chapter:
            continuity = self.analyze_continuity(
                previous_closing, opening_text, from_chapter, chapter_number
            )

        # Calculate overall quality
        overall_scores = [
            opening.hook_strength,
            closing.cliffhanger_strength
        ]

        if continuity:
            overall_scores.append(continuity.continuity_score)

        avg_score = sum(overall_scores) / len(overall_scores)

        if avg_score >= 0.8:
            overall_quality = "excellent"
        elif avg_score >= 0.6:
            overall_quality = "good"
        elif avg_score >= 0.4:
            overall_quality = "fair"
        else:
            overall_quality = "poor"

        # Predict reader engagement
        reader_engagement = (
            opening.engagement_prediction * 0.4 +
            closing.cliffhanger_strength * 0.4 +
            (continuity.continuity_score if continuity else 0.5) * 0.2
        )

        # Generate recommendations
        recommendations = self._generate_recommendations(
            opening, closing, continuity, overall_quality
        )

        return ChapterBoundaryReport(
            chapter_number=chapter_number,
            opening=opening,
            closing=closing,
            continuity=continuity,
            overall_quality=overall_quality,
            reader_engagement_prediction=reader_engagement,
            recommendations=recommendations
        )

    def _determine_hook_type(
        self,
        has_question: bool,
        has_action: bool,
        has_dialogue: bool,
        has_surprise: bool,
        text: str
    ) -> HookType:
        """Determine hook type"""
        if has_question:
            return HookType.QUESTION
        elif has_action:
            return HookType.ACTION
        elif has_dialogue:
            return HookType.DIALOGUE
        elif has_surprise:
            return HookType.SURPRISE
        elif any(re.search(pattern, text) for pattern in self.weak_opening_patterns):
            return HookType.WEAK
        else:
            return HookType.ATMOSPHERE

    def _determine_cliffhanger_type(
        self,
        has_revelation: bool,
        has_danger: bool,
        has_question: bool,
        has_emotional_peak: bool,
        text: str
    ) -> CliffhangerType:
        """Determine cliffhanger type"""
        if has_revelation:
            return CliffhangerType.REVELATION
        elif has_danger:
            return CliffhangerType.DANGER
        elif has_question:
            return CliffhangerType.QUESTION
        elif has_emotional_peak:
            return CliffhangerType.EMOTIONAL
        elif any(re.search(pattern, text) for pattern in self.weak_closing_patterns):
            return CliffhangerType.WEAK
        else:
            return CliffhangerType.UNRESOLVED

    def _calculate_curiosity_score(self, text: str) -> float:
        """Calculate curiosity score"""
        score = 0.0

        # Questions create curiosity
        if re.search(r'[?？]', text):
            score += 0.3

        # Question words
        if any(word in text for word in ["谁", "什么", "为什么", "怎么"]):
            score += 0.2

        # Uncertainty indicators
        if any(word in text for word in ["似乎", "好像", "也许", "可能"]):
            score += 0.2

        # Mystery/suspense words
        if any(word in text for word in ["秘密", "神秘", "奇怪", "不可思议"]):
            score += 0.3

        return min(1.0, score)

    def _calculate_tension_score(self, text: str) -> float:
        """Calculate tension score"""
        score = 0.0

        # Action/danger words
        if any(word in text for word in ["冲", "跑", "逃", "危险", "紧迫"]):
            score += 0.4

        # Emotional intensity
        if any(word in text for word in ["愤怒", "恐惧", "震惊", "绝望"]):
            score += 0.3

        # Stakes/urgency
        if any(word in text for word in ["必须", "马上", "生死", "关键"]):
            score += 0.3

        return min(1.0, score)

    def _calculate_novelty_score(self, text: str) -> float:
        """Calculate novelty score"""
        score = 0.5  # Base score

        # Unusual/surprising elements
        if any(word in text for word in ["突然", "意外", "没想到", "震惊"]):
            score += 0.3

        # Specific details (not generic)
        if not any(re.search(pattern, text) for pattern in self.weak_opening_patterns):
            score += 0.2

        return min(1.0, score)

    def _calculate_suspense_score(self, text: str) -> float:
        """Calculate suspense score"""
        score = 0.0

        # Danger/threat
        if any(word in text for word in self.danger_keywords):
            score += 0.4

        # Uncertainty
        if any(word in text for word in ["不知道", "不确定", "疑惑"]):
            score += 0.3

        # Questions
        if re.search(r'[?？]', text):
            score += 0.3

        return min(1.0, score)

    def _calculate_emotional_impact(self, text: str) -> float:
        """Calculate emotional impact"""
        score = 0.0

        # Strong emotions
        if any(word in text for word in ["爱", "恨", "悲伤", "绝望", "希望"]):
            score += 0.4

        # Intensity words
        if any(word in text for word in ["非常", "极其", "深深", "彻底"]):
            score += 0.3

        # Personal stake
        if any(word in text for word in ["生命", "命运", "一切"]):
            score += 0.3

        return min(1.0, score)

    def _calculate_curiosity_created(self, text: str) -> float:
        """Calculate curiosity created by closing"""
        return self._calculate_curiosity_score(text)  # Same logic

    def _has_emotional_peak(self, text: str) -> bool:
        """Check if text has emotional peak"""
        emotional_words = ["爱", "恨", "悲伤", "绝望", "愤怒", "喜悦", "震惊"]
        return any(word in text for word in emotional_words)

    def _has_jarring_transition(self, previous: str, current: str) -> bool:
        """Check if transition is jarring"""
        # Simplified: check for complete lack of connection
        return not any(marker in current for marker in self.continuity_markers)

    def _generate_opening_suggestions(
        self,
        hook_type: HookType,
        hook_strength: float,
        curiosity_score: float,
        tension_score: float
    ) -> List[str]:
        """Generate opening improvement suggestions"""
        suggestions = []

        if hook_type == HookType.WEAK:
            suggestions.append("开头过于平淡，建议使用问句、动作或对话来增强吸引力")

        if curiosity_score < 0.4:
            suggestions.append("开头缺乏悬念，建议添加疑问或神秘元素")

        if tension_score < 0.4:
            suggestions.append("开头张力不足，可以考虑从冲突或危机开始")

        if hook_strength < 0.5:
            suggestions.append("钩子强度较低，建议重新构思开头以抓住读者注意力")

        if not suggestions:
            suggestions.append("开头质量良好")

        return suggestions

    def _generate_closing_suggestions(
        self,
        cliffhanger_type: CliffhangerType,
        cliffhanger_strength: float,
        suspense_score: float
    ) -> List[str]:
        """Generate closing improvement suggestions"""
        suggestions = []

        if cliffhanger_type == CliffhangerType.WEAK:
            suggestions.append("结尾缺乏悬念，建议在关键时刻收尾，留下疑问")

        if suspense_score < 0.4:
            suggestions.append("结尾悬念不足，可以考虑揭示新信息或制造危机")

        if cliffhanger_strength < 0.5:
            suggestions.append("悬念强度较低，建议加强结尾的吸引力以促使读者继续阅读")

        if not suggestions:
            suggestions.append("结尾质量良好")

        return suggestions

    def _generate_recommendations(
        self,
        opening: OpeningAnalysis,
        closing: ClosingAnalysis,
        continuity: Optional[ContinuityAnalysis],
        overall_quality: str
    ) -> List[str]:
        """Generate overall recommendations"""
        recommendations = []

        if opening.hook_strength < 0.6:
            recommendations.append("开头需要改进以增强吸引力")

        if closing.cliffhanger_strength < 0.6:
            recommendations.append("结尾需要改进以增强悬念")

        if continuity and continuity.continuity_score < 0.6:
            recommendations.append("章节间需要更好的衔接")

        if overall_quality == "poor":
            recommendations.append("章节边界整体需要重新构思")

        if not recommendations:
            recommendations.append("章节边界质量整体良好")

        return recommendations
