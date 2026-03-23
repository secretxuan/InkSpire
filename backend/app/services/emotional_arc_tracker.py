"""
Emotional Arc Tracking System

This module provides intelligent emotional arc tracking to ensure
consistent and engaging emotional progression throughout novels.

Key features:
- Emotional tone analysis per chapter (joy, sadness, tension, etc.)
- Emotional arc mapping across story
- Emotional inconsistency detection
- Pacing analysis for emotional beats
- Emotional climax identification
- Character emotional response tracking

Round 199: 情感弧线追踪系统
"""

from typing import Dict, List, Optional, Set, Tuple, Any
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import logging
from collections import defaultdict
from statistics import mean

logger = logging.getLogger(__name__)


class EmotionType(str, Enum):
    """Types of emotions"""
    JOY = "joy"  # 喜悦
    SADNESS = "sadness"  # 悲伤
    ANGER = "anger"  # 愤怒
    FEAR = "fear"  # 恐惧
    SURPRISE = "surprise"  # 惊讶
    DISGUST = "disgust"  # 厌恶
    ANTICIPATION = "anticipation"  # 期待
    TRUST = "trust"  # 信任
    LOVE = "love"  # 爱
    HATE = "hate"  # 恨
    TENSION = "tension"  # 紧张
    RELIEF = "relief"  # 释然
    HOPE = "hope"  # 希望
    DESPAIR = "despair"  # 绝望
    NEUTRAL = "neutral"  # 中性


class EmotionalIntensity(str, Enum):
    """Intensity levels for emotions"""
    VERY_LOW = "very_low"  # 微弱
    LOW = "low"  # 低
    MODERATE = "moderate"  # 中等
    HIGH = "high"  # 高
    VERY_HIGH = "very_high"  # 非常强
    OVERWHELMING = "overwhelming"  # 压倒性


class ArcProblemType(str, Enum):
    """Types of emotional arc problems"""
    FLAT_ARC = "flat_arc"  # Emotional arc too flat
    SUDDEN_JUMP = "sudden_jump"  # Sudden emotional change
    INCONSISTENT_RESPONSE = "inconsistent_response"  # Character responds inconsistently
    MISSED_CLIMAX = "missed_climax"  # Missed emotional climax opportunity
    POOR_PACING = "poor_pacing"  # Emotional beats poorly paced
    REPETITIVE = "repetitive"  # Same emotion repeated too much
    ABRUPT_END = "abrupt_end"  # Emotional arc ends abruptly


@dataclass
class EmotionalState:
    """Emotional state of a chapter or scene"""
    chapter_number: int

    # Primary emotions
    primary_emotion: EmotionType = EmotionType.NEUTRAL
    primary_intensity: EmotionalIntensity = EmotionalIntensity.MODERATE

    # Secondary emotions
    secondary_emotions: Dict[EmotionType, float] = field(default_factory=dict)  # emotion -> intensity (0-1)

    # Overall emotional tone (0-1)
    positive_affect: float = 0.5  # Positive vs negative
    arousal: float = 0.5  # High energy vs low energy
    tension: float = 0.0  # Tension level

    # Context
    emotional_beats: List[str] = field(default_factory=list)  # Key emotional moments
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class EmotionalTransition:
    """Transition between emotional states"""
    from_chapter: int
    to_chapter: int
    from_emotion: EmotionType
    to_emotion: EmotionType

    # Analysis
    smoothness: float = 0.0  # 0-1, how smooth the transition is
    justification: str = ""  # Why the transition makes sense
    is_abrupt: bool = False
    confidence: float = 0.0


@dataclass
class ArcProblem:
    """Detected problem in emotional arc"""
    problem_type: ArcProblemType
    chapter_number: int
    severity: str  # "critical", "high", "medium", "low"

    # Details
    description: str = ""
    current_emotion: EmotionType = EmotionType.NEUTRAL
    expected_emotion: Optional[EmotionType] = None

    # Suggestions
    suggestions: List[str] = field(default_factory=list)

    # Metadata
    detected_at: datetime = field(default_factory=datetime.now)


