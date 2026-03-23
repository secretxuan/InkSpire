"""
Intelligent Writing Assistant System

This module provides real-time assistance for authors during the
creative writing process, including conflict detection, relationship
management, and inspiration generation.

Key features:
- Plot conflict detection (logical contradictions, timeline issues)
- Character relationship management and visualization
- Worldview consistency checking
- Creative inspiration generation
- Writing progress tracking
- Real-time writing assistance

Round 207: 智能创作助手系统
"""

from typing import Dict, List, Optional, Tuple, Any, Set
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from collections import defaultdict, Counter
from enum import Enum
import re
import logging

logger = logging.getLogger(__name__)


class ConflictType(str, Enum):
    """Types of plot conflicts"""
    LOGICAL_CONTRADICTION = "logical_contradiction"
    TIMELINE_CONFLICT = "timeline_conflict"
    CHARACTER_BEHAVIOR = "character_behavior_inconsistent"
    WORLDVIEW_VIOLATION = "worldview_violation"
    PLOT_HOLE = "plot_hole"


class RelationshipType(str, Enum):
    """Types of character relationships"""
    FRIEND = "friend"
    ENEMY = "enemy"
    ROMANTIC = "romantic"
    FAMILY = "family"
    MENTOR = "mentor"
    RIVAL = "rival"
    NEUTRAL = "neutral"


class InspirationType(str, Enum):
    """Types of creative inspiration"""
    PLOT_TWIST = "plot_twist"
    DIALOGUE = "dialogue"
    SCENE_DESCRIPTION = "scene_description"
    CHARACTER_DEVELOPMENT = "character_development"
    RESOLUTION = "resolution"
    CLIMAX = "climax"


@dataclass
class ConflictAlert:
    """Alert for detected conflict"""
    alert_type: ConflictType
    severity: str  # critical, major, minor
    location: str  # chapter/section
    description: str
    suggestion: str
    conflicting_elements: List[str] = field(default_factory=list)

    def __str__(self):
        return f"[{self.severity.upper()}] {self.alert_type.value}: {self.description}"


@dataclass
class CharacterRelationship:
    """Relationship between two characters"""
    character_a: str
    character_b: str
    relationship_type: RelationshipType
    strength: float = 0.5  # 0-1
    development_stage: str = "developing"  # developing, stable, deteriorating
    key_moments: List[str] = field(default_factory=list)
    first_encounter: Optional[str] = None
    last_encounter: Optional[str] = None

    def __repr__(self):
        return f"{self.character_a} -{self.relationship_type.value}-> {self.character_b}"


@dataclass
class WorldviewRule:
    """Rule from the story's worldview"""
    rule_id: str
    category: str  # magic, technology, culture, geography, etc.
    description: str
    constraints: List[str] = field(default_factory=list)
    examples: List[str] = field(default_factory=list)
    violations: List[str] = field(default_factory=list)


@dataclass
class InspirationSuggestion:
    """Creative writing suggestion"""
    suggestion_type: InspirationType
    title: str
    description: str
    examples: List[str] = field(default_factory=list)
    confidence: float = 0.0
    context_relevance: float = 0.0


@dataclass
class WritingProgress:
    """Writing progress tracking"""
    novel_id: str
    total_chapters: int = 0
    completed_chapters: int = 0
    total_words: int = 0
    target_chapters: int = 0
    target_words: int = 0
    start_date: datetime = field(default_factory=datetime.now)
    last_update: datetime = field(default_factory=datetime.now)
    daily_average: float = 0.0
    estimated_completion: Optional[datetime] = None
    milestones: List[Dict[str, Any]] = field(default_factory=list)


