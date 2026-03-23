"""
Plot Coherence Tracking System

This module provides comprehensive plot coherence tracking for long novels,
ensuring consistency across characters, events, timelines, and foreshadowing.

Key features:
- Foreshadowing lifecycle management (plant, track, payoff)
- Character relationship graph visualization and tracking
- Timeline consistency validation
- Plot dependency graph analysis
- Coherence scoring and recommendations

Round 194: 情节连贯性追踪系统
"""

from typing import Dict, List, Optional, Any, Tuple, Set
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import logging
import re
from collections import defaultdict, Counter

logger = logging.getLogger(__name__)


class ForeshadowingStatus(str, Enum):
    """Status of foreshadowing elements"""
    PLANTED = "planted"  # 伏笔已种下
    DEVELOPING = "developing"  # 伏笔发展中
    READY_TO_PAYOFF = "ready_to_payoff"  # 准备回收
    PAID_OFF = "paid_off"  # 已回收
    ABANDONED = "abandoned"  # 已放弃


class RelationshipType(str, Enum):
    """Types of character relationships"""
    ALLY = "ally"  # 盟友
    ENEMY = "enemy"  # 敌人
    MENTOR = "mentor"  # 导师
    STUDENT = "student"  # 学生
    FAMILY = "family"  # 家人
    ROMANTIC = "romantic"  # 恋爱
    FRIEND = "friend"  # 朋友
    RIVAL = "rival"  # 竞争者
    NEUTRAL = "neutral"  # 中立
    UNKNOWN = "unknown"  # 未知


class TimelineEventType(str, Enum):
    """Types of timeline events"""
    BIRTH = "birth"  # 出生
    DEATH = "death"  # 死亡
    MEETING = "meeting"  # 相遇
    SEPARATION = "separation"  # 分离
    DISCOVERY = "discovery"  # 发现
    BATTLE = "battle"  # 战斗
    JOURNEY = "journey"  # 旅行
    TRANSFORMATION = "transformation"  # 转变
    OTHER = "other"  # 其他


@dataclass
class ForeshadowingElement:
    """A foreshadowing element"""
    element_id: str
    description: str

    # Lifecycle
    status: ForeshadowingStatus = ForeshadowingStatus.PLANTED

    # Planting
    planted_chapter: int = 0
    planted_content: str = ""
    planting_keywords: List[str] = field(default_factory=list)

    # Development
    developed_chapters: List[int] = field(default_factory=list)
    development_notes: List[str] = field(default_factory=list)

    # Payoff
    payoff_chapter: Optional[int] = None
    payoff_content: str = ""
    payoff_quality: float = 0.0  # 0-1

    # Tracking
    importance: float = 0.5  # 0-1, how important this foreshadowing is
    urgency: float = 0.0  # 0-1, how urgently it needs payoff

    # Metadata
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)


@dataclass
class RelationshipEdge:
    """Relationship between two characters"""
    character_a: str
    character_b: str
    relationship_type: RelationshipType

    # Relationship strength and details
    strength: float = 0.5  # 0-1, how strong the relationship is
    description: str = ""

    # Timeline
    formed_chapter: int = 0
    changed_chapters: List[int] = field(default_factory=list)
    change_history: List[Tuple[int, RelationshipType, str]] = field(default_factory=list)

    # Current status
    is_active: bool = True
    sentiment: float = 0.0  # -1 (hostile) to +1 (friendly)

    # Metadata
    updated_at: datetime = field(default_factory=datetime.now)


@dataclass
class TimelineEvent:
    """Event in story timeline"""
    event_id: str
    event_type: TimelineEventType
    description: str

    # Timing
    chapter_number: int
    relative_time: str = ""  # e.g., "三天后", "同年", "十年后"
    absolute_time: Optional[str] = None  # e.g., "修历123年春"

    # Participants
    characters_involved: Set[str] = field(default_factory=set)
    locations: Set[str] = field(default_factory=set)

    # Dependencies
    prerequisites: List[str] = field(default_factory=list)  # event_ids
    consequences: List[str] = field(default_factory=list)  # event_ids

    # Metadata
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class PlotDependencyNode:
    """Node in plot dependency graph"""
    node_id: str
    node_type: str  # "event", "revelation", "conflict", "resolution"
    description: str

    # Chapter location
    chapter_number: int

    # Dependencies
    depends_on: List[str] = field(default_factory=list)  # node_ids
    enables: List[str] = field(default_factory=list)  # node_ids

    # Status
    is_resolved: bool = False

    # Coherence metrics
    logical_consistency: float = 0.0  # 0-1
    narrative_necessity: float = 0.0  # 0-1


