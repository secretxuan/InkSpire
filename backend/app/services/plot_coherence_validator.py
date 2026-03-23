"""
Plot Coherence Validation System

This module validates plot coherence across long novels, checking for
contradictions, logical gaps, timeline issues, and causality problems.

Key features:
- Plot event extraction and tracking
- Contradiction detection (前后矛盾检查)
- Causality validation (因果关系验证)
- Timeline consistency checking (时间线一致性)
- Information source validation (信息来源验证)
- Motivation analysis (动机分析)
- Plot hole detection (剧情漏洞检测)

Round 214: 情节连贯性验证系统
"""

from typing import Dict, List, Optional, Tuple, Set
from dataclasses import dataclass, field
from collections import defaultdict
from enum import Enum
import re
import logging

logger = logging.getLogger(__name__)


class PlotEventType(str, Enum):
    """Types of plot events"""
    CHARACTER_INTRO = "character_intro"  # 角色登场
    CHARACTER_DEATH = "character_death"  # 角色死亡
    REVELATION = "revelation"  # 真相揭露
    DECISION = "decision"  # 重要决定
    CONFLICT = "conflict"  # 冲突发生
    RESOLUTION = "resolution"  # 问题解决
    DISCOVERY = "discovery"  # 发现
    BETRAYAL = "betrayal"  # 背叛
    ALLIANCE = "alliance"  # 结盟
    SEPARATION = "separation"  # 分离


class CoherenceIssueType(str, Enum):
    """Types of coherence issues"""
    CONTRADICTION = "contradiction"  # 矛盾
    LOGICAL_GAP = "logical_gap"  # 逻辑漏洞
    TIMELINE_ERROR = "timeline_error"  # 时间线错误
    INFO_SOURCE = "info_source"  # 信息来源问题
    MISSING_MOTIVATION = "missing_motivation"  # 缺乏动机
    CAUSALITY_BREAK = "causality_break"  # 因果断裂
    INCONSISTENT_SETTING = "inconsistent_setting"  # 设定不一致


class Severity(str, Enum):
    """Issue severity levels"""
    CRITICAL = "critical"  # 严重（必须修复）
    HIGH = "high"  # 高（建议修复）
    MEDIUM = "medium"  # 中（可以修复）
    LOW = "low"  # 低（可选修复）


@dataclass
class PlotEvent:
    """A plot event"""
    event_id: str
    event_type: PlotEventType
    chapter_number: int

    # Content
    description: str
    characters_involved: List[str]
    location: Optional[str]

    # Causality
    causes: List[str]  # IDs of events that caused this
    effects: List[str]  # IDs of events this causes

    # Timeline
    time_marker: Optional[str]

    # Metadata
    key_info: List[str]  # Important information revealed


@dataclass
class CharacterState:
    """State of a character at a point in time"""
    character_name: str
    chapter_number: int

    # Status
    is_alive: bool
    location: str
    knowledge: Set[str]  # Information the character knows
    relationships: Dict[str, str]  # Relationship with other characters
    motivation: str  # Current motivation/goal


@dataclass
class CoherenceIssue:
    """A coherence issue found in the plot"""
    issue_id: str
    issue_type: CoherenceIssueType
    severity: Severity

    # Details
    description: str
    location_chapter: int

    # Conflicting information
    conflict_source: str  # What conflicts with what
    event_id_1: Optional[str] = None  # First event involved
    event_id_2: Optional[str] = None  # Second event involved

    # Suggestion
    suggested_fix: str = ""


@dataclass
class PlotTimeline:
    """Timeline of plot events"""
    events: List[PlotEvent]
    character_states: Dict[str, List[CharacterState]]

    # Timeline validation
    is_valid: bool
    issues: List[CoherenceIssue]


@dataclass
class CoherenceReport:
    """Report on plot coherence"""
    total_events: int
    timeline_valid: bool

    # Issue summary
    total_issues: int
    critical_issues: int
    high_issues: int
    medium_issues: int
    low_issues: int

    # Issues by type
    issues_by_type: Dict[str, int]

    # Specific issues
    contradictions: List[CoherenceIssue]
    logical_gaps: List[CoherenceIssue]
    timeline_errors: List[CoherenceIssue]

    # Overall score
    coherence_score: float  # 0-1

    # Recommendations
    recommendations: List[str]