class PlotConflictDetector:
    """Detect plot conflicts and inconsistencies"""

    def __init__(self):
        """Initialize PlotConflictDetector"""
        # Contradiction patterns
        self.contradiction_patterns = [
            (r'(.{2,10})是(.{2,10})的', r'\1不是\2的'),  # A是B的 -> A不是B的
            (r'(.{2,10})没有(.{2,10})', r'\1有\2'),  # A没有B -> A有B
            (r'(.{2,10})已经(.{2,5})', r'\1还没有\2'),  # A已经X -> A还没有X
        ]

        # Time indicators
        self.time_indicators = {
            'morning': ['早上', '清晨', '早晨', '黎明'],
            'noon': ['中午', '正午', '午时'],
            'afternoon': ['下午', '午后'],
            'evening': ['晚上', '傍晚', '黄昏'],
            'night': ['深夜', '夜里', '夜晚', '午夜']
        }

    def detect_conflicts(
        self,
        chapters: Dict[int, str],
        character_states: Optional[Dict[str, Dict]] = None,
        timeline: Optional[Dict[int, str]] = None
    ) -> List[ConflictAlert]:
        """Detect all types of conflicts"""
        conflicts = []

        # Logical contradictions
        logical_conflicts = self._detect_logical_contradictions(chapters)
        conflicts.extend(logical_conflicts)

        # Timeline conflicts
        if timeline:
            timeline_conflicts = self._detect_timeline_conflicts(chapters, timeline)
            conflicts.extend(timeline_conflicts)

        # Character behavior consistency
        if character_states:
            behavior_conflicts = self._detect_character_inconsistencies(
                chapters, character_states
            )
            conflicts.extend(behavior_conflicts)

        # Sort by severity
        severity_order = {'critical': 0, 'major': 1, 'minor': 2}
        conflicts.sort(key=lambda c: severity_order.get(c.severity, 3))

        return conflicts

    def _detect_logical_contradictions(
        self,
        chapters: Dict[int, str]
    ) -> List[ConflictAlert]:
        """Detect logical contradictions"""
        conflicts = []

        # Extract statements from chapters
        all_statements = []
        for chapter_num, content in chapters.items():
            statements = self._extract_statements(content)
            for statement in statements:
                all_statements.append((chapter_num, statement))

        # Check for contradictions
        for i, (chapter1, stmt1) in enumerate(all_statements):
            for chapter2, stmt2 in all_statements[i+1:]:
                if self._are_contradictory(stmt1, stmt2):
                    conflicts.append(ConflictAlert(
                        alert_type=ConflictType.LOGICAL_CONTRADICTION,
                        severity="major",
                        location=f"章节 {chapter1} 和 {chapter2}",
                        description=f"发现矛盾: '{stmt1}' vs '{stmt2}'",
                        suggestion="检查两个描述的一致性，确保世界观设定统一",
                        conflicting_elements=[stmt1, stmt2]
                    ))

        return conflicts

    def _extract_statements(self, content: str) -> List[str]:
        """Extract factual statements from content"""
        statements = []

        # Simple pattern: X是Y, X没有Y, X在Y
        patterns = [
            r'(.{2,10})是(.{2,10})的',
            r'(.{2,10})没有(.{2,10})',
            r'(.{2,10})在(.{2,10})',
            r'(.{2,10})有(.{2,10})能力'
        ]

        for pattern in patterns:
            matches = re.findall(pattern, content)
            for match in matches:
                statements.append(f"{match[0]}{match[1]}")

        return statements

    def _are_contradictory(self, stmt1: str, stmt2: str) -> bool:
        """Check if two statements contradict"""
        # Simple keyword-based contradiction detection
        contradictions = [
            ('是', '不是'),
            ('有', '没有'),
            ('能', '不能'),
            ('会', '不会'),
            ('活着', '死亡'),
            ('存在', '不存在')
        ]

        for pos, neg in contradictions:
            if pos in stmt1 and neg in stmt2:
                # Check if they're about the same subject
                subject1 = self._extract_subject(stmt1)
                subject2 = self._extract_subject(stmt2)
                if subject1 and subject1 == subject2:
                    return True

        return False

    def _extract_subject(self, statement: str) -> Optional[str]:
        """Extract subject from statement"""
        # Simple: take first 2-4 characters
        if len(statement) >= 4:
            return statement[:4]
        return None

    def _detect_timeline_conflicts(
        self,
        chapters: Dict[int, str],
        timeline: Dict[int, str]
    ) -> List[ConflictAlert]:
        """Detect timeline conflicts"""
        conflicts = []

        # Check if timeline matches content
        for chapter_num, content in chapters.items():
            expected_time = timeline.get(chapter_num, "")

            if expected_time:
                detected_time = self._detect_time_of_day(content)

                if detected_time and detected_time != expected_time:
                    # Check if they're compatible
                    if not self._times_compatible(expected_time, detected_time):
                        conflicts.append(ConflictAlert(
                            alert_type=ConflictType.TIMELINE_CONFLICT,
                            severity="minor",
                            location=f"章节 {chapter_num}",
                            description=f"时间描述不符: 大纲设定'{expected_time}'，内容中'{detected_time}'",
                            suggestion="调整章节内容或更新时间线设定",
                            conflicting_elements=[expected_time, detected_time]
                        ))

        return conflicts

    def _detect_time_of_day(self, content: str) -> Optional[str]:
        """Detect time of day from content"""
        for time_period, indicators in self.time_indicators.items():
            for indicator in indicators:
                if indicator in content:
                    return time_period
        return None

    def _times_compatible(self, time1: str, time2: str) -> bool:
        """Check if two time periods are compatible"""
        # Morning and noon are compatible
        if {time1, time2} <= {'morning', 'noon'}:
            return True
        # Evening and night are compatible
        if {time1, time2} <= {'evening', 'night'}:
            return True

        return time1 == time2

    def _detect_character_inconsistencies(
        self,
        chapters: Dict[int, str],
        character_states: Dict[str, Dict]
    ) -> List[ConflictAlert]:
        """Detect character behavior inconsistencies"""
        conflicts = []

        for chapter_num, content in chapters.items():
            # Check if character actions match their state
            for char_name, char_state in character_states.items():
                if char_name not in content:
                    continue

                # Check for state violations
                if char_state.get('status') == 'dead' and any(
                    action in content for action in ['说', '想', '做', '走']
                ):
                    conflicts.append(ConflictAlert(
                        alert_type=ConflictType.CHARACTER_BEHAVIOR,
                        severity="critical",
                        location=f"章节 {chapter_num}",
                        description=f"角色{char_name}已死亡，但在章节中出现",
                        suggestion="检查角色状态，或修改章节内容",
                        conflicting_elements=[f"{char_name}状态: {char_state.get('status')}"]
                    ))

        return conflicts


