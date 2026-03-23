"""
Character Consistency Tracker Service

This system tracks character attributes, relationships, and locations
across chapters to detect and prevent consistency issues in long novels.
"""

from typing import Dict, List, Optional, Any, Set, Tuple
from dataclasses import dataclass, field
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_
import logging
import re

from app.models.character import Character, CharacterRole
from app.models.novel import Novel
from app.models.chapter import Chapter


logger = logging.getLogger(__name__)


@dataclass
class CharacterState:
    """Character state at a specific point in time"""
    character_id: int
    character_name: str
    chapter_number: int

    # Attributes
    age: Optional[int] = None
    cultivation_level: Optional[str] = None
    power_level: int = 0  # Numerical power level
    location: Optional[str] = None
    status: str = "alive"  # alive, dead, injured, missing

    # Relationships
    relationships: Dict[str, str] = field(default_factory=dict)  # name -> relation
    master: Optional[str] = None
    disciples: List[str] = field(default_factory=list)

    # Unique features
    appearance_features: List[str] = field(default_factory=list)
    special_items: List[str] = field(default_factory=list)

    # Timestamp
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())


@dataclass
class ConsistencyIssue:
    """Detected consistency issue"""
    issue_id: str
    issue_type: str  # ability_change, relationship_change, location_jump, feature_loss, etc.
    severity: str  # critical, warning, info

    character_name: str
    chapter_from: int
    chapter_to: int

    description: str
    details: Dict[str, Any] = field(default_factory=dict)

    # Suggestion
    suggestion: str = ""

    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())


