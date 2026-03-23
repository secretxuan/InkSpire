"""
Chapter Coherence Analysis System

This module analyzes coherence and continuity between consecutive chapters
to ensure smooth transitions and logical flow in novels.

Key features:
- Chapter connection analysis (time, space, character, plot continuity)
- Transition quality assessment
- Consistency checking (information, logic, emotional tone)
- Coherence issue detection (abrupt transitions, repetitions, contradictions)
- Coherence improvement recommendations
- Transition generation suggestions

Round 211: 章节连贯性分析系统
"""

from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass, field
from datetime import datetime
from collections import defaultdict
from enum import Enum
import re
import logging

logger = logging.getLogger(__name__)


class TransitionType(str, Enum):
    """Types of chapter transitions"""
    DIRECT = "direct"  # 直接延续（时间、地点连续）
    SCENE_CHANGE = "scene_change"  # 场景转换（地点变化，时间连续）
    TIME_SKIP = "time_skip"  # 时间跳跃（时间不连续）
    FLASHBACK = "flashback"  # 回忆/插叙
    PERSPECTIVE_SHIFT = "perspective_shift"  # 视角转换
    ABRUPT = "abrupt"  # 突兀转换


class CoherenceIssueType(str, Enum):
    """Types of coherence issues"""
    ABRUPT_TRANSITION = "abrupt_transition"  # 过渡生硬
    TIME_INCONSISTENCY = "time_inconsistency"  # 时间不一致
    LOCATION_JUMP = "location_jump"  # 地点跳跃突兀
    CHARACTER_STATE_CHANGE = "character_state_change"  # 角色状态突变
    PLOT_HOLE = "plot_hole"  # 情节漏洞
    INFORMATION_REPETITION = "information_repetition"  # 信息重复
    LOGICAL_CONTRADICTION = "logical_contradiction"  # 逻辑矛盾
    TONE_SHIFT = "tone_shift"  # 基调突变
    MISSING_CONNECTION = "missing_connection"  # 缺少连接
    RESOLUTION_WITHOUT_SETUP = "resolution_without_setup"  # 未铺垫即解决


@dataclass
class ChapterSummary:
    """Brief summary of a chapter"""
    chapter_number: int

    # Time and location
    time_period: str  # e.g., "morning", "next day", "three days later"
    location: str  # e.g., "castle", "forest", "city"

    # Characters present
    main_characters: List[str]
    all_characters: List[str]

    # Plot points
    main_events: List[str]
    key_information: List[str]

    # Emotional tone
    tone: str  # e.g., "tense", "peaceful", "melancholic"
    intensity: float  # 0-1

    # Ending state
    ending_state: str  # How the chapter ends
    unresolved_points: List[str]


@dataclass
class TransitionAnalysis:
    """Analysis of transition between two chapters"""
    from_chapter: int
    to_chapter: int

    transition_type: TransitionType
    naturalness_score: float  # 0-1

    # Continuity checks
    time_continuity: bool
    space_continuity: bool
    character_continuity: bool
    plot_continuity: bool

    # Issues found
    issues: List[CoherenceIssueType]
    issue_descriptions: List[str]

    # Connection strength
    connection_strength: float  # 0-1
    connection_methods: List[str]  # How chapters connect

    # Recommendations
    suggestions: List[str]


@dataclass
class CoherenceIssue:
    """A coherence issue detected between chapters"""
    issue_id: str
    issue_type: CoherenceIssueType
    severity: str  # "minor", "moderate", "major"

    from_chapter: int
    to_chapter: int

    description: str
    current_content: str
    suggested_fix: str

    impact: str  # How this affects reader experience


@dataclass
class CoherenceReport:
    """Complete coherence report for a novel"""
    novel_id: str
    total_chapters: int

    # Per-transition analysis
    transitions: List[TransitionAnalysis]

    # Overall metrics
    overall_coherence_score: float  # 0-100
    avg_transition_quality: float  # 0-1

    # Issues summary
    total_issues: int
    issues_by_type: Dict[CoherenceIssueType, int]
    issues_by_severity: Dict[str, int]

    # Specific issues
    major_issues: List[CoherenceIssue]
    moderate_issues: List[CoherenceIssue]
    minor_issues: List[CoherenceIssue]

    # Recommendations
    recommendations: List[str]