class CharacterRelationshipManager:
    """Manage character relationships"""

    def __init__(self):
        """Initialize CharacterRelationshipManager"""
        self.relationships: Dict[str, CharacterRelationship] = {}
        # Key: "charA_charB" (alphabetically sorted)

    def add_relationship(
        self,
        char_a: str,
        char_b: str,
        relationship_type: RelationshipType,
        strength: float = 0.5,
        context: str = ""
    ) -> CharacterRelationship:
        """Add or update relationship"""
        # Create consistent key
        key = self._create_relationship_key(char_a, char_b)

        relationship = CharacterRelationship(
            character_a=char_a,
            character_b=char_b,
            relationship_type=relationship_type,
            strength=strength,
            key_moments=[context] if context else []
        )

        self.relationships[key] = relationship
        return relationship

    def get_relationship(self, char_a: str, char_b: str) -> Optional[CharacterRelationship]:
        """Get relationship between two characters"""
        key = self._create_relationship_key(char_a, char_b)
        return self.relationships.get(key)

    def get_all_relationships(self, character: str) -> List[CharacterRelationship]:
        """Get all relationships for a character"""
        relationships = []

        for key, rel in self.relationships.items():
            if rel.character_a == character or rel.character_b == character:
                relationships.append(rel)

        return relationships

    def detect_relationship_conflicts(
        self,
        chapters: Dict[int, str]
    ) -> List[ConflictAlert]:
        """Detect relationship conflicts in content"""
        conflicts = []

        # Check for relationship inconsistencies
        for chapter_num, content in chapters.items():
            for key, rel in self.relationships.items():
                # Check if relationship is violated in content
                conflict = self._check_relationship_violation(rel, content, chapter_num)
                if conflict:
                    conflicts.append(conflict)

        return conflicts

    def _create_relationship_key(self, char_a: str, char_b: str) -> str:
        """Create consistent relationship key"""
        chars = sorted([char_a, char_b])
        return f"{chars[0]}_{chars[1]}"

    def _check_relationship_violation(
        self,
        relationship: CharacterRelationship,
        content: str,
        chapter_num: int
    ) -> Optional[ConflictAlert]:
        """Check if relationship is violated in content"""
        # Enemy interaction patterns
        if relationship.relationship_type == RelationshipType.ENEMY:
            # Check if they act friendly
            friendly_actions = ['拥抱', '感谢', '帮助', '称赞']
            for action in friendly_actions:
                if action in content:
                    if relationship.character_a in content and relationship.character_b in content:
                        return ConflictAlert(
                            alert_type=ConflictType.CHARACTER_BEHAVIOR,
                            severity="major",
                            location=f"章节 {chapter_num}",
                            description=f"角色{relationship.character_a}和{relationship.character_b}是敌对关系，但出现友好互动",
                            suggestion="确认角色关系设定，或修改互动方式"
                        )

        # Romantic relationship patterns
        if relationship.relationship_type == RelationshipType.ROMANTIC:
            # Check if they act like strangers
            if relationship.character_a in content and relationship.character_b in content:
                # Should have some romantic interaction
                romantic_indicators = ['爱', '喜欢', '拥抱', '亲吻']
                has_romance = any(indicator in content for indicator in romantic_indicators)

                if not has_romance and relationship.strength > 0.7:
                    return ConflictAlert(
                        alert_type=ConflictType.CHARACTER_BEHAVIOR,
                        severity="minor",
                        location=f"章节 {chapter_num}",
                        description=f"角色{relationship.character_a}和{relationship.character_b}是情侣，但缺乏互动",
                        suggestion="增加角色间的互动或情感表达"
                    )

        return None

    def analyze_relationship_dynamics(self) -> Dict[str, Any]:
        """Analyze overall relationship dynamics"""
        dynamics = {
            'total_relationships': len(self.relationships),
            'relationship_types': defaultdict(int),
            'strong_relationships': 0,
            'developing_relationships': 0,
            'deteriorating_relationships': 0
        }

        for rel in self.relationships.values():
            dynamics['relationship_types'][rel.relationship_type.value] += 1

            if rel.strength > 0.7:
                dynamics['strong_relationships'] += 1

            if rel.development_stage == 'developing':
                dynamics['developing_relationships'] += 1
            elif rel.development_stage == 'deteriorating':
                dynamics['deteriorating_relationships'] += 1

        return dict(dynamics)


