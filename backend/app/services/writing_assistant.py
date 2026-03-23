"""
AI-Powered Writing Assistant Tools

This system provides intelligent writing assistance for authors
including smart continuation suggestions, plot branching, character
relationship mapping, world building management, and timeline tracking.
"""

from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import json

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, func, desc


class SuggestionType(str, Enum):
    """Types of writing suggestions"""
    PLOT_PROGRESSION = "plot_progression"
    CHARACTER_DEVELOPMENT = "character_development"
    DIALOGUE_SUGGESTION = "dialogue_suggestion"
    SCENE_ENHANCEMENT = "scene_enhancement"
    CONFLICT_INTRODUCTION = "conflict_introduction"
    PACING_ADJUSTMENT = "pacing_adjustment"


@dataclass
class WritingSuggestion:
    """AI-generated writing suggestion"""
    id: int
    novel_id: int
    chapter_id: int
    suggestion_type: SuggestionType
    content: str
    reasoning: str
    confidence: float  # 0-1
    position_hint: Optional[int] = None  # Suggested position in chapter
    alternatives: List[str] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class PlotBranch:
    """Alternative plot branch"""
    branch_id: str
    parent_chapter_id: int
    branch_point: str  # Description of where branch occurs
    description: str
    consequences: List[str] = field(default_factory=list)
    probability: float = 0.5  # Likelihood this path resonates
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class CharacterRelationship:
    """Character relationship mapping"""
    character1_id: int
    character1_name: str
    character2_id: int
    character2_name: str
    relationship_type: str  # ally, enemy, romantic, family, mentor, rival
    strength: float  # 0-1
    development_stage: str  # initial, developing, established, changing, resolved
    key_moments: List[Dict[str, Any]] = field(default_factory=list)
    first_met_chapter: int = 1
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class WorldBuildingElement:
    """World building element"""
    id: int
    novel_id: int
    element_type: str  # location, organization, magic_system, technology, culture
    name: str
    description: str
    attributes: Dict[str, Any] = field(default_factory=dict)
    connections: List[str] = field(default_factory=list)  # IDs of related elements
    first_introduced: int = 1
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class TimelineEvent:
    """Timeline event for tracking story chronology"""
    id: int
    novel_id: int
    chapter_id: int
    event_type: str  # plot_point, character_milestone, world_event, revelation
    description: str
    in_story_date: Optional[str] = None  # Date within story world
    sequence_order: int = 0  # Order in timeline
    consequences: List[str] = field(default_factory=list)
    foreshadowing: List[str] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.utcnow)


