"""
Intelligent Character Arc Dynamic Tracking and Synchronization System

This system provides comprehensive character arc tracking with visual progression,
state management, and automatic consistency checking for long-form novels.
"""

from typing import Dict, List, Optional, Any, Tuple, Set
from dataclasses import dataclass, field
from datetime import datetime, date, timedelta
from enum import Enum
import json
import re
import random
from collections import Counter, defaultdict
from decimal import Decimal

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, func, desc


class ArcPhase(str, Enum):
    """Character arc phases (Hero's Journey inspired)"""
    UNKNOWN = "unknown"
    ORDINARY_WORLD = "ordinary_world"
    CALL_TO_ADVENTURE = "call_to_adventure"
    REFUSAL = "refusal"
    MENTOR = "mentor"
    CROSSING_THRESHOLD = "crossing_threshold"
    TESTS_ALLIES = "tests_allies"
    APPROACH = "approach"
    ORDEAL = "ordeal"
    REWARD = "reward"
    ROAD_BACK = "road_back"
    RESURRECTION = "resurrection"
    RETURN = "return"


class Archetype(str, Enum):
    """Character archetypes"""
    HERO = "hero"
    MENTOR = "mentor"
    THRESHOLD_GUARDIAN = "threshold_guardian"
    HERALD = "herald"
    SHAPESHIFTER = "shapeshifter"
    SHADOW = "shadow"
    ALLY = "ally"
    TRICKSTER = "trickster"
    VILLAIN = "villain"


class CharacterState(str, Enum):
    """Character emotional/mental states"""
    UNKNOWN = "unknown"
    HAPPY = "happy"
    SAD = "sad"
    ANGRY = "angry"
    AFRAID = "afraid"
    CONFIDENT = "confident"
    DOUBTFUL = "doubtful"
    HOPEFUL = "hopeful"
    DESPAIRING = "despairing"
    VENGEFUL = "vengeful"
    FORGIVING = "forgiving"
    IN_LOVE = "in_love"
    HEARTBROKEN = "heartbroken"


class ArcType(str, Enum):
    """Types of character arcs"""
    GROWTH = "growth"
    FALL = "fall"
    FLAT = "flat"
    TRANSFORMATION = "transformation"
    REDEMPTION = "redemption"
    CORRUPTION = "corruption"


@dataclass
class CharacterArc:
    """Character arc definition"""
    arc_id: str
    novel_id: str
    character_id: str
    character_name: str

    # Arc type
    arc_type: ArcType
    archetype: Archetype

    # Phases
    current_phase: ArcPhase = ArcPhase.UNKNOWN
    completed_phases: List[ArcPhase] = field(default_factory=list)

    # Progress
    progress_percentage: float = 0.0
    chapter_start: Optional[int] = None
    chapter_end: Optional[int] = None

    # State tracking
    emotional_journey: List[Tuple[int, CharacterState]] = field(default_factory=list)

    # Key events
    key_events: Dict[str, int] = field(default_factory=dict)

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class ArcTemplate:
    """Template for character arc"""
    template_id: str
    name: str
    description: str

    # Phases
    phases: List[ArcPhase] = field(default_factory=list)
    phase_descriptions: Dict[ArcPhase, str] = field(default_factory=dict)

    # Typical arc types
    suitable_archetypes: List[Archetype] = field(default_factory=list)

    # Duration
    typical_length_chapters: Tuple[int, int] = (10, 50)


@dataclass
class StateTransition:
    """Character state transition"""
    transition_id: str
    character_id: str

    # Transition details
    from_state: CharacterState
    to_state: CharacterState
    chapter_id: int

    # Context
    trigger_event: str = ""
    emotional_intensity: float = 0.5

    # Validation
    is_consistent_with_arc: bool = True
    arc_coherence_score: float = 0.8

    # Metadata
    detected_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class ArcConsistencyIssue:
    """Arc consistency issue"""
    issue_id: str
    novel_id: str
    character_id: str

    # Issue details
    issue_type: str
    severity: str
    description: str

    # Location
    chapter_id: Optional[int] = None

    # Suggestions
    suggested_fixes: List[str] = field(default_factory=list)

    # Metadata
    detected_at: datetime = field(default_factory=datetime.utcnow)