class WorldviewConsistencyChecker:
    """Check worldview consistency"""

    def __init__(self):
        """Initialize WorldviewConsistencyChecker"""
        self.rules: Dict[str, WorldviewRule] = {}

    def add_rule(
        self,
        rule_id: str,
        category: str,
        description: str,
        constraints: List[str],
        examples: List[str]
    ) -> WorldviewRule:
        """Add a worldview rule"""
        rule = WorldviewRule(
            rule_id=rule_id,
            category=category,
            description=description,
            constraints=constraints,
            examples=examples
        )

        self.rules[rule_id] = rule
        return rule

    def check_consistency(
        self,
        chapters: Dict[int, str]
    ) -> List[ConflictAlert]:
        """Check all chapters against worldview rules"""
        conflicts = []

        for chapter_num, content in chapters.items():
            for rule in self.rules.values():
                violations = self._check_rule_violations(rule, content)

                for violation in violations:
                    conflicts.append(ConflictAlert(
                        alert_type=ConflictType.WORLDVIEW_VIOLATION,
                        severity="major",
                        location=f"章节 {chapter_num}",
                        description=f"违反世界观规则: {rule.description}",
                        suggestion=f"约束: {', '.join(rule.constraints)}",
                        conflicting_elements=[violation]
                    ))

        return conflicts

    def _check_rule_violations(
        self,
        rule: WorldviewRule,
        content: str
    ) -> List[str]:
        """Check if rule is violated in content"""
        violations = []

        # Check against constraints
        for constraint in rule.constraints:
            # Simple keyword matching (would be more sophisticated in production)
            if '不能' in constraint or '禁止' in constraint:
                # Extract forbidden element
                forbidden = constraint.replace('不能', '').replace('禁止', '').strip()

                # Check if forbidden element appears in content (allowing for variations)
                if forbidden in content:
                    violations.append(f"禁止元素: {forbidden}")
                else:
                    # Check for partial matches or similar words
                    forbidden_parts = forbidden.split()
                    if len(forbidden_parts) >= 2:
                        # Check if most parts appear in content
                        matches = sum(1 for part in forbidden_parts if part in content)
                        if matches >= len(forbidden_parts) * 0.5:
                            violations.append(f"疑似禁止元素: {forbidden}")

        return violations