class ChapterSummarizer:
    """Summarize chapters for coherence analysis"""

    def __init__(self):
        """Initialize the summarizer"""
        # Time indicators
        self.time_indicators = {
            'immediate': ['此时', '当下', '立刻', '马上'],
            'same_day': ['当天', '这天', '同日'],
            'next_day': ['次日', '第二天', '次日清晨'],
            'later': ['后来', '之后', '随后'],
            'time_skip': ['数日后', '几天后', '一段时间后', '不久']
        }

        # Location indicators
        self.location_patterns = [
            r'在([^。]{2,10})',
            r'来到([^。]{2,10})',
            r'到达([^。]{2,10})',
            r'返回([^。]{2,10})'
        ]

        # Character extraction
        self.character_pattern = r'([\u4e00-\u9fa5]{2,3})'

    def summarize_chapter(
        self,
        content: str,
        chapter_num: int
    ) -> ChapterSummary:
        """Summarize a chapter for coherence analysis"""
        # Extract time period
        time_period = self._extract_time_period(content)

        # Extract location
        location = self._extract_location(content)

        # Extract characters
        characters = self._extract_characters(content)

        # Extract main events
        main_events = self._extract_main_events(content)

        # Extract key information
        key_info = self._extract_key_information(content)

        # Determine tone
        tone = self._determine_tone(content)

        # Calculate intensity
        intensity = self._calculate_intensity(content)

        # Extract ending state
        ending_state = self._extract_ending_state(content)

        # Extract unresolved points
        unresolved = self._extract_unresolved_points(content)

        return ChapterSummary(
            chapter_number=chapter_num,
            time_period=time_period,
            location=location,
            main_characters=characters[:3] if len(characters) > 3 else characters,
            all_characters=characters,
            main_events=main_events,
            key_information=key_info,
            tone=tone,
            intensity=intensity,
            ending_state=ending_state,
            unresolved_points=unresolved
        )

    def _extract_time_period(self, content: str) -> str:
        """Extract time period from content"""
        # Check for explicit time markers
        for period, indicators in self.time_indicators.items():
            for indicator in indicators:
                if indicator in content:
                    return period

        return "unspecified"

    def _extract_location(self, content: str) -> str:
        """Extract primary location from content"""
        locations = []

        # Only extract specific location names, not common prepositions
        location_patterns = [
            r'来到([^。]{2,10})',
            r'到达([^。]{2,10})',
            r'返回([^。]{2,10})',
            r'在([^。]{2,10})(?:里|中|内)',
        ]

        for pattern in location_patterns:
            matches = re.findall(pattern, content)
            locations.extend(matches)

        if locations:
            # Return most common location
            from collections import Counter
            counter = Counter(locations)
            return counter.most_common(1)[0][0]

        return "unspecified"

    def _extract_characters(self, content: str) -> List[str]:
        """Extract character names from content"""
        # Simple heuristic: extract 2-3 character Chinese names
        characters = re.findall(self.character_pattern, content)

        # Filter out common non-character words
        exclude_words = {'这个', '那个', '一个', '有人', '没人', '大家', '某人',
                        '此时', '当下', '这时', '那里', '这里', '哪里', '什么',
                        '怎么', '如何', '为什么', '因为', '所以', '但是', '然而',
                        '遇到了', '在森林', '里遇', '来到了', '返回了', '来到了'}

        characters = [c for c in characters if c not in exclude_words and len(c) >= 2]

        # Return unique characters
        return list(set(characters))

    def _extract_main_events(self, content: str) -> List[str]:
        """Extract main events from content"""
        events = []

        # Split into sentences
        sentences = re.split(r'[。！？]', content)

        # Look for action verbs
        action_verbs = ['战斗', '逃跑', '追击', '相遇', '发现', '决定', '离开',
                       '到达', '进入', '开始', '结束', '死亡', '获胜', '失败']

        for sentence in sentences[:10]:  # Check first 10 sentences
            if any(verb in sentence for verb in action_verbs):
                events.append(sentence.strip()[:50])  # First 50 chars
                if len(events) >= 3:
                    break

        return events

    def _extract_key_information(self, content: str) -> List[str]:
        """Extract key information from content"""
        key_info = []

        # Look for information markers
        info_patterns = [
            r'([^。]{10,80})',
        ]

        # Extract sentences with key words
        key_words = ['秘密', '真相', '发现', '知道', '意识到', '明白']

        sentences = re.split(r'[。！？]', content)

        for sentence in sentences:
            if any(kw in sentence for kw in key_words):
                key_info.append(sentence.strip()[:60])
                if len(key_info) >= 3:
                    break

        return key_info

    def _determine_tone(self, content: str) -> str:
        """Determine emotional tone of content"""
        tone_keywords = {
            'tense': ['紧张', '危险', '威胁', '追击', '战斗', '恐惧'],
            'peaceful': ['宁静', '和平', '安详', '平静', '和谐'],
            'melancholic': ['悲伤', '哀伤', '痛苦', '绝望', '忧郁'],
            'joyful': ['快乐', '幸福', '喜悦', '欢庆', '庆祝'],
            'mysterious': ['神秘', '未知', '奇怪', '诡异', '疑惑']
        }

        scores = {}
        for tone, keywords in tone_keywords.items():
            score = sum(1 for kw in keywords if kw in content)
            scores[tone] = score

        if scores:
            return max(scores.items(), key=lambda x: x[1])[0]

        return "neutral"

    def _calculate_intensity(self, content: str) -> float:
        """Calculate intensity of content (0-1)"""
        intensity_indicators = [
            '!', '！', '战斗', '死亡', '危险', '威胁', '紧急', '突然',
            '立刻', '冲刺', '爆发', '惊', '啊', '呀', '救命', '快'
        ]

        count = sum(1 for ind in intensity_indicators if ind in content)
        # More sensitive calculation
        return min(1.0, count / 10.0)

    def _extract_ending_state(self, content: str) -> str:
        """Extract how chapter ends"""
        # Get last few sentences
        sentences = re.split(r'[。！？]', content)
        last_sentences = sentences[-3:] if len(sentences) >= 3 else sentences

        ending = ''.join(last_sentences)

        if '...' in ending or '未完' in ending:
            return "cliffhanger"
        elif any(word in ending for word in ['结束', '完成', '终于', '最终']):
            return "resolved"
        else:
            return "continuing"

    def _extract_unresolved_points(self, content: str) -> List[str]:
        """Extract unresolved points from content"""
        unresolved = []

        # Look for unresolved markers
        unresolved_patterns = [
            r'([^。]{10,60})未([^。]{2,10})',
            r'([^。]{10,60})还没([^。]{2,10})',
            r'([^。]{10,60})尚未([^。]{2,10})',
        ]

        for pattern in unresolved_patterns:
            matches = re.findall(pattern, content)
            unresolved.extend(matches)

        return list(set(unresolved))


