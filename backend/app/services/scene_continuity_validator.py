"""
Multi-Chapter Scene Continuity Validator

This module provides intelligent validation of scene continuity across
chapter boundaries to ensure smooth transitions and logical consistency.

Key features:
- Temporal continuity tracking (time of day, time progression)
- Spatial continuity tracking (location, character positions)
- Character state continuity (injuries, possessions, status)
- Weather and environment continuity
- Prop and object tracking
- Transition smoothness validation

Round 200: 多章节场景连续性验证器
"""

from typing import Dict, List, Optional, Set, Tuple, Any
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
import logging
import re
from collections import defaultdict

logger = logging.getLogger(__name__)


class ContinuityIssueType(str, Enum):
    """Types of continuity issues"""
    TIME_GAP = "time_gap"  # Unexplained time jump
    LOCATION_JUMP = "location_jump"  # Sudden location change
    CHARACTER_DISAPPEARANCE = "character_disappearance"  # Character vanishes
    CHARACTER_APPEARANCE = "character_appearance"  # Character appears without explanation
    INJURY_INCONSISTENCY = "injury_inconsistency"  # Injury appears/disappears
    PROP_DISCREPANCY = "prop_discrepancy"  # Object appears/disappears
    WEATHER_CHANGE = "weather_change"  # Weather changes abruptly
    CONTRADICTORY_STATE = "contradictory_state"  # Character state contradiction
    SCENE_BREAK = "scene_break"  # Jarring scene transition


class IssueSeverity(str, Enum):
    """Severity levels for continuity issues"""
    CRITICAL = "critical"  # Breaks story logic
    HIGH = "high"  # Very noticeable
    MEDIUM = "medium"  # Noticeable
    LOW = "low"  # Minor detail
    INFO = "info"  # Just informational


@dataclass
class TimeState:
    """Time state of a scene"""
    hour: int = 12  # 0-23
    minute: int = 0
    period: str = ""  # "morning", "afternoon", "evening", "night"
    estimated_duration: float = 0.0  # Minutes scene covers

    def __post_init__(self):
        """Derive period from hour if not set"""
        if not self.period:
            if 5 <= self.hour < 12:
                self.period = "morning"
            elif 12 <= self.hour < 17:
                self.period = "afternoon"
            elif 17 <= self.hour < 21:
                self.period = "evening"
            else:
                self.period = "night"


@dataclass
class LocationState:
    """Location state of a scene"""
    place_name: str = ""
    indoor: Optional[bool] = None  # True=indoor, False=outdoor, None=unknown
    specific_location: str = ""  # e.g., "kitchen", "bedroom"

    def __str__(self):
        if self.specific_location:
            return f"{self.place_name} - {self.specific_location}"
        return self.place_name


@dataclass
class CharacterSceneState:
    """State of a character in a scene"""
    character_name: str
    present: bool = True
    position: str = ""  # Where they are in the scene
    status: str = ""  # e.g., "standing", "sitting", "injured"
    injuries: List[str] = field(default_factory=list)
    possessions: List[str] = field(default_factory=list)
    clothing: str = ""


@dataclass
class EnvironmentalState:
    """Environmental conditions"""
    weather: str = ""  # "sunny", "raining", "cloudy", etc.
    temperature: str = ""  # "hot", "cold", "warm"
    lighting: str = ""  # "bright", "dim", "dark"


@dataclass
class SceneState:
    """Complete state of a scene/chapter"""
    chapter_number: int

    # Time
    time: TimeState = field(default_factory=TimeState)

    # Location
    location: LocationState = field(default_factory=LocationState)

    # Characters
    characters: Dict[str, CharacterSceneState] = field(default_factory=dict)

    # Environment
    environment: EnvironmentalState = field(default_factory=EnvironmentalState)

    # Props mentioned
    props: Set[str] = field(default_factory=set)

    # Scene breaks
    has_scene_break: bool = False


@dataclass
class ContinuityIssue:
    """Detected continuity issue"""
    issue_type: ContinuityIssueType
    severity: IssueSeverity
    chapter_from: int
    chapter_to: int

    # Details
    description: str = ""
    expected_state: str = ""
    actual_state: str = ""
    affected_characters: List[str] = field(default_factory=list)

    # Suggestions
    suggestions: List[str] = field(default_factory=list)

    # Metadata
    detected_at: datetime = field(default_factory=datetime.now)


