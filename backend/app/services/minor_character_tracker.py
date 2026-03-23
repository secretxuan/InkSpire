"""
Minor Character and Subplot Tracking System

This module tracks minor characters and subplots in long novels,
ensuring they are properly concluded and not abandoned.

Key features:
- Minor character detection and tracking
- Subplot identification and monitoring
- Character-subplot relationship mapping
- Abandoned thread detection
- Completion quality assessment
- Reintegration suggestions

Round 213: 次要角色与支线追踪系统
"""

from typing import Dict, List, Optional, Tuple, Set, Any
from dataclasses import dataclass, field
from datetime import datetime
from collections import defaultdict, Counter
from enum import Enum
import re
import logging

logger = logging.getLogger(__name__)


class CharacterImportance(str, Enum):
    """Importance level of character"""
    PROTAGONIST = "protagonist"  # 主角
    ANTAGONIST = "antagonist"  # 反派
    MAJOR_SUPPORTING = "major_supporting"  # 重要配角
    MINOR_SUPPORTING = "minor_supporting"  # 次要配角
    BACKGROUND = "background"  # 背景角色


class SubplotStatus(str, Enum):
    """Status of subplot"""
    INTRODUCED = "introduced"  # 已引入
    DEVELOPING = "developing"  # 发展中
    PAUSED = "paused"  # 暂停
    RESOLVED = "resolved"  # 已解决
    ABANDONED = "abandoned"  # 已放弃


class SubplotType(str, Enum):
    """Types of subplots"""
    ROMANCE = "romance"  # 感情线
    MYSTERY = "mystery"  # 悬疑线
    REVENGE = "revenge"  # 复仇线
    GROWTH = "growth"  # 成长线
    CONFLICT = "conflict"  # 冲突线
    BACKGROUND = "background"  # 背景故事
    SIDE_QUEST = "side_quest"  # 支线任务


@dataclass
class MinorCharacter:
    """A minor character in the novel"""
    character_id: str
    character_name: str

    # Importance
    importance: CharacterImportance
    first_appeared: int  # Chapter number
    last_appeared: int  # Chapter number
    total_appearances: int

    # Character info
    role: str  # "mentor", "rival", "love_interest", etc.
    affiliation: Optional[str]  # Organization/faction

    # Relationships
    connected_characters: List[str]  # IDs of related characters
    related_subplots: List[str]  # IDs of subplots this character is in

    # Status
    is_active: bool
    chapters_since_last_appearance: int
    is_forgotten: bool

    # Completion
    has_conclusion: bool
    conclusion_type: Optional[str]  # "death", "departure", "resolution", etc.

    # Quality
    consistency_score: float  # 0-1


@dataclass
class Subplot:
    """A subplot in the novel"""
    subplot_id: str
    subplot_name: str
    subplot_type: SubplotType

    # Status
    status: SubplotStatus
    first_appeared: int  # Chapter number
    last_appeared: int  # Chapter number
    total_mentions: int

    # Content
    key_characters: List[str]  # Character IDs involved
    key_events: List[str]
    unresolved_questions: List[str]

    # Connection to main plot
    connection_strength: float  # 0-1
    relevance_to_main: float  # 0-1

    # Activity
    chapters_since_last_mention: int
    is_stale: bool

    # Completion
    has_resolution: bool
    resolution_quality: float  # 0-1


@dataclass
class CharacterSubplotRelation:
    """Relationship between character and subplot"""
    character_id: str
    subplot_id: str

    # Relationship type
    role: str  # "protagonist", "antagonist", "observer", etc.
    importance: float  # 0-1

    # Involvement
    first_involved: int  # Chapter number
    last_involved: int  # Chapter number
    total_involvements: int


@dataclass
class CompletionReport:
    """Report on subplot and character completion"""
    total_minor_characters: int
    resolved_characters: int
    abandoned_characters: int
    character_completion_rate: float

    total_subplots: int
    resolved_subplots: int
    abandoned_subplots: int
    subplot_completion_rate: float

    overall_completion_score: float  # 0-1

    issues: List[str]
    suggestions: List[str]