@dataclass
class EmotionalArcReport:
    """Comprehensive emotional arc analysis"""
    total_chapters: int = 0
    overall_positive_affect: float = 0.0  # Average positive affect
    overall_tension: float = 0.0  # Average tension

    # Emotional progression
    chapter_states: Dict[int, EmotionalState] = field(default_factory=dict)
    transitions: List[EmotionalTransition] = field(default_factory=list)

    # Problems detected
    problems: List[ArcProblem] = field(default_factory=list)
    problems_by_type: Dict[ArcProblemType, int] = field(default_factory=dict)

    # Key moments
    emotional_climaxes: List[int] = field(default_factory=list)  # Chapter numbers
    lowest_points: List[int] = field(default_factory=list)  # Chapter numbers
    turning_points: List[int] = field(default_factory=list)  # Chapter numbers

    # Arc analysis
    arc_type: str = ""  # "rising", "falling", "u-shaped", "inverted-u", "flat", etc.
    arc_quality_score: float = 0.0  # 0-1

    # Recommendations
    recommendations: List[str] = field(default_factory=list)

    generated_at: datetime = field(default_factory=datetime.now)


class EmotionalAnalyzer:
    """
    Analyze emotional content of chapters

    Extracts and scores emotional states from text.
    """

    def __init__(self):
        """Initialize EmotionalAnalyzer"""
        # Emotion keywords (simplified - would use NLP in production)
        self.emotion_keywords = {
            EmotionType.JOY: ["快乐", "高兴", "喜悦", "开心", "幸福", "愉快", "欢乐"],
            EmotionType.SADNESS: ["悲伤", "难过", "痛苦", "伤心", "哀伤", "痛苦"],
            EmotionType.ANGER: ["愤怒", "生气", "恼怒", "暴怒", "怒火"],
            EmotionType.FEAR: ["恐惧", "害怕", "惊恐", "担忧", "不安"],
            EmotionType.SURPRISE: ["惊讶", "震惊", "意外", "吃惊"],
            EmotionType.TENSION: ["紧张", "紧绷", "压抑", "焦虑"],
            EmotionType.HOPE: ["希望", "期待", "盼望"],
            EmotionType.DESPAIR: ["绝望", "失望", "无望"],
            EmotionType.LOVE: ["爱", "喜爱", "深情"],
            EmotionType.HATE: ["恨", "憎恨", "厌恶"],
        }

        # Intensity indicators
        self.intensity_keywords = {
            EmotionalIntensity.VERY_HIGH: ["极其", "非常", "特别", "无比"],
            EmotionalIntensity.HIGH: ["很", "十分", "相当"],
            EmotionalIntensity.MODERATE: ["有些", "有点"],
            EmotionalIntensity.LOW: ["略微", "稍微"],
        }

    def analyze_chapter_emotion(
        self,
        chapter_number: int,
        content: str
    ) -> EmotionalState:
        """
        Analyze emotional state of a chapter

        Args:
            chapter_number: Chapter number
            content: Chapter text content

        Returns:
            EmotionalState
        """
        # Count emotion keywords
        emotion_counts = defaultdict(int)
        for emotion_type, keywords in self.emotion_keywords.items():
            for keyword in keywords:
                emotion_counts[emotion_type] += content.count(keyword)

        # Determine primary emotion
        if emotion_counts:
            primary_emotion = max(emotion_counts, key=emotion_counts.get)
            max_count = emotion_counts[primary_emotion]
        else:
            primary_emotion = EmotionType.NEUTRAL
            max_count = 0

        # Determine intensity (simplified)
        if max_count > 5:
            intensity = EmotionalIntensity.HIGH
        elif max_count > 2:
            intensity = EmotionalIntensity.MODERATE
        elif max_count > 0:
            intensity = EmotionalIntensity.LOW
        else:
            intensity = EmotionalIntensity.VERY_LOW

        # Calculate positive affect (simplified)
        positive_emotions = {EmotionType.JOY, EmotionType.LOVE, EmotionType.HOPE, EmotionType.TRUST}
        negative_emotions = {EmotionType.SADNESS, EmotionType.ANGER, EmotionType.FEAR, EmotionType.DESPAIR, EmotionType.HATE}

        positive_score = sum(emotion_counts[e] for e in positive_emotions)
        negative_score = sum(emotion_counts[e] for e in negative_emotions)

        total = positive_score + negative_score
        if total > 0:
            positive_affect = positive_score / total
        else:
            positive_affect = 0.5  # Neutral

        # Calculate tension
        tension_score = emotion_counts[EmotionType.TENSION] + emotion_counts[EmotionType.FEAR]
        tension = min(1.0, tension_score / 10.0) if tension_score > 0 else 0.0

        # Calculate arousal (energy level)
        high_arousal = {EmotionType.ANGER, EmotionType.FEAR, EmotionType.SURPRISE, EmotionType.JOY}
        low_arousal = {EmotionType.SADNESS, EmotionType.DESPAIR, EmotionType.NEUTRAL}

        high_score = sum(emotion_counts[e] for e in high_arousal)
        low_score = sum(emotion_counts[e] for e in low_arousal)

        total_arousal = high_score + low_score
        if total_arousal > 0:
            arousal = high_score / total_arousal
        else:
            arousal = 0.5

        return EmotionalState(
            chapter_number=chapter_number,
            primary_emotion=primary_emotion,
            primary_intensity=intensity,
            secondary_emotions=dict(emotion_counts),
            positive_affect=positive_affect,
            arousal=arousal,
            tension=tension
        )


