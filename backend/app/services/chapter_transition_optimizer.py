"""
Chapter Transition Optimization System

This module analyzes and optimizes transitions between chapters,
ensuring smooth flow and maintaining reader engagement.

Key features:
- Chapter opening analysis (开头衔接分析)
- Chapter ending analysis (结尾悬念分析)
- Transition smoothness scoring (衔接流畅度评分)
- Context continuity checking (上下文连贯性检查)
- Transition suggestion generation (衔接建议生成)

Round 217: 章节衔接优化系统
"""

from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field
from collections import defaultdict
from enum import Enum
import re
import logging

logger = logging.getLogger(__name__)


class TransitionQuality(str, Enum):
    """Quality of chapter transition"""
    EXCELLENT = "excellent"  # 优秀
    GOOD = "good"  # 良好
    FAIR = "fair"  # 一般
    POOR = "poor"  # 较差


class OpeningType(str, Enum):
    """Types of chapter openings"""
    DIRECT_CONTINUATION = "direct_continuation"  # 直接延续
    TIME_SKIP = "time_skip"  # 时间跳跃
    SCENE_CHANGE = "scene_change"  # 场景转换
    FLASHBACK = "flashback"  # 回忆插叙
    NEW_INTRODUCTION = "new_introduction"  # 新引入
    ABRUPT = "abrupt"  # 突兀开始


class EndingType(str, Enum):
    """Types of chapter endings"""
    CLIFFHANGER = "cliffhanger"  # 悬念
    RESOLUTION = "resolution"  # 解决
    PAUSE = "pause"  # 暂停
    FADE_OUT = "fade_out"  # 淡出
    ABRUPT = "abrupt"  # 突然结束


@dataclass
class ChapterOpening:
    """Analysis of chapter opening"""
    chapter_number: int
    opening_type: OpeningType
    opening_text: str

    # Quality metrics
    context_connection: float  # 0-1, how well it connects to previous chapter
    naturalness: float  # 0-1
    reader_engagement: float  # 0-1

    # Issues
    issues: List[str]

    # Suggestions
    suggestions: List[str]


@dataclass
class ChapterEnding:
    """Analysis of chapter ending"""
    chapter_number: int
    ending_type: EndingType
    ending_text: str

    # Quality metrics
    hook_strength: float  # 0-1, how strong the hook is
    suspense_level: float  # 0-1
    satisfaction: float  # 0-1

    # Issues
    issues: List[str]

    # Suggestions
    suggestions: List[str]


@dataclass
class TransitionAnalysis:
    """Analysis of transition between two chapters"""
    from_chapter: int
    to_chapter: int

    # Types
    opening_type: OpeningType
    ending_type: EndingType

    # Quality metrics
    smoothness: float  # 0-1
    continuity: float  # 0-1
    overall_quality: TransitionQuality

    # Connection elements
    has_bridge: bool  # Whether there's a bridging element
    bridge_type: str  # Type of bridge if present

    # Issues
    issues: List[str]

    # Suggestions
    suggestions: List[str]


@dataclass
class TransitionReport:
    """Report on chapter transitions"""
    total_chapters: int
    total_transitions: int

    # Quality summary
    avg_smoothness: float
    avg_continuity: float
    overall_quality_score: float  # 0-1

    # Transition breakdown
    excellent_transitions: int
    good_transitions: int
    fair_transitions: int
    poor_transitions: int

    # Common issues
    common_issues: List[str]

    # Recommendations
    recommendations: List[str]