class MinorCharacterExtractor:
    """Extract minor characters from content"""

    def __init__(self):
        """Initialize the extractor"""
        # Role indicators
        self.role_indicators = {
            'mentor': ['导师', '师父', '老师', '前辈'],
            'rival': ['对手', '竞争者', '敌手'],
            'love_interest': ['恋人', '心上人', '喜欢的人'],
            'friend': ['朋友', '好友', '伙伴'],
            'family': ['父亲', '母亲', '兄弟', '姐妹', '亲人'],
            'servant': ['仆人', '随从', '助手']
        }

        # Background character indicators
        self.background_indicators = ['路人', '村民', '士兵', '守卫', '店小二']

    def extract_characters(
        self,
        content: str,
        chapter_num: int,
        known_protagonists: Set[str]
    ) -> List[MinorCharacter]:
        """Extract minor characters from content"""
        characters = []

        # Extract character names
        character_names = self._extract_character_names(content, known_protagonists)

        for name in character_names:
            # Determine importance
            importance = self._determine_importance(content, name, known_protagonists)

            # Skip if too minor
            if importance == CharacterImportance.BACKGROUND:
                continue

            # Extract role
            role = self._extract_role(content, name)

            # Create character
            char_id = f"char_{name}_{chapter_num}"

            character = MinorCharacter(
                character_id=char_id,
                character_name=name,
                importance=importance,
                first_appeared=chapter_num,
                last_appeared=chapter_num,
                total_appearances=1,
                role=role,
                affiliation=None,
                connected_characters=[],
                related_subplots=[],
                is_active=True,
                chapters_since_last_appearance=0,
                is_forgotten=False,
                has_conclusion=False,
                conclusion_type=None,
                consistency_score=1.0
            )

            characters.append(character)

        return characters

    def _extract_character_names(
        self,
        content: str,
        known_protagonists: Set[str]
    ) -> List[str]:
        """Extract character names"""
        # Find all potential character names
        names = re.findall(r'([\u4e00-\u9fa5]{2,3})', content)

        # Filter out common non-character words
        exclude = {
            '这个', '那个', '一个', '有人', '大家', '没有',
            '此时', '这里', '那里', '什么', '怎么', '如何',
            '他的', '她的', '它的', '我的', '我们的', '他们的',
            '在森林', '里遇', '遇到了', '来到了', '继续',
            '但是', '因为', '所以', '虽然', '然后', '之后'
        }

        # Filter out protagonists (they're tracked separately)
        names = [n for n in names if n not in exclude and n not in known_protagonists]

        # Return names that appear multiple times (likely actual characters)
        name_counts = Counter(names)
        return [name for name, count in name_counts.items() if count >= 2]

    def _determine_importance(
        self,
        content: str,
        name: str,
        known_protagonists: Set[str]
    ) -> CharacterImportance:
        """Determine character importance"""
        # Count mentions
        mention_count = content.count(name)

        # Check for dialogue
        dialogue_count = content.count(f'{name}说') + content.count(f'{name}道')

        # Check for actions
        action_count = content.count(f'{name}的') + content.count(f'{name}在')

        if mention_count >= 5 or dialogue_count >= 2:
            return CharacterImportance.MAJOR_SUPPORTING
        elif mention_count >= 3 or action_count >= 2:
            return CharacterImportance.MINOR_SUPPORTING
        else:
            return CharacterImportance.BACKGROUND

    def _extract_role(self, content: str, name: str) -> str:
        """Extract character role"""
        for role, indicators in self.role_indicators.items():
            for indicator in indicators:
                # Check if name is associated with role indicator
                pattern = f'{name}.*{indicator}|{indicator}.*{name}'
                if re.search(pattern, content):
                    return role

        return "unknown"