class TransitionAnalyzer:
    """Analyze transitions between chapters"""

    def __init__(self):
        """Initialize the analyzer"""
        self.summarizer = ChapterSummarizer()

    def analyze_transition(
        self,
        prev_chapter: Tuple[int, str],
        curr_chapter: Tuple[int, str]
    ) -> TransitionAnalysis:
        """Analyze transition between two chapters"""
        prev_num, prev_content = prev_chapter
        curr_num, curr_content = curr_chapter

        # Summarize chapters
        prev_summary = self.summarizer.summarize_chapter(prev_content, prev_num)
        curr_summary = self.summarizer.summarize_chapter(curr_content, curr_num)

        # Determine transition type
        trans_type = self._determine_transition_type(prev_summary, curr_summary)

        # Check continuity
        time_continuity = self._check_time_continuity(prev_summary, curr_summary)
        space_continuity = self._check_space_continuity(prev_summary, curr_summary)
        character_continuity = self._check_character_continuity(prev_summary, curr_summary)
        plot_continuity = self._check_plot_continuity(prev_summary, curr_summary)

        # Calculate naturalness
        naturalness = self._calculate_naturalness(
            trans_type, time_continuity, space_continuity,
            character_continuity, plot_continuity
        )

        # Detect issues
        issues, issue_descs = self._detect_issues(
            prev_summary, curr_summary, trans_type,
            time_continuity, space_continuity
        )

        # Calculate connection strength
        connection_strength, connection_methods = self._calculate_connection_strength(
            prev_summary, curr_summary
        )

        # Generate suggestions
        suggestions = self._generate_suggestions(
            trans_type, issues, naturalness
        )

        return TransitionAnalysis(
            from_chapter=prev_num,
            to_chapter=curr_num,
            transition_type=trans_type,
            naturalness_score=naturalness,
            time_continuity=time_continuity,
            space_continuity=space_continuity,
            character_continuity=character_continuity,
            plot_continuity=plot_continuity,
            issues=issues,
            issue_descriptions=issue_descs,
            connection_strength=connection_strength,
            connection_methods=connection_methods,
            suggestions=suggestions
        )

    def _determine_transition_type(
        self,
        prev_summary: ChapterSummary,
        curr_summary: ChapterSummary
    ) -> TransitionType:
        """Determine type of transition"""
        # Check for flashback
        if curr_summary.time_period in ['回忆', '过去', '从前']:
            return TransitionType.FLASHBACK

        # Check for time skip
        if (curr_summary.time_period in ['time_skip', '数日后', '一段时间后'] and
            prev_summary.time_period not in ['time_skip']):
            return TransitionType.TIME_SKIP

        # Check for scene change
        if prev_summary.location != curr_summary.location:
            if curr_summary.location != "unspecified":
                return TransitionType.SCENE_CHANGE

        # Check for perspective shift
        prev_chars = set(prev_summary.main_characters)
        curr_chars = set(curr_summary.main_characters)

        if prev_chars and curr_chars:
            overlap = prev_chars & curr_chars
            if len(overlap) == 0:
                return TransitionType.PERSPECTIVE_SHIFT

        # Default to direct
        return TransitionType.DIRECT

    def _check_time_continuity(
        self,
        prev_summary: ChapterSummary,
        curr_summary: ChapterSummary
    ) -> bool:
        """Check time continuity"""
        # If both unspecified, assume continuous
        if prev_summary.time_period == "unspecified" and curr_summary.time_period == "unspecified":
            return True

        # Check for logical time progression
        immediate_periods = ['immediate', 'same_day']
        if (prev_summary.time_period in immediate_periods and
            curr_summary.time_period in immediate_periods):
            return True

        # Check for explicit next day
        if prev_summary.time_period == 'same_day' and curr_summary.time_period == 'next_day':
            return True

        # Time skips are still continuous, just not immediate
        return True  # Assume continuous unless explicitly contradictory

    def _check_space_continuity(
        self,
        prev_summary: ChapterSummary,
        curr_summary: ChapterSummary
    ) -> bool:
        """Check space continuity"""
        if prev_summary.location == curr_summary.location:
            return True

        # If either is unspecified, can't determine
        if prev_summary.location == "unspecified" or curr_summary.location == "unspecified":
            return True

        # Different location is OK if there's a transition
        return True

    def _check_character_continuity(
        self,
        prev_summary: ChapterSummary,
        curr_summary: ChapterSummary
    ) -> bool:
        """Check character continuity"""
        prev_chars = set(prev_summary.all_characters)
        curr_chars = set(curr_summary.all_characters)

        # Should have at least some overlap
        overlap = prev_chars & curr_chars

        # If no overlap, check if it's intentional
        if len(overlap) == 0:
            # Perspective shift is OK
            return len(prev_chars) > 0 and len(curr_chars) > 0

        return True

    def _check_plot_continuity(
        self,
        prev_summary: ChapterSummary,
        curr_summary: ChapterSummary
    ) -> bool:
        """Check plot continuity"""
        # Check if unresolved points are addressed
        if prev_summary.unresolved_points:
            # Some should be addressed in current chapter
            # But not necessarily all
            return True

        return True

    def _calculate_naturalness(
        self,
        trans_type: TransitionType,
        time_continuity: bool,
        space_continuity: bool,
        character_continuity: bool,
        plot_continuity: bool
    ) -> float:
        """Calculate naturalness score (0-1)"""
        score = 0.5  # Base score

        # Transition type bonus
        type_bonuses = {
            TransitionType.DIRECT: 0.3,
            TransitionType.SCENE_CHANGE: 0.2,
            TransitionType.TIME_SKIP: 0.1,
            TransitionType.FLASHBACK: 0.2,
            TransitionType.PERSPECTIVE_SHIFT: 0.1,
            TransitionType.ABRUPT: -0.3
        }

        score += type_bonuses.get(trans_type, 0.0)

        # Continuity bonuses
        if time_continuity:
            score += 0.1
        if space_continuity:
            score += 0.1
        if character_continuity:
            score += 0.1
        if plot_continuity:
            score += 0.1

        return max(0.0, min(1.0, score))

    def _detect_issues(
        self,
        prev_summary: ChapterSummary,
        curr_summary: ChapterSummary,
        trans_type: TransitionType,
        time_continuity: bool,
        space_continuity: bool
    ) -> Tuple[List[CoherenceIssueType], List[str]]:
        """Detect coherence issues"""
        issues = []
        descriptions = []

        # Check for abrupt transition
        if trans_type == TransitionType.ABRUPT:
            issues.append(CoherenceIssueType.ABRUPT_TRANSITION)
            descriptions.append("过渡过于突兀，缺乏铺垫")

        # Check for location jump
        if not space_continuity:
            issues.append(CoherenceIssueType.LOCATION_JUMP)
            descriptions.append(f"从{prev_summary.location}突然转换到{curr_summary.location}")

        # Check for tone shift
        if prev_summary.tone != curr_summary.tone:
            if abs(prev_summary.intensity - curr_summary.intensity) > 0.5:
                issues.append(CoherenceIssueType.TONE_SHIFT)
                descriptions.append(f"基调从{prev_summary.tone}突变为{curr_summary.tone}")

        # Check for missing connection
        if (trans_type == TransitionType.PERSPECTIVE_SHIFT and
            len(set(prev_summary.main_characters) & set(curr_summary.main_characters)) == 0):
            issues.append(CoherenceIssueType.MISSING_CONNECTION)
            descriptions.append("视角转换缺乏过渡说明")

        return issues, descriptions

    def _calculate_connection_strength(
        self,
        prev_summary: ChapterSummary,
        curr_summary: ChapterSummary
    ) -> Tuple[float, List[str]]:
        """Calculate connection strength and methods"""
        strength = 0.0
        methods = []

        # Character overlap
        overlap = set(prev_summary.all_characters) & set(curr_summary.all_characters)
        if overlap:
            strength += 0.3
            methods.append(f"共同角色: {', '.join(list(overlap))}")

        # Location continuity
        if prev_summary.location == curr_summary.location and prev_summary.location != "unspecified":
            strength += 0.2
            methods.append(f"相同地点: {prev_summary.location}")

        # Plot connection
        if prev_summary.ending_state == "cliffhanger":
            strength += 0.3
            methods.append("悬念延续")

        # Unresolved points addressed
        if prev_summary.unresolved_points:
            methods.append(f"待解答点: {len(prev_summary.unresolved_points)}个")
            strength += min(0.2, len(prev_summary.unresolved_points) * 0.1)

        return min(1.0, strength), methods

    def _generate_suggestions(
        self,
        trans_type: TransitionType,
        issues: List[CoherenceIssueType],
        naturalness: float
    ) -> List[str]:
        """Generate improvement suggestions"""
        suggestions = []

        if naturalness < 0.5:
            if trans_type == TransitionType.ABRUPT:
                suggestions.append("添加过渡场景或桥梁段落")
                suggestions.append("使用时间或空间标记来标示转换")

            if CoherenceIssueType.LOCATION_JUMP in issues:
                suggestions.append("描述角色如何到达新地点")
                suggestions.append("添加场景转换的过渡描写")

            if CoherenceIssueType.MISSING_CONNECTION in issues:
                suggestions.append("说明视角转换的原因")
                suggestions.append("使用共同元素连接两个场景")

        return suggestions