class CreativeInspirationGenerator:
    """Generate creative writing inspiration"""

    def __init__(self):
        """Initialize CreativeInspirationGenerator"""
        # Inspiration templates
        self.plot_twist_templates = [
            "原来{character}一直隐瞒着{secret}",
            "看似{event}，实际上{reality}",
            "在关键时刻，{character}发现了{discovery}",
            "一切都与{element}有关"
        ]

        self.dialogue_templates = [
            "{character}深情地说道：'{dialogue}'",
            "{character}愤怒地质问：'{dialogue}'",
            "{character}轻声叹息：'{dialogue}'"
        ]

        self.scene_description_templates = [
            "{time}的{location}，{atmosphere}笼罩着一切",
            "{character}站在{location}，看着{view}，心中充满{emotion}",
            "在{weather}中，{location}显得{appearance}"
        ]

    def generate_inspiration(
        self,
        context: Dict[str, Any],
        inspiration_type: Optional[InspirationType] = None,
        n: int = 5
    ) -> List[InspirationSuggestion]:
        """Generate creative suggestions"""
        suggestions = []

        # Determine which types to generate
        if inspiration_type:
            types = [inspiration_type]
        else:
            types = [
                InspirationType.PLOT_TWIST,
                InspirationType.DIALOGUE,
                InspirationType.SCENE_DESCRIPTION
            ]

        # Generate suggestions for each type
        for insp_type in types:
            type_suggestions = self._generate_by_type(insp_type, context, n)
            suggestions.extend(type_suggestions)

        # Sort by relevance
        suggestions.sort(key=lambda s: s.context_relevance, reverse=True)

        return suggestions[:n]

    def _generate_by_type(
        self,
        insp_type: InspirationType,
        context: Dict[str, Any],
        n: int
    ) -> List[InspirationSuggestion]:
        """Generate suggestions by type"""
        suggestions = []

        if insp_type == InspirationType.PLOT_TWIST:
            suggestions = self._generate_plot_twists(context, n)

        elif insp_type == InspirationType.DIALOGUE:
            suggestions = self._generate_dialogues(context, n)

        elif insp_type == InspirationType.SCENE_DESCRIPTION:
            suggestions = self._generate_scene_descriptions(context, n)

        return suggestions

    def _generate_plot_twists(
        self,
        context: Dict[str, Any],
        n: int
    ) -> List[InspirationSuggestion]:
        """Generate plot twist suggestions"""
        suggestions = []

        characters = context.get('characters', ['主角', '反派'])
        secrets = context.get('potential_secrets', ['真实身份', '隐藏动机', '过去经历'])
        events = context.get('events', ['某个事件', '意外发现'])
        discoveries = context.get('discoveries', ['惊人真相', '重要线索'])
        elements = context.get('elements', ['关键物品', '神秘力量'])

        for i, template in enumerate(self.plot_twist_templates[:n]):
            character = characters[i % len(characters)] if characters else '主角'
            secret = secrets[i % len(secrets)] if secrets else '秘密'
            event = events[i % len(events)] if events else '事件'
            reality = discoveries[i % len(discoveries)] if discoveries else '真相'
            element = elements[i % len(elements)] if elements else '元素'

            try:
                suggestion = template.format(
                    character=character,
                    secret=secret,
                    event=event,
                    reality=reality,
                    element=element
                )
            except KeyError:
                # If template has missing keys, use simpler version
                suggestion = f"{character}的{secret}被揭示"

            suggestions.append(InspirationSuggestion(
                suggestion_type=InspirationType.PLOT_TWIST,
                title="情节转折建议",
                description=suggestion,
                confidence=0.7,
                context_relevance=0.6
            ))

        return suggestions

    def _generate_dialogues(
        self,
        context: Dict[str, Any],
        n: int
    ) -> List[InspirationSuggestion]:
        """Generate dialogue suggestions"""
        suggestions = []

        characters = context.get('characters', ['角色A', '角色B'])
        emotions = context.get('emotions', ['激动', '悲伤', '愤怒'])
        dialogues = context.get('dialogue_topics', ['这个决定', '过去的事情'])

        for template in self.dialogue_templates[:n]:
            character = characters[0] if characters else '角色'
            dialogue = dialogues[0] if dialogues else '重要的话'

            suggestion = template.format(
                character=character,
                dialogue=dialogue
            )

            suggestions.append(InspirationSuggestion(
                suggestion_type=InspirationType.DIALOGUE,
                title="对话建议",
                description=suggestion,
                confidence=0.6,
                context_relevance=0.5
            ))

        return suggestions

    def _generate_scene_descriptions(
        self,
        context: Dict[str, Any],
        n: int
    ) -> List[InspirationSuggestion]:
        """Generate scene description suggestions"""
        suggestions = []

        locations = context.get('locations', ['房间', '街道'])
        times = context.get('times', ['清晨', '黄昏'])
        atmospheres = context.get('atmospheres', ['宁静', '紧张'])

        for template in self.scene_description_templates[:n]:
            location = locations[0] if locations else '场景'
            time = times[0] if times else '时刻'
            atmosphere = atmospheres[0] if atmospheres else '氛围'

            suggestion = template.format(
                time=time,
                location=location,
                atmosphere=atmosphere,
                character='主角',
                view='远方的景色',
                emotion='复杂的情绪',
                weather='微风',
                appearance='格外美丽'
            )

            suggestions.append(InspirationSuggestion(
                suggestion_type=InspirationType.SCENE_DESCRIPTION,
                title="场景描写建议",
                description=suggestion,
                confidence=0.5,
                context_relevance=0.4
            ))

        return suggestions


