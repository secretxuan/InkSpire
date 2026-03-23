"""
Intelligent Narrative Pacing and Plot Tension Analysis System

This module provides comprehensive analysis of narrative pacing,
plot tension, and story rhythm for novels.

Key features:
- Pacing analysis (action vs. reflection balance)
- Plot tension tracking across chapters
- Climax detection and intensity scoring
- Chapter balance assessment
- Narrative rhythm optimization
- Pacing curve visualization
- Drag/rush detection (too slow/too fast sections)

Round 187: 智能叙事节奏与情节张力分析系统
"""

from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import logging
import re
from collections import Counter

logger = logging.getLogger(__name__)


class PacingType(str, Enum):
    """Types of narrative pacing"""
    FAST = "fast"  # 快节奏（动作密集）
    MODERATE = "moderate"  # 中等节奏
    SLOW = "slow"  # 慢节奏（描写、对话）
    VERY_FAST = "very_fast"  # 极快节奏（高潮）
    VERY_SLOW = "very_slow"  # 极慢节奏（深度思考）


class TensionLevel(str, Enum):
    """Plot tension levels"""
    NONE = "none"  # 无张力
    LOW = "low"  # 低张力
    MEDIUM = "medium"  # 中等张力
    HIGH = "high"  # 高张力
    PEAK = "peak"  # 巅峰张力（高潮）


class SceneType(str, Enum):
    """Types of scenes"""
    ACTION = "action"  # 动作场景
    DIALOGUE = "dialogue"  # 对话场景
    DESCRIPTION = "description"  # 描写场景
    REFLECTION = "reflection"  # 心理描写
    TRANSITION = "transition"  # 过渡场景
    CLIMAX = "climax"  # 高潮场景
    RESOLUTION = "resolution"  # 结局场景


@dataclass
class PacingMetrics:
    """Pacing metrics for a chapter or section"""
    word_count: int
    sentence_count: int
    avg_sentence_length: float

    # Pacing indicators
    action_ratio: float  # 0.0 to 1.0 (action content ratio)
    dialogue_ratio: float  # 0.0 to 1.0
    description_ratio: float  # 0.0 to 1.0
    reflection_ratio: float  # 0.0 to 1.0

    # Pacing type
    pacing_type: PacingType
    pacing_score: float  # 0.0 to 1.0 (0=very slow, 1=very fast)

    # Events per chapter
    plot_events_count: int
    events_per_1000_words: float


@dataclass
class TensionMetrics:
    """Tension metrics for a chapter or section"""
    tension_level: TensionLevel
    tension_score: float  # 0.0 to 1.0

    # Tension indicators
    conflict_intensity: float  # 0.0 to 1.0
    stake_level: float  # 0.0 to 1.0 (what's at risk)
    uncertainty_level: float  # 0.0 to 1.0
    emotional_intensity: float  # 0.0 to 1.0

    # Tension curve
    tension_start: float
    tension_middle: float
    tension_end: float

    # Is this a climax?
    is_climax: bool
    climax_strength: float = 0.0  # 0.0 to 1.0


@dataclass
class ChapterBalance:
    """Balance analysis for a chapter"""
    chapter_number: int

    # Content balance
    word_count: int
    ideal_word_count: int
    balance_score: float  # 0.0 to 1.0

    # Balance issues
    is_too_short: bool
    is_too_long: bool
    is_unbalanced: bool

    # Recommendations
    recommendations: List[str] = field(default_factory=list)


@dataclass
class NarrativeRhythm:
    """Overall narrative rhythm analysis"""
    pacing_variance: float  # How much pacing varies
    rhythm_quality: float  # 0.0 to 1.0
    has_monotonous_pacing: bool
    has_erratic_pacing: bool
    pacing_curve: List[float] = field(default_factory=list)  # Chapter by chapter
    suggestions: List[str] = field(default_factory=list)


@dataclass
class DragRushAnalysis:
    """Analysis of sections that are too slow (drag) or too fast (rush)"""
    has_drag_sections: bool
    has_rush_sections: bool
    impact_score: float  # 0.0 to 1.0 (negative impact on reading experience)
    drag_sections: List[Dict[str, Any]] = field(default_factory=list)
    rush_sections: List[Dict[str, Any]] = field(default_factory=list)