class SubplotTracker:
    """Track subplots across chapters"""

    def __init__(self):
        """Initialize the tracker"""
        self.subplots: Dict[str, Subplot] = {}

    def detect_subplot(
        self,
        content: str,
        chapter_num: int,
        subplot_id: Optional[str] = None
    ) -> Optional[Subplot]:
        """Detect subplot in content"""
        # Determine subplot type
        subplot_type = self._determine_subplot_type(content)

        if subplot_type is None:
            return None

        # Extract key elements
        key_characters = self._extract_key_characters(content)
        key_events = self._extract_key_events(content)
        unresolved_questions = self._extract_unresolved_questions(content)

        # Generate ID if not provided
        if subplot_id is None:
            subplot_id = f"subplot_{chapter_num}_{subplot_type.value}"

        # Create subplot
        subplot = Subplot(
            subplot_id=subplot_id,
            subplot_name=f"{subplot_type.value}_plot",
            subplot_type=subplot_type,
            status=SubplotStatus.INTRODUCED,
            first_appeared=chapter_num,
            last_appeared=chapter_num,
            total_mentions=1,
            key_characters=key_characters,
            key_events=key_events,
            unresolved_questions=unresolved_questions,
            connection_strength=0.5,
            relevance_to_main=0.5,
            chapters_since_last_mention=0,
            is_stale=False,
            has_resolution=False,
            resolution_quality=0.0
        )

        return subplot

    def update_subplot(
        self,
        subplot_id: str,
        content: str,
        chapter_num: int
    ) -> None:
        """Update existing subplot"""
        if subplot_id not in self.subplots:
            return

        subplot = self.subplots[subplot_id]
        subplot.last_appeared = chapter_num
        subplot.total_mentions += 1
        subplot.chapters_since_last_mention = 0

        # Check for resolution
        if self._check_resolution(content):
            subplot.status = SubplotStatus.RESOLVED
            subplot.has_resolution = True
            subplot.resolution_quality = 0.8

    def get_subplot(self, subplot_id: str) -> Optional[Subplot]:
        """Get subplot by ID"""
        return self.subplots.get(subplot_id)

    def update_activity_status(self, current_chapter: int) -> None:
        """Update activity status for all subplots"""
        for subplot_id, subplot in self.subplots.items():
            subplot.chapters_since_last_mention = current_chapter - subplot.last_appeared

            # Consider stale if not mentioned for 15+ chapters
            if subplot.chapters_since_last_mention >= 15:
                subplot.is_stale = True
            elif subplot.status == SubplotStatus.DEVELOPING and subplot.chapters_since_last_mention >= 25:
                subplot.status = SubplotStatus.ABANDONED

    def _determine_subplot_type(self, content: str) -> Optional[SubplotType]:
        """Determine subplot type"""
        # Check for romance indicators
        romance_keywords = ['喜欢', '爱', '恋', '心动', '表白']
        if any(kw in content for kw in romance_keywords):
            return SubplotType.ROMANCE

        # Check for mystery indicators
        mystery_keywords = ['谜', '秘密', '神秘', '疑问', '真相']
        if any(kw in content for kw in mystery_keywords):
            return SubplotType.MYSTERY

        # Check for revenge indicators
        revenge_keywords = ['复仇', '报仇', '仇恨', '敌人']
        if any(kw in content for kw in revenge_keywords):
            return SubplotType.REVENGE

        # Check for growth indicators
        growth_keywords = ['成长', '进步', '突破', '提升', '修炼']
        if any(kw in content for kw in growth_keywords):
            return SubplotType.GROWTH

        # Check for conflict indicators
        conflict_keywords = ['冲突', '争斗', '战斗', '矛盾']
        if any(kw in content for kw in conflict_keywords):
            return SubplotType.CONFLICT

        return None

    def _extract_key_characters(self, content: str) -> List[str]:
        """Extract key characters involved in subplot"""
        names = re.findall(r'([\u4e00-\u9fa5]{2,3})', content)

        # Filter common words
        exclude = {'这个', '那个', '一个', '有人', '没有', '此时', '这里'}
        names = [n for n in names if n not in exclude]

        # Return most frequent names
        counter = Counter(names)
        return [name for name, count in counter.most_common(3) if count >= 2]

    def _extract_key_events(self, content: str) -> List[str]:
        """Extract key events in subplot"""
        events = []

        # Look for event patterns
        event_patterns = [
            r'([^。]{5,30})(?:相遇|发现|决定|离开)',
            r'([^。]{5,30})(?:战斗|逃跑|追击)',
        ]

        for pattern in event_patterns:
            matches = re.findall(pattern, content)
            events.extend(matches[:2])

        return events

    def _extract_unresolved_questions(self, content: str) -> List[str]:
        """Extract unresolved questions"""
        questions = []

        # Look for question patterns
        question_patterns = [
            r'([^。]{5,30})\?',
            r'(?:疑问|不解|困惑)([^。]{5,30})',
        ]

        for pattern in question_patterns:
            matches = re.findall(pattern, content)
            questions.extend(matches[:2])

        return questions

    def _check_resolution(self, content: str) -> bool:
        """Check if subplot is resolved"""
        resolution_keywords = [
            '终于', '解决', '结束', '完成', '成功',
            '真相大白', '水落石出', '尘埃落定'
        ]

        return any(kw in content for kw in resolution_keywords)