class ArcValidator:
    """
    Validate emotional arc consistency

    Detects problems and inconsistencies in emotional progression.
    """

    def __init__(self):
        """Initialize ArcValidator"""
        self.states: Dict[int, EmotionalState] = {}

    def validate_arc(
        self,
        chapter_states: Dict[int, EmotionalState]
    ) -> List[ArcProblem]:
        """
        Validate emotional arc across all chapters

        Args:
            chapter_states: Emotional state per chapter

        Returns:
            List of detected problems
        """
        self.states = chapter_states
        problems = []

        if not chapter_states:
            return problems

        # Check for flat arc
        flat_problems = self._check_flat_arc()
        problems.extend(flat_problems)

        # Check for sudden jumps
        jump_problems = self._check_sudden_jumps()
        problems.extend(jump_problems)

        # Check for missed climaxes
        climax_problems = self._check_missed_climaxes()
        problems.extend(climax_problems)

        # Check for poor pacing
        pacing_problems = self._check_pacing()
        problems.extend(pacing_problems)

        # Check for repetitive emotions
        repetitive_problems = self._check_repetitive()
        problems.extend(repetitive_problems)

        return problems

    def _check_flat_arc(self) -> List[ArcProblem]:
        """Check if emotional arc is too flat"""
        problems = []

        if len(self.states) < 3:
            return problems

        # Calculate variance in emotions
        emotions = [state.primary_emotion for state in self.states.values()]

        # Count unique emotions
        unique_emotions = set(emotions)

        if len(unique_emotions) <= 2:
            # Too few emotional variations
            problem = ArcProblem(
                problem_type=ArcProblemType.FLAT_ARC,
                chapter_number=len(self.states),
                severity="medium",
                description="情感弧线过于平缓，缺乏变化",
                current_emotion=emotions[0] if emotions else EmotionType.NEUTRAL,
                suggestions=[
                    "考虑增加情感变化，让读者体验更丰富的情感",
                    "在适当位置引入情感转折点",
                    "深化角色的情感反应"
                ]
            )
            problems.append(problem)

        return problems

    def _check_sudden_jumps(self) -> List[ArcProblem]:
        """Check for sudden emotional jumps"""
        problems = []
        chapter_numbers = sorted(self.states.keys())

        for i in range(len(chapter_numbers) - 1):
            current_chapter = chapter_numbers[i]
            next_chapter = chapter_numbers[i + 1]

            current_state = self.states[current_chapter]
            next_state = self.states[next_chapter]

            # Check for emotion change without justification
            if current_state.primary_emotion != next_state.primary_emotion:
                # Check if transition is justified (simplified)
                if not self._is_transition_justified(current_state, next_state):
                    problem = ArcProblem(
                        problem_type=ArcProblemType.SUDDEN_JUMP,
                        chapter_number=next_chapter,
                        severity="high",
                        description=f"情感从{current_state.primary_emotion.value}突然变为{next_state.primary_emotion.value}",
                        current_emotion=next_state.primary_emotion,
                        expected_emotion=current_state.primary_emotion,
                        suggestions=[
                            f"添加过渡场景或情节来合理化情感变化",
                            f"增加角色的内心独白来解释情感转变",
                            "考虑使用渐进式的情感转变"
                        ]
                    )
                    problems.append(problem)

        return problems

    def _is_transition_justified(
        self,
        from_state: EmotionalState,
        to_state: EmotionalState
    ) -> bool:
        """Check if emotional transition is justified"""
        # Simplified logic - in production would analyze plot events

        # Certain transitions are generally acceptable
        acceptable_transitions = {
            (EmotionType.JOY, EmotionType.SADNESS),  # Tragedy
            (EmotionType.SADNESS, EmotionType.JOY),  # Recovery
            (EmotionType.FEAR, EmotionType.RELIEF),  # Resolution
            (EmotionType.TENSION, EmotionType.JOY),  # Success
        }

        return (from_state.primary_emotion, to_state.primary_emotion) in acceptable_transitions

    def _check_missed_climaxes(self) -> List[ArcProblem]:
        """Check for missed emotional climax opportunities"""
        problems = []
        chapter_numbers = sorted(self.states.keys())

        if len(chapter_numbers) < 5:
            return problems

        # Look for buildup without climax
        # Simplified: check if tension builds then drops without peak

        max_tension = max(state.tension for state in self.states.values())

        if max_tension < 0.7:
            # Never reached high tension - might be missing climax
            problem = ArcProblem(
                problem_type=ArcProblemType.MISSED_CLIMAX,
                chapter_number=len(chapter_numbers),
                severity="medium",
                description="故事可能缺少情感高潮",
                suggestions=[
                    "考虑在故事中段或后段增加紧张情节",
                    "创建一个让所有冲突爆发的关键时刻",
                    "让角色面临重大考验"
                ]
            )
            problems.append(problem)

        return problems

    def _check_pacing(self) -> List[ArcProblem]:
        """Check emotional pacing"""
        problems = []

        # Check if emotions change too frequently
        chapter_numbers = sorted(self.states.keys())

        if len(chapter_numbers) >= 5:
            # Count emotion changes
            changes = 0
            for i in range(len(chapter_numbers) - 1):
                if self.states[chapter_numbers[i]].primary_emotion != \
                   self.states[chapter_numbers[i + 1]].primary_emotion:
                    changes += 1

            # Too many changes = poor pacing
            if changes > len(chapter_numbers) * 0.6:  # More than 60% of transitions
                problem = ArcProblem(
                    problem_type=ArcProblemType.POOR_PACING,
                    chapter_number=len(chapter_numbers),
                    severity="medium",
                    description=f"情感变化过于频繁（{changes}次变化）",
                    suggestions=[
                        "减少情感变化频率，让情感有充分时间发展",
                        "在每个情感状态停留更长时间",
                        "确保情感变化有充分理由"
                    ]
                )
                problems.append(problem)

        return problems

    def _check_repetitive(self) -> List[ArcProblem]:
        """Check for repetitive emotions"""
        problems = []

        # Count consecutive same emotions
        chapter_numbers = sorted(self.states.keys())

        emotion_runs = defaultdict(int)
        current_run = 1
        current_emotion = None

        for chapter_num in chapter_numbers:
            emotion = self.states[chapter_num].primary_emotion

            if emotion == current_emotion:
                current_run += 1
            else:
                if current_emotion:
                    emotion_runs[current_emotion] = max(emotion_runs[current_emotion], current_run)
                current_emotion = emotion
                current_run = 1

        # Check for long runs
        for emotion, run_length in emotion_runs.items():
            if run_length >= 4:  # 4+ chapters of same emotion
                problem = ArcProblem(
                    problem_type=ArcProblemType.REPETITIVE,
                    chapter_number=len(chapter_numbers),
                    severity="low",
                    description=f"情感{emotion.value}重复出现{run_length}章",
                    current_emotion=emotion,
                    suggestions=[
                        f"在连续{emotion.value}情感中引入变化",
                        "添加次要情感来丰富情感层次",
                        "通过情节发展推动情感变化"
                    ]
                )
                problems.append(problem)

        return problems