class WritingProgressTracker:
    """Track writing progress"""

    def __init__(self):
        """Initialize WritingProgressTracker"""
        self.progress: Dict[str, WritingProgress] = {}

    def start_novel(
        self,
        novel_id: str,
        target_chapters: int,
        target_words: int
    ) -> WritingProgress:
        """Start tracking a new novel"""
        progress = WritingProgress(
            novel_id=novel_id,
            target_chapters=target_chapters,
            target_words=target_words
        )

        self.progress[novel_id] = progress
        return progress

    def update_progress(
        self,
        novel_id: str,
        chapters_completed: int,
        words_written: int
    ) -> WritingProgress:
        """Update progress"""
        if novel_id not in self.progress:
            raise ValueError(f"No progress tracking for novel {novel_id}")

        progress = self.progress[novel_id]
        progress.completed_chapters = chapters_completed
        progress.total_words = words_written
        progress.last_update = datetime.now()

        # Calculate daily average
        days_active = (progress.last_update - progress.start_date).days + 1
        progress.daily_average = words_written / days_active

        # Estimate completion
        if progress.daily_average > 0:
            remaining_words = progress.target_words - words_written
            days_remaining = remaining_words / progress.daily_average
            progress.estimated_completion = progress.last_update + timedelta(days=days_remaining)

        return progress

    def get_progress_summary(self, novel_id: str) -> Dict[str, Any]:
        """Get progress summary"""
        if novel_id not in self.progress:
            return {'error': 'Novel not found'}

        progress = self.progress[novel_id]

        chapter_completion = progress.completed_chapters / progress.target_chapters if progress.target_chapters > 0 else 0
        word_completion = progress.total_words / progress.target_words if progress.target_words > 0 else 0

        return {
            'novel_id': novel_id,
            'completed_chapters': progress.completed_chapters,
            'total_chapters': progress.target_chapters,
            'chapter_completion': f"{chapter_completion:.1%}",
            'total_words': progress.total_words,
            'target_words': progress.target_words,
            'word_completion': f"{word_completion:.1%}",
            'daily_average': f"{progress.daily_average:.0f}",
            'start_date': progress.start_date.strftime('%Y-%m-%d'),
            'estimated_completion': progress.estimated_completion.strftime('%Y-%m-%d') if progress.estimated_completion else 'TBD'
        }


