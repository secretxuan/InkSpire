"""
Intelligent World-Building Consistency Validation System

This module provides comprehensive validation and management of world-building
consistency for long-form novels.

Key features:
- Power system consistency tracking (cultivation levels, magic systems, etc.)
- Geographic location relationship management
- Timeline continuity validation
- Character setting tracking and validation
- Foreshadowing planting and payoff tracking
- Logic hole detection
- World-building rule enforcement
- Cross-chapter reference validation

Round 188: 智能世界观一致性验证系统
"""

from typing import Dict, List, Optional, Any, Tuple, Set
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import logging
import re
from collections import defaultdict, Counter

logger = logging.getLogger(__name__)


class ConsistencyIssueType(str, Enum):
    """Types of consistency issues"""
    CONTRADICTION = "contradiction"  # 直接矛盾
    INCONSISTENCY = "inconsistency"  # 不一致
    VIOLATION = "violation"  # 违反设定
    MISSING_INFO = "missing_info"  # 缺少信息
    UNRESOLVED = "unresolved"  # 未解决（伏笔未回收）
    LOGIC_HOLE = "logic_hole"  # 逻辑漏洞


class Severity(str, Enum):
    """Severity levels for issues"""
    CRITICAL = "critical"  # 严重影响故事逻辑
    HIGH = "high"  # 明显问题
    MEDIUM = "medium"  # 中等问题
    LOW = "low"  # 轻微问题
    INFO = "info"  # 信息提示


class SystemType(str, Enum):
    """Types of world-building systems"""
    POWER_SYSTEM = "power_system"  # 力量体系（修仙等级、魔法等）
    GEOGRAPHY = "geography"  # 地理系统
    TIMELINE = "timeline"  # 时间线
    CHARACTER_SETTING = "character_setting"  # 角色设定
    MAGIC_RULE = "magic_rule"  # 魔法规则
    TECHNOLOGY = "technology"  # 科技水平
    ORGANIZATION = "organization"  # 组织/势力
    LORE = "lore"  # 背景设定


@dataclass
class WorldBuildingRule:
    """A world-building rule"""
    rule_id: str
    system_type: SystemType
    name: str  # Rule name
    description: str  # Rule description

    # Rule definition
    rule_expression: str  # Could be a constraint or relationship
    constraints: List[str] = field(default_factory=list)
    examples: List[str] = field(default_factory=list)

    # Metadata
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)

    # Where in the story this was established
    established_chapter: int = 0
    chapter_section: str = ""


@dataclass
class ConsistencyIssue:
    """A consistency issue detected"""
    issue_id: str
    issue_type: ConsistencyIssueType
    severity: Severity

    # Issue details
    description: str
    location_chapter: int
    conflicting_chapters: List[int] = field(default_factory=list)

    # Rule that was violated
    violated_rule_id: Optional[str] = None

    # Context
    context_before: str = ""
    context_after: str = ""
    suggested_fix: str = ""

    # Metadata
    detected_at: datetime = field(default_factory=datetime.now)
    resolved: bool = False
    resolved_at: Optional[datetime] = None


@dataclass
class Foreshadowing:
    """A foreshadowing element"""
    foreshadowing_id: str
    planted_chapter: int
    description: str
    keywords: List[str] = field(default_factory=list)

    # Payoff tracking
    paid_off: bool = False
    payoff_chapter: Optional[int] = None

    # Metadata
    created_at: datetime = field(default_factory=datetime.now)


@dataclass
class CharacterSetting:
    """Character's world-building settings"""
    character_id: str
    character_name: str

    # Power/Ability settings
    power_level: str = ""  # e.g., "金丹期", "大魔法师"
    abilities: List[str] = field(default_factory=list)
    limitations: List[str] = field(default_factory=list)

    # Background settings
    origin: str = ""  # Where they come from
    affiliation: str = ""  # Organization/faction
    relationships: Dict[str, str] = field(default_factory=dict)  # character_id -> relationship

    # Tracking
    first_appearance: int = 0
    last_appearance: int = 0
    appearance_chapters: List[int] = field(default_factory=list)

    # Metadata
    updated_at: datetime = field(default_factory=datetime.now)


@dataclass
class TimelineEvent:
    """An event in the story timeline"""
    event_id: str
    chapter: int
    event_description: str
    timing_reference: str = ""  # e.g., "三天后", "同年"

    # Relative timing
    relative_to_chapter: Optional[int] = None
    relative_offset: int = 0  # Days offset (positive = after, negative = before)

    # Absolute timing (if known)
    absolute_time: Optional[str] = None

    # Metadata
    created_at: datetime = field(default_factory=datetime.now)