class OpeningAnalyzer:
    """Analyze chapter openings"""

    def __init__(self):
        """Initialize the analyzer"""
        # Bridge phrases (indicate continuation)
        self.bridge_phrases = [
            '与此同时', '在另一边', '话说', '镜头一转',
            '而在', '此时', '而在远方', '次日'
        ]

        # Time skip phrases
        self.time_skip_phrases = [
            r'[^。]{0,10}(?:后|之后|后来)',
            r'[^。]{0,10}(?:天|周|月|年)(?:后|之后)',
            r'一段时间(?:后|之后)?'
        ]

        # Scene change phrases (removed overlap with bridge_phrases)
        self.scene_change_phrases = [
            '镜头一转', '画面一转', '场景转换'
        ]

        # Flashback phrases
        self.flashback_phrases = [
            r'回忆(?:起)?',
            r'想起(?:当)?',
            r'记得(?:那(?:时|天)年)?',
            r'从前(?:，)?'
        ]

    def analyze_opening(
        self,
        opening_text: str,
        chapter_num: int,
        prev_chapter_ending: Optional[str] = None
    ) -> ChapterOpening:
        """Analyze chapter opening"""
        # Determine opening type
        opening_type = self._determine_opening_type(opening_text)

        # Calculate metrics
        context_connection = self._calculate_context_connection(opening_text, prev_chapter_ending)
        naturalness = self._calculate_naturalness(opening_text, opening_type)
        reader_engagement = self._calculate_reader_engagement(opening_text)

        # Identify issues
        issues = self._identify_issues(opening_text, opening_type, context_connection)

        # Generate suggestions
        suggestions = self._generate_suggestions(opening_type, issues)

        return ChapterOpening(
            chapter_number=chapter_num,
            opening_type=opening_type,
            opening_text=opening_text,
            context_connection=context_connection,
            naturalness=naturalness,
            reader_engagement=reader_engagement,
            issues=issues,
            suggestions=suggestions
        )

    def _determine_opening_type(self, text: str) -> OpeningType:
        """Determine type of opening"""
        # Check for flashback
        for pattern in self.flashback_phrases:
            if re.search(pattern, text):
                return OpeningType.FLASHBACK

        # Check for scene change
        for phrase in self.scene_change_phrases:
            if phrase in text:
                return OpeningType.SCENE_CHANGE

        # Check for time skip
        for pattern in self.time_skip_phrases:
            if re.search(pattern, text):
                return OpeningType.TIME_SKIP

        # Check for bridge phrases
        if any(phrase in text for phrase in self.bridge_phrases):
            return OpeningType.DIRECT_CONTINUATION

        return OpeningType.NEW_INTRODUCTION

    def _calculate_context_connection(
        self,
        opening_text: str,
        prev_ending: Optional[str]
    ) -> float:
        """Calculate connection to previous chapter"""
        if not prev_ending:
            return 0.5  # Neutral if no previous chapter

        # Check for bridge phrases
        bridge_count = sum(1 for phrase in self.bridge_phrases if phrase in opening_text)
        if bridge_count > 0:
            return 0.8

        # Check for character/plot continuity
        # Extract potential character names from both
        opening_chars = set(re.findall(r'[\u4e00-\u9fa5]{2,3}', opening_text))
        ending_chars = set(re.findall(r'[\u4e00-\u9fa5]{2,3}', prev_ending))

        overlap = opening_chars & ending_chars
        if overlap:
            return 0.7

        return 0.3

    def _calculate_naturalness(
        self,
        text: str,
        opening_type: OpeningType
    ) -> float:
        """Calculate naturalness of opening"""
        score = 0.5

        # Direct continuation is most natural
        if opening_type == OpeningType.DIRECT_CONTINUATION:
            score = 0.8
        # Abrupt is least natural
        elif opening_type == OpeningType.ABRUPT:
            score = 0.3

        return score

    def _calculate_reader_engagement(self, text: str) -> float:
        """Calculate reader engagement"""
        engagement = 0.3  # Base

        # Hooks and questions
        if '？' in text or '?' in text:
            engagement += 0.2

        # Action and conflict
        action_words = ['战斗', '冲突', '面对', '遭遇']
        if any(word in text for word in action_words):
            engagement += 0.2

        return min(1.0, engagement)

    def _identify_issues(
        self,
        text: str,
        opening_type: OpeningType,
        context_connection: float
    ) -> List[str]:
        """Identify issues in opening"""
        issues = []

        if opening_type == OpeningType.ABRUPT:
            issues.append("章节开头突兀，缺乏过渡")

        if context_connection < 0.4:
            issues.append("与前章缺乏关联")

        if len(text) < 10:
            issues.append("开头过短，缺乏必要信息")

        return issues

    def _generate_suggestions(
        self,
        opening_type: OpeningType,
        issues: List[str]
    ) -> List[str]:
        """Generate improvement suggestions"""
        suggestions = []

        if opening_type == OpeningType.ABRUPT:
            suggestions.append("添加过渡语句，如'与此同时'或'次日清晨'")

        if "缺乏关联" in ' '.join(issues):
            suggestions.append("增加与前章的情节或角色关联")

        if "开头过短" in ' '.join(issues):
            suggestions.append("补充必要的时间、地点或角色信息")

        return suggestions


