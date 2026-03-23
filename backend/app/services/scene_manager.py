"""
AI-Powered Scene Generation and Management System

This system provides comprehensive tools for creating, managing, and optimizing
individual scenes within chapters, treating scenes as the fundamental building
blocks of novel narrative.
"""

from typing import Dict, List, Optional, Any, Tuple, Set
from dataclasses import dataclass, field
from datetime import datetime, date, timedelta
from enum import Enum
import json
import re
from collections import Counter, defaultdict
from decimal import Decimal

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, func, desc


class SceneType(str, Enum):
    """Types of scenes in narrative"""
    ACTION = "action"  # Conflict, movement, external events
    DIALOGUE = "dialogue"  # Character conversations
    REFLECTION = "reflection"  # Internal thoughts, introspection
    EXPOSITION = "exposition"  # Background information
    TRANSITION = "transition"  # Moving between locations/time
    CLIMAX = "climax"  # Peak of dramatic tension
    RESOLUTION = "resolution"  # Aftermath, settling
    FLASHBACK = "flashback"  # Past events
    FORESHADOW = "foreshadow"  # Hints at future events
    REVELATION = "revelation"  # Major information reveal


class ScenePurpose(str, Enum):
    """Purpose of scene in story"""
    ADVANCE_PLOT = "advance_plot"  # Move story forward
    CHARACTER_DEVELOPMENT = "character_development"  # Reveal character
    BUILD_TENSION = "build_tension"  # Increase suspense
    PROVIDE_RELIEF = "provide_relief"  # Release tension
    ESTABLISH_SETTING = "establish_setting"  # Show location/world
    REVEAL_INFORMATION = "reveal_information"  # Exposition
    CREATE_EMOTION = "create_emotion"  # Evoke reader feelings
    THEME_REINFORCEMENT = "theme_reinforcement"  # Support theme
    RELATIONSHIP_BUILD = "relationship_build"  # Develop character bonds
    CONFLICT_INTRODUCTION = "conflict_introduction"  # Present obstacles


class ScenePacing(str, Enum):
    """Pacing levels for scenes"""
    VERY_SLOW = "very_slow"  # Contemplative, detailed
    SLOW = "slow"  # Relaxed, descriptive
    MODERATE = "moderate"  # Balanced
    FAST = "fast"  # Energetic, active
    VERY_FAST = "very_fast"  # Frantic, urgent


@dataclass
class Scene:
    """Individual scene within a chapter"""
    scene_id: str
    novel_id: int
    chapter_id: int
    scene_number: int

    # Content
    content: str = ""
    summary: str = ""

    # Classification
    scene_type: SceneType = SceneType.ACTION
    primary_purpose: ScenePurpose = ScenePurpose.ADVANCE_PLOT
    secondary_purposes: List[ScenePurpose] = field(default_factory=list)

    # Structure
    word_count: int = 0
    paragraph_count: int = 0
    dialogue_percentage: float = 0.0  # 0-1

    # Quality metrics
    tension_level: float = 0.5  # 0-1
    emotional_impact: float = 0.5  # 0-1
    pacing: ScenePacing = ScenePacing.MODERATE

    # Characters
    present_characters: List[int] = field(default_factory=list)
    point_of_view_character: Optional[int] = None

    # Setting
    location: str = ""
    time_of_day: str = ""

    # Analysis
    scene_goal: str = ""
    scene_conflict: str = ""
    scene_outcome: str = ""

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class SceneTransition:
    """Transition between scenes"""
    transition_id: str
    from_scene_id: str
    to_scene_id: str

    # Type
    transition_type: str  # "cut", "fade", "dissolve", "smash_cut", "ellipsis"
    description: str

    # Quality
    smoothness: float = 0.0  # 0-1, how well does it flow
    clarity: float = 0.0  # 0-1, how clear is the change

    # Techniques
    time_jump: bool = False
    location_change: bool = False
    pov_change: bool = False


@dataclass
class SceneBeat:
    """Individual beat within a scene"""
    beat_id: str
    scene_id: str
    beat_type: str  # "setup", "complication", "climax", "resolution"

    # Content
    action: str = ""
    dialogue: str = ""
    internal_thought: str = ""

    # Function
    emotional_shift: str = ""

    # Position
    sequence_order: int = 0