@dataclass
class CoherenceReport:
    """Overall coherence report"""
    total_score: float = 0.0  # 0-1

    # Foreshadowing metrics
    foreshadowing_score: float = 0.0
    planted_count: int = 0
    paid_off_count: int = 0
    abandoned_count: int = 0
    overdue_foreshadowings: List[str] = field(default_factory=list)

    # Relationship metrics
    relationship_consistency: float = 0.0
    total_relationships: int = 0
    active_relationships: int = 0
    relationship_changes: int = 0

    # Timeline metrics
    timeline_consistency: float = 0.0
    total_events: int = 0
    timeline_violations: List[str] = field(default_factory=list)

    # Plot dependency metrics
    plot_logic_score: float = 0.0
    total_nodes: int = 0
    resolved_nodes: int = 0
    circular_dependencies: List[str] = field(default_factory=list)

    # Recommendations
    recommendations: List[str] = field(default_factory=list)

    # Metadata
    generated_at: datetime = field(default_factory=datetime.now)


class ForeshadowingLifecycleManager:
    """
    Manage foreshadowing elements throughout the novel

    Tracks foreshadowing from planting to payoff, ensuring
    no important plot threads are abandoned.
    """

    def __init__(self):
        """Initialize ForeshadowingLifecycleManager"""
        self.foreshadowings: Dict[str, ForeshadowingElement] = {}
        self.chapter_foreshadowings: Dict[int, List[str]] = defaultdict(list)

        # Patterns for detecting foreshadowing
        self.foreshadowing_keywords = [
            "神秘", "奇怪", "意外", "发现", "秘密", "隐藏",
            "伏笔", "暗示", "预示", "不祥", "异常"
        ]

    def plant_foreshadowing(
        self,
        element_id: str,
        description: str,
        chapter: int,
        content: str,
        importance: float = 0.5,
        keywords: List[str] = None
    ) -> ForeshadowingElement:
        """
        Plant a new foreshadowing element

        Args:
            element_id: Unique identifier
            description: What is being foreshadowed
            chapter: Chapter where planted
            content: Content snippet
            importance: How important (0-1)
            keywords: Keywords for tracking

        Returns:
            ForeshadowingElement
        """
        element = ForeshadowingElement(
            element_id=element_id,
            description=description,
            planted_chapter=chapter,
            planted_content=content,
            importance=importance,
            planting_keywords=keywords or []
        )

        self.foreshadowings[element_id] = element
        self.chapter_foreshadowings[chapter].append(element_id)

        logger.info(f"Planted foreshadowing '{element_id}' in chapter {chapter}")

        return element

    def develop_foreshadowing(
        self,
        element_id: str,
        chapter: int,
        note: str
    ):
        """
        Record development of a foreshadowing element

        Args:
            element_id: Foreshadowing element ID
            chapter: Current chapter
            note: Development note
        """
        if element_id not in self.foreshadowings:
            logger.warning(f"Foreshadowing '{element_id}' not found")
            return

        element = self.foreshadowings[element_id]

        if chapter not in element.developed_chapters:
            element.developed_chapters.append(chapter)

        element.development_notes.append(f"Chapter {chapter}: {note}")
        element.status = ForeshadowingStatus.DEVELOPING
        element.updated_at = datetime.now()

        logger.info(f"Developed foreshadowing '{element_id}' in chapter {chapter}")

    def payoff_foreshadowing(
        self,
        element_id: str,
        chapter: int,
        content: str,
        quality: float = 0.8
    ):
        """
        Payoff a foreshadowing element

        Args:
            element_id: Foreshadowing element ID
            chapter: Chapter where paid off
            content: Payoff content
            quality: Quality of payoff (0-1)
        """
        if element_id not in self.foreshadowings:
            logger.warning(f"Foreshadowing '{element_id}' not found")
            return

        element = self.foreshadowings[element_id]

        element.payoff_chapter = chapter
        element.payoff_content = content
        element.payoff_quality = quality
        element.status = ForeshadowingStatus.PAID_OFF
        element.updated_at = datetime.now()

        logger.info(f"Paid off foreshadowing '{element_id}' in chapter {chapter}")

    def detect_foreshadowing_in_content(
        self,
        chapter: int,
        content: str
    ) -> List[ForeshadowingElement]:
        """
        Detect potential foreshadowing in content

        Args:
            chapter: Chapter number
            content: Chapter content

        Returns:
            List of detected foreshadowing elements
        """
        detected = []

        # Look for foreshadowing keywords
        for keyword in self.foreshadowing_keywords:
            if keyword in content:
                # Extract sentences with keyword
                sentences = re.split(r'[。！？.!?]', content)
                for sentence in sentences:
                    if keyword in sentence and len(sentence.strip()) > 5:
                        element_id = f"foreshadow_{chapter}_{len(detected)}"
                        element = self.plant_foreshadowing(
                            element_id=element_id,
                            description=f"Detected: {sentence.strip()[:50]}",
                            chapter=chapter,
                            content=sentence.strip(),
                            importance=0.5,
                            keywords=[keyword]
                        )
                        detected.append(element)

        return detected

    def check_overdue_foreshadowings(
        self,
        current_chapter: int,
        chapter_threshold: int = 20
    ) -> List[ForeshadowingElement]:
        """
        Check for foreshadowings that should be paid off

        Args:
            current_chapter: Current chapter number
            chapter_threshold: How many chapters before considered overdue

        Returns:
            List of overdue foreshadowings
        """
        overdue = []

        for element in self.foreshadowings.values():
            if element.status in [ForeshadowingStatus.PLANTED, ForeshadowingStatus.DEVELOPING]:
                chapters_since_planting = current_chapter - element.planted_chapter

                # Calculate urgency based on importance and time
                element.urgency = min(1.0, chapters_since_planting / (chapter_threshold * (1.1 - element.importance)))

                if element.urgency > 0.7:  # High urgency threshold
                    overdue.append(element)

        return overdue

    def get_abandoned_foreshadowings(
        self,
        current_chapter: int,
        abandonment_threshold: int = 50
    ) -> List[ForeshadowingElement]:
        """
        Get foreshadowings that are likely abandoned

        Args:
            current_chapter: Current chapter number
            abandonment_threshold: Chapters before considered abandoned

        Returns:
            List of abandoned foreshadowings
        """
        abandoned = []

        for element in self.foreshadowings.values():
            if element.status in [ForeshadowingStatus.PLANTED, ForeshadowingStatus.DEVELOPING]:
                if current_chapter - element.planted_chapter > abandonment_threshold:
                    element.status = ForeshadowingStatus.ABANDONED
                    abandoned.append(element)

        return abandoned