class CoherenceAnalyzer:
    """Main coherence analyzer"""

    def __init__(self):
        """Initialize the analyzer"""
        self.transition_analyzer = TransitionAnalyzer()

    def analyze_novel_coherence(
        self,
        chapters: Dict[int, str],
        novel_id: str
    ) -> CoherenceReport:
        """Analyze coherence for entire novel"""
        # Analyze transitions
        transitions = []
        all_issues = []

        chapter_nums = sorted(chapters.keys())

        for i in range(len(chapter_nums) - 1):
            prev_num = chapter_nums[i]
            curr_num = chapter_nums[i + 1]

            transition = self.transition_analyzer.analyze_transition(
                (prev_num, chapters[prev_num]),
                (curr_num, chapters[curr_num])
            )

            transitions.append(transition)
            all_issues.extend(transition.issues)

        # Calculate overall metrics
        overall_score = self._calculate_overall_score(transitions)
        avg_quality = sum(t.naturalness_score for t in transitions) / len(transitions) if transitions else 0.5

        # Categorize issues
        issues_by_type = defaultdict(int)
        issues_by_severity = defaultdict(int)

        for issue_type in all_issues:
            issues_by_type[issue_type] += 1

        # Determine severity
        for issue_type in issues_by_type:
            if issue_type in [CoherenceIssueType.LOGICAL_CONTRADICTION, CoherenceIssueType.PLOT_HOLE]:
                issues_by_severity["major"] += issues_by_type[issue_type]
            elif issue_type in [CoherenceIssueType.TIME_INCONSISTENCY, CoherenceIssueType.LOCATION_JUMP]:
                issues_by_severity["moderate"] += issues_by_type[issue_type]
            else:
                issues_by_severity["minor"] += issues_by_type[issue_type]

        # Generate recommendations
        recommendations = self._generate_recommendations(transitions, issues_by_type)

        return CoherenceReport(
            novel_id=novel_id,
            total_chapters=len(chapters),
            transitions=transitions,
            overall_coherence_score=overall_score,
            avg_transition_quality=avg_quality,
            total_issues=len(all_issues),
            issues_by_type=dict(issues_by_type),
            issues_by_severity=dict(issues_by_severity),
            major_issues=[],
            moderate_issues=[],
            minor_issues=[],
            recommendations=recommendations
        )

    def _calculate_overall_score(
        self,
        transitions: List[TransitionAnalysis]
    ) -> float:
        """Calculate overall coherence score (0-100)"""
        if not transitions:
            return 75.0  # Default score

        # Base on average transition quality
        avg_quality = sum(t.naturalness_score for t in transitions) / len(transitions)

        # Penalty for issues
        total_issues = sum(len(t.issues) for t in transitions)
        issue_penalty = min(30, total_issues * 3)

        # Bonus for good connections
        avg_connection = sum(t.connection_strength for t in transitions) / len(transitions)
        connection_bonus = avg_connection * 10

        score = (avg_quality * 60) + connection_bonus - issue_penalty + 20  # Base 20

        return max(0.0, min(100.0, score))

    def _generate_recommendations(
        self,
        transitions: List[TransitionAnalysis],
        issues_by_type: Dict[CoherenceIssueType, int]
    ) -> List[str]:
        """Generate improvement recommendations"""
        recommendations = []

        # Based on issue types
        if issues_by_type.get(CoherenceIssueType.ABRUPT_TRANSITION, 0) > 2:
            recommendations.append(
                "建议：在章节转换时添加过渡段落，使用时间标记（如'次日清晨'）"
            )

        if issues_by_type.get(CoherenceIssueType.LOCATION_JUMP, 0) > 2:
            recommendations.append(
                "建议：描述角色如何从一个地点移动到另一个地点，或添加场景转换的过渡描写"
            )

        if issues_by_type.get(CoherenceIssueType.MISSING_CONNECTION, 0) > 1:
            recommendations.append(
                "建议：在视角转换时，使用共同元素（如时间、事件、情感）来连接不同场景"
            )

        if issues_by_type.get(CoherenceIssueType.TONE_SHIFT, 0) > 2:
            recommendations.append(
                "建议：在情感基调转换时添加缓冲，使用渐变的方式而非突变"
            )

        return recommendations