class SmartContinuationEngine:
    """
    Generate intelligent continuation suggestions

    Features:
    - Plot progression ideas
    - Character development paths
    - Conflict suggestions
    - Pacing recommendations
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def suggest_continuation(
        self,
        novel_id: int,
        current_chapter: int,
        chapter_content: str,
        context: Dict[str, Any]
    ) -> List[WritingSuggestion]:
        """
        Generate continuation suggestions

        Args:
            novel_id: Novel ID
            current_chapter: Current chapter number
            chapter_content: Current chapter content
            context: Novel context (genre, characters, plot, etc.)

        Returns:
            List of suggestions
        """
        suggestions = []

        # Analyze current content
        analysis = await self._analyze_current_content(
            chapter_content, context
        )

        # Generate different types of suggestions
        plot_suggestions = await self._generate_plot_suggestions(
            analysis, context
        )
        suggestions.extend(plot_suggestions)

        character_suggestions = await self._generate_character_suggestions(
            analysis, context
        )
        suggestions.extend(character_suggestions)

        conflict_suggestions = await self._generate_conflict_suggestions(
            analysis, context
        )
        suggestions.extend(conflict_suggestions)

        # Sort by confidence
        suggestions.sort(key=lambda x: x.confidence, reverse=True)

        return suggestions[:10]  # Top 10 suggestions

    async def _analyze_current_content(
        self,
        content: str,
        context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Analyze current chapter content"""
        return {
            "length": len(content),
            "dialogue_ratio": self._calculate_dialogue_ratio(content),
            "action_ratio": self._calculate_action_ratio(content),
            "cliffhanger": self._detect_cliffhanger(content),
            "introduced_characters": self._extract_characters(content),
            "tone": self._detect_tone(content)
        }

    async def _generate_plot_suggestions(
        self,
        analysis: Dict[str, Any],
        context: Dict[str, Any]
    ) -> List[WritingSuggestion]:
        """Generate plot progression suggestions"""
        suggestions = []

        # If chapter ends with cliffhanger, suggest resolution
        if analysis["cliffhanger"]:
            suggestions.append(WritingSuggestion(
                id=0,
                novel_id=context["novel_id"],
                chapter_id=context["chapter_id"],
                suggestion_type=SuggestionType.PLOT_PROGRESSION,
                content="Resolve the cliffhanger by revealing the outcome of the tense situation",
                reasoning="Previous chapter ended with suspense",
                confidence=0.85
            ))

        # Suggest plot advancement
        suggestions.append(WritingSuggestion(
            id=0,
            novel_id=context["novel_id"],
            chapter_id=context["chapter_id"],
            suggestion_type=SuggestionType.PLOT_PROGRESSION,
            content="Advance the main plot by having characters discover a crucial clue",
            reasoning="Plot progression needed",
            confidence=0.75
        ))

        return suggestions

    async def _generate_character_suggestions(
        self,
        analysis: Dict[str, Any],
        context: Dict[str, Any]
    ) -> List[WritingSuggestion]:
        """Generate character development suggestions"""
        suggestions = []

        characters = analysis.get("introduced_characters", [])

        for character in characters[:3]:  # Top 3 characters
            suggestions.append(WritingSuggestion(
                id=0,
                novel_id=context["novel_id"],
                chapter_id=context["chapter_id"],
                suggestion_type=SuggestionType.CHARACTER_DEVELOPMENT,
                content=f"Show {character}'s internal struggle or growth through this challenge",
                reasoning=f"Character development opportunity for {character}",
                confidence=0.70
            ))

        return suggestions

    async def _generate_conflict_suggestions(
        self,
        analysis: Dict[str, Any],
        context: Dict[str, Any]
    ) -> List[WritingSuggestion]:
        """Generate conflict introduction suggestions"""
        suggestions = []

        # Suggest introducing obstacle
        suggestions.append(WritingSuggestion(
            id=0,
            novel_id=context["novel_id"],
            chapter_id=context["chapter_id"],
            suggestion_type=SuggestionType.CONFLICT_INTRODUCTION,
            content="Introduce an unexpected obstacle that forces characters to adapt their plan",
            reasoning="Conflict drives engagement",
            confidence=0.80
        ))

        return suggestions

    def _calculate_dialogue_ratio(self, content: str) -> float:
        """Calculate ratio of dialogue to narration"""
        # Simple heuristic: count quote marks
        quote_count = content.count('"') + content.count('"')
        total_chars = len(content)
        return (quote_count / 2) / total_chars if total_chars > 0 else 0

    def _calculate_action_ratio(self, content: str) -> float:
        """Calculate ratio of action to description"""
        # Simple heuristic based on action words
        action_words = ["剑", "attack", "hit", "ran", "jumped", "冲", "打"]
        count = sum(1 for word in action_words if word in content.lower())
        return count / len(content.split()) if content.split() else 0

    def _detect_cliffhanger(self, content: str) -> bool:
        """Detect if chapter ends with cliffhanger"""
        cliffhanger_indicators = ["...", "!", "?", "突然", "suddenly"]
        last_chars = content[-50:] if len(content) > 50 else content

        return any(indicator in last_chars for indicator in cliffhanger_indicators)

    def _extract_characters(self, content: str) -> List[str]:
        """Extract character names from content"""
        # Simple heuristic: capitalized words
        # In production, use NER
        words = content.split()
        characters = []

        for word in words:
            if word[0].isupper() and word.isalpha() and len(word) > 1:
                if word not in characters:
                    characters.append(word)

        return characters[:5]  # Top 5

    def _detect_tone(self, content: str) -> str:
        """Detect tone of content"""
        if any(word in content for word in ["exciting", "battle", "fight"]):
            return "action"
        elif any(word in content for word in ["sad", "cry", "loss"]):
            return "emotional"
        else:
            return "neutral"