@dataclass
class SceneAnalysis:
    """Complete scene analysis"""
    scene_id: str

    # Structure
    total_scenes: int = 0
    scene_types: Dict[SceneType, int] = field(default_factory=dict)
    scene_purposes: Dict[ScenePurpose, int] = field(default_factory=dict)

    # Pacing
    pacing_profile: List[ScenePacing] = field(default_factory=list)
    tension_arc: List[float] = field(default_factory=list)

    # Quality
    average_tension: float = 0.0
    tension_variance: float = 0.0
    pacing_consistency: float = 0.0

    # Issues
    low_tension_scenes: List[str] = field(default_factory=list)
    rushed_scenes: List[str] = field(default_factory=list)
    overlong_scenes: List[str] = field(default_factory=list)
    purposeless_scenes: List[str] = field(default_factory=list)

    # Suggestions
    scene_suggestions: List[str] = field(default_factory=list)

    # Metadata
    analyzed_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class SceneTemplate:
    """Pre-built scene templates"""
    template_id: str
    name: str
    scene_type: SceneType
    primary_purpose: ScenePurpose
    description: str

    # Structure
    typical_beats: List[str] = field(default_factory=list)
    typical_length: str = ""  # "500-1000 words"

    # Elements
    essential_elements: List[str] = field(default_factory=list)
    optional_elements: List[str] = field(default_factory=list)

    # Examples
    example_opening: str = ""
    example_climax: str = ""


@dataclass
class SceneSuggestion:
    """AI-generated scene improvement suggestion"""
    suggestion_id: str
    scene_id: str

    # Suggestion
    suggestion_type: str  # "pacing", "tension", "dialogue", "description", etc.
    description: str
    priority: str  # "low", "medium", "high", "critical"

    # Details
    suggested_action: str = ""
    reasoning: List[str] = field(default_factory=list)
    expected_impact: str = ""


class SceneDetector:
    """
    Detect and identify scenes in chapters

    Features:
    - Scene boundary detection
    - Scene type classification
    - Scene purpose inference
    """

    def __init__(self, db: AsyncSession):
        self.db = db

        # Scene boundary indicators
        self.boundary_patterns = [
            r"\n\s*\n\s*\n+",  # Multiple blank lines
            r"\*{3,}",  # Asterisks
            r"-{3,}",  # Dashes
            r"#{3,}",  # Hash marks
        ]

    async def detect_scenes(
        self,
        chapter_content: str,
        chapter_id: int
    ) -> List[Tuple[str, int]]:
        """
        Detect scene boundaries in chapter

        Args:
            chapter_content: Full chapter text
            chapter_id: Chapter ID

        Returns:
            List of (scene_content, scene_number) tuples
        """
        # Split by boundaries
        scenes = []
        scene_number = 1

        # Try each pattern
        for pattern in self.boundary_patterns:
            potential_splits = re.split(pattern, chapter_content)

            if len(potential_splits) > 1:
                # Found boundaries
                for content in potential_splits:
                    content = content.strip()
                    if len(content) > 100:  # Minimum scene length
                        scenes.append((content, scene_number))
                        scene_number += 1
                break

        # If no boundaries found, treat entire chapter as one scene
        if not scenes:
            scenes.append((chapter_content.strip(), 1))

        return scenes

    async def classify_scene_type(
        self,
        scene_content: str
    ) -> Tuple[SceneType, float]:
        """
        Classify scene type

        Args:
            scene_content: Scene text

        Returns:
            (scene_type, confidence)
        """
        content_lower = scene_content.lower()

        # Check for dialogue
        dialogue_ratio = self._calculate_dialogue_ratio(scene_content)

        # Check for action
        action_indicators = ["fought", "ran", "jumped", "attacked", "chased"]
        action_score = sum(1 for ind in action_indicators if ind in content_lower)

        # Check for internal thought
        thought_indicators = ["thought", "felt", "wondered", "realized", "remembered"]
        thought_score = sum(1 for ind in thought_indicators if ind in content_lower)

        # Classify
        if dialogue_ratio > 0.4:
            return SceneType.DIALOGUE, 0.8
        elif action_score >= 2:
            return SceneType.ACTION, 0.7
        elif thought_score >= 2:
            return SceneType.REFLECTION, 0.7
        else:
            return SceneType.ACTION, 0.5

    def _calculate_dialogue_ratio(self, content: str) -> float:
        """Calculate ratio of dialogue to total content"""
        dialogue_matches = re.findall(r'"[^"]*"', content)
        dialogue_chars = sum(len(match) for match in dialogue_matches)
        total_chars = len(content)

        return dialogue_chars / max(1, total_chars)