class EndingAnalyzer:
    """Analyze chapter endings"""

    def __init__(self):
        """Initialize the analyzer"""
        # Cliffhanger indicators
        self.cliffhanger_patterns = [
            r'[^。]{5,30}\?',
            r'[^。]{5,30}(?:突然|忽然|意外)',
            r'[^。]{5,30}(?:但是|然而|可是)',
            r'[^。]{5,30}(?:发现|意识到)'
        ]

        # Resolution indicators
        self.resolution_patterns = [
            r'(?:终于|最终|成功|完成|结束)',
            r'(?:解决|和解|胜利)'
        ]

    def analyze_ending(
        self,
        ending_text: str,
        chapter_num: int
    ) -> ChapterEnding:
        """Analyze chapter ending"""
        # Determine ending type
        ending_type = self._determine_ending_type(ending_text)

        # Calculate metrics
        hook_strength = self._calculate_hook_strength(ending_text, ending_type)
        suspense_level = self._calculate_suspense_level(ending_text)
        satisfaction = self._calculate_satisfaction(ending_text, ending_type)

        # Identify issues
        issues = self._identify_issues(ending_text, ending_type)

        # Generate suggestions
        suggestions = self._generate_suggestions(ending_type, issues)

        return ChapterEnding(
            chapter_number=chapter_num,
            ending_type=ending_type,
            ending_text=ending_text,
            hook_strength=hook_strength,
            suspense_level=suspense_level,
            satisfaction=satisfaction,
            issues=issues,
            suggestions=suggestions
        )

    def _determine_ending_type(self, text: str) -> EndingType:
        """Determine type of ending"""
        # Check for cliffhanger
        for pattern in self.cliffhanger_patterns:
            if re.search(pattern, text):
                return EndingType.CLIFFHANGER

        # Check for resolution
        for pattern in self.resolution_patterns:
            if re.search(pattern, text):
                return EndingType.RESOLUTION

        # Check for pause
        pause_indicators = ['暂时', '等待', '未完']
        if any(indicator in text for indicator in pause_indicators):
            return EndingType.PAUSE

        # Default
        return EndingType.FADE_OUT

    def _calculate_hook_strength(self, text: str, ending_type: EndingType) -> float:
        """Calculate strength of ending hook"""
        if ending_type == EndingType.CLIFFHANGER:
            return 0.9
        elif ending_type == EndingType.RESOLUTION:
            return 0.3
        else:
            return 0.5

    def _calculate_suspense_level(self, text: str) -> float:
        """Calculate suspense level"""
        suspense = 0.3  # Base

        # Question marks
        if '？' in text or '?' in text:
            suspense += 0.3

        # Mystery words
        mystery_words = ['秘密', '未知', '疑惑', '奇怪']
        if any(word in text for word in mystery_words):
            suspense += 0.2

        return min(1.0, suspense)

    def _calculate_satisfaction(self, text: str, ending_type: EndingType) -> float:
        """Calculate reader satisfaction with ending"""
        if ending_type == EndingType.RESOLUTION:
            return 0.8
        elif ending_type == EndingType.CLIFFHANGER:
            return 0.4  # Mixed - creates tension but not satisfaction
        else:
            return 0.5

    def _identify_issues(self, text: str, ending_type: EndingType) -> List[str]:
        """Identify issues in ending"""
        issues = []

        if ending_type == EndingType.ABRUPT:
            issues.append("结尾突兀，缺乏收尾")

        if ending_type == EndingType.FADE_OUT:
            issues.append("结尾平淡，缺乏吸引力")

        if len(text) < 10:
            issues.append("结尾过短，缺乏内容")

        return issues

    def _generate_suggestions(self, ending_type: EndingType, issues: List[str]) -> List[str]:
        """Generate improvement suggestions"""
        suggestions = []

        if ending_type == EndingType.FADE_OUT:
            suggestions.append("增加悬念或冲突，让结尾更有吸引力")

        if "结尾突兀" in ' '.join(issues):
            suggestions.append("添加适当的收尾或过渡")

        if "结尾过短" in ' '.join(issues):
            suggestions.append("扩展结尾内容，增加细节或情感")

        return suggestions