class CharacterRelationshipGraph:
    """
    Track and visualize character relationships

    Maintains a graph of character relationships and their evolution.
    """

    def __init__(self):
        """Initialize CharacterRelationshipGraph"""
        self.nodes: Set[str] = set()  # Character names
        self.edges: Dict[Tuple[str, str], RelationshipEdge] = {}
        self.character_appearances: Dict[str, Set[int]] = defaultdict(set)

    def add_character(self, character_name: str, chapter: int):
        """
        Add a character to the graph

        Args:
            character_name: Name of character
            chapter: Chapter of first appearance
        """
        self.nodes.add(character_name)
        self.character_appearances[character_name].add(chapter)

    def add_relationship(
        self,
        character_a: str,
        character_b: str,
        relationship_type: RelationshipType,
        chapter: int,
        strength: float = 0.5,
        description: str = "",
        sentiment: float = 0.0
    ) -> RelationshipEdge:
        """
        Add or update a relationship between characters

        Args:
            character_a: First character
            character_b: Second character
            relationship_type: Type of relationship
            chapter: Chapter where relationship formed/changed
            strength: Relationship strength (0-1)
            description: Description of relationship
            sentiment: Sentiment score (-1 to +1)

        Returns:
            RelationshipEdge
        """
        # Ensure characters exist
        self.add_character(character_a, chapter)
        self.add_character(character_b, chapter)

        # Create edge key (sorted for consistency)
        key = tuple(sorted([character_a, character_b]))

        if key in self.edges:
            # Update existing relationship
            edge = self.edges[key]
            edge.change_history.append((chapter, relationship_type, description))
            edge.changed_chapters.append(chapter)
            edge.relationship_type = relationship_type
            edge.strength = strength
            edge.description = description
            edge.sentiment = sentiment
            edge.updated_at = datetime.now()
        else:
            # Create new relationship
            edge = RelationshipEdge(
                character_a=character_a,
                character_b=character_b,
                relationship_type=relationship_type,
                strength=strength,
                description=description,
                sentiment=sentiment,
                formed_chapter=chapter
            )
            self.edges[key] = edge

        logger.info(f"Updated relationship: {character_a} - {character_b} ({relationship_type})")

        return edge

    def get_relationship(
        self,
        character_a: str,
        character_b: str
    ) -> Optional[RelationshipEdge]:
        """
        Get relationship between two characters

        Args:
            character_a: First character
            character_b: Second character

        Returns:
            RelationshipEdge or None
        """
        key = tuple(sorted([character_a, character_b]))
        return self.edges.get(key)

    def get_character_relationships(
        self,
        character_name: str
    ) -> List[RelationshipEdge]:
        """
        Get all relationships for a character

        Args:
            character_name: Character name

        Returns:
            List of RelationshipEdge
        """
        relationships = []

        for key, edge in self.edges.items():
            if character_name in key and edge.is_active:
                relationships.append(edge)

        return relationships

    def detect_relationship_changes(
        self,
        chapter: int,
        content: str
    ) -> List[Tuple[str, str, str]]:
        """
        Detect relationship changes in content

        Args:
            chapter: Chapter number
            content: Chapter content

        Returns:
            List of (char_a, char_b, change_description)
        """
        changes = []

        # Simple pattern-based detection
        # In production, would use more sophisticated NLP

        # Look for conflict indicators
        conflict_patterns = [
            (r"(\w{2,4})与(\w{2,4})为敌", "enemy"),
            (r"(\w{2,4})攻击(\w{2,4})", "enemy"),
            (r"(\w{2,4})背叛(\w{2,4})", "enemy"),
        ]

        # Look for alliance indicators
        alliance_patterns = [
            (r"(\w{2,4})与(\w{2,4})结盟", "ally"),
            (r"(\w{2,4})加入(\w{2,4})", "ally"),
        ]

        all_patterns = conflict_patterns + alliance_patterns

        for pattern, rel_type in all_patterns:
            matches = re.findall(pattern, content)
            for char_a, char_b in matches:
                if char_a in self.nodes and char_b in self.nodes:
                    changes.append((char_a, char_b, rel_type))

        return changes

    def calculate_relationship_consistency(self) -> float:
        """
        Calculate overall relationship consistency score

        Returns:
            Consistency score (0-1)
        """
        if not self.edges:
            return 1.0

        # Check for frequent changes (inconsistency)
        total_changes = sum(len(edge.changed_chapters) for edge in self.edges.values())
        total_relationships = len(self.edges)

        if total_relationships == 0:
            return 1.0

        avg_changes = total_changes / total_relationships

        # More changes = less consistent
        consistency = max(0.0, 1.0 - (avg_changes / 10.0))

        return consistency