class IntelligentWritingAssistant:
    """Main intelligent writing assistant system"""

    def __init__(self):
        """Initialize IntelligentWritingAssistant"""
        self.conflict_detector = PlotConflictDetector()
        self.relationship_manager = CharacterRelationshipManager()
        self.worldview_checker = WorldviewConsistencyChecker()
        self.inspiration_generator = CreativeInspirationGenerator()
        self.progress_tracker = WritingProgressTracker()

    def analyze_chapter_conflicts(
        self,
        chapters: Dict[int, str],
        character_states: Optional[Dict[str, Dict]] = None,
        timeline: Optional[Dict[int, str]] = None
    ) -> List[ConflictAlert]:
        """Analyze conflicts across chapters"""
        return self.conflict_detector.detect_conflicts(
            chapters, character_states, timeline
        )

    def add_character_relationship(
        self,
        char_a: str,
        char_b: str,
        relationship_type: RelationshipType,
        strength: float = 0.5,
        context: str = ""
    ) -> CharacterRelationship:
        """Add character relationship"""
        return self.relationship_manager.add_relationship(
            char_a, char_b, relationship_type, strength, context
        )

    def get_relationship_network(self, character: str) -> Dict[str, Any]:
        """Get relationship network for a character"""
        relationships = self.relationship_manager.get_all_relationships(character)
        dynamics = self.relationship_manager.analyze_relationship_dynamics()

        return {
            'character': character,
            'relationships': [
                {
                    'with': rel.character_b if rel.character_a == character else rel.character_a,
                    'type': rel.relationship_type.value,
                    'strength': rel.strength,
                    'stage': rel.development_stage
                }
                for rel in relationships
            ],
            'network_stats': dynamics
        }

    def add_worldview_rule(
        self,
        rule_id: str,
        category: str,
        description: str,
        constraints: List[str],
        examples: List[str]
    ) -> WorldviewRule:
        """Add worldview rule"""
        return self.worldview_checker.add_rule(
            rule_id, category, description, constraints, examples
        )

    def check_worldview_consistency(
        self,
        chapters: Dict[int, str]
    ) -> List[ConflictAlert]:
        """Check worldview consistency"""
        return self.worldview_checker.check_consistency(chapters)

    def generate_inspiration(
        self,
        context: Dict[str, Any],
        inspiration_type: Optional[InspirationType] = None,
        n: int = 5
    ) -> List[InspirationSuggestion]:
        """Generate creative inspiration"""
        return self.inspiration_generator.generate_inspiration(
            context, inspiration_type, n
        )

    def start_writing_project(
        self,
        novel_id: str,
        target_chapters: int,
        target_words: int
    ) -> WritingProgress:
        """Start tracking writing project"""
        return self.progress_tracker.start_novel(
            novel_id, target_chapters, target_words
        )

    def update_writing_progress(
        self,
        novel_id: str,
        chapters_completed: int,
        words_written: int
    ) -> WritingProgress:
        """Update writing progress"""
        return self.progress_tracker.update_progress(
            novel_id, chapters_completed, words_written
        )

    def get_progress_report(self, novel_id: str) -> Dict[str, Any]:
        """Get comprehensive progress report"""
        return self.progress_tracker.get_progress_summary(novel_id)

    def get_comprehensive_assistance(
        self,
        novel_id: str,
        chapters: Dict[int, str],
        context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Get comprehensive writing assistance"""
        # Detect conflicts
        conflicts = self.analyze_chapter_conflicts(chapters)

        # Check worldview consistency
        worldview_conflicts = self.check_worldview_consistency(chapters)

        # Generate inspiration
        inspirations = self.generate_inspiration(context)

        # Get progress
        progress = self.get_progress_report(novel_id)

        # Get relationship dynamics
        character = context.get('main_character', '')
        relationships = self.get_relationship_network(character) if character else {}

        return {
            'conflicts': {
                'total': len(conflicts),
                'critical': len([c for c in conflicts if c.severity == 'critical']),
                'major': len([c for c in conflicts if c.severity == 'major']),
                'minor': len([c for c in conflicts if c.severity == 'minor']),
                'details': [str(c) for c in conflicts[:5]]  # Top 5
            },
            'worldview_conflicts': {
                'total': len(worldview_conflicts),
                'details': [str(c) for c in worldview_conflicts[:3]]
            },
            'inspirations': [
                {
                    'title': insp.title,
                    'description': insp.description,
                    'type': insp.suggestion_type.value
                }
                for insp in inspirations[:3]
            ],
            'progress': progress,
            'relationships': relationships
        }