class TransitionAnalyzer:
    """Analyze transitions between chapters"""

    def __init__(self):
        """Initialize the analyzer"""
        self.opening_analyzer = OpeningAnalyzer()
        self.ending_analyzer = EndingAnalyzer()

    def analyze_transition(
        self,
        prev_chapter_content: str,
        curr_chapter_content: str,
        from_chapter: int,
        to_chapter: int
    ) -> TransitionAnalysis:
        """Analyze transition between two chapters"""
        # Extract ending (last 100 chars)
        ending_text = prev_chapter_content[-100:] if len(prev_chapter_content) > 100 else prev_chapter_content

        # Extract opening (first 100 chars)
        opening_text = curr_chapter_content[:100] if len(curr_chapter_content) > 100 else curr_chapter_content

        # Analyze opening
        opening = self.opening_analyzer.analyze_opening(opening_text, to_chapter, ending_text)

        # Analyze ending
        ending = self.ending_analyzer.analyze_ending(ending_text, from_chapter)

        # Calculate transition quality
        smoothness = self._calculate_smoothness(opening, ending)
        continuity = self._calculate_continuity(opening, ending)

        # Determine overall quality
        overall_quality = self._determine_quality(smoothness, continuity)

        # Check for bridge
        has_bridge = opening.opening_type == OpeningType.DIRECT_CONTINUATION
        bridge_type = opening.opening_type.value if has_bridge else ""

        # Collect issues
        issues = opening.issues + ending.issues
        if smoothness < 0.5:
            issues.append("衔接不流畅")

        # Collect suggestions
        suggestions = opening.suggestions + ending.suggestions

        return TransitionAnalysis(
            from_chapter=from_chapter,
            to_chapter=to_chapter,
            opening_type=opening.opening_type,
            ending_type=ending.ending_type,
            smoothness=smoothness,
            continuity=continuity,
            overall_quality=overall_quality,
            has_bridge=has_bridge,
            bridge_type=bridge_type,
            issues=issues,
            suggestions=suggestions
        )

    def _calculate_smoothness(
        self,
        opening: ChapterOpening,
        ending: ChapterEnding
    ) -> float:
        """Calculate smoothness of transition"""
        # Base smoothness
        smoothness = 0.5

        # Direct continuation is smoother
        if opening.opening_type == OpeningType.DIRECT_CONTINUATION:
            smoothness += 0.3

        # Abrupt opening reduces smoothness
        if opening.opening_type == OpeningType.ABRUPT:
            smoothness -= 0.3

        # Cliffhanger ending leads to expectation
        if ending.ending_type == EndingType.CLIFFHANGER:
            smoothness += 0.1

        return max(0.0, min(1.0, smoothness))

    def _calculate_continuity(
        self,
        opening: ChapterOpening,
        ending: ChapterEnding
    ) -> float:
        """Calculate continuity of transition"""
        return opening.context_connection

    def _determine_quality(
        self,
        smoothness: float,
        continuity: float
    ) -> TransitionQuality:
        """Determine overall transition quality"""
        score = (smoothness + continuity) / 2

        if score >= 0.8:
            return TransitionQuality.EXCELLENT
        elif score >= 0.6:
            return TransitionQuality.GOOD
        elif score >= 0.4:
            return TransitionQuality.FAIR
        else:
            return TransitionQuality.POOR