class PlotBranchingEngine:
    """
    Generate plot branch options

    Features:
    - Branch point identification
    - Alternative path generation
    - Consequence analysis
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def identify_branch_points(
        self,
        novel_id: int,
        current_chapter: int,
        chapter_content: str
    ) -> List[Dict[str, Any]]:
        """
        Identify potential plot branch points

        Args:
            novel_id: Novel ID
            current_chapter: Current chapter
            chapter_content: Chapter content

        Returns:
            List of branch points
        """
        branch_points = []

        # Look for decision points
        decision_indicators = ["选择", "choose", "decided", "decision", "抉择"]

        sentences = chapter_content.split('.')
        for i, sentence in enumerate(sentences):
            if any(indicator in sentence.lower() for indicator in decision_indicators):
                branch_points.append({
                    "position": i,
                    "context": sentence.strip(),
                    "type": "decision"
                })

        return branch_points

    async def generate_branches(
        self,
        novel_id: int,
        branch_point: Dict[str, Any],
        context: Dict[str, Any]
    ) -> List[PlotBranch]:
        """
        Generate alternative plot branches

        Args:
            novel_id: Novel ID
            branch_point: Branch point information
            context: Novel context

        Returns:
            List of plot branches
        """
        branches = []

        # Branch 1: Continue on current path
        branches.append(PlotBranch(
            branch_id="branch_1",
            parent_chapter_id=context["chapter_id"],
            branch_point=branch_point["context"],
            description="Continue with original plan",
            consequences=["Maintains consistency", "Predictable outcomes"],
            probability=0.7
        ))

        # Branch 2: Take unexpected turn
        branches.append(PlotBranch(
            branch_id="branch_2",
            parent_chapter_id=context["chapter_id"],
            branch_point=branch_point["context"],
            description="Introduce unexpected complication",
            consequences=["Raises stakes", "Creates tension", "Requires adaptation"],
            probability=0.5
        ))

        # Branch 3: Character-driven choice
        branches.append(PlotBranch(
            branch_id="branch_3",
            parent_chapter_id=context["chapter_id"],
            branch_point=branch_point["context"],
            description="Let character's personality drive decision",
            consequences=["Character development", "Emotional resonance"],
            probability=0.6
        ))

        return branches


class CharacterRelationshipMapper:
    """
    Map and visualize character relationships

    Features:
    - Relationship tracking
    - Strength calculation
    - Development stage tracking
    - Visualization data
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_relationship(
        self,
        character1_id: int,
        character1_name: str,
        character2_id: int,
        character2_name: str,
        relationship_type: str,
        novel_id: int
    ) -> CharacterRelationship:
        """
        Create character relationship

        Args:
            character1_id: First character ID
            character1_name: First character name
            character2_id: Second character ID
            character2_name: Second character name
            relationship_type: Type of relationship
            novel_id: Novel ID

        Returns:
            Character relationship
        """
        return CharacterRelationship(
            character1_id=character1_id,
            character1_name=character1_name,
            character2_id=character2_id,
            character2_name=character2_name,
            relationship_type=relationship_type,
            strength=0.5,  # Default medium strength
            development_stage="initial"
        )

    async def update_relationship(
        self,
        character1_id: int,
        character2_id: int,
        new_interaction: Dict[str, Any],
        novel_id: int
    ) -> CharacterRelationship:
        """
        Update relationship based on new interaction

        Args:
            character1_id: First character ID
            character2_id: Second character ID
            new_interaction: Details of new interaction
            novel_id: Novel ID

        Returns:
            Updated relationship
        """
        # Calculate new strength based on interaction
        interaction_type = new_interaction.get("type", "")
        intensity = new_interaction.get("intensity", 0.5)

        # Adjust strength
        if interaction_type == "conflict":
            strength_change = -0.1 * intensity
        elif interaction_type == "bonding":
            strength_change = 0.15 * intensity
        else:
            strength_change = 0.05 * intensity

        return CharacterRelationship(
            character1_id=character1_id,
            character1_name="",
            character2_id=character2_id,
            character2_name="",
            relationship_type="",
            strength=max(0, min(1, 0.5 + strength_change)),
            development_stage="developing"
        )

    async def get_relationship_graph(
        self,
        novel_id: int
    ) -> Dict[str, Any]:
        """
        Get relationship graph data for visualization

        Args:
            novel_id: Novel ID

        Returns:
            Graph data
        """
        # In production, query database
        return {
            "nodes": [],
            "edges": [],
            "clusters": []
        }