class EmotionalArcSystem:
    """
    Main system for emotional arc tracking

    Combines analysis and validation for comprehensive arc management.
    """

    def __init__(self):
        """Initialize EmotionalArcSystem"""
        self.analyzer = EmotionalAnalyzer()
        self.validator = ArcValidator()

    def analyze_novel(
        self,
        chapters: Dict[int, str]
    ) -> EmotionalArcReport:
        """
        Analyze emotional arc for entire novel

        Args:
            chapters: Dictionary of chapter_number -> content

        Returns:
            EmotionalArcReport
        """
        # Analyze each chapter
        chapter_states = {}
        for chapter_num in sorted(chapters.keys()):
            content = chapters[chapter_num]
            state = self.analyzer.analyze_chapter_emotion(chapter_num, content)
            chapter_states[chapter_num] = state

        # Validate arc
        problems = self.validator.validate_arc(chapter_states)

        # Generate transitions
        transitions = self._generate_transitions(chapter_states)

        # Identify key moments
        climaxes = self._identify_climaxes(chapter_states)
        lowest_points = self._identify_lowest_points(chapter_states)
        turning_points = self._identify_turning_points(chapter_states)

        # Determine arc type
        arc_type = self._determine_arc_type(chapter_states)

        # Calculate quality score
        quality_score = self._calculate_quality_score(chapter_states, problems)

        # Calculate overall metrics
        if chapter_states:
            overall_positive = mean(s.positive_affect for s in chapter_states.values())
            overall_tension = mean(s.tension for s in chapter_states.values())
        else:
            overall_positive = 0.5
            overall_tension = 0.0

        # Count problems by type
        problems_by_type = defaultdict(int)
        for problem in problems:
            problems_by_type[problem.problem_type] += 1

        # Generate recommendations
        recommendations = self._generate_recommendations(problems, arc_type, quality_score)

        return EmotionalArcReport(
            total_chapters=len(chapters),
            overall_positive_affect=overall_positive,
            overall_tension=overall_tension,
            chapter_states=chapter_states,
            transitions=transitions,
            problems=problems,
            problems_by_type=dict(problems_by_type),
            emotional_climaxes=climaxes,
            lowest_points=lowest_points,
            turning_points=turning_points,
            arc_type=arc_type,
            arc_quality_score=quality_score,
            recommendations=recommendations
        )

    def _generate_transitions(
        self,
        chapter_states: Dict[int, EmotionalState]
    ) -> List[EmotionalTransition]:
        """Generate emotional transitions between chapters"""
        transitions = []
        chapter_numbers = sorted(chapter_states.keys())

        for i in range(len(chapter_numbers) - 1):
            from_chapter = chapter_numbers[i]
            to_chapter = chapter_numbers[i + 1]

            from_state = chapter_states[from_chapter]
            to_state = chapter_states[to_chapter]

            # Calculate smoothness (simplified)
            if from_state.primary_emotion == to_state.primary_emotion:
                smoothness = 1.0
            else:
                # Check if transition is acceptable
                if self.validator._is_transition_justified(from_state, to_state):
                    smoothness = 0.7
                else:
                    smoothness = 0.3

            transition = EmotionalTransition(
                from_chapter=from_chapter,
                to_chapter=to_chapter,
                from_emotion=from_state.primary_emotion,
                to_emotion=to_state.primary_emotion,
                smoothness=smoothness,
                is_abrupt=smoothness < 0.5
            )
            transitions.append(transition)

        return transitions

    def _identify_climaxes(
        self,
        chapter_states: Dict[int, EmotionalState]
    ) -> List[int]:
        """Identify emotional climax chapters"""
        climaxes = []

        # Find chapters with highest tension or arousal
        max_tension = 0
        max_arousal = 0

        for state in chapter_states.values():
            max_tension = max(max_tension, state.tension)
            max_arousal = max(max_arousal, state.arousal)

        # Chapters near peaks are climaxes
        for chapter_num, state in chapter_states.items():
            if state.tension >= max_tension * 0.8 or state.arousal >= max_arousal * 0.8:
                climaxes.append(chapter_num)

        return sorted(climaxes)

    def _identify_lowest_points(
        self,
        chapter_states: Dict[int, EmotionalState]
    ) -> List[int]:
        """Identify emotional low points"""
        lowest = []

        # Find chapters with lowest positive affect
        min_positive = 1.0

        for state in chapter_states.values():
            min_positive = min(min_positive, state.positive_affect)

        # Chapters near minimum are low points
        for chapter_num, state in chapter_states.items():
            if state.positive_affect <= min_positive + 0.1:
                lowest.append(chapter_num)

        return sorted(lowest)

    def _identify_turning_points(
        self,
        chapter_states: Dict[int, EmotionalState]
    ) -> List[int]:
        """Identify emotional turning points"""
        turning_points = []
        chapter_numbers = sorted(chapter_states.keys())

        for i in range(1, len(chapter_numbers) - 1):
            prev_chapter = chapter_numbers[i - 1]
            current_chapter = chapter_numbers[i]
            next_chapter = chapter_numbers[i + 1]

            prev_emotion = chapter_states[prev_chapter].primary_emotion
            current_emotion = chapter_states[current_chapter].primary_emotion
            next_emotion = chapter_states[next_chapter].primary_emotion

            # Turning point: emotion changes and stays changed
            if current_emotion != prev_emotion and current_emotion != next_emotion:
                turning_points.append(current_chapter)

        return turning_points

    def _determine_arc_type(
        self,
        chapter_states: Dict[int, EmotionalState]
    ) -> str:
        """Determine the type of emotional arc"""
        if not chapter_states:
            return "unknown"

        chapter_numbers = sorted(chapter_states.keys())
        if len(chapter_numbers) < 3:
            return "short"

        # Get positive affect values
        values = [chapter_states[ch].positive_affect for ch in chapter_numbers]

        first_third = values[:len(values)//3]
        middle_third = values[len(values)//3:2*len(values)//3]
        last_third = values[2*len(values)//3:]

        avg_first = mean(first_third) if first_third else 0.5
        avg_middle = mean(middle_third) if middle_third else 0.5
        avg_last = mean(last_third) if last_third else 0.5

        # Classify arc type
        if avg_first < avg_middle < avg_last:
            return "rising"  # 上升弧线
        elif avg_first > avg_middle > avg_last:
            return "falling"  # 下降弧线
        elif avg_first > avg_middle and avg_middle < avg_last:
            return "u_shaped"  # U型弧线
        elif avg_first < avg_middle and avg_middle > avg_last:
            return "inverted_u"  # 倒U型弧线
        else:
            return "flat"  # 平缓弧线

    def _calculate_quality_score(
        self,
        chapter_states: Dict[int, EmotionalState],
        problems: List[ArcProblem]
    ) -> float:
        """Calculate overall arc quality score"""
        if not chapter_states:
            return 0.0

        # Base score
        score = 1.0

        # Penalize problems
        for problem in problems:
            if problem.severity == "critical":
                score -= 0.2
            elif problem.severity == "high":
                score -= 0.1
            elif problem.severity == "medium":
                score -= 0.05
            elif problem.severity == "low":
                score -= 0.02

        return max(0.0, score)

    def _generate_recommendations(
        self,
        problems: List[ArcProblem],
        arc_type: str,
        quality_score: float
    ) -> List[str]:
        """Generate improvement recommendations"""
        recommendations = []

        if quality_score > 0.8:
            recommendations.append("情感弧线质量优秀，继续保持。")
            return recommendations

        if quality_score < 0.4:
            recommendations.append("情感弧线需要重大改进：")

        # Add specific recommendations based on problems
        problem_types = {p.problem_type for p in problems}

        if ArcProblemType.FLAT_ARC in problem_types:
            recommendations.append("- 增加情感变化和转折点")

        if ArcProblemType.SUDDEN_JUMP in problem_types:
            recommendations.append("- 添加过渡场景来平滑情感转换")

        if ArcProblemType.MISSED_CLIMAX in problem_types:
            recommendations.append("- 在故事中后段创建情感高潮")

        if ArcProblemType.POOR_PACING in problem_types:
            recommendations.append("- 调整情感节奏，避免变化过快")

        return recommendations