class ArcTemplateLibrary:
    """Library of character arc templates"""

    def __init__(self):
        self.templates: Dict[str, ArcTemplate] = {}
        self._initialize_templates()

    def _initialize_templates(self):
        """Initialize predefined templates"""
        heros_journey = ArcTemplate(
            template_id="heros_journey",
            name="Hero's Journey",
            description="Classic monomyth structure",
            phases=[
                ArcPhase.ORDINARY_WORLD,
                ArcPhase.CALL_TO_ADVENTURE,
                ArcPhase.REFUSAL,
                ArcPhase.MENTOR,
                ArcPhase.CROSSING_THRESHOLD,
                ArcPhase.TESTS_ALLIES,
                ArcPhase.APPROACH,
                ArcPhase.ORDEAL,
                ArcPhase.REWARD,
                ArcPhase.ROAD_BACK,
                ArcPhase.RESURRECTION,
                ArcPhase.RETURN
            ],
            suitable_archetypes=[Archetype.HERO],
            typical_length_chapters=(20, 100)
        )
        self.templates[heros_journey.template_id] = heros_journey

        growth_arc = ArcTemplate(
            template_id="growth_arc",
            name="Growth Arc",
            description="Character grows and changes",
            phases=[
                ArcPhase.ORDINARY_WORLD,
                ArcPhase.CALL_TO_ADVENTURE,
                ArcPhase.TESTS_ALLIES,
                ArcPhase.ORDEAL,
                ArcPhase.RETURN
            ],
            suitable_archetypes=[Archetype.HERO, Archetype.ALLY],
            typical_length_chapters=(10, 50)
        )
        self.templates[growth_arc.template_id] = growth_arc

    async def get_template(self, template_id: str) -> Optional[ArcTemplate]:
        """Get template by ID"""
        return self.templates.get(template_id)

    async def suggest_template(self, arc_type: ArcType, archetype: Archetype) -> List[ArcTemplate]:
        """Suggest templates based on type and archetype"""
        suggestions = []
        for template in self.templates.values():
            if archetype in template.suitable_archetypes:
                suggestions.append(template)
        return suggestions


class CharacterStateTracker:
    """Track character states across chapters"""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.state_transitions: Dict[str, List[StateTransition]] = {}

    async def detect_character_state(
        self,
        character_name: str,
        chapter_content: str,
        chapter_id: int
    ) -> CharacterState:
        """Detect character's emotional state from content"""
        content_lower = chapter_content.lower()

        state_indicators = {
            CharacterState.HAPPY: ['happy', 'joyful', 'cheerful', 'elated', 'smiled', 'laughed'],
            CharacterState.SAD: ['sad', 'cried', 'wept', 'sorrowful', 'grief', 'depressed'],
            CharacterState.ANGRY: ['angry', 'furious', 'rage', 'shouted', 'yelled', 'glared'],
            CharacterState.AFRAID: ['afraid', 'scared', 'terrified', 'feared', 'trembled', 'fled'],
            CharacterState.CONFIDENT: ['confident', 'sure', 'certain', 'brave', 'bold', 'determined'],
            CharacterState.DOUBTFUL: ['doubt', 'unsure', 'hesitated', 'uncertain', 'questioned'],
            CharacterState.HOPEFUL: ['hope', 'optimistic', 'believed', 'trusted', 'faith'],
            CharacterState.DESPAIRING: ['hopeless', 'despair', 'gave up', 'lost hope'],
            CharacterState.VENGEFUL: ['revenge', 'vengeful', 'avenge', 'retaliate'],
            CharacterState.IN_LOVE: ['love', 'loved', 'romantic', 'adored', 'cherished'],
            CharacterState.HEARTBROKEN: ['heartbreak', 'heartbroken', 'betrayed', 'lost love']
        }

        state_scores = {}
        for state, indicators in state_indicators.items():
            score = sum(1 for ind in indicators if ind in content_lower)
            state_scores[state] = score

        if state_scores:
            detected_state = max(state_scores, key=state_scores.get)
            if state_scores[detected_state] > 0:
                return detected_state

        return CharacterState.UNKNOWN

    async def track_state_transition(
        self,
        character_id: str,
        character_name: str,
        from_state: CharacterState,
        to_state: CharacterState,
        chapter_id: int,
        trigger_event: str = ""
    ) -> StateTransition:
        """Track character state transition"""
        transition = StateTransition(
            transition_id=f"trans_{random.randint(1000, 9999)}",
            character_id=character_id,
            from_state=from_state,
            to_state=to_state,
            chapter_id=chapter_id,
            trigger_event=trigger_event
        )

        if character_id not in self.state_transitions:
            self.state_transitions[character_id] = []

        self.state_transitions[character_id].append(transition)
        return transition