class PlotEventExtractor:
    """Extract plot events from content"""

    def __init__(self):
        """Initialize the extractor"""
        # Event type patterns
        self.death_patterns = [
            r'([\u4e00-\u9fa5]{2,3})去世了',
            r'([\u4e00-\u9fa5]{2,3})死亡',
            r'([\u4e00-\u9fa5]{2,3})被杀',
            r'([\u4e00-\u9fa5]{2,3})牺牲',
        ]

        self.revelation_patterns = [
            r'([^。]{5,30})真相',
            r'([^。]{5,30})秘密',
            r'([^。]{5,30})发现',
        ]

        self.decision_patterns = [
            r'([\u4e00-\u9fa5]{2,3})决定',
            r'([\u4e00-\u9fa5]{2,3})计划',
        ]

    def extract_events(
        self,
        content: str,
        chapter_num: int
    ) -> List[PlotEvent]:
        """Extract plot events from content"""
        events = []

        # Check for death events
        for pattern in self.death_patterns:
            matches = re.finditer(pattern, content)
            for match in matches:
                character = match.group(1)
                event = PlotEvent(
                    event_id=f"death_{character}_ch{chapter_num}",
                    event_type=PlotEventType.CHARACTER_DEATH,
                    chapter_number=chapter_num,
                    description=f"{character}死亡",
                    characters_involved=[character],
                    location=None,
                    causes=[],
                    effects=[],
                    time_marker=None,
                    key_info=[f"{character}死亡"]
                )
                events.append(event)

        # Check for revelation events
        for pattern in self.revelation_patterns:
            matches = re.finditer(pattern, content)
            for i, match in enumerate(matches):
                description = match.group(0)
                event = PlotEvent(
                    event_id=f"revelation_{i}_ch{chapter_num}",
                    event_type=PlotEventType.REVELATION,
                    chapter_number=chapter_num,
                    description=description,
                    characters_involved=[],
                    location=None,
                    causes=[],
                    effects=[],
                    time_marker=None,
                    key_info=[description]
                )
                events.append(event)

        return events


class TimelineValidator:
    """Validate timeline consistency"""

    def __init__(self):
        """Initialize the validator"""
        self.time_markers = {
            'morning': ['早晨', '清晨', '早上', '黎明'],
            'noon': ['中午', '正午'],
            'afternoon': ['下午', '午后'],
            'evening': ['傍晚', '黄昏', '晚上'],
            'night': ['夜晚', '深夜', '半夜'],
        }

    def validate_timeline(
        self,
        events: List[PlotEvent]
    ) -> List[CoherenceIssue]:
        """Validate timeline consistency"""
        issues = []

        # Check for events out of order
        for i, event in enumerate(events):
            for j, other_event in enumerate(events):
                if i < j:
                    # Check if death occurs after appearance
                    if (event.event_type == PlotEventType.CHARACTER_DEATH and
                        other_event.event_type == PlotEventType.CHARACTER_INTRO and
                        event.chapter_number < other_event.chapter_number):
                        # Character dies before being introduced
                        for char in event.characters_involved:
                            if char in other_event.characters_involved:
                                issues.append(CoherenceIssue(
                                    issue_id=f"timeline_death_before_intro_{char}",
                                    issue_type=CoherenceIssueType.TIMELINE_ERROR,
                                    severity=Severity.CRITICAL,
                                    description=f"角色{char}在第{event.chapter_number}章死亡，但在第{other_event.chapter_number}章才出现",
                                    location_chapter=event.chapter_number,
                                    conflict_source=f"死亡时间({event.chapter_number}) vs 出现时间({other_event.chapter_number})",
                                    event_id_1=event.event_id,
                                    event_id_2=other_event.event_id,
                                    suggested_fix=f"调整角色{char}的出现或死亡时间"
                                ))

        return issues