@dataclass
class ContinuityReport:
    """Comprehensive continuity report"""
    total_chapters: int = 0
    total_issues: int = 0

    # Issues by type
    issues_by_type: Dict[ContinuityIssueType, int] = field(default_factory=dict)

    # Issues by severity
    critical_issues: List[ContinuityIssue] = field(default_factory=list)
    high_issues: List[ContinuityIssue] = field(default_factory=list)
    medium_issues: List[ContinuityIssue] = field(default_factory=list)
    low_issues: List[ContinuityIssue] = field(default_factory=list)

    # All issues
    all_issues: List[ContinuityIssue] = field(default_factory=list)

    # Scene states
    scene_states: Dict[int, SceneState] = field(default_factory=dict)

    # Overall score
    continuity_score: float = 0.0  # 0-1

    # Recommendations
    recommendations: List[str] = field(default_factory=list)

    generated_at: datetime = field(default_factory=datetime.now)


class SceneStateExtractor:
    """
    Extract scene state from chapter content

    Uses pattern matching and heuristics to identify scene elements.
    """

    def __init__(self):
        """Initialize SceneStateExtractor"""
        # Time patterns
        self.time_patterns = {
            "morning": ["早上", "清晨", "早晨", "黎明"],
            "afternoon": ["下午", "午后", "中午"],
            "evening": ["傍晚", "黄昏", "晚上"],
            "night": ["深夜", "夜晚", "半夜", "夜里"],
        }

        # Location patterns
        self.location_patterns = {
            "indoor": ["房间", "屋内", "室内", "家里"],
            "outdoor": ["外面", "户外", "街道", "野外"],
        }

    def extract_scene_state(
        self,
        chapter_number: int,
        content: str
    ) -> SceneState:
        """
        Extract scene state from chapter content

        Args:
            chapter_number: Chapter number
            content: Chapter text content

        Returns:
            SceneState
        """
        scene = SceneState(chapter_number=chapter_number)

        # Extract time
        scene.time = self._extract_time(content)

        # Extract location
        scene.location = self._extract_location(content)

        # Extract characters (simplified)
        # In production, would use NER
        scene.characters = self._extract_characters(content)

        # Extract environment
        scene.environment = self._extract_environment(content)

        return scene

    def _extract_time(self, content: str) -> TimeState:
        """Extract time information"""
        time_state = TimeState()

        # Check for time periods
        for period, keywords in self.time_patterns.items():
            for keyword in keywords:
                if keyword in content:
                    time_state.period = period
                    break

        # Try to extract specific hour (simplified)
        hour_match = re.search(r'(\d+)点', content)
        if hour_match:
            time_state.hour = int(hour_match.group(1)) % 24

        return time_state

    def _extract_location(self, content: str) -> LocationState:
        """Extract location information"""
        location = LocationState()

        # Check for indoor/outdoor
        for status, keywords in self.location_patterns.items():
            for keyword in keywords:
                if keyword in content:
                    location.indoor = (status == "indoor")
                    break

        # Extract place names (simplified)
        if "房间" in content:
            location.place_name = "房间"
        elif "街道" in content:
            location.place_name = "街道"
        elif "森林" in content:
            location.place_name = "森林"

        return location

    def _extract_characters(self, content: str) -> Dict[str, CharacterSceneState]:
        """Extract character information (simplified)"""
        characters = {}

        # Extract potential character names (simplified)
        name_pattern = r'([\u4e00-\u9fa5]{2,3})(?:是|在|走|说)'
        matches = re.findall(name_pattern, content)

        for name in matches[:5]:  # Limit to first 5 names
            if name not in characters:
                characters[name] = CharacterSceneState(
                    character_name=name,
                    present=True
                )

        return characters

    def _extract_environment(self, content: str) -> EnvironmentalState:
        """Extract environmental information"""
        env = EnvironmentalState()

        # Weather
        if "雨" in content or "下雨" in content:
            env.weather = "raining"
        elif "晴" in content or "阳光" in content:
            env.weather = "sunny"
        elif "云" in content or "阴" in content:
            env.weather = "cloudy"

        # Lighting
        if "黑暗" in content or "漆黑" in content:
            env.lighting = "dark"
        elif "明亮" in content or "光线充足" in content:
            env.lighting = "bright"

        return env