class ArcProgressAnalyzer:
    """Analyze character arc progress"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def detect_current_phase(
        self,
        character_arc: CharacterArc,
        recent_content: str,
        current_chapter: int
    ) -> ArcPhase:
        """Detect character's current arc phase"""
        content_lower = recent_content.lower()

        phase_indicators = {
            ArcPhase.CALL_TO_ADVENTURE: ['called to', 'invited to', 'chosen', 'discovered'],
            ArcPhase.MENTOR: ['met', 'teacher', 'guide', 'mentor', 'master', 'learned from'],
            ArcPhase.CROSSING_THRESHOLD: ['crossed', 'left behind', 'point of no return'],
            ArcPhase.ORDEAL: ['greatest challenge', 'final battle', 'faced', 'confronted'],
            ArcPhase.RETURN: ['returned', 'home', 'back', 'transformed', 'changed', 'complete']
        }

        for phase, indicators in phase_indicators.items():
            if any(ind in content_lower for ind in indicators):
                return phase

        return character_arc.current_phase

    async def calculate_arc_progress(
        self,
        character_arc: CharacterArc,
        total_chapters: int,
        current_chapter: int
    ) -> float:
        """Calculate arc progress percentage"""
        if total_chapters == 0:
            return 0.0


        phase_count = len(character_arc.completed_phases)
        
        if character_arc.arc_type in [ArcType.GROWTH, ArcType.FLAT]:
            expected_total_phases = 5
        elif character_arc.arc_type in [ArcType.TRANSFORMATION, ArcType.REDEMPTION]:
            expected_total_phases = 8
        else:
            expected_total_phases = 3

        phase_progress = (phase_count / expected_total_phases) * 70
        chapter_progress = ((current_chapter - (character_arc.chapter_start or 1)) / max(total_chapters, 1)) * 30

        return min(100.0, phase_progress + chapter_progress)

    async def check_arc_consistency(
        self,
        character_arc: CharacterArc,
        state_transitions: List[StateTransition]
    ) -> List[ArcConsistencyIssue]:
        """Check arc for consistency issues"""
        issues = []

        for i, trans in enumerate(state_transitions):
            if i > 0:
                prev_trans = state_transitions[i - 1]
                incompatible_pairs = [
                    (CharacterState.HAPPY, CharacterState.DESPAIRING),
                    (CharacterState.IN_LOVE, CharacterState.HEARTBROKEN),
                    (CharacterState.CONFIDENT, CharacterState.AFRAID)
                ]

                for state1, state2 in incompatible_pairs:
                    if (prev_trans.to_state == state1 and
                        trans.to_state == state2 and
                        trans.chapter_id - prev_trans.chapter_id < 3):
                        issues.append(ArcConsistencyIssue(
                            issue_id=f"issue_{random.randint(1000, 9999)}",
                            novel_id=character_arc.novel_id,
                            character_id=character_arc.character_id,
                            issue_type="sudden_state_change",
                            severity="medium",
                            description=f"Sudden state change from {state1.value} to {state2.value}",
                            chapter_id=trans.chapter_id,
                            suggested_fixes=["Add transition chapters", "Build up gradually"]
                        ))

        return issues