class SceneAnalyzer:
    """
    Analyze scene quality and characteristics

    Features:
    - Tension analysis
    - Pacing evaluation
    - Purpose validation
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def analyze_scene(
        self,
        scene: Scene
    ) -> Dict[str, Any]:
        """
        Analyze scene quality

        Args:
            scene: Scene to analyze

        Returns:
            Analysis results
        """
        analysis = {}

        # Tension analysis
        analysis["tension_level"] = await self._analyze_tension(scene.content)

        # Pacing analysis
        analysis["pacing"] = await self._analyze_pacing(scene)

        # Purpose validation
        analysis["purpose_fulfilled"] = await self._validate_purpose(scene)

        # Dialogue quality
        analysis["dialogue_quality"] = await self._analyze_dialogue(scene.content)

        return analysis

    async def _analyze_tension(self, content: str) -> float:
        """Analyze tension level (0-1)"""
        tension_indicators = [
            "suddenly", "urgent", "danger", "threatened", "raced",
            "struggled", "desperate", "terrified", "exploded"
        ]

        content_lower = content.lower()
        score = sum(1 for ind in tension_indicators if ind in content_lower)

        # Normalize
        return min(1.0, score / 5.0)

    async def _analyze_pacing(self, scene: Scene) -> ScenePacing:
        """Analyze scene pacing"""
        words_per_sentence = scene.word_count / max(1, scene.paragraph_count)

        if words_per_sentence < 10:
            return ScenePacing.VERY_FAST
        elif words_per_sentence < 15:
            return ScenePacing.FAST
        elif words_per_sentence < 20:
            return ScenePacing.MODERATE
        elif words_per_sentence < 25:
            return ScenePacing.SLOW
        else:
            return ScenePacing.VERY_SLOW

    async def _validate_purpose(self, scene: Scene) -> bool:
        """Check if scene fulfills its purpose"""
        # Simplified: check if scene has clear goal/conflict/outcome
        return bool(scene.scene_goal and scene.scene_conflict)

    async def _analyze_dialogue(self, content: str) -> float:
        """Analyze dialogue quality (0-1)"""
        # Check for natural dialogue patterns
        dialogue_matches = re.findall(r'"[^"]*"', content)

        if not dialogue_matches:
            return 0.5  # No dialogue

        # Check for variety
        unique_starts = set()
        for dialogue in dialogue_matches:
            if len(dialogue) > 3:
                unique_starts.add(dialogue[:3].lower())

        variety_score = len(unique_starts) / max(1, len(dialogue_matches))
        return min(1.0, variety_score * 2)


class SceneTransitionManager:
    """
    Manage scene transitions

    Features:
    - Transition detection
    - Smoothness analysis
    - Transition suggestions
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def detect_transition(
        self,
        from_scene: Scene,
        to_scene: Scene
    ) -> SceneTransition:
        """
        Detect and analyze transition

        Args:
            from_scene: Source scene
            to_scene: Destination scene

        Returns:
            Transition analysis
        """
        transition = SceneTransition(
            transition_id=f"trans_{from_scene.scene_id}_{to_scene.scene_id}",
            from_scene_id=from_scene.scene_id,
            to_scene_id=to_scene.scene_id,
            transition_type="cut",
            description="Scene transition"
        )

        # Check for changes
        transition.time_jump = from_scene.time_of_day != to_scene.time_of_day
        transition.location_change = from_scene.location != to_scene.location
        transition.pov_change = (from_scene.point_of_view_character !=
                                to_scene.point_of_view_character)

        # Analyze smoothness
        transition.smoothness = await self._calculate_smoothness(from_scene, to_scene)
        transition.clarity = await self._calculate_clarity(from_scene, to_scene)

        return transition

    async def _calculate_smoothness(
        self,
        from_scene: Scene,
        to_scene: Scene
    ) -> float:
        """Calculate transition smoothness (0-1)"""
        # If multiple changes, less smooth
        changes = 0
        if from_scene.location != to_scene.location:
            changes += 1
        if from_scene.time_of_day != to_scene.time_of_day:
            changes += 1
        if from_scene.point_of_view_character != to_scene.point_of_view_character:
            changes += 1

        # More changes = less smooth (unless handled well)
        return max(0.0, 1.0 - (changes * 0.2))

    async def _calculate_clarity(
        self,
        from_scene: Scene,
        to_scene: Scene
    ) -> float:
        """Calculate transition clarity (0-1)"""
        # Simplified: check if destination scene establishes location/POV quickly
        if to_scene.location and to_scene.point_of_view_character:
            return 0.9
        elif to_scene.location or to_scene.point_of_view_character:
            return 0.6
        else:
            return 0.3