class CharacterSubplotMapper:
    """Map relationships between characters and subplots"""

    def __init__(self):
        """Initialize the mapper"""
        self.relations: Dict[str, List[CharacterSubplotRelation]] = defaultdict(list)
        self.character_subplots: Dict[str, Set[str]] = defaultdict(set)
        self.subplot_characters: Dict[str, Set[str]] = defaultdict(set)

    def add_relation(
        self,
        character_id: str,
        subplot_id: str,
        chapter_num: int,
        role: str = "participant",
        importance: float = 0.5
    ) -> None:
        """Add a character-subplot relation"""
        # Create relation
        relation = CharacterSubplotRelation(
            character_id=character_id,
            subplot_id=subplot_id,
            role=role,
            importance=importance,
            first_involved=chapter_num,
            last_involved=chapter_num,
            total_involvements=1
        )

        # Store relation
        self.relations[character_id].append(relation)
        self.character_subplots[character_id].add(subplot_id)
        self.subplot_characters[subplot_id].add(character_id)

    def get_character_subplots(self, character_id: str) -> List[str]:
        """Get all subplots a character is involved in"""
        return list(self.character_subplots.get(character_id, set()))

    def get_subplot_characters(self, subplot_id: str) -> List[str]:
        """Get all characters involved in a subplot"""
        return list(self.subplot_characters.get(subplot_id, set()))

    def find_connections(
        self,
        character_id: str,
        subplot_id: str
    ) -> List[CharacterSubplotRelation]:
        """Find connections between character and subplot"""
        return [
            rel for rel in self.relations.get(character_id, [])
            if rel.subplot_id == subplot_id
        ]


class CompletionAnalyzer:
    """Analyze completion of characters and subplots"""

    def __init__(self):
        """Initialize the analyzer"""
        pass

    def analyze_completion(
        self,
        characters: Dict[str, MinorCharacter],
        subplots: Dict[str, Subplot],
        total_chapters: int
    ) -> CompletionReport:
        """Generate completion report"""

        # Analyze characters
        total_chars = len(characters)
        resolved_chars = sum(1 for c in characters.values() if c.has_conclusion)
        abandoned_chars = sum(1 for c in characters.values() if c.is_forgotten)
        char_completion = resolved_chars / total_chars if total_chars > 0 else 0.0

        # Analyze subplots
        total_subplots = len(subplots)
        resolved_subplots = sum(1 for s in subplots.values() if s.has_resolution)
        abandoned_subplots = sum(1 for s in subplots.values() if s.status == SubplotStatus.ABANDONED)
        subplot_completion = resolved_subplots / total_subplots if total_subplots > 0 else 0.0

        # Overall score
        overall_score = (char_completion + subplot_completion) / 2

        # Generate issues and suggestions
        issues = self._identify_issues(characters, subplots)
        suggestions = self._generate_suggestions(characters, subplots, total_chapters)

        return CompletionReport(
            total_minor_characters=total_chars,
            resolved_characters=resolved_chars,
            abandoned_characters=abandoned_chars,
            character_completion_rate=char_completion,
            total_subplots=total_subplots,
            resolved_subplots=resolved_subplots,
            abandoned_subplots=abandoned_subplots,
            subplot_completion_rate=subplot_completion,
            overall_completion_score=overall_score,
            issues=issues,
            suggestions=suggestions
        )

    def _identify_issues(
        self,
        characters: Dict[str, MinorCharacter],
        subplots: Dict[str, Subplot]
    ) -> List[str]:
        """Identify completion issues"""
        issues = []

        # Check for forgotten characters
        forgotten = [c for c in characters.values() if c.is_forgotten]
        if forgotten:
            issues.append(f"有{len(forgotten)}个角色可能被遗忘")

        # Check for abandoned subplots
        abandoned = [s for s in subplots.values() if s.status == SubplotStatus.ABANDONED]
        if abandoned:
            issues.append(f"有{len(abandoned)}个支线可能被放弃")

        # Check for unresolved characters
        unresolved = [c for c in characters.values()
                     if not c.has_conclusion and not c.is_forgotten]
        if len(unresolved) > len(characters) * 0.5:
            issues.append("超过50%的配角没有结局")

        return issues

    def _generate_suggestions(
        self,
        characters: Dict[str, MinorCharacter],
        subplots: Dict[str, Subplot],
        total_chapters: int
    ) -> List[str]:
        """Generate improvement suggestions"""
        suggestions = []

        # Suggest reintroducing forgotten characters
        forgotten = [c for c in characters.values() if c.is_forgotten]
        for char in forgotten[:3]:  # Limit to top 3
            suggestions.append(f"考虑让角色{char.character_name}在后续章节回归")

        # Suggest resolving abandoned subplots
        abandoned = [s for s in subplots.values() if s.status == SubplotStatus.ABANDONED]
        for subplot in abandoned[:2]:  # Limit to top 2
            suggestions.append(f"考虑收尾支线: {subplot.subplot_name}")

        # Suggest conclusion methods
        unresolved = [c for c in characters.values()
                     if not c.has_conclusion and c.importance == CharacterImportance.MAJOR_SUPPORTING]
        if unresolved:
            suggestions.append(f"为{len(unresolved)}个重要配角设计结局（死亡、离开、或归隐）")

        return suggestions