class TimelineValidator:
    """
    Validate timeline consistency

    Ensures events occur in logical temporal order.
    """

    def __init__(self):
        """Initialize TimelineValidator"""
        self.events: Dict[str, TimelineEvent] = {}
        self.chapter_events: Dict[int, List[str]] = defaultdict(list)

        # Temporal markers
        self.temporal_markers = [
            "天后", "个月后", "年后",
            "次日", "次日清晨", "当晚",
            "同时", "与此同时", "此前", "此后"
        ]

    def add_event(
        self,
        event_id: str,
        event_type: TimelineEventType,
        description: str,
        chapter: int,
        relative_time: str = "",
        absolute_time: str = None,
        characters: Set[str] = None,
        locations: Set[str] = None
    ) -> TimelineEvent:
        """
        Add a timeline event

        Args:
            event_id: Unique identifier
            event_type: Type of event
            description: Event description
            chapter: Chapter number
            relative_time: Relative time marker
            absolute_time: Absolute time marker
            characters: Characters involved
            locations: Locations involved

        Returns:
            TimelineEvent
        """
        event = TimelineEvent(
            event_id=event_id,
            event_type=event_type,
            description=description,
            chapter_number=chapter,
            relative_time=relative_time,
            absolute_time=absolute_time,
            characters_involved=characters or set(),
            locations=locations or set()
        )

        self.events[event_id] = event
        self.chapter_events[chapter].append(event_id)

        logger.info(f"Added event '{event_id}' in chapter {chapter}")

        return event

    def detect_events_in_content(
        self,
        chapter: int,
        content: str
    ) -> List[TimelineEvent]:
        """
        Detect timeline events in content

        Args:
            chapter: Chapter number
            content: Chapter content

        Returns:
            List of detected events
        """
        detected = []

        # Look for event indicators
        event_indicators = {
            TimelineEventType.MEETING: ["相遇", "遇见", "遇到", "见面"],
            TimelineEventType.SEPARATION: ["分离", "离开", "告别", "离去"],
            TimelineEventType.DISCOVERY: ["发现", "找到", "察觉", "意识到"],
            TimelineEventType.BATTLE: ["战斗", "交战", "大战", "激战"],
            TimelineEventType.JOURNEY: ["出发", "启程", "赶路", "旅行"],
            TimelineEventType.DEATH: ["死亡", "身亡", "牺牲", "死去"],
            TimelineEventType.TRANSFORMATION: ["突破", "蜕变", "进化", "转变"]
        }

        sentences = re.split(r'[。！？.!?]', content)

        for sentence in sentences:
            for event_type, keywords in event_indicators.items():
                if any(kw in sentence for kw in keywords):
                    event_id = f"event_{chapter}_{len(detected)}"
                    event = self.add_event(
                        event_id=event_id,
                        event_type=event_type,
                        description=sentence.strip()[:100],
                        chapter=chapter
                    )
                    detected.append(event)
                    break

        return detected

    def validate_timeline(self) -> List[str]:
        """
        Validate timeline consistency

        Returns:
            List of violation descriptions
        """
        violations = []

        # Sort events by chapter
        sorted_events = sorted(self.events.values(), key=lambda e: e.chapter_number)

        # Check for logical inconsistencies
        for i, event in enumerate(sorted_events):
            # Check if death occurs before later appearances
            if event.event_type == TimelineEventType.DEATH:
                character = list(event.characters_involved)[0] if event.characters_involved else None

                if character:
                    # Look for events after death involving this character
                    for later_event in sorted_events[i+1:]:
                        if character in later_event.characters_involved:
                            if later_event.event_type not in [TimelineEventType.DEATH, TimelineEventType.BIRTH]:
                                violations.append(
                                    f"Character {character} appears in chapter {later_event.chapter_number} "
                                    f"after death in chapter {event.chapter_number}"
                                )

        return violations

    def extract_temporal_flow(self, content: str) -> List[str]:
        """
        Extract temporal markers from content

        Args:
            content: Chapter content

        Returns:
            List of temporal markers found
        """
        markers_found = []

        for marker in self.temporal_markers:
            if marker in content:
                markers_found.append(marker)

        return markers_found