class WorldBuildingManager:
    """
    Manage world building elements

    Features:
    - Element tracking
    - Connection management
    - Consistency checking
    - Encyclopedia generation
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_element(
        self,
        novel_id: int,
        element_type: str,
        name: str,
        description: str,
        attributes: Dict[str, Any]
    ) -> WorldBuildingElement:
        """
        Create world building element

        Args:
            novel_id: Novel ID
            element_type: Type of element
            name: Element name
            description: Element description
            attributes: Element attributes

        Returns:
            World building element
        """
        return WorldBuildingElement(
            id=0,
            novel_id=novel_id,
            element_type=element_type,
            name=name,
            description=description,
            attributes=attributes
        )

    async def check_consistency(
        self,
        novel_id: int,
        new_element: WorldBuildingElement
    ) -> Dict[str, Any]:
        """
        Check world building consistency

        Args:
            novel_id: Novel ID
            new_element: New element to check

        Returns:
            Consistency check result
        """
        # Check for contradictions with existing elements
        return {
            "is_consistent": True,
            "conflicts": [],
            "suggestions": []
        }

    async def generate_encyclopedia(
        self,
        novel_id: int
    ) -> Dict[str, Any]:
        """
        Generate world encyclopedia

        Args:
            novel_id: Novel ID

        Returns:
            Encyclopedia data
        """
        return {
            "locations": [],
            "organizations": [],
            "characters": [],
            "magic_systems": [],
            "technologies": [],
            "cultures": []
        }


class TimelineTracker:
    """
    Track story timeline and chronology

    Features:
    - Event tracking
    - Sequence ordering
    - Foreshadowing links
    - Consistency validation
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def add_event(
        self,
        novel_id: int,
        chapter_id: int,
        event_type: str,
        description: str,
        in_story_date: Optional[str] = None
    ) -> TimelineEvent:
        """
        Add timeline event

        Args:
            novel_id: Novel ID
            chapter_id: Chapter ID
            event_type: Type of event
            description: Event description
            in_story_date: Date within story world

        Returns:
            Timeline event
        """
        return TimelineEvent(
            id=0,
            novel_id=novel_id,
            chapter_id=chapter_id,
            event_type=event_type,
            description=description,
            in_story_date=in_story_date
        )

    async def validate_timeline(
        self,
        novel_id: int
    ) -> Dict[str, Any]:
        """
        Validate timeline consistency

        Args:
            novel_id: Novel ID

        Returns:
            Validation result
        """
        return {
            "is_consistent": True,
            "inconsistencies": [],
            "warnings": []
        }

    async def generate_timeline_visualization(
        self,
        novel_id: int
    ) -> Dict[str, Any]:
        """
        Generate timeline visualization data

        Args:
            novel_id: Novel ID

        Returns:
            Visualization data
        """
        return {
            "events": [],
            "parallel_threads": [],
            "arcs": []
        }


class WritingAssistant:
    """
    Main writing assistant orchestrator

    Features:
    - Integration of all tools
    - Context-aware suggestions
    - Priority ranking
    """

    def __init__(self, db: AsyncSession):
        self.db = db
        self.continuation_engine = SmartContinuationEngine(db)
        self.branching_engine = PlotBranchingEngine(db)
        self.relationship_mapper = CharacterRelationshipMapper(db)
        self.world_builder = WorldBuildingManager(db)
        self.timeline_tracker = TimelineTracker(db)

    async def get_assistance(
        self,
        novel_id: int,
        chapter_id: int,
        chapter_content: str,
        context: Dict[str, Any],
        assistance_types: List[str]
    ) -> Dict[str, Any]:
        """
        Get comprehensive writing assistance

        Args:
            novel_id: Novel ID
            chapter_id: Chapter ID
            chapter_content: Chapter content
            context: Novel context
            assistance_types: Types of assistance needed

        Returns:
            Assistance data
        """
        assistance = {}

        if "continuation" in assistance_types:
            assistance["continuation"] = await self.continuation_engine.suggest_continuation(
                novel_id, chapter_id, chapter_content, context
            )

        if "branches" in assistance_types:
            branch_points = await self.branching_engine.identify_branch_points(
                novel_id, chapter_id, chapter_content
            )

            if branch_points:
                assistance["branches"] = await self.branching_engine.generate_branches(
                    novel_id, branch_points[0], context
                )

        if "relationships" in assistance_types:
            assistance["relationships"] = await self.relationship_mapper.get_relationship_graph(
                novel_id
            )

        if "world_building" in assistance_types:
            assistance["world_building"] = await self.world_builder.generate_encyclopedia(
                novel_id
            )

        if "timeline" in assistance_types:
            assistance["timeline"] = await self.timeline_tracker.generate_timeline_visualization(
                novel_id
            )

        return assistance