class ContradictionDetector:
    """Detect contradictions in plot"""

    def __init__(self):
        """Initialize the detector"""
        # Contradiction patterns
        self.contradiction_pairs = [
            ('好人', '坏人'),
            ('朋友', '敌人'),
            ('活着', '死亡'),
            ('在这里', '不在这里'),
            ('知道', '不知道'),
        ]

    def detect_contradictions(
        self,
        events: List[PlotEvent],
        character_states: Dict[str, List[CharacterState]]
    ) -> List[CoherenceIssue]:
        """Detect contradictions in plot"""
        issues = []

        # Check character states for contradictions
        for character, states in character_states.items():
            for i, state1 in enumerate(states):
                for state2 in states[i+1:]:
                    # Check if character dies but appears later
                    if not state1.is_alive and state2.is_alive:
                        if state2.chapter_number > state1.chapter_number:
                            issues.append(CoherenceIssue(
                                issue_id=f"contradiction_death_revival_{character}",
                                issue_type=CoherenceIssueType.CONTRADICTION,
                                severity=Severity.CRITICAL,
                                description=f"角色{character}在第{state1.chapter_number}章死亡，但在第{state2.chapter_number}章活着出现",
                                location_chapter=state2.chapter_number,
                                conflict_source=f"死亡状态 vs 活着状态",
                                suggested_fix=f"检查角色{character}的生死设定，确保一致性"
                            ))

                    # Check location contradictions (same time, different locations)
                    if (state1.location != state2.location and
                        state1.chapter_number == state2.chapter_number):
                        issues.append(CoherenceIssue(
                            issue_id=f"contradiction_location_{character}",
                            issue_type=CoherenceIssueType.CONTRADICTION,
                            severity=Severity.HIGH,
                            description=f"角色{character}在同一章出现在不同位置",
                            location_chapter=state1.chapter_number,
                            conflict_source=f"{state1.location} vs {state2.location}",
                            suggested_fix="确保角色在同一时间只能在一个地点"
                        ))

        # Check knowledge contradictions
        for character, states in character_states.items():
            for i, state1 in enumerate(states):
                for state2 in states[i+1:]:
                    # Check if character loses knowledge they should have
                    if state1.knowledge and not state2.knowledge:
                        lost_knowledge = state1.knowledge - state2.knowledge
                        if lost_knowledge and state2.chapter_number > state1.chapter_number:
                            issues.append(CoherenceIssue(
                                issue_id=f"contradiction_knowledge_loss_{character}",
                                issue_type=CoherenceIssueType.LOGICAL_GAP,
                                severity=Severity.MEDIUM,
                                description=f"角色{character}似乎忘记了某些已知信息",
                                location_chapter=state2.chapter_number,
                                conflict_source=f"知识减少：{lost_knowledge}",
                                suggested_fix="确保角色不会无故忘记已知信息"
                            ))

        return issues


class CausalityValidator:
    """Validate causality in plot"""

    def __init__(self):
        """Initialize the validator"""
        # Causality indicators
        self.cause_indicators = ['因为', '由于', '鉴于', '原因']
        self.effect_indicators = ['所以', '因此', '导致', '结果']

    def validate_causality(
        self,
        events: List[PlotEvent]
    ) -> List[CoherenceIssue]:
        """Validate causality between events"""
        issues = []

        # Check for events without clear causes
        for event in events:
            if not event.causes and event.event_type in [
                PlotEventType.DECISION,
                PlotEventType.BETRAYAL,
                PlotEventType.ALLIANCE
            ]:
                # These event types should have clear causes
                issues.append(CoherenceIssue(
                    issue_id=f"causality_missing_cause_{event.event_id}",
                    issue_type=CoherenceIssueType.MISSING_MOTIVATION,
                    severity=Severity.MEDIUM,
                    description=f"事件'{event.description}'缺乏明确的动机或原因",
                    location_chapter=event.chapter_number,
                    conflict_source="缺少因果关系",
                    suggested_fix="为事件添加明确的动机或前置条件"
                ))

        return issues


class InformationSourceValidator:
    """Validate information sources (can characters know what they know?)"""

    def __init__(self):
        """Initialize the validator"""
        pass

    def validate_information_sources(
        self,
        events: List[PlotEvent],
        character_states: Dict[str, List[CharacterState]]
    ) -> List[CoherenceIssue]:
        """Validate if characters could realistically know information"""
        issues = []

        # Check if characters know information without source
        for character, states in character_states.items():
            for state in states:
                for info in state.knowledge:
                    # Check if information appeared in events before this state
                    info_source_found = False
                    for event in events:
                        if (event.chapter_number < state.chapter_number and
                            info in event.key_info and
                            character in event.characters_involved):
                            info_source_found = True
                            break

                    if not info_source_found and state.chapter_number > 1:
                        issues.append(CoherenceIssue(
                            issue_id=f"info_source_{character}_{state.chapter_number}",
                            issue_type=CoherenceIssueType.INFO_SOURCE,
                            severity=Severity.HIGH,
                            description=f"角色{character}知道'{info}'但缺乏信息来源",
                            location_chapter=state.chapter_number,
                            conflict_source=f"信息：{info}",
                            suggested_fix=f"为角色{character}获取信息'{info}'提供合理的来源"
                        ))

        return issues