class MinorCharacterManager:
    """Main minor character and subplot management system"""

    def __init__(self):
        """Initialize the manager"""
        self.extractor = MinorCharacterExtractor()
        self.subplot_tracker = SubplotTracker()
        self.mapper = CharacterSubplotMapper()
        self.completion_analyzer = CompletionAnalyzer()

        self.characters: Dict[str, MinorCharacter] = {}
        self.protagonists: Set[str] = set()

    def set_protagonists(self, protagonist_names: List[str]) -> None:
        """Set protagonist names (to exclude from minor character tracking)"""
        self.protagonists = set(protagonist_names)

    def process_chapter(
        self,
        novel_id: str,
        chapter_content: str,
        chapter_num: int
    ) -> Dict[str, Any]:
        """Process a chapter for minor characters and subplots"""
        result = {
            'characters_found': 0,
            'subplots_found': 0,
            'characters_updated': 0,
            'subplots_updated': 0
        }

        # Extract characters
        characters = self.extractor.extract_characters(
            chapter_content, chapter_num, self.protagonists
        )

        for char in characters:
            if char.character_id not in self.characters:
                self.characters[char.character_id] = char
                result['characters_found'] += 1
            else:
                # Update existing character
                existing = self.characters[char.character_id]
                existing.last_appeared = chapter_num
                existing.total_appearances += 1
                existing.chapters_since_last_appearance = 0
                existing.is_forgotten = False
                result['characters_updated'] += 1

        # Detect subplots
        subplot = self.subplot_tracker.detect_subplot(chapter_content, chapter_num)
        if subplot:
            if subplot.subplot_id not in self.subplot_tracker.subplots:
                self.subplot_tracker.subplots[subplot.subplot_id] = subplot
                result['subplots_found'] += 1
            else:
                self.subplot_tracker.update_subplot(subplot.subplot_id, chapter_content, chapter_num)
                result['subplots_updated'] += 1

        # Update activity status
        self._update_activity_status(chapter_num)

        return result

    def _update_activity_status(self, current_chapter: int) -> None:
        """Update activity status"""
        # Update characters
        for char in self.characters.values():
            char.chapters_since_last_appearance = current_chapter - char.last_appeared

            # Consider forgotten if not mentioned for 20+ chapters
            if char.chapters_since_last_appearance >= 20:
                char.is_forgotten = True

        # Update subplots
        self.subplot_tracker.update_activity_status(current_chapter)

    def get_completion_report(
        self,
        novel_id: str,
        total_chapters: int
    ) -> CompletionReport:
        """Generate completion report"""
        return self.completion_analyzer.analyze_completion(
            self.characters,
            self.subplot_tracker.subplots,
            total_chapters
        )

    def analyze_structure(
        self,
        novel_id: str,
        total_chapters: int
    ) -> Dict[str, Any]:
        """Analyze overall structure"""
        # Get completion report
        report = self.get_completion_report(novel_id, total_chapters)

        # Generate summary
        summary = {
            'minor_characters': {
                'total': report.total_minor_characters,
                'resolved': report.resolved_characters,
                'abandoned': report.abandoned_characters,
                'completion_rate': report.character_completion_rate
            },
            'subplots': {
                'total': report.total_subplots,
                'resolved': report.resolved_subplots,
                'abandoned': report.abandoned_subplots,
                'completion_rate': report.subplot_completion_rate
            },
            'overall': {
                'completion_score': report.overall_completion_score,
                'issues': report.issues,
                'suggestions': report.suggestions
            }
        }

        return summary