class SceneTemplateLibrary:
    """
    Library of scene templates

    Features:
    - Pre-built scene templates
    - Genre-specific templates
    - Beat-by-beat structure
    """

    def __init__(self, db: AsyncSession):
        self.db = db
        self.templates = self._initialize_templates()

    def _initialize_templates(self) -> Dict[str, SceneTemplate]:
        """Initialize built-in templates"""
        templates = {}

        # Action scene template
        templates["action_scene"] = SceneTemplate(
            template_id="action_scene",
            name="Action Scene",
            scene_type=SceneType.ACTION,
            primary_purpose=ScenePurpose.ADVANCE_PLOT,
            description="High-energy conflict or confrontation",
            typical_beats=[
                "Setup: Establish stakes",
                "Inciting incident: Conflict begins",
                "Rising action: Escalation",
                "Climax: Peak moment",
                "Falling action: Immediate aftermath"
            ],
            typical_length="800-1500 words",
            essential_elements=[
                "Clear objective",
                "Obstacles to overcome",
                "Physical or emotional risk",
                "Active protagonist"
            ],
            optional_elements=[
                "Environmental hazards",
                "Allies or enemies",
                "Revelations or twists"
            ]
        )

        # Dialogue scene template
        templates["dialogue_scene"] = SceneTemplate(
            template_id="dialogue_scene",
            name="Dialogue Scene",
            scene_type=SceneType.DIALOGUE,
            primary_purpose=ScenePurpose.CHARACTER_DEVELOPMENT,
            description="Character conversation revealing personality/plot",
            typical_beats=[
                "Opening: Establish context",
                "Exchange: Information or conflict",
                "Escalation: Tension rises",
                "Climax: Key revelation or decision",
                "Resolution: New understanding"
            ],
            typical_length="600-1200 words",
            essential_elements=[
                "Distinct character voices",
                "Clear purpose for conversation",
                "Subtext and conflict",
                "Character goals"
            ],
            optional_elements=[
                "Action beats",
                "Internal thoughts",
                "Setting details"
            ]
        )

        # Revelation scene template
        templates["revelation_scene"] = SceneTemplate(
            template_id="revelation_scene",
            name="Revelation Scene",
            scene_type=SceneType.REVELATION,
            primary_purpose=ScenePurpose.REVEAL_INFORMATION,
            description="Major information reveal to characters/reader",
            typical_beats=[
                "Setup: Normal situation",
                "Hint: Something unusual",
                "Discovery: Information revealed",
                "Reaction: Character response",
                "Impact: Consequences established"
            ],
            typical_length="500-1000 words",
            essential_elements=[
                "Significant information",
                "Emotional impact",
                "Clear delivery",
                "Character reactions"
            ],
            optional_elements=[
                "Misdirection",
                "Partial reveal",
                "Delayed reaction"
            ]
        )

        return templates

    async def get_template(
        self,
        template_id: str
    ) -> Optional[SceneTemplate]:
        """Get scene template by ID"""
        return self.templates.get(template_id)

    async def list_templates(
        self,
        scene_type: Optional[SceneType] = None
    ) -> List[SceneTemplate]:
        """List available templates"""
        templates = list(self.templates.values())

        if scene_type:
            templates = [t for t in templates if t.scene_type == scene_type]

        return templates