class SceneContinuityValidator:
    """
    Validate scene continuity across chapters

    Detects inconsistencies and gaps in scene transitions.
    """

    def __init__(self):
        """Initialize SceneContinuityValidator"""
        self.scene_states: Dict[int, SceneState] = {}

    def validate_continuity(
        self,
        scene_states: Dict[int, SceneState]
    ) -> List[ContinuityIssue]:
        """
        Validate continuity across all chapters

        Args:
            scene_states: Scene state per chapter

        Returns:
            List of detected issues
        """
        self.scene_states = scene_states
        issues = []

        if len(scene_states) < 2:
            return issues

        chapter_numbers = sorted(scene_states.keys())

        # Check each transition
        for i in range(len(chapter_numbers) - 1):
            current_chapter = chapter_numbers[i]
            next_chapter = chapter_numbers[i + 1]

            current_scene = scene_states[current_chapter]
            next_scene = scene_states[next_chapter]

            # Check time continuity
            time_issues = self._check_time_continuity(current_scene, next_scene)
            issues.extend(time_issues)

            # Check location continuity
            location_issues = self._check_location_continuity(current_scene, next_scene)
            issues.extend(location_issues)

            # Check character continuity
            character_issues = self._check_character_continuity(current_scene, next_scene)
            issues.extend(character_issues)

            # Check environmental continuity
            env_issues = self._check_environment_continuity(current_scene, next_scene)
            issues.extend(env_issues)

        return issues

    def _check_time_continuity(
        self,
        current: SceneState,
        next_scene: SceneState
    ) -> List[ContinuityIssue]:
        """Check time continuity"""
        issues = []

        # Check for unexplained time jumps
        if current.time.period and next_scene.time.period:
            # Define period order
            period_order = ["morning", "afternoon", "evening", "night"]

            try:
                current_idx = period_order.index(current.time.period)
                next_idx = period_order.index(next_scene.time.period)

                # If time moves backward without explanation
                if next_idx < current_idx and next_idx < current_idx - 1:
                    issue = ContinuityIssue(
                        issue_type=ContinuityIssueType.TIME_GAP,
                        severity=IssueSeverity.MEDIUM,
                        chapter_from=current.chapter_number,
                        chapter_to=next_scene.chapter_number,
                        description=f"时间从{current.time.period}变为{next_scene.time.period}，可能缺少过渡",
                        expected_state=f"时间应持续或前进",
                        actual_state=f"时间回退到{next_scene.time.period}",
                        suggestions=["添加时间过渡说明", "明确时间跳跃的原因"]
                    )
                    issues.append(issue)
            except ValueError:
                pass  # Period not in list

        return issues

    def _check_location_continuity(
        self,
        current: SceneState,
        next_scene: SceneState
    ) -> List[ContinuityIssue]:
        """Check location continuity"""
        issues = []

        if current.location.place_name and next_scene.location.place_name:
            # If location changes completely without explanation
            if (current.location.place_name != next_scene.location.place_name and
                not self._is_location_change_justified(current, next_scene)):

                severity = IssueSeverity.HIGH if current.location.indoor != next_scene.location.indoor else IssueSeverity.MEDIUM

                issue = ContinuityIssue(
                    issue_type=ContinuityIssueType.LOCATION_JUMP,
                    severity=severity,
                    chapter_from=current.chapter_number,
                    chapter_to=next_scene.chapter_number,
                    description=f"地点从{current.location.place_name}突然变为{next_scene.location.place_name}",
                    expected_state=f"保持在{current.location.place_name}或添加过渡",
                    actual_state=f"直接出现在{next_scene.location.place_name}",
                    suggestions=["添加场景转换说明", "描述如何到达新地点"]
                )
                issues.append(issue)

        return issues

    def _is_location_change_justified(
        self,
        current: SceneState,
        next_scene: SceneState
    ) -> bool:
        """Check if location change is justified"""
        # Simplified - in production would check for travel indicators
        return False

    def _check_character_continuity(
        self,
        current: SceneState,
        next_scene: SceneState
    ) -> List[ContinuityIssue]:
        """Check character continuity"""
        issues = []

        current_characters = set(current.characters.keys())
        next_characters = set(next_scene.characters.keys())

        # Check for disappeared characters
        disappeared = current_characters - next_characters
        for char in disappeared:
            if current.characters[char].present:
                issue = ContinuityIssue(
                    issue_type=ContinuityIssueType.CHARACTER_DISAPPEARANCE,
                    severity=IssueSeverity.LOW,
                    chapter_from=current.chapter_number,
                    chapter_to=next_scene.chapter_number,
                    description=f"角色{char}在下一章中消失",
                    expected_state=f"{char}应该在场或有离开的说明",
                    actual_state=f"{char}未提及",
                    affected_characters=[char],
                    suggestions=["说明角色的去向", "添加角色离开的场景"]
                )
                issues.append(issue)

        # Check for appeared characters
        appeared = next_characters - current_characters
        for char in appeared:
            issue = ContinuityIssue(
                issue_type=ContinuityIssueType.CHARACTER_APPEARANCE,
                severity=IssueSeverity.MEDIUM,
                chapter_from=current.chapter_number,
                chapter_to=next_scene.chapter_number,
                description=f"角色{char}突然出现",
                expected_state=f"应先介绍{char}",
                actual_state=f"{char}直接出现",
                affected_characters=[char],
                suggestions=["添加角色登场说明", "描述角色从何处来"]
            )
            issues.append(issue)

        return issues

    def _check_environment_continuity(
        self,
        current: SceneState,
        next_scene: SceneState
    ) -> List[ContinuityIssue]:
        """Check environmental continuity"""
        issues = []

        # Check weather changes
        if current.environment.weather and next_scene.environment.weather:
            if current.environment.weather != next_scene.environment.weather:
                issue = ContinuityIssue(
                    issue_type=ContinuityIssueType.WEATHER_CHANGE,
                    severity=IssueSeverity.LOW,
                    chapter_from=current.chapter_number,
                    chapter_to=next_scene.chapter_number,
                    description=f"天气从{current.environment.weather}变为{next_scene.environment.weather}",
                    expected_state=f"保持{current.environment.weather}天气",
                    actual_state=f"变为{next_scene.environment.weather}",
                    suggestions=["添加天气变化说明", "明确时间流逝导致天气变化"]
                )
                issues.append(issue)

        return issues