class ChapterTransitionOptimizer:
    """Main chapter transition optimization system"""

    def __init__(self):
        """Initialize the optimizer"""
        self.transition_analyzer = TransitionAnalyzer()
        self.transitions: List[TransitionAnalysis] = []

    def analyze_all_transitions(
        self,
        chapters: Dict[int, str]
    ) -> TransitionReport:
        """Analyze all chapter transitions"""
        # Clear previous transitions
        self.transitions = []

        # Analyze each transition
        chapter_nums = sorted(chapters.keys())
        for i in range(len(chapter_nums) - 1):
            from_ch = chapter_nums[i]
            to_ch = chapter_nums[i + 1]

            transition = self.transition_analyzer.analyze_transition(
                chapters[from_ch],
                chapters[to_ch],
                from_ch,
                to_ch
            )

            self.transitions.append(transition)

        # Generate report
        return self._generate_report(chapters)

    def _generate_report(
        self,
        chapters: Dict[int, str]
    ) -> TransitionReport:
        """Generate transition report"""
        total_chapters = len(chapters)
        total_transitions = len(self.transitions)

        if total_transitions == 0:
            return TransitionReport(
                total_chapters=total_chapters,
                total_transitions=0,
                avg_smoothness=0.5,
                avg_continuity=0.5,
                overall_quality_score=0.5,
                excellent_transitions=0,
                good_transitions=0,
                fair_transitions=0,
                poor_transitions=0,
                common_issues=[],
                recommendations=["需要至少2个章节来分析衔接"]
            )

        # Calculate averages
        avg_smoothness = sum(t.smoothness for t in self.transitions) / total_transitions
        avg_continuity = sum(t.continuity for t in self.transitions) / total_transitions
        overall_score = (avg_smoothness + avg_continuity) / 2

        # Count by quality
        excellent = sum(1 for t in self.transitions if t.overall_quality == TransitionQuality.EXCELLENT)
        good = sum(1 for t in self.transitions if t.overall_quality == TransitionQuality.GOOD)
        fair = sum(1 for t in self.transitions if t.overall_quality == TransitionQuality.FAIR)
        poor = sum(1 for t in self.transitions if t.overall_quality == TransitionQuality.POOR)

        # Identify common issues
        all_issues = []
        for t in self.transitions:
            all_issues.extend(t.issues)

        issue_counter = defaultdict(int)
        for issue in all_issues:
            issue_counter[issue] += 1

        common_issues = [issue for issue, count in sorted(issue_counter.items(), key=lambda x: x[1], reverse=True)[:5]]

        # Generate recommendations
        recommendations = self._generate_recommendations(
            excellent, good, fair, poor, common_issues
        )

        return TransitionReport(
            total_chapters=total_chapters,
            total_transitions=total_transitions,
            avg_smoothness=avg_smoothness,
            avg_continuity=avg_continuity,
            overall_quality_score=overall_score,
            excellent_transitions=excellent,
            good_transitions=good,
            fair_transitions=fair,
            poor_transitions=poor,
            common_issues=common_issues,
            recommendations=recommendations
        )

    def _generate_recommendations(
        self,
        excellent: int,
        good: int,
        fair: int,
        poor: int,
        common_issues: List[str]
    ) -> List[str]:
        """Generate improvement recommendations"""
        recommendations = []

        if poor > 0:
            recommendations.append(f"有{poor}个章节衔接质量较差，需要重点优化")

        if fair > good:
            recommendations.append("部分章节衔接质量一般，建议增加过渡语句")

        if "缺乏过渡" in ' '.join(common_issues):
            recommendations.append("多处缺乏过渡，建议使用时间标记或场景转换语")

        if "缺乏关联" in ' '.join(common_issues):
            recommendations.append("加强章节间的情节和角色关联")

        if excellent + good >= fair + poor:
            recommendations.append("整体衔接质量良好，继续保持")

        if not recommendations:
            recommendations.append("章节衔接整体尚可")

        return recommendations