class PlotDependencyAnalyzer:
    """
    Analyze plot dependencies and logical flow

    Creates a dependency graph of plot events to ensure
    logical consistency and narrative necessity.
    """

    def __init__(self):
        """Initialize PlotDependencyAnalyzer"""
        self.nodes: Dict[str, PlotDependencyNode] = {}
        self.chapter_nodes: Dict[int, List[str]] = defaultdict(list)

    def add_node(
        self,
        node_id: str,
        node_type: str,
        description: str,
        chapter: int,
        depends_on: List[str] = None
    ) -> PlotDependencyNode:
        """
        Add a plot node

        Args:
            node_id: Unique identifier
            node_type: Type of node
            description: Description
            chapter: Chapter number
            depends_on: List of node IDs this depends on

        Returns:
            PlotDependencyNode
        """
        node = PlotDependencyNode(
            node_id=node_id,
            node_type=node_type,
            description=description,
            chapter_number=chapter,
            depends_on=depends_on or []
        )

        self.nodes[node_id] = node
        self.chapter_nodes[chapter].append(node_id)

        # Update dependencies
        for dep_id in node.depends_on:
            if dep_id in self.nodes:
                if node_id not in self.nodes[dep_id].enables:
                    self.nodes[dep_id].enables.append(node_id)

        logger.info(f"Added plot node '{node_id}' in chapter {chapter}")

        return node

    def detect_plot_nodes(
        self,
        chapter: int,
        content: str
    ) -> List[PlotDependencyNode]:
        """
        Detect plot nodes in content

        Args:
            chapter: Chapter number
            content: Chapter content

        Returns:
            List of detected nodes
        """
        detected = []

        # Node type patterns
        node_patterns = {
            "conflict": ["冲突", "矛盾", "争执", "对抗"],
            "revelation": ["发现", "真相", "揭露", "揭示"],
            "resolution": ["解决", "化解", "平息", "结束"],
            "transformation": ["改变", "转变", "突破", "蜕变"]
        }

        sentences = re.split(r'[。！？.!?]', content)

        for sentence in sentences:
            for node_type, keywords in node_patterns.items():
                if any(kw in sentence for kw in keywords):
                    node_id = f"node_{chapter}_{len(detected)}"
                    node = self.add_node(
                        node_id=node_id,
                        node_type=node_type,
                        description=sentence.strip()[:100],
                        chapter=chapter
                    )
                    detected.append(node)
                    break

        return detected

    def analyze_dependencies(self) -> List[str]:
        """
        Analyze dependencies and detect issues

        Returns:
            List of issue descriptions
        """
        issues = []

        # Check for circular dependencies
        visited = set()
        rec_stack = set()

        def has_cycle(node_id, path=None):
            if path is None:
                path = []

            if node_id in rec_stack:
                cycle_path = path[path.index(node_id):] + [node_id]
                return True, cycle_path

            if node_id in visited:
                return False, []

            visited.add(node_id)
            rec_stack.add(node_id)
            path.append(node_id)

            for dep_id in self.nodes[node_id].depends_on:
                if dep_id in self.nodes:
                    has_c, cycle = has_cycle(dep_id, path)
                    if has_c:
                        return True, cycle

            rec_stack.remove(node_id)
            path.pop()
            return False, []

        for node_id in self.nodes:
            if node_id not in visited:
                has_c, cycle = has_cycle(node_id)
                if has_c:
                    issues.append(f"Circular dependency detected: {' -> '.join(cycle)}")

        return issues

    def calculate_logical_consistency(self) -> float:
        """
        Calculate overall logical consistency score

        Returns:
            Consistency score (0-1)
        """
        if not self.nodes:
            return 1.0

        issues = self.analyze_dependencies()

        # Each issue reduces consistency
        consistency = max(0.0, 1.0 - (len(issues) * 0.2))

        return consistency