class ArcVisualizer:
    """Generate visual representations of character arcs"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def generate_arc_progress_chart(
        self,
        character_arc: CharacterArc
    ) -> Dict[str, Any]:
        """Generate arc progress chart data"""
        return {
            "character_name": character_arc.character_name,
            "arc_type": character_arc.arc_type.value,
            "archetype": character_arc.archetype.value,
            "current_phase": character_arc.current_phase.value,
            "completed_phases": [p.value for p in character_arc.completed_phases],
            "progress_percentage": character_arc.progress_percentage,
            "emotional_journey": [(ch, s.value) for ch, s in character_arc.emotional_journey]
        }

    async def generate_state_timeline(
        self,
        character_id: str,
        state_transitions: List[StateTransition]
    ) -> List[Dict[str, Any]]:
        """Generate state timeline visualization"""
        timeline = []
        for trans in state_transitions:
            timeline.append({
                "chapter": trans.chapter_id,
                "from_state": trans.from_state.value,
                "to_state": trans.to_state.value,
                "trigger": trans.trigger_event,
                "intensity": trans.emotional_intensity
            })
        return sorted(timeline, key=lambda x: x["chapter"])


class CharacterArcSystem:
    """Main character arc tracking system"""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.template_library = ArcTemplateLibrary()
        self.state_tracker = CharacterStateTracker(db)
        self.progress_analyzer = ArcProgressAnalyzer(db)
        self.visualizer = ArcVisualizer(db)
        self.character_arcs: Dict[str, CharacterArc] = {}

    async def create_character_arc(
        self,
        novel_id: str,
        character_id: str,
        character_name: str,
        arc_type: ArcType,
        archetype: Archetype,
        template_id: Optional[str] = None
    ) -> CharacterArc:
        """Create character arc"""
        template = None
        if template_id:
            template = await self.template_library.get_template(template_id)

        arc = CharacterArc(
            arc_id=f"arc_{random.randint(1000, 9999)}",
            novel_id=novel_id,
            character_id=character_id,
            character_name=character_name,
            arc_type=arc_type,
            archetype=archetype,
            current_phase=ArcPhase.ORDINARY_WORLD if template else ArcPhase.UNKNOWN
        )

        if template and template.phases:
            arc.key_events = {phase: None for phase in template.phases}

        self.character_arcs[arc.arc_id] = arc
        return arc

    async def update_arc_progress(
        self,
        arc_id: str,
        chapter_id: int,
        chapter_content: str,
        total_chapters: int
    ) -> Tuple[CharacterArc, List[ArcConsistencyIssue]]:
        """Update arc progress based on new chapter"""
        if arc_id not in self.character_arcs:
            raise ValueError(f"Arc {arc_id} not found")

        arc = self.character_arcs[arc_id]

        arc.current_phase = await self.progress_analyzer.detect_current_phase(
            character_arc=arc,
            recent_content=chapter_content,
            current_chapter=chapter_id
        )

        state = await self.state_tracker.detect_character_state(
            character_name=arc.character_name,
            chapter_content=chapter_content,
            chapter_id=chapter_id
        )

        if state != CharacterState.UNKNOWN:
            arc.emotional_journey.append((chapter_id, state))

        if arc.current_phase not in arc.completed_phases:
            if arc.current_phase != ArcPhase.UNKNOWN:
                arc.completed_phases.append(arc.current_phase)

        arc.progress_percentage = await self.progress_analyzer.calculate_arc_progress(
            character_arc=arc,
            total_chapters=total_chapters,
            current_chapter=chapter_id
        )

        arc.updated_at = datetime.utcnow()

        state_transitions = self.state_tracker.state_transitions.get(arc.character_id, [])
        issues = await self.progress_analyzer.check_arc_consistency(arc, state_transitions)

        return arc, issues

    async def suggest_next_phase(
        self,
        arc_id: str
    ) -> Optional[ArcPhase]:
        """Suggest next phase for character arc"""
        if arc_id not in self.character_arcs:
            return None

        arc = self.character_arcs[arc_id]

        templates = await self.template_library.suggest_template(
            arc_type=arc.arc_type,
            archetype=arc.archetype
        )

        if templates:
            template = templates[0]
            for phase in template.phases:
                if phase not in arc.completed_phases:
                    return phase

        return None

    async def get_arc_visualization(
        self,
        arc_id: str
    ) -> Dict[str, Any]:
        """Get visualization data for character arc"""
        if arc_id not in self.character_arcs:
            return {}

        arc = self.character_arcs[arc_id]

        progress_chart = await self.visualizer.generate_arc_progress_chart(arc)

        state_transitions = self.state_tracker.state_transitions.get(arc.character_id, [])
        state_timeline = await self.visualizer.generate_state_timeline(arc.character_id, state_transitions)

        return {
            "progress_chart": progress_chart,
            "state_timeline": state_timeline
        }

    async def get_all_arcs_for_novel(
        self,
        novel_id: str
    ) -> List[CharacterArc]:
        """Get all character arcs for novel"""
        return [arc for arc in self.character_arcs.values() if arc.novel_id == novel_id]

    async def check_all_consistency(
        self,
        novel_id: str
    ) -> List[ArcConsistencyIssue]:
        """Check consistency of all arcs in novel"""
        all_issues = []
        arcs = await self.get_all_arcs_for_novel(novel_id)

        for arc in arcs:
            state_transitions = self.state_tracker.state_transitions.get(arc.character_id, [])
            issues = await self.progress_analyzer.check_arc_consistency(arc, state_transitions)
            all_issues.extend(issues)

        return all_issues