@dataclass
class GeographicLocation:
    """A geographic location in the world"""
    location_id: str
    name: str
    location_type: str  # city, mountain, forest, etc.

    # Relationships
    connected_locations: Dict[str, str] = field(default_factory=dict)  # location_id -> distance/direction
    nearby_landmarks: List[str] = field(default_factory=list)

    # Characteristics
    characteristics: List[str] = field(default_factory=list)

    # First mentioned
    first_mentioned_chapter: int = 0

    # Metadata
    created_at: datetime = field(default_factory=datetime.now)


class WorldBuildingConsistencyValidator:
    """
    World-building consistency validator

    Tracks and validates world-building elements across chapters
    to ensure long-form narrative consistency.
    """

    def __init__(self):
        """Initialize WorldBuildingConsistencyValidator"""
        # Storage
        self.rules: Dict[str, WorldBuildingRule] = {}
        self.issues: List[ConsistencyIssue] = []
        self.foreshadowings: List[Foreshadowing] = []
        self.character_settings: Dict[str, CharacterSetting] = {}
        self.timeline_events: List[TimelineEvent] = []
        self.locations: Dict[str, GeographicLocation] = {}

        # Chapter tracking
        self.chapter_world_elements: Dict[int, Dict[str, Set[str]]] = defaultdict(
            lambda: defaultdict(set)
        )  # chapter -> system_type -> element_ids

        # Power level tracking
        self.power_progression: Dict[str, Dict[int, str]] = defaultdict(
            lambda: defaultdict(str)
        )  # character_id -> chapter -> power_level

        # Location appearances
        self.location_appearances: Dict[str, Set[int]] = defaultdict(set)

        # Cultivation/magic system keywords
        self.cultivation_levels = [
            "炼气", "筑基", "金丹", "元婴", "化神", "炼虚", "合体", "大乘", "渡劫",
            "一级", "二级", "三级", "四级", "五级", "六级", "七级", "八级", "九级",
            "初级", "中级", "高级", "大师级", "宗师级", "王者级"
        ]

        self.time_keywords = [
            "第一天", "第二天", "第三天", "次日", "三天后", "一周后", "一个月后",
            "同年", "隔年", "不久", "片刻", "瞬间", "许久"
        ]

        self.direction_keywords = [
            "东", "南", "西", "北", "东南", "西南", "东北", "西北",
            "左", "右", "前", "后", "上方", "下方", "远处"
        ]

    def add_world_building_rule(
        self,
        rule_id: str,
        system_type: SystemType,
        name: str,
        description: str,
        rule_expression: str,
        established_chapter: int = 0,
        **kwargs
    ) -> WorldBuildingRule:
        """
        Add a world-building rule

        Args:
            rule_id: Unique rule identifier
            system_type: Type of system
            name: Rule name
            description: Rule description
            rule_expression: Rule definition
            established_chapter: Chapter where rule was established
            **kwargs: Additional rule attributes

        Returns:
            WorldBuildingRule
        """
        rule = WorldBuildingRule(
            rule_id=rule_id,
            system_type=system_type,
            name=name,
            description=description,
            rule_expression=rule_expression,
            constraints=kwargs.get("constraints", []),
            examples=kwargs.get("examples", []),
            established_chapter=established_chapter
        )

        self.rules[rule_id] = rule
        logger.info(f"Added world-building rule: {name} ({system_type})")

        return rule

    def track_chapter_world_elements(
        self,
        chapter_number: int,
        content: str,
        world_rules: List[str] = None
    ) -> Dict[str, List[str]]:
        """
        Track world-building elements mentioned in a chapter

        Args:
            chapter_number: Chapter number
            content: Chapter content
            world_rules: List of rule IDs to validate against

        Returns:
            Dictionary of system_type -> list of element_ids found
        """
        elements_found = defaultdict(list)

        # Extract power system mentions
        power_mentions = self._extract_power_system_mentions(content)
        elements_found[SystemType.POWER_SYSTEM] = power_mentions

        # Extract location mentions
        location_mentions = self._extract_location_mentions(content)
        elements_found[SystemType.GEOGRAPHY] = location_mentions

        # Extract timeline mentions
        timeline_mentions = self._extract_timeline_mentions(content)
        elements_found[SystemType.TIMELINE] = timeline_mentions

        # Extract character mentions
        character_mentions = self._extract_character_mentions(content)
        elements_found[SystemType.CHARACTER_SETTING] = character_mentions

        # Store in chapter tracking
        for system_type, element_ids in elements_found.items():
            for element_id in element_ids:
                self.chapter_world_elements[chapter_number][system_type].add(element_id)

        logger.debug(f"Tracked {len(power_mentions)} power mentions in chapter {chapter_number}")

        return dict(elements_found)

    def _extract_power_system_mentions(self, content: str) -> List[str]:
        """Extract power system level mentions"""
        mentions = []

        for level in self.cultivation_levels:
            if level in content:
                mentions.append(level)

        return list(set(mentions))

    def _extract_location_mentions(self, content: str) -> List[str]:
        """Extract geographic location mentions"""
        mentions = []

        # Pattern for location names (Chinese characters 2-4 chars)
        location_pattern = r'([一-龥]{2,4})(山|河|湖|海|城|国|森林|平原|沙漠|岛)'
        matches = re.findall(location_pattern, content)
        mentions.extend(matches)

        # Also check known locations
        for location_id, location in self.locations.items():
            if location.name in content:
                mentions.append(location_id)

        return list(set(mentions))

    def _extract_timeline_mentions(self, content: str) -> List[str]:
        """Extract timeline references"""
        mentions = []

        for keyword in self.time_keywords:
            if keyword in content:
                mentions.append(keyword)

        return list(set(mentions))

    def _extract_character_mentions(self, content: str) -> List[str]:
        """Extract character name mentions"""
        # Get all character names we're tracking
        character_names = [setting.character_name for setting in self.character_settings.values()]

        mentions = []
        for name in character_names:
            if name in content:
                mentions.append(name)

        return list(set(mentions))

    def validate_power_system_consistency(
        self,
        character_id: str,
        character_name: str,
        current_chapter: int,
        current_level: str,
        chapters_content: Dict[int, str]
    ) -> List[ConsistencyIssue]:
        """
        Validate power system progression consistency

        Args:
            character_id: Character ID
            character_name: Character name
            current_chapter: Current chapter number
            current_level: Current power level
            chapters_content: Dictionary of chapter -> content

        Returns:
            List of consistency issues
        """
        issues = []

        # Store current level
        self.power_progression[character_id][current_chapter] = current_level

        # Get previous level
        previous_chapters = [ch for ch in range(1, current_chapter) if ch in self.power_progression[character_id]]

        if previous_chapters:
            previous_chapter = max(previous_chapters)
            previous_level = self.power_progression[character_id][previous_chapter]

            # Check if progression makes sense
            if not self._is_valid_progression(previous_level, current_level):
                issue = ConsistencyIssue(
                    issue_id=f"power_regression_{character_id}_{current_chapter}",
                    issue_type=ConsistencyIssueType.INCONSISTENCY,
                    severity=Severity.HIGH,
                    description=f"{character_name}的修为等级从'{previous_level}'变为'{current_level}'，可能不合理",
                    location_chapter=current_chapter,
                    conflicting_chapters=[previous_chapter],
                    suggested_fix="检查修为等级设定，确保升级过程合理"
                )
                issues.append(issue)

        # Check for contradictions in content
        for chapter_num, content in chapters_content.items():
            if character_name in content:
                # Check for multiple different levels mentioned in same chapter
                levels_found = self._extract_power_system_mentions(content)
                if len(levels_found) > 3:  # Too many different levels
                    issue = ConsistencyIssue(
                        issue_id=f"power_confusion_{chapter_num}",
                        issue_type=ConsistencyIssueType.VIOLATION,
                        severity=Severity.MEDIUM,
                        description=f"第{chapter_num}章中{character_name}的修为等级描述混乱",
                        location_chapter=chapter_num,
                        suggested_fix="统一同一章节内的修为等级描述"
                    )
                    issues.append(issue)

        return issues

    def _is_valid_progression(self, previous_level: str, current_level: str) -> bool:
        """Check if power progression is valid"""
        # Common progression orders (simplified)
        valid_progressions = [
            ["炼气", "筑基", "金丹", "元婴", "化神"],
            ["一级", "二级", "三级", "四级", "五级"],
            ["初级", "中级", "高级", "大师级"]
        ]

        for progression in valid_progressions:
            try:
                prev_idx = progression.index(previous_level)
                curr_idx = progression.index(current_level)
                # Should progress forward (or at least not go too far back)
                return curr_idx >= prev_idx - 1  # Allow small regression
            except ValueError:
                continue

        # If not in known progression, be lenient
        return True

    def validate_geographic_consistency(
        self,
        content: str,
        chapter_number: int
    ) -> List[ConsistencyIssue]:
        """
        Validate geographic consistency

        Args:
            content: Chapter content
            chapter_number: Chapter number

        Returns:
            List of consistency issues
        """
        issues = []

        # Check for contradictory distance/direction descriptions
        # Simplified: look for obvious contradictions like "north" and "south" in same sentence

        direction_pairs = [
            ("东", "西"),
            ("南", "北"),
            ("左", "右"),
            ("前", "后")
        ]

        sentences = content.split('。')
        for sentence in sentences:
            for dir1, dir2 in direction_pairs:
                if dir1 in sentence and dir2 in sentence:
                    # Check if they're describing different things (allow some flexibility)
                    if "一边" in sentence or "另一边" in sentence:
                        continue  # Different sides is OK

                    issue = ConsistencyIssue(
                        issue_id=f"direction_confusion_{chapter_number}",
                        issue_type=ConsistencyIssueType.CONTRADICTION,
                        severity=Severity.MEDIUM,
                        description=f"方向描述可能矛盾：同时提到'{dir1}'和'{dir2}'",
                        location_chapter=chapter_number,
                        context_before=sentence,
                        suggested_fix="明确描述不同方向的对象"
                    )
                    issues.append(issue)

        return issues

    def validate_timeline_consistency(
        self,
        chapters: Dict[int, str]
    ) -> List[ConsistencyIssue]:
        """
        Validate timeline continuity across chapters

        Args:
            chapters: Dictionary of chapter -> content

        Returns:
            List of consistency issues
        """
        issues = []

        # Extract timeline events from each chapter
        chapter_events = {}
        for chapter_num, content in chapters.items():
            events = self._extract_timeline_mentions(content)
            chapter_events[chapter_num] = events

        # Check for timeline gaps or jumps
        for i in range(1, len(chapters) + 1):
            if i in chapter_events and i + 1 in chapter_events:
                current_events = chapter_events[i]
                next_events = chapter_events[i + 1]

                # Check if there's a clear time progression
                has_progression = any(
                    self._is_time_related(current, next)
                    for current in current_events
                    for next in next_events
                )

                if not has_progression and len(current_events) > 0 and len(next_events) > 0:
                    issues.append(ConsistencyIssue(
                        issue_id=f"timeline_gap_{i}_{i+1}",
                        issue_type=ConsistencyIssueType.INCONSISTENCY,
                        severity=Severity.LOW,
                        description=f"第{i}章到第{i+1}章的时间线可能不连贯",
                        location_chapter=i,
                        conflicting_chapters=[i, i+1],
                        suggested_fix="增加时间过渡描述"
                    ))

        return issues

    def _is_time_related(self, time1: str, time2: str) -> bool:
        """Check if two time references are related"""
        # Common progressions
        progressions = [
            ("第一天", "第二天"),
            ("次日", "两天后"),
            ("一周后", "一个月后")
        ]

        for t1, t2 in progressions:
            if (t1 in time1 or t1 in time2) and (t2 in time1 or t2 in time2):
                return True

        return False

    def validate_character_setting_consistency(
        self,
        character_id: str,
        character_name: str,
        current_chapter: int,
        new_abilities: List[str],
        chapters_content: Dict[int, str]
    ) -> List[ConsistencyIssue]:
        """
        Validate character setting consistency

        Args:
            character_id: Character ID
            character_name: Character name
            current_chapter: Current chapter
            new_abilities: New abilities mentioned
            chapters_content: All chapters content

        Returns:
            List of consistency issues
        """
        issues = []

        # Get or create character setting
        if character_id not in self.character_settings:
            setting = CharacterSetting(
                character_id=character_id,
                character_name=character_name,
                first_appearance=current_chapter
            )
            self.character_settings[character_id] = setting
        else:
            setting = self.character_settings[character_id]

        # Update abilities
        for ability in new_abilities:
            if ability not in setting.abilities:
                setting.abilities.append(ability)

        setting.last_appearance = current_chapter
        if current_chapter not in setting.appearance_chapters:
            setting.appearance_chapters.append(current_chapter)

        # Check for sudden unexplained power gains
        if len(new_abilities) > 5:
            issue = ConsistencyIssue(
                issue_id=f"sudden_power_gain_{character_id}_{current_chapter}",
                issue_type=ConsistencyIssueType.VIOLATION,
                severity=Severity.MEDIUM,
                description=f"{character_name}突然获得大量新能力，可能缺乏铺垫",
                location_chapter=current_chapter,
                suggested_fix="增加能力获取的铺垫和训练过程"
            )
            issues.append(issue)

        return issues

    def detect_foreshadowing(
        self,
        content: str,
        chapter_number: int
    ) -> List[str]:
        """
        Detect potential foreshadowing in content

        Args:
            content: Chapter content
            chapter_number: Chapter number

        Returns:
            List of foreshadowing descriptions
        """
        foreshadowing_patterns = [
            r"(?:似乎|隐隐约|莫名的)?(?:感觉|觉得|预感)(?:到|.+?)",
            r"不详.*?预兆",
            r"埋下.*?伏笔",
            r"奇怪.*?现象",
            r"神秘.*?力量"
        ]

        detected = []

        for pattern in foreshadowing_patterns:
            matches = re.findall(pattern, content)
            detected.extend(matches)

        return list(set(detected))

    def check_foreshadowing_payoff(
        self,
        foreshadowing_id: str,
        content: str,
        chapter_number: int
    ) -> bool:
        """
        Check if a foreshadowing has been paid off

        Args:
            foreshadowing_id: Foreshadowing ID
            content: Chapter content
            chapter_number: Chapter number

        Returns:
            True if paid off
        """
        foreshadowing = None
        for f in self.foreshadowings:
            if f.foreshadowing_id == foreshadowing_id:
                foreshadowing = f
                break

        if not foreshadowing:
            return False

        # Check if keywords from foreshadowing appear in content
        for keyword in foreshadowing.keywords:
            if keyword in content:
                foreshadowing.paid_off = True
                foreshadowing.payoff_chapter = chapter_number
                return True

        return False

    def create_foreshadowing(
        self,
        chapter_number: int,
        description: str,
        keywords: List[str]
    ) -> Foreshadowing:
        """
        Create a foreshadowing record

        Args:
            chapter_number: Chapter where foreshadowing is planted
            description: Description of foreshadowing
            keywords: Keywords to track for payoff

        Returns:
            Foreshadowing
        """
        foreshadowing_id = f"foreshadow_{chapter_number}_{datetime.now().strftime('%Y%m%d%H%M%S')}"

        foreshadowing = Foreshadowing(
            foreshadowing_id=foreshadowing_id,
            planted_chapter=chapter_number,
            description=description,
            keywords=keywords
        )

        self.foreshadowings.append(foreshadowing)

        logger.info(f"Created foreshadowing: {description} (chapter {chapter_number})")

        return foreshadowing

    def detect_logic_holes(
        self,
        content: str,
        chapter_number: int,
        previous_chapters: Dict[int, str]
    ) -> List[ConsistencyIssue]:
        """
        Detect logic holes in the plot

        Args:
            content: Current chapter content
            chapter_number: Chapter number
            previous_chapters: Dictionary of previous chapter -> content

        Returns:
            List of consistency issues
        """
        issues = []

        # Check for unexplained plot developments
        sudden_developments = [
            "突然", "意外", "忽然", "毫无征兆"
        ]

        for keyword in sudden_developments:
            if keyword in content:
                # Check if there was any setup in previous chapters
                has_setup = False
                for prev_content in previous_chapters.values():
                    # Simple check: look for related keywords
                    setup_keywords = ["准备", "计划", "打算", "预示", "暗示"]
                    if any(setup in prev_content for setup in setup_keywords):
                        has_setup = True
                        break

                if not has_setup and len(previous_chapters) > 0:
                    issue = ConsistencyIssue(
                        issue_id=f"logic_hole_{chapter_number}",
                        issue_type=ConsistencyIssueType.LOGIC_HOLE,
                        severity=Severity.MEDIUM,
                        description=f"情节发展缺乏铺垫：'{keyword}'出现但没有前期铺垫",
                        location_chapter=chapter_number,
                        suggested_fix="在前期章节增加相关铺垫和暗示"
                    )
                    issues.append(issue)

        return issues

    def validate_cross_chapter_consistency(
        self,
        chapters: Dict[int, str]
    ) -> List[ConsistencyIssue]:
        """
        Perform comprehensive cross-chapter consistency validation

        Args:
            chapters: Dictionary of chapter -> content

        Returns:
            List of all consistency issues found
        """
        all_issues = []

        # Validate each system type
        for chapter_num, content in chapters.items():
            # Geographic consistency
            geo_issues = self.validate_geographic_consistency(content, chapter_num)
            all_issues.extend(geo_issues)

            # Timeline consistency
            # (Already handled by validate_timeline_consistency)

        # Timeline consistency across all chapters
        timeline_issues = self.validate_timeline_consistency(chapters)
        all_issues.extend(timeline_issues)

        # Check for unresolved foreshadowings
        for foreshadowing in self.foreshadowings:
            if not foreshadowing.paid_off:
                # Check if we're past reasonable payoff window
                # (e.g., if planted before chapter 5 and we're past chapter 15)
                reasonable_window = 10  # chapters
                if foreshadowing.planted_chapter < len(chapters) - reasonable_window:
                    issue = ConsistencyIssue(
                        issue_id=f"unresolved_foreshadow_{foreshadowing.foreshadowing_id}",
                        issue_type=ConsistencyIssueType.UNRESOLVED,
                        severity=Severity.LOW,
                        description=f"伏笔未回收：'{foreshadowing.description}'（第{foreshadowing.planted_chapter}章埋下）",
                        location_chapter=foreshadowing.planted_chapter,
                        conflicting_chapters=[],
                        suggested_fix="在后续章节中回收此伏笔"
                    )
                    all_issues.append(issue)

        # Detect logic holes across chapters
        for i in range(1, len(chapters) + 1):
            if i > 1:
                previous_chapters = {ch: content for ch, content in chapters.items() if ch < i}
                content = chapters[i]

                logic_issues = self.detect_logic_holes(content, i, previous_chapters)
                all_issues.extend(logic_issues)

        return all_issues

    def generate_world_building_report(
        self,
        chapters: Dict[int, str]
    ) -> Dict[str, Any]:
        """
        Generate comprehensive world-building consistency report

        Args:
            chapters: Dictionary of chapter -> content

        Returns:
            Comprehensive report
        """
        # Track elements for each chapter
        for chapter_num, content in chapters.items():
            self.track_chapter_world_elements(chapter_num, content)

        # Validate consistency
        issues = self.validate_cross_chapter_consistency(chapters)

        # Categorize issues
        critical_issues = [i for i in issues if i.severity == Severity.CRITICAL]
        high_issues = [i for i in issues if i.severity == Severity.HIGH]
        medium_issues = [i for i in issues if i.severity == Severity.MEDIUM]
        low_issues = [i for i in issues if i.severity == Severity.LOW]

        # Get statistics
        total_rules = len(self.rules)
        total_characters = len(self.character_settings)
        total_locations = len(self.locations)
        total_foreshadowings = len(self.foreshadowings)
        unpaid_foreshadowings = [f for f in self.foreshadowings if not f.paid_off]

        return {
            "summary": {
                "total_chapters": len(chapters),
                "total_rules": total_rules,
                "characters_tracked": total_characters,
                "locations_tracked": total_locations,
                "foreshadowings_planted": total_foreshadowings,
                "foreshadowings_unpaid": len(unpaid_foreshadowings)
            },
            "issues": {
                "critical": len(critical_issues),
                "high": len(high_issues),
                "medium": len(medium_issues),
                "low": len(low_issues),
                "total": len(issues),
                "details": [
                    {
                        "type": issue.issue_type.value,
                        "severity": issue.severity.value,
                        "description": issue.description,
                        "chapter": issue.location_chapter,
                        "fix": issue.suggested_fix
                    }
                    for issue in issues[:20]  # Limit to first 20 issues
                ]
            },
            "recommendations": self._generate_recommendations(issues)
        }

    def _generate_recommendations(self, issues: List[ConsistencyIssue]) -> List[str]:
        """Generate recommendations based on issues found"""
        recommendations = []

        issue_types = Counter(issue.issue_type for issue in issues)

        if issue_types[ConsistencyIssueType.CONTRADICTION] > 0:
            recommendations.append("发现直接矛盾，建议优先解决设定冲突")

        if issue_types[ConsistencyIssueType.UNRESOLVED] > 5:
            recommendations.append("有较多伏笔未回收，建议在后续章节中处理")

        if issue_types[ConsistencyIssueType.LOGIC_HOLE] > 3:
            recommendations.append("发现多处逻辑漏洞，建议增加情节铺垫")

        if issue_types[ConsistencyIssueType.VIOLATION] > 0:
            recommendations.append("发现违反设定的内容，需要修正或增加解释")

        if not recommendations:
            recommendations.append("世界观设定整体较为一致")

        return recommendations