class PlotCoherenceTracker:
    """
    Main orchestrator for plot coherence tracking

    Combines all coherence tracking systems into one interface.
    """

    def __init__(self):
        """Initialize PlotCoherenceTracker"""
        self.foreshadowing_manager = ForeshadowingLifecycleManager()
        self.relationship_graph = CharacterRelationshipGraph()
        self.timeline_validator = TimelineValidator()
        self.dependency_analyzer = PlotDependencyAnalyzer()

        self.current_chapter = 0

    def process_chapter(
        self,
        chapter_number: int,
        content: str
    ) -> CoherenceReport:
        """
        Process a chapter and update all tracking systems

        Args:
            chapter_number: Chapter number
            content: Chapter content

        Returns:
            CoherenceReport
        """
        self.current_chapter = chapter_number

        # Detect foreshadowings
        self.foreshadowing_manager.detect_foreshadowing_in_content(chapter_number, content)

        # Detect events
        self.timeline_validator.detect_events_in_content(chapter_number, content)

        # Detect plot nodes
        self.dependency_analyzer.detect_plot_nodes(chapter_number, content)

        # Detect and add characters from content
        import re
        character_pattern = r'([\u4e00-\u9fa5]{2,4})'
        potential_names = set(re.findall(character_pattern, content))
        common_words = {"这个", "那个", "什么", "怎么", "因为", "所以", "但是", "如果",
                       "虽然", "然后", "接着", "于是", "开始", "成为", "朋友"}
        character_names = potential_names - common_words

        for name in character_names:
            self.relationship_graph.add_character(name, chapter_number)

        # Generate report
        return self.generate_coherence_report()

    def generate_coherence_report(self) -> CoherenceReport:
        """
        Generate comprehensive coherence report

        Returns:
            CoherenceReport
        """
        # Foreshadowing metrics
        overdue = self.foreshadowing_manager.check_overdue_foreshadowings(
            self.current_chapter
        )
        abandoned = self.foreshadowing_manager.get_abandoned_foreshadowings(
            self.current_chapter
        )

        total_foreshadowings = len(self.foreshadowing_manager.foreshadowings)
        paid_off = sum(1 for f in self.foreshadowing_manager.foreshadowings.values()
                      if f.status == ForeshadowingStatus.PAID_OFF)

        foreshadowing_score = 0.0
        if total_foreshadowings > 0:
            payoff_rate = paid_off / total_foreshadowings
            abandonment_rate = len(abandoned) / total_foreshadowings
            foreshadowing_score = max(0.0, payoff_rate - abandonment_rate * 0.5)

        # Relationship metrics
        relationship_consistency = self.relationship_graph.calculate_relationship_consistency()
        total_relationships = len(self.relationship_graph.edges)
        active_relationships = sum(1 for e in self.relationship_graph.edges.values() if e.is_active)

        # Timeline metrics
        timeline_violations = self.timeline_validator.validate_timeline()
        timeline_consistency = max(0.0, 1.0 - (len(timeline_violations) * 0.3))
        total_events = len(self.timeline_validator.events)

        # Plot dependency metrics
        dependency_issues = self.dependency_analyzer.analyze_dependencies()
        plot_logic_score = self.dependency_analyzer.calculate_logical_consistency()
        total_nodes = len(self.dependency_analyzer.nodes)
        resolved_nodes = sum(1 for n in self.dependency_analyzer.nodes.values() if n.is_resolved)

        # Calculate overall score
        total_score = (
            foreshadowing_score * 0.3 +
            relationship_consistency * 0.25 +
            timeline_consistency * 0.25 +
            plot_logic_score * 0.2
        )

        # Generate recommendations
        recommendations = []

        if overdue:
            recommendations.append(f"有 {len(overdue)} 个伏笔需要尽快回收")
            # Add specific foreshadowing details
            for f in overdue[:3]:  # Limit to top 3
                recommendations.append(f"  - {f.description}")

        if abandoned:
            recommendations.append(f"有 {len(abandoned)} 个伏笔可能被遗弃，建议回收或删除")

        if timeline_violations:
            recommendations.append(f"发现 {len(timeline_violations)} 个时间线矛盾")

        if dependency_issues:
            recommendations.append(f"发现 {len(dependency_issues)} 个情节依赖问题")

        if relationship_consistency < 0.7:
            recommendations.append("角色关系变化较频繁，建议保持稳定性")

        return CoherenceReport(
            total_score=total_score,
            foreshadowing_score=foreshadowing_score,
            planted_count=total_foreshadowings,
            paid_off_count=paid_off,
            abandoned_count=len(abandoned),
            overdue_foreshadowings=[f.element_id for f in overdue],
            relationship_consistency=relationship_consistency,
            total_relationships=total_relationships,
            active_relationships=active_relationships,
            timeline_consistency=timeline_consistency,
            total_events=total_events,
            timeline_violations=timeline_violations,
            plot_logic_score=plot_logic_score,
            total_nodes=total_nodes,
            resolved_nodes=resolved_nodes,
            circular_dependencies=dependency_issues,
            recommendations=recommendations
        )

    def get_foreshadowing_summary(self) -> Dict[str, Any]:
        """Get summary of all foreshadowings"""
        return {
            "total": len(self.foreshadowing_manager.foreshadowings),
            "planted": sum(1 for f in self.foreshadowing_manager.foreshadowings.values()
                          if f.status == ForeshadowingStatus.PLANTED),
            "developing": sum(1 for f in self.foreshadowing_manager.foreshadowings.values()
                             if f.status == ForeshadowingStatus.DEVELOPING),
            "paid_off": sum(1 for f in self.foreshadowing_manager.foreshadowings.values()
                           if f.status == ForeshadowingStatus.PAID_OFF),
            "abandoned": sum(1 for f in self.foreshadowing_manager.foreshadowings.values()
                            if f.status == ForeshadowingStatus.ABANDONED)
        }

    def get_relationship_graph_summary(self) -> Dict[str, Any]:
        """Get summary of relationship graph"""
        return {
            "characters": len(self.relationship_graph.nodes),
            "relationships": len(self.relationship_graph.edges),
            "active": sum(1 for e in self.relationship_graph.edges.values() if e.is_active)
        }