class SceneQualityValidator:
    """
    Validate scene quality

    Features:
    - Purpose checking
    - Pacing validation
    - Consistency verification
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def validate_scene(
        self,
        scene: Scene,
        chapter_context: str
    ) -> Tuple[float, List[str]]:
        """
        Validate scene quality

        Args:
            scene: Scene to validate
            chapter_context: Surrounding chapter content

        Returns:
            (quality_score, issues)
        """
        issues = []

        # Check length
        if scene.word_count < 200:
            issues.append("Scene too short (< 200 words)")
        elif scene.word_count > 3000:
            issues.append("Scene too long (> 3000 words)")

        # Check purpose
        if not scene.scene_goal:
            issues.append("No clear scene goal")

        if not scene.scene_conflict:
            issues.append("No scene conflict identified")

        # Check characters
        if not scene.present_characters:
            issues.append("No characters in scene")

        # Calculate quality score
        quality = 1.0 - (len(issues) / 10.0)
        quality = max(0.0, quality)

        return quality, issues


class SceneManager:
    """
    Main scene management system

    Features:
    - Scene creation and management
    - Quality analysis
    - Template application
    """

    def __init__(self, db: AsyncSession):
        self.db = db
        self.detector = SceneDetector(db)
        self.analyzer = SceneAnalyzer(db)
        self.transition_manager = SceneTransitionManager(db)
        self.template_library = SceneTemplateLibrary(db)
        self.validator = SceneQualityValidator(db)

    async def create_scene(
        self,
        novel_id: int,
        chapter_id: int,
        scene_number: int,
        content: str
    ) -> Scene:
        """Create new scene"""
        scene = Scene(
            scene_id=f"scene_{novel_id}_{chapter_id}_{scene_number}",
            novel_id=novel_id,
            chapter_id=chapter_id,
            scene_number=scene_number,
            content=content,
            word_count=len(content.split())
        )

        # Auto-detect type
        scene_type, confidence = await self.detector.classify_scene_type(content)
        scene.scene_type = scene_type

        return scene

    async def analyze_chapter_scenes(
        self,
        chapter_id: int,
        scenes: List[Scene]
    ) -> SceneAnalysis:
        """Analyze all scenes in chapter"""
        analysis = SceneAnalysis(scene_id=f"analysis_chapter_{chapter_id}")
        analysis.total_scenes = len(scenes)

        # Analyze each scene
        tension_levels = []
        pacing_profiles = []

        for scene in scenes:
            # Count types
            analysis.scene_types[scene.scene_type] = \
                analysis.scene_types.get(scene.scene_type, 0) + 1

            analysis.scene_purposes[scene.primary_purpose] = \
                analysis.scene_purposes.get(scene.primary_purpose, 0) + 1

            # Collect metrics
            tension_levels.append(scene.tension_level)
            pacing_profiles.append(scene.pacing)

            # Check for issues
            if scene.tension_level < 0.3:
                analysis.low_tension_scenes.append(scene.scene_id)

            if scene.word_count < 200:
                analysis.rushed_scenes.append(scene.scene_id)

            if scene.word_count > 3000:
                analysis.overlong_scenes.append(scene.scene_id)

        # Calculate averages
        if tension_levels:
            analysis.average_tension = sum(tension_levels) / len(tension_levels)
            analysis.tension_variance = max(tension_levels) - min(tension_levels)

        analysis.pacing_profile = pacing_profiles

        return analysis

    async def generate_scene_suggestions(
        self,
        scene: Scene,
        analysis: Dict[str, Any]
    ) -> List[SceneSuggestion]:
        """Generate AI-powered scene improvement suggestions"""
        suggestions = []

        # Pacing suggestions
        if analysis.get("pacing") in [ScenePacing.VERY_FAST, ScenePacing.VERY_SLOW]:
            suggestions.append(SceneSuggestion(
                suggestion_id=f"pace_{scene.scene_id}",
                scene_id=scene.scene_id,
                suggestion_type="pacing",
                description="Consider adjusting scene pacing",
                priority="medium",
                suggested_action="Add/remove detail to moderate pacing",
                reasoning=["Extreme pacing can disengage readers"],
                expected_impact="Improved reader engagement"
            ))

        # Tension suggestions
        if scene.tension_level < 0.4:
            suggestions.append(SceneSuggestion(
                suggestion_id=f"tension_{scene.scene_id}",
                scene_id=scene.scene_id,
                suggestion_type="tension",
                description="Increase scene tension",
                priority="high",
                suggested_action="Add conflict, stakes, or urgency",
                reasoning=["Low tension may reduce reader engagement"],
                expected_impact="More compelling scene"
            ))

        return suggestions

    async def apply_scene_template(
        self,
        scene: Scene,
        template_id: str,
        customization: Dict[str, str]
    ) -> List[str]:
        """Apply scene template"""
        template = await self.template_library.get_template(template_id)

        if not template:
            return []

        # Return template beats as guidance
        return template.typical_beats

    async def validate_scene_quality(
        self,
        scene: Scene,
        chapter_context: str
    ) -> Tuple[float, List[str]]:
        """Validate scene quality"""
        return await self.validator.validate_scene(scene, chapter_context)