class CharacterConsistencyTracker:
    """
    Character consistency tracker for long novels

    Tracks:
    - Character abilities and cultivation levels
    - Character relationships and hierarchies
    - Character locations and movements
    - Unique features and items
    - Character status (alive, dead, etc.)
    """

    # Cultivation level hierarchy (for xianxia novels)
    CULTIVATION_HIERARCHY = {
        "凡人": 0,
        "炼气": 10,
        "筑基": 20,
        "金丹": 30,
        "元婴": 40,
        "化神": 50,
        "炼虚": 60,
        "合体": 70,
        "大乘": 80,
        "渡劫": 90,
        "仙人": 100
    }

    def __init__(self, db: AsyncSession):
        """
        Initialize CharacterConsistencyTracker

        Args:
            db: Database session
        """
        self.db = db
        self.character_history: Dict[int, List[CharacterState]] = {}
        self.issues: List[ConsistencyIssue] = []

    async def extract_character_state_from_chapter(
        self,
        novel_id: int,
        chapter_number: int,
        chapter_content: str
    ) -> List[CharacterState]:
        """
        Extract character states from chapter content

        Args:
            novel_id: The novel ID
            chapter_number: Chapter number
            chapter_content: Chapter text content

        Returns:
            List of character states found in this chapter
        """
        states = []

        # Get all characters for this novel
        result = await self.db.execute(
            select(Character).where(Character.novel_id == novel_id)
        )
        characters = result.scalars().all()

        for character in characters:
            # Extract mentions and attributes from content
            state = await self._extract_character_state(
                character=character,
                chapter_number=chapter_number,
                content=chapter_content
            )

            if state:
                states.append(state)

        return states

    async def _extract_character_state(
        self,
        character: Character,
        chapter_number: int,
        content: str
    ) -> Optional[CharacterState]:
        """
        Extract single character's state from content

        Args:
            character: Character object
            chapter_number: Chapter number
            content: Chapter content

        Returns:
            CharacterState or None if character not mentioned
        """
        # Check if character is mentioned
        character_names = [character.name]
        if character.alias:
            character_names.extend(character.alias.split(","))

        mentioned = False
        for name in character_names:
            if name in content:
                mentioned = True
                break

        if not mentioned:
            return None

        # Extract attributes
        state = CharacterState(
            character_id=character.id,
            character_name=character.name,
            chapter_number=chapter_number,
            age=character.age,
            cultivation_level=character.cultivation_level,
            power_level=self._get_power_level(character.cultivation_level),
            location=self._extract_location(content, character.name),
            appearance_features=character.appearance.split(",") if character.appearance else [],
            special_items=[]  # Would need NLP to extract
        )

        # Extract relationships
        state.relationships = await self._extract_relationships(content, character.name)

        # Extract status
        state.status = self._extract_status(content, character.name)

        return state

    async def check_consistency(
        self,
        novel_id: int,
        current_chapter: int,
        new_content: str
    ) -> List[ConsistencyIssue]:
        """
        Check consistency issues for new chapter

        Args:
            novel_id: The novel ID
            current_chapter: Current chapter number
            new_content: New chapter content

        Returns:
            List of consistency issues found
        """
        self.issues = []

        # Extract current states
        current_states = await self.extract_character_state_from_chapter(
            novel_id=novel_id,
            chapter_number=current_chapter,
            chapter_content=new_content
        )

        # Load historical states
        await self._load_character_history(novel_id)

        # Check each character
        for current_state in current_states:
            history = self.character_history.get(current_state.character_id, [])

            for previous_state in history:
                await self._check_ability_consistency(previous_state, current_state)
                await self._check_relationship_consistency(previous_state, current_state)
                await self._check_location_consistency(previous_state, current_state)
                await self._check_feature_consistency(previous_state, current_state)
                await self._check_status_consistency(previous_state, current_state)

        return self.issues

    async def _check_ability_consistency(
        self,
        previous: CharacterState,
        current: CharacterState
    ):
        """Check for ability/cultivation level inconsistencies"""
        if previous.cultivation_level and current.cultivation_level:
            prev_level = self.CULTIVATION_HIERARCHY.get(previous.cultivation_level, 0)
            curr_level = self.CULTIVATION_HIERARCHY.get(current.cultivation_level, 0)

            # Check for downgrade without explanation
            if curr_level < prev_level:
                self.issues.append(ConsistencyIssue(
                    issue_id=f"ability_{current.character_name}_{current.chapter_number}",
                    issue_type="ability_downgrade",
                    severity="critical",
                    character_name=current.character_name,
                    chapter_from=previous.chapter_number,
                    chapter_to=current.chapter_number,
                    description=f"{current.character_name}的修为从{previous.cultivation_level}降到{current.cultivation_level}",
                    details={
                        "previous_level": previous.cultivation_level,
                        "current_level": current.cultivation_level,
                        "previous_power": prev_level,
                        "current_power": curr_level
                    },
                    suggestion=f"修为不应该倒退，除非有特殊原因（如走火入魔、受伤等）。请检查{current.chapter_number}章的描述。"
                ))

            # Check for too rapid advancement
            chapter_diff = current.chapter_number - previous.chapter_number
            if curr_level > prev_level and chapter_diff < 5:
                level_diff = curr_level - prev_level
                if level_diff >= 20:  # Jumped multiple major realms
                    self.issues.append(ConsistencyIssue(
                        issue_id=f"ability_{current.character_name}_{current.chapter_number}",
                        issue_type="rapid_advancement",
                        severity="warning",
                        character_name=current.character_name,
                        chapter_from=previous.chapter_number,
                        chapter_to=current.chapter_number,
                        description=f"{current.character_name}在{chapter_diff}章内从{previous.cultivation_level}突破到{current.cultivation_level}",
                        details={
                            "chapter_diff": chapter_diff,
                            "level_diff": level_diff
                        },
                        suggestion=f"突破过快可能缺乏合理性。建议增加修炼过程描写，或延长时间跨度。"
                    ))

    async def _check_relationship_consistency(
        self,
        previous: CharacterState,
        current: CharacterState
    ):
        """Check for relationship inconsistencies"""
        for other_person, prev_relation in previous.relationships.items():
            curr_relation = current.relationships.get(other_person)

            if curr_relation and curr_relation != prev_relation:
                # Check for contradictory relationships
                relation_pairs = [
                    ("师父", "徒弟"),
                    ("长辈", "晚辈"),
                    ("上级", "下级"),
                    ("正派", "魔修")
                ]

                is_contradiction = False
                for pair in relation_pairs:
                    if (prev_relation == pair[0] and curr_relation == pair[1]) or \
                       (prev_relation == pair[1] and curr_relation == pair[0]):
                        is_contradiction = True
                        break

                if is_contradiction:
                    self.issues.append(ConsistencyIssue(
                        issue_id=f"relation_{current.character_name}_{other_person}_{current.chapter_number}",
                        issue_type="relationship_contradiction",
                        severity="critical",
                        character_name=current.character_name,
                        chapter_from=previous.chapter_number,
                        chapter_to=current.chapter_number,
                        description=f"{current.character_name}与{other_person}的关系从'{prev_relation}'变成'{curr_relation}'",
                        details={
                            "other_person": other_person,
                            "previous_relation": prev_relation,
                            "current_relation": curr_relation
                        },
                        suggestion=f"关系反转需要合理解释（如恩断义绝、真相揭露等）。"
                    ))

    async def _check_location_consistency(
        self,
        previous: CharacterState,
        current: CharacterState
    ):
        """Check for location inconsistencies"""
        if previous.location and current.location:
            if previous.location != current.location:
                chapter_diff = current.chapter_number - previous.chapter_number

                # If location changed instantly without travel
                if chapter_diff <= 1:
                    self.issues.append(ConsistencyIssue(
                        issue_id=f"location_{current.character_name}_{current.chapter_number}",
                        issue_type="instant_teleportation",
                        severity="warning",
                        character_name=current.character_name,
                        chapter_from=previous.chapter_number,
                        chapter_to=current.chapter_number,
                        description=f"{current.character_name}从{previous.location}瞬间移动到{current.location}",
                        details={
                            "previous_location": previous.location,
                            "current_location": current.location
                        },
                        suggestion=f"除非有传送阵、飞行法宝等设定，否则角色无法瞬间移动。请补充移动过程。"
                    ))

    async def _check_feature_consistency(
        self,
        previous: CharacterState,
        current: CharacterState
    ):
        """Check for appearance feature inconsistencies"""
        # Check if features disappeared
        for feature in previous.appearance_features:
            if feature not in current.appearance_features:
                self.issues.append(ConsistencyIssue(
                    issue_id=f"feature_{current.character_name}_{current.chapter_number}",
                    issue_type="feature_loss",
                    severity="info",
                    character_name=current.character_name,
                    chapter_from=previous.chapter_number,
                    chapter_to=current.chapter_number,
                    description=f"{current.character_name}的特征'{feature}'未在当前章节提及",
                    details={
                        "missing_feature": feature
                    },
                    suggestion=f"重要特征应持续提及或明确说明变化。"
                ))

    async def _check_status_consistency(
        self,
        previous: CharacterState,
        current: CharacterState
    ):
        """Check for status inconsistencies"""
        if previous.status == "dead" and current.status == "alive":
            self.issues.append(ConsistencyIssue(
                issue_id=f"status_{current.character_name}_{current.chapter_number}",
                issue_type="resurrection_without_explanation",
                severity="critical",
                character_name=current.character_name,
                chapter_from=previous.chapter_number,
                chapter_to=current.chapter_number,
                description=f"{current.character_name}死后复活，缺乏解释",
                details={
                    "previous_status": previous.status,
                    "current_status": current.status
                },
                suggestion=f"角色复活需要明确的机制（如夺舍、转世、复活术等）。"
            ))

    async def generate_consistency_report(
        self,
        novel_id: int
    ) -> Dict[str, Any]:
        """
        Generate comprehensive consistency report

        Args:
            novel_id: The novel ID

        Returns:
            Consistency report
        """
        await self._load_character_history(novel_id)

        # Get all chapters
        result = await self.db.execute(
            select(Chapter).where(
                and_(
                    Chapter.novel_id == novel_id,
                    Chapter.status == "published"
                )
            ).order_by(Chapter.chapter_number)
        )
        chapters = result.scalars().all()

        report = {
            "novel_id": novel_id,
            "total_chapters": len(chapters),
            "tracked_characters": len(self.character_history),
            "issues": {
                "critical": len([i for i in self.issues if i.severity == "critical"]),
                "warning": len([i for i in self.issues if i.severity == "warning"]),
                "info": len([i for i in self.issues if i.severity == "info"])
            },
            "issues_by_type": {},
            "affected_characters": set(),
            "recommendations": []
        }

        # Group issues by type
        for issue in self.issues:
            if issue.issue_type not in report["issues_by_type"]:
                report["issues_by_type"][issue.issue_type] = 0
            report["issues_by_type"][issue.issue_type] += 1
            report["affected_characters"].add(issue.character_name)

        report["affected_characters"] = list(report["affected_characters"])

        # Generate recommendations
        if report["issues"]["critical"] > 0:
            report["recommendations"].append(
                f"发现{report['issues']['critical']}个严重一致性问题，建议优先修复"
            )

        return report

    async def get_character_timeline(
        self,
        character_id: int
    ) -> List[Dict[str, Any]]:
        """
        Get character's timeline across chapters

        Args:
            character_id: The character ID

        Returns:
            List of timeline entries
        """
        if character_id not in self.character_history:
            return []

        timeline = []
        for state in self.character_history[character_id]:
            timeline.append({
                "chapter": state.chapter_number,
                "cultivation": state.cultivation_level,
                "location": state.location,
                "status": state.status,
                "relationships": state.relationships
            })

        return sorted(timeline, key=lambda x: x["chapter"])

    async def suggest_fixes(
        self,
        issue_id: str
    ) -> List[str]:
        """
        Suggest fixes for a specific issue

        Args:
            issue_id: The issue ID

        Returns:
            List of fix suggestions
        """
        issue = next((i for i in self.issues if i.issue_id == issue_id), None)

        if not issue:
            return []

        fixes = []

        if issue.issue_type == "ability_downgrade":
            fixes = [
                f"在{issue.chapter_from}章到{issue.chapter_to}章之间增加受伤、走火入魔等情节",
                f"检查{issue.chapter_to}章的描述，确认是否为笔误",
                f"增加角色因特殊原因失去力量的剧情线"
            ]
        elif issue.issue_type == "rapid_advancement":
            fixes = [
                f"在{issue.chapter_from}章到{issue.chapter_to}章之间增加修炼过程的描写",
                f"延长时间跨度，说明实际经过了较长时间",
                f"增加奇遇、法宝等辅助突破的合理设定"
            ]
        elif issue.issue_type == "relationship_contradiction":
            fixes = [
                f"增加关系转变的合理剧情（如真相揭露、恩断义绝等）",
                f"检查是否为笔误，修正关系描述"
            ]
        elif issue.issue_type == "instant_teleportation":
            fixes = [
                f"补充移动过程（如使用传送阵、飞行法宝等）",
                f"延长时间跨度，说明实际经过了较长时间"
            ]
        elif issue.issue_type == "resurrection_without_explanation":
            fixes = [
                f"增加明确的复活机制（夺舍、转世、复活术等）",
                f"检查是否为笔误，确认角色是否真的死亡"
            ]

        return fixes

    # Helper methods

    async def _load_character_history(self, novel_id: int):
        """Load character history from database"""
        result = await self.db.execute(
            select(Chapter).where(
                and_(
                    Chapter.novel_id == novel_id,
                    Chapter.status == "published"
                )
            ).order_by(Chapter.chapter_number)
        )
        chapters = result.scalars().all()

        for chapter in chapters:
            states = await self.extract_character_state_from_chapter(
                novel_id=novel_id,
                chapter_number=chapter.chapter_number,
                chapter_content=chapter.content
            )

            for state in states:
                if state.character_id not in self.character_history:
                    self.character_history[state.character_id] = []
                self.character_history[state.character_id].append(state)

    def _get_power_level(self, cultivation: Optional[str]) -> int:
        """Get numerical power level from cultivation string"""
        if not cultivation:
            return 0

        # Try to extract level from string
        for level_name, level_value in self.CULTIVATION_HIERARCHY.items():
            if level_name in cultivation:
                return level_value

        return 0

    def _extract_location(self, content: str, character_name: str) -> Optional[str]:
        """Extract character location from content"""
        # Simple keyword-based extraction
        location_patterns = [
            r"在([^，。]{2,10})",
            r"位于([^，。]{2,10})",
            r"来到([^，。]{2,10})",
            r"身处([^，。]{2,10})"
        ]

        for pattern in location_patterns:
            matches = re.finditer(pattern, content)
            for match in matches:
                location = match.group(1)
                if character_name not in location:  # Avoid capturing character name as location
                    return location

        return None

    async def _extract_relationships(
        self,
        content: str,
        character_name: str
    ) -> Dict[str, str]:
        """Extract character relationships from content"""
        relationships = {}

        # Simple pattern matching
        patterns = [
            r"([^，。]{2,5})是" + character_name + r"的([^，。]{2,5})",
            character_name + r"称([^，。]{2,5})为([^，。]{2,5})",
            r"([^，。]{2,5})叫" + character_name + r"([^，。]{2,5})"
        ]

        for pattern in patterns:
            matches = re.finditer(pattern, content)
            for match in matches:
                if len(match.groups()) >= 2:
                    other_person = match.group(1)
                    relation = match.group(2)
                    relationships[other_person] = relation

        return relationships

    def _extract_status(self, content: str, character_name: str) -> str:
        """Extract character status from content"""
        # Check for death indicators
        death_patterns = [
            f"{character_name}身亡",
            f"{character_name}死亡",
            f"{character_name}陨落",
            f"{character_name}被杀",
            f"{character_name}战死"
        ]

        for pattern in death_patterns:
            if pattern in content:
                return "dead"

        # Check for injury indicators
        injury_patterns = [
            f"{character_name}重伤",
            f"{character_name}受伤"
        ]

        for pattern in injury_patterns:
            if pattern in content:
                return "injured"

        return "alive"