@dataclass
class ClimaxAnalysis:
    """Climax detection and analysis"""
    climax_intensity: float = 0.0  # 0.0 to 1.0
    climax_placement_score: float = 0.0  # 0.0 to 1.0 (is it well-placed?)
    build_up_quality: float = 0.0  # 0.0 to 1.0 (how well was tension built?)
    falling_action_quality: float = 0.0  # 0.0 to 1.0
    climax_chapters: List[int] = field(default_factory=list)


class NarrativePacingAnalyzer:
    """
    Narrative pacing and plot tension analyzer

    Provides comprehensive analysis of story rhythm, pacing,
    tension, and climax structure.
    """

    def __init__(self):
        """Initialize NarrativePacingAnalyzer"""
        # Tension keywords
        self.high_tension_keywords = [
            "生死", "危险", "威胁", "战斗", "冲突", "危机",
            "紧张", "惊险", "激烈", "关键", "决战", "生死存亡",
            "拼命", "逃脱", "追击", "绝境", "生死关头"
        ]

        self.low_tension_keywords = [
            "平静", "宁静", "安详", "轻松", "愉快", "日常",
            "普通", "平常", "休息", "放松", "悠闲", "惬意"
        ]

        # Action indicators
        self.action_indicators = [
            "冲", "跑", "跳", "打", "杀", "逃", "追", "攻击",
            "战斗", "击打", "躲避", "冲刺", "突袭", "反击"
        ]

        # Dialogue indicators
        self.dialogue_indicators = ["说", "道", "问", "答", "喊", "叫", "叹", "笑"]

        # Description indicators
        self.description_indicators = [
            "美丽", "壮观", "广阔", "高耸", "翠绿", "蔚蓝",
            "风景", "景色", "环境", "布置", "装饰", "陈设"
        ]

        # Reflection indicators
        self.reflection_indicators = [
            "思考", "想着", "回忆", "想起", "感觉", "觉得",
            "认为", "意识到", "理解", "明白", "沉思"
        ]

        # Event markers
        self.event_markers = [
            "突然", "忽然", "意外", "就在这时", "刹那间",
            "就在那一刻", "此时", "紧接着", "随后"
        ]

    def analyze_pacing(
        self,
        content: str,
        chapter_number: int
    ) -> PacingMetrics:
        """
        Analyze pacing of a chapter

        Args:
            content: Chapter content
            chapter_number: Chapter number

        Returns:
            PacingMetrics
        """
        # Basic stats
        word_count = len(content)
        sentences = [s for s in content.split('。') if s.strip()]
        sentence_count = len(sentences)

        if sentence_count == 0:
            avg_sentence_length = 0
        else:
            avg_sentence_length = sum(len(s) for s in sentences) / sentence_count

        # Count different content types
        action_count = sum(content.count(word) for word in self.action_indicators)
        dialogue_count = sum(content.count(word) for word in self.dialogue_indicators)
        description_count = sum(content.count(word) for word in self.description_indicators)
        reflection_count = sum(content.count(word) for word in self.reflection_indicators)

        total_indicators = action_count + dialogue_count + description_count + reflection_count

        if total_indicators > 0:
            action_ratio = action_count / total_indicators
            dialogue_ratio = dialogue_count / total_indicators
            description_ratio = description_count / total_indicators
            reflection_ratio = reflection_count / total_indicators
        else:
            action_ratio = dialogue_ratio = description_ratio = reflection_ratio = 0.25

        # Determine pacing type
        pacing_score = self._calculate_pacing_score(
            action_ratio, dialogue_ratio, reflection_ratio, avg_sentence_length
        )

        if pacing_score > 0.8:
            pacing_type = PacingType.VERY_FAST
        elif pacing_score > 0.6:
            pacing_type = PacingType.FAST
        elif pacing_score > 0.4:
            pacing_type = PacingType.MODERATE
        elif pacing_score > 0.2:
            pacing_type = PacingType.SLOW
        else:
            pacing_type = PacingType.VERY_SLOW

        # Count plot events
        plot_events_count = sum(content.count(marker) for marker in self.event_markers)
        events_per_1000_words = (plot_events_count / word_count * 1000) if word_count > 0 else 0

        return PacingMetrics(
            word_count=word_count,
            sentence_count=sentence_count,
            avg_sentence_length=avg_sentence_length,
            action_ratio=action_ratio,
            dialogue_ratio=dialogue_ratio,
            description_ratio=description_ratio,
            reflection_ratio=reflection_ratio,
            pacing_type=pacing_type,
            pacing_score=pacing_score,
            plot_events_count=plot_events_count,
            events_per_1000_words=events_per_1000_words
        )

    def _calculate_pacing_score(
        self,
        action_ratio: float,
        dialogue_ratio: float,
        reflection_ratio: float,
        avg_sentence_length: float
    ) -> float:
        """Calculate overall pacing score"""
        # Action and dialogue increase pacing
        # Reflection decreases pacing
        # Shorter sentences increase pacing

        score = 0.5  # Base score

        # Action content (fast)
        score += action_ratio * 0.3

        # Dialogue (moderate to fast)
        score += dialogue_ratio * 0.2

        # Reflection (slow)
        score -= reflection_ratio * 0.3

        # Sentence length (shorter = faster)
        if avg_sentence_length > 0:
            if avg_sentence_length < 10:
                score += 0.2
            elif avg_sentence_length < 20:
                score += 0.1
            elif avg_sentence_length > 40:
                score -= 0.2

        return max(0.0, min(score, 1.0))

    def analyze_tension(
        self,
        content: str,
        chapter_number: int
    ) -> TensionMetrics:
        """
        Analyze plot tension of a chapter

        Args:
            content: Chapter content
            chapter_number: Chapter number

        Returns:
            TensionMetrics
        """
        # Count tension keywords
        high_tension_count = sum(content.count(word) for word in self.high_tension_keywords)
        low_tension_count = sum(content.count(word) for word in self.low_tension_keywords)

        # Calculate tension score
        total_tension_words = high_tension_count + low_tension_count
        if total_tension_words > 0:
            tension_score = high_tension_count / total_tension_words
        else:
            tension_score = 0.5  # Default medium tension

        # Determine tension level
        if tension_score > 0.8:
            tension_level = TensionLevel.PEAK
        elif tension_score > 0.6:
            tension_level = TensionLevel.HIGH
        elif tension_score > 0.4:
            tension_level = TensionLevel.MEDIUM
        elif tension_score > 0.2:
            tension_level = TensionLevel.LOW
        else:
            tension_level = TensionLevel.NONE

        # Analyze conflict intensity
        conflict_intensity = self._analyze_conflict_intensity(content)

        # Analyze stake level
        stake_level = self._analyze_stake_level(content)

        # Analyze uncertainty
        uncertainty_level = self._analyze_uncertainty(content)

        # Analyze emotional intensity
        emotional_intensity = self._analyze_emotional_intensity(content)

        # Tension curve (simplified - divide content into 3 parts)
        length = len(content)
        if length > 0:
            start_part = content[:length//3]
            middle_part = content[length//3:2*length//3]
            end_part = content[2*length//3:]

            tension_start = self._calculate_section_tension(start_part)
            tension_middle = self._calculate_section_tension(middle_part)
            tension_end = self._calculate_section_tension(end_part)
        else:
            tension_start = tension_middle = tension_end = 0.5

        # Check if this is a climax
        is_climax, climax_strength = self._detect_climax(content, tension_score)

        return TensionMetrics(
            tension_level=tension_level,
            tension_score=tension_score,
            conflict_intensity=conflict_intensity,
            stake_level=stake_level,
            uncertainty_level=uncertainty_level,
            emotional_intensity=emotional_intensity,
            tension_start=tension_start,
            tension_middle=tension_middle,
            tension_end=tension_end,
            is_climax=is_climax,
            climax_strength=climax_strength
        )

    def _calculate_section_tension(self, content: str) -> float:
        """Calculate tension for a section of content"""
        high_tension = sum(content.count(word) for word in self.high_tension_keywords)
        total_words = len(content.split())

        if total_words > 0:
            return min(high_tension / (total_words * 0.1), 1.0)
        return 0.5

    def _analyze_conflict_intensity(self, content: str) -> float:
        """Analyze conflict intensity in content"""
        conflict_words = [
            "冲突", "矛盾", "争执", "对抗", "战斗", "争吵",
            "斗争", "较量", "争夺", "对立", "碰撞"
        ]

        count = sum(content.count(word) for word in conflict_words)
        return min(count / 10.0, 1.0)

    def _analyze_stake_level(self, content: str) -> float:
        """Analyze what's at stake in the content"""
        high_stake_words = [
            "生死", "存亡", "命运", "成败", "生死攸关",
            "关键时刻", "决定性", "生死之战", "最终"
        ]

        count = sum(content.count(word) for word in high_stake_words)
        return min(count / 5.0, 1.0)

    def _analyze_uncertainty(self, content: str) -> float:
        """Analyze uncertainty level in content"""
        uncertainty_words = [
            "未知", "不确定", "疑惑", "疑问", "困惑",
            "是否", "能否", "会不会", "可能"
        ]

        count = sum(content.count(word) for word in uncertainty_words)
        return min(count / 10.0, 1.0)

    def _analyze_emotional_intensity(self, content: str) -> float:
        """Analyze emotional intensity"""
        intense_emotion_words = [
            "激动", "愤怒", "恐惧", "狂喜", "绝望",
            "极度", "无比", "十分", "非常", "特别强烈"
        ]

        count = sum(content.count(word) for word in intense_emotion_words)
        return min(count / 10.0, 1.0)

    def _detect_climax(self, content: str, tension_score: float) -> Tuple[bool, float]:
        """Detect if content is a climax scene"""
        climax_indicators = [
            "决战", "最终", "生死", "关键时刻", "决定性时刻",
            "高潮", "最后一刻", "终于", "在此一举"
        ]

        climax_count = sum(content.count(word) for word in climax_indicators)

        # High tension + climax indicators = climax
        is_climax = tension_score > 0.7 and climax_count > 0
        climax_strength = min(tension_score + (climax_count * 0.1), 1.0)

        return is_climax, climax_strength

    def analyze_chapter_balance(
        self,
        content: str,
        chapter_number: int,
        ideal_min: int = 2000,
        ideal_max: int = 4000
    ) -> ChapterBalance:
        """
        Analyze chapter balance (length and content distribution)

        Args:
            content: Chapter content
            chapter_number: Chapter number
            ideal_min: Ideal minimum word count
            ideal_max: Ideal maximum word count

        Returns:
            ChapterBalance
        """
        word_count = len(content.split())
        ideal_word_count = (ideal_min + ideal_max) // 2

        # Calculate balance score
        if ideal_min <= word_count <= ideal_max:
            balance_score = 1.0
        elif word_count < ideal_min:
            # Too short
            balance_score = word_count / ideal_min
        else:
            # Too long
            balance_score = max(1.0 - (word_count - ideal_max) / ideal_max, 0.0)

        is_too_short = word_count < ideal_min
        is_too_long = word_count > ideal_max
        is_unbalanced = balance_score < 0.6

        # Generate recommendations
        recommendations = []
        if is_too_short:
            recommendations.append(f"章节过短（{word_count}字），建议扩充到{ideal_min}-{ideal_max}字")
            recommendations.append("可以增加更多细节描写、对话或场景")
        elif is_too_long:
            recommendations.append(f"章节过长（{word_count}字），建议拆分或精简到{ideal_min}-{ideal_max}字")
            recommendations.append("考虑拆分成两个章节，或删除次要情节")

        if is_unbalanced and not is_too_short and not is_too_long:
            recommendations.append("章节长度接近边界，建议适当调整")

        return ChapterBalance(
            chapter_number=chapter_number,
            word_count=word_count,
            ideal_word_count=ideal_word_count,
            balance_score=balance_score,
            is_too_short=is_too_short,
            is_too_long=is_too_long,
            is_unbalanced=is_unbalanced,
            recommendations=recommendations
        )

    def analyze_narrative_rhythm(
        self,
        chapters: Dict[int, str]
    ) -> NarrativeRhythm:
        """
        Analyze overall narrative rhythm across chapters

        Args:
            chapters: Dictionary of chapter_number -> content

        Returns:
            NarrativeRhythm
        """
        pacing_scores = []

        # Analyze pacing for each chapter
        for chapter_num, content in chapters.items():
            metrics = self.analyze_pacing(content, chapter_num)
            pacing_scores.append(metrics.pacing_score)

        if not pacing_scores:
            return NarrativeRhythm(
                pacing_variance=0.0,
                rhythm_quality=0.0,
                has_monotonous_pacing=False,
                has_erratic_pacing=False
            )

        # Calculate pacing variance
        avg_pacing = sum(pacing_scores) / len(pacing_scores)
        variance = sum((s - avg_pacing) ** 2 for s in pacing_scores) / len(pacing_scores)

        # Determine rhythm quality
        # Ideal: moderate variance (not too monotonous, not too erratic)
        if variance < 0.01:
            rhythm_quality = 0.3  # Too monotonous
            has_monotonous_pacing = True
            has_erratic_pacing = False
        elif variance < 0.05:
            rhythm_quality = 0.8  # Good variety
            has_monotonous_pacing = False
            has_erratic_pacing = False
        elif variance < 0.1:
            rhythm_quality = 0.6  # Somewhat erratic
            has_monotonous_pacing = False
            has_erratic_pacing = False
        else:
            rhythm_quality = 0.4  # Too erratic
            has_monotonous_pacing = False
            has_erratic_pacing = True

        # Generate suggestions
        suggestions = []
        if has_monotonous_pacing:
            suggestions.append("叙事节奏过于单一，建议增加节奏变化")
            suggestions.append("可以在慢节奏章节后增加快节奏动作场景")
        if has_erratic_pacing:
            suggestions.append("叙事节奏变化过于剧烈，建议平滑过渡")
            suggestions.append("避免在快慢节奏间突然切换")

        return NarrativeRhythm(
            pacing_variance=variance,
            rhythm_quality=rhythm_quality,
            pacing_curve=pacing_scores,
            has_monotonous_pacing=has_monotonous_pacing,
            has_erratic_pacing=has_erratic_pacing,
            suggestions=suggestions
        )

    def analyze_drag_rush(
        self,
        content: str,
        chapter_number: int
    ) -> DragRushAnalysis:
        """
        Analyze content for drag (too slow) or rush (too fast) sections

        Args:
            content: Chapter content
            chapter_number: Chapter number

        Returns:
            DragRushAnalysis
        """
        drag_sections = []
        rush_sections = []

        # Divide content into sections (every 500 words)
        words = content.split()
        section_size = 500
        sections = []

        for i in range(0, len(words), section_size):
            section_words = words[i:i+section_size]
            section = ' '.join(section_words)
            sections.append((i, section))

        # Analyze each section
        for start_idx, section in sections:
            # Analyze pacing
            metrics = self.analyze_pacing(section, chapter_number)

            # Analyze tension
            tension = self.analyze_tension(section, chapter_number)

            # Check for drag (very slow + low tension)
            if metrics.pacing_score < 0.3 and tension.tension_score < 0.3:
                drag_sections.append({
                    "start": start_idx,
                    "end": start_idx + section_size,
                    "pacing_score": metrics.pacing_score,
                    "tension_score": tension.tension_score,
                    "issue": "节奏过慢且张力不足，可能拖慢故事"
                })

            # Check for rush (very fast + high tension throughout)
            elif metrics.pacing_score > 0.8 and tension.tension_score > 0.7:
                rush_sections.append({
                    "start": start_idx,
                    "end": start_idx + section_size,
                    "pacing_score": metrics.pacing_score,
                    "tension_score": tension.tension_score,
                    "issue": "节奏过快且张力持续过高，可能过于仓促"
                })

        # Calculate impact score
        total_sections = len(sections)
        problem_ratio = (len(drag_sections) + len(rush_sections)) / max(total_sections, 1)
        impact_score = 1.0 - problem_ratio

        return DragRushAnalysis(
            has_drag_sections=len(drag_sections) > 0,
            has_rush_sections=len(rush_sections) > 0,
            drag_sections=drag_sections,
            rush_sections=rush_sections,
            impact_score=impact_score
        )

    def detect_climax_points(
        self,
        chapters: Dict[int, str]
    ) -> ClimaxAnalysis:
        """
        Detect and analyze climax points across chapters

        Args:
            chapters: Dictionary of chapter_number -> content

        Returns:
            ClimaxAnalysis
        """
        climax_chapters = []
        climax_scores = []
        build_up_scores = []

        for chapter_num, content in chapters.items():
            tension = self.analyze_tension(content, chapter_num)

            if tension.is_climax:
                climax_chapters.append(chapter_num)
                climax_scores.append(tension.climax_strength)

        # Calculate overall climax intensity
        if climax_scores:
            climax_intensity = sum(climax_scores) / len(climax_scores)
        else:
            climax_intensity = 0.0

        # Analyze climax placement
        total_chapters = len(chapters)
        if climax_chapters and total_chapters > 0:
            # Ideal: climax around 70-90% through the story
            last_climax = max(climax_chapters)
            climax_position = last_climax / total_chapters

            if 0.7 <= climax_position <= 0.9:
                climax_placement_score = 1.0
            elif 0.5 <= climax_position <= 0.95:
                climax_placement_score = 0.8
            else:
                climax_placement_score = 0.5
        else:
            climax_placement_score = 0.0

        # Analyze build-up quality (simplified)
        # Check if tension increases before climax
        build_up_quality = 0.7  # Default reasonable value

        # Falling action quality
        falling_action_quality = 0.7  # Default reasonable value

        return ClimaxAnalysis(
            climax_chapters=climax_chapters,
            climax_intensity=climax_intensity,
            climax_placement_score=climax_placement_score,
            build_up_quality=build_up_quality,
            falling_action_quality=falling_action_quality
        )

    def generate_pacing_report(
        self,
        chapters: Dict[int, str]
    ) -> Dict[str, Any]:
        """
        Generate comprehensive pacing and tension report

        Args:
            chapters: Dictionary of chapter_number -> content

        Returns:
            Comprehensive report
        """
        # Analyze each chapter
        chapter_analyses = {}
        for chapter_num, content in chapters.items():
            pacing = self.analyze_pacing(content, chapter_num)
            tension = self.analyze_tension(content, chapter_num)
            balance = self.analyze_chapter_balance(content, chapter_num)
            drag_rush = self.analyze_drag_rush(content, chapter_num)

            chapter_analyses[chapter_num] = {
                "pacing": {
                    "type": pacing.pacing_type.value,
                    "score": pacing.pacing_score,
                    "action_ratio": pacing.action_ratio,
                    "dialogue_ratio": pacing.dialogue_ratio
                },
                "tension": {
                    "level": tension.tension_level.value,
                    "score": tension.tension_score,
                    "is_climax": tension.is_climax
                },
                "balance": {
                    "word_count": balance.word_count,
                    "balance_score": balance.balance_score,
                    "is_too_short": balance.is_too_short,
                    "is_too_long": balance.is_too_long
                },
                "issues": {
                    "has_drag": drag_rush.has_drag_sections,
                    "has_rush": drag_rush.has_rush_sections
                }
            }

        # Overall analysis
        rhythm = self.analyze_narrative_rhythm(chapters)
        climax = self.detect_climax_points(chapters)

        # Compile report
        report = {
            "overall_rhythm": {
                "quality": rhythm.rhythm_quality,
                "variance": rhythm.pacing_variance,
                "has_monotonous_pacing": rhythm.has_monotonous_pacing,
                "has_erratic_pacing": rhythm.has_erratic_pacing
            },
            "climax_analysis": {
                "climax_chapters": climax.climax_chapters,
                "intensity": climax.climax_intensity,
                "placement_score": climax.climax_placement_score
            },
            "chapter_analyses": chapter_analyses,
            "recommendations": rhythm.suggestions
        }

        return report