class PlotCoherenceValidator:
    """Main plot coherence validation system"""

    def __init__(self):
        """Initialize the validator"""
        self.event_extractor = PlotEventExtractor()
        self.timeline_validator = TimelineValidator()
        self.contradiction_detector = ContradictionDetector()
        self.causality_validator = CausalityValidator()
        self.info_source_validator = InformationSourceValidator()

        self.events: List[PlotEvent] = []
        self.character_states: Dict[str, List[CharacterState]] = defaultdict(list)

    def process_chapter(
        self,
        content: str,
        chapter_num: int
    ) -> Dict[str, int]:
        """Process a chapter and extract events"""
        # Extract events
        events = self.event_extractor.extract_events(content, chapter_num)
        self.events.extend(events)

        # Update character states (simplified)
        # In practice, would use NLP to extract more detailed states

        return {
            'events_extracted': len(events),
            'total_events': len(self.events)
        }

    def validate_coherence(
        self,
        total_chapters: int
    ) -> CoherenceReport:
        """Validate overall plot coherence"""
        all_issues = []

        # Validate timeline
        timeline_issues = self.timeline_validator.validate_timeline(self.events)
        all_issues.extend(timeline_issues)

        # Detect contradictions
        contradictions = self.contradiction_detector.detect_contradictions(
            self.events,
            dict(self.character_states)
        )
        all_issues.extend(contradictions)

        # Validate causality
        causality_issues = self.causality_validator.validate_causality(self.events)
        all_issues.extend(causality_issues)

        # Validate information sources
        info_issues = self.info_source_validator.validate_information_sources(
            self.events,
            dict(self.character_states)
        )
        all_issues.extend(info_issues)

        # Categorize issues
        issues_by_type = defaultdict(int)
        for issue in all_issues:
            issues_by_type[issue.issue_type.value] += 1

        # Count by severity
        critical = sum(1 for i in all_issues if i.severity == Severity.CRITICAL)
        high = sum(1 for i in all_issues if i.severity == Severity.HIGH)
        medium = sum(1 for i in all_issues if i.severity == Severity.MEDIUM)
        low = sum(1 for i in all_issues if i.severity == Severity.LOW)

        # Calculate coherence score
        if total_chapters > 0:
            base_score = 1.0
            score_reduction = (
                critical * 0.15 +
                high * 0.10 +
                medium * 0.05 +
                low * 0.02
            )
            coherence_score = max(0.0, base_score - score_reduction)
        else:
            coherence_score = 1.0

        # Generate recommendations
        recommendations = self._generate_recommendations(all_issues)

        return CoherenceReport(
            total_events=len(self.events),
            timeline_valid=len(timeline_issues) == 0,
            total_issues=len(all_issues),
            critical_issues=critical,
            high_issues=high,
            medium_issues=medium,
            low_issues=low,
            issues_by_type=dict(issues_by_type),
            contradictions=contradictions,
            logical_gaps=[i for i in all_issues if i.issue_type == CoherenceIssueType.LOGICAL_GAP],
            timeline_errors=timeline_issues,
            coherence_score=coherence_score,
            recommendations=recommendations
        )

    def _generate_recommendations(
        self,
        issues: List[CoherenceIssue]
    ) -> List[str]:
        """Generate improvement recommendations"""
        recommendations = []

        # Count issues by type
        issue_types = defaultdict(int)
        for issue in issues:
            issue_types[issue.issue_type] += 1

        if issue_types.get(CoherenceIssueType.CONTRADICTION, 0) > 0:
            recommendations.append(f"发现{issue_types[CoherenceIssueType.CONTRADICTION]}处矛盾，需要统一设定")

        if issue_types.get(CoherenceIssueType.LOGICAL_GAP, 0) > 0:
            recommendations.append("存在逻辑漏洞，建议补充缺失的情节环节")

        if issue_types.get(CoherenceIssueType.TIMELINE_ERROR, 0) > 0:
            recommendations.append("时间线存在问题，需要调整事件顺序")

        if issue_types.get(CoherenceIssueType.INFO_SOURCE, 0) > 0:
            recommendations.append("部分信息缺乏来源，需要为角色获取信息提供合理途径")

        if issue_types.get(CoherenceIssueType.MISSING_MOTIVATION, 0) > 0:
            recommendations.append("部分事件缺乏动机，需要补充角色行为的原因")

        if not recommendations:
            recommendations.append("情节连贯性良好，未发现明显问题")

        return recommendations