class SceneContinuitySystem:
    """
    Main system for scene continuity validation

    Combines extraction and validation for comprehensive continuity checks.
    """

    def __init__(self):
        """Initialize SceneContinuitySystem"""
        self.extractor = SceneStateExtractor()
        self.validator = SceneContinuityValidator()

    def analyze_novel(
        self,
        chapters: Dict[int, str]
    ) -> ContinuityReport:
        """
        Analyze scene continuity for entire novel

        Args:
            chapters: Dictionary of chapter_number -> content

        Returns:
            ContinuityReport
        """
        # Extract scene states
        scene_states = {}
        for chapter_num in sorted(chapters.keys()):
            content = chapters[chapter_num]
            state = self.extractor.extract_scene_state(chapter_num, content)
            scene_states[chapter_num] = state

        # Validate continuity
        issues = self.validator.validate_continuity(scene_states)

        # Categorize issues
        critical = [iss for iss in issues if iss.severity == IssueSeverity.CRITICAL]
        high = [iss for iss in issues if iss.severity == IssueSeverity.HIGH]
        medium = [iss for iss in issues if iss.severity == IssueSeverity.MEDIUM]
        low = [iss for iss in issues if iss.severity == IssueSeverity.LOW]

        # Count by type
        by_type = defaultdict(int)
        for issue in issues:
            by_type[issue.issue_type] += 1

        # Calculate continuity score
        if scene_states:
            base_score = 1.0
            for issue in issues:
                if issue.severity == IssueSeverity.CRITICAL:
                    base_score -= 0.2
                elif issue.severity == IssueSeverity.HIGH:
                    base_score -= 0.1
                elif issue.severity == IssueSeverity.MEDIUM:
                    base_score -= 0.05
                elif issue.severity == IssueSeverity.LOW:
                    base_score -= 0.02

            continuity_score = max(0.0, base_score)
        else:
            continuity_score = 1.0

        # Generate recommendations
        recommendations = self._generate_recommendations(issues, continuity_score)

        return ContinuityReport(
            total_chapters=len(chapters),
            total_issues=len(issues),
            issues_by_type=dict(by_type),
            critical_issues=critical,
            high_issues=high,
            medium_issues=medium,
            low_issues=low,
            all_issues=issues,
            scene_states=scene_states,
            continuity_score=continuity_score,
            recommendations=recommendations
        )

    def _generate_recommendations(
        self,
        issues: List[ContinuityIssue],
        score: float
    ) -> List[str]:
        """Generate improvement recommendations"""
        recommendations = []

        if not issues:
            recommendations.append("场景连续性良好，未发现问题。")
            return recommendations

        if score < 0.5:
            recommendations.append("场景连续性需要改进：")

        # Common issues
        time_issues = [iss for iss in issues if iss.issue_type == ContinuityIssueType.TIME_GAP]
        if time_issues:
            recommendations.append(f"- 发现{len(time_issues)}个时间连续性问题，建议添加时间过渡说明")

        location_issues = [iss for iss in issues if iss.issue_type == ContinuityIssueType.LOCATION_JUMP]
        if location_issues:
            recommendations.append(f"- 发现{len(location_issues)}个地点跳跃问题，建议添加场景转换")

        character_issues = [iss for iss in issues if iss.issue_type in [
            ContinuityIssueType.CHARACTER_DISAPPEARANCE,
            ContinuityIssueType.CHARACTER_APPEARANCE
        ]]
        if character_issues:
            recommendations.append(f"- 发现{len(character_issues)}个角色出场/退场问题，建议添加说明")

        return recommendations

    def get_scene_state(self, chapter_number: int) -> Optional[SceneState]:
        """Get scene state for a specific chapter"""
        return self.validator.scene_states.get(chapter_number)
