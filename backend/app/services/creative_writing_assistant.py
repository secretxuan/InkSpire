"""
AI-Powered Creative Writing Assistant and Idea Generator

This system provides comprehensive tools for helping authors overcome
creative blocks, generate ideas, and find inspiration throughout
the writing process.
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


class IdeaType(str, Enum):
    """Types of creative ideas"""
    PLOT_TWIST = "plot_twist"  # Unexpected plot development
    CHARACTER_DEVELOPMENT = "character_development"  # Character growth idea
    SCENE_SUGGESTION = "scene_suggestion"  # Scene to write
    DIALOGUE_PROMPT = "dialogue_prompt"  # Conversation idea
    CONFLICT_INTRODUCTION = "conflict_introduction"  # New conflict
    RESOLUTION_PATH = "resolution_path"  # How to resolve plot
    WORLDBUILDING_ELEMENT = "worldbuilding_element"  # Setting/lore idea
    THEME_EXPLORATION = "theme_exploration"  # Thematic development
    EMOTIONAL_BEAT = "emotional_beat"  # Emotional moment
    STRUCTURAL_SUGGESTION = "structural_suggestion"  # Structure change


class BlockType(str, Enum):
    """Types of creative blocks"""
    BLANK_PAGE = "blank_page"  # Don't know where to start
    PLOT_HOLE = "plot_hole"  # Story problem
    CHARACTER_STUCK = "character_stuck"  # Character not progressing
    SCENE_TRANSITION = "scene_transition"  # Can't connect scenes
    DIALOGUE_BLOCKED = "dialogue_blocked"  # Don't know what characters say
    MID_NARRATIVE_SLUMP = "mid_narrative_slump"  # Lost momentum
    ENDING_PROBLEMS = "ending_problems"  # Can't finish story
    INSPIRATION_DRY = "inspiration_dry"  # No new ideas
    MOTIVATION_LOW = "motivation_low"  # Not feeling inspired


class InspirationSource(str, Enum):
    """Sources of inspiration"""
    PROMPT_LIBRARY = "prompt_library"  # Pre-built prompts
    RANDOM_GENERATION = "random_generation"  # Random combinations
    GENRE_CONVENTIONS = "genre_conventions"  # Genre-specific ideas
    CHARACTER_ANALYSIS = "character_analysis"  # Character-based ideas
    PATTERN_RECOGNITION = "pattern_recognition"  # Story patterns
    THEME_EXPLORATION = "theme_exploration"  # Thematic ideas
    CROSS_GENRE = "cross_genre"  # Mix genres
    ROLE_REVERSAL = "role_reversal"  # Reverse expectations
    WHAT_IF_SCENARIOS = "what_if_scenarios"  # Alternative paths


@dataclass
class CreativeIdea:
    """Generated creative idea"""
    idea_id: str
    novel_id: int
    idea_type: IdeaType

    # Content
    title: str = ""
    description: str = ""
    details: str = ""

    # Context
    chapter_context: int = 0  # Chapter this idea relates to
    character_focus: int = 0  # Character this idea relates to

    # Quality
    creativity_score: float = 0.5  # 0-1
    feasibility_score: float = 0.5  # 0-1
    relevance_score: float = 0.5  # 0-1

    # Implementation
    suggested_approach: str = ""
    potential_variations: List[str] = field(default_factory=list)

    # Metadata
    source: InspirationSource = InspirationSource.RANDOM_GENERATION
    generated_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class BlockDiagnosis:
    """Diagnosis of creative block"""
    diagnosis_id: str
    novel_id: int
    block_type: BlockType

    # Analysis
    severity: str = "medium"  # "low", "medium", "high", "critical"
    description: str = ""
    possible_causes: List[str] = field(default_factory=list)

    # Context
    affected_chapters: List[int] = field(default_factory=list)
    affected_characters: List[int] = field(default_factory=list)

    # Solutions
    suggested_solutions: List[str] = field(default_factory=list)
    exercises: List[str] = field(default_factory=list)

    # Metadata
    diagnosed_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class WritingPrompt:
    """Writing prompt for inspiration"""
    prompt_id: str
    category: str

    # Content
    title: str = ""
    prompt_text: str = ""
    constraints: List[str] = field(default_factory=list)

    # Context
    genre: str = ""
    difficulty: str = "medium"  # "easy", "medium", "hard", "expert"

    # Usage
    estimated_time: str = ""  # "15-30 minutes"
    expected_output: str = ""  # "500-1000 words"

    # Examples
    example_start: str = ""


@dataclass
class IdeaGenerationSession:
    """Idea generation session"""
    session_id: str
    novel_id: int

    # Context
    focus_area: str = ""  # "plot", "character", "scene", etc.
    current_chapter: int = 0
    current_problem: str = ""

    # Generated ideas
    ideas_generated: List[CreativeIdea] = field(default_factory=list)
    selected_ideas: List[str] = field(default_factory=list)

    # Feedback
    helpful_ideas: int = 0
    rejected_ideas: int = 0

    # Metadata
    started_at: datetime = field(default_factory=datetime.utcnow)
    completed_at: Optional[datetime] = None


class IdeaGenerator:
    """
    Generate creative ideas

    Features:
    - Plot twist generation
    - Character development ideas
    - Scene suggestions
    - Dialogue prompts
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def generate_plot_twist(
        self,
        current_plot: str,
        characters: List[Dict[str, Any]]
    ) -> CreativeIdea:
        """
        Generate plot twist idea

        Args:
            current_plot: Current plot summary
            characters: List of characters

        Returns:
            Plot twist idea
        """
        # Twist patterns
        twist_patterns = [
            "The ally is actually working for the enemy",
            "The supposed victim is the mastermind",
            "The protagonist's goal is based on false information",
            "A minor character holds the key to everything",
            "The antagonist has a noble motivation",
            "The protagonist must choose between two goods",
            "The true enemy is within the protagonist's circle",
            "The prophecy was misinterpreted"
        ]

        # Select a twist
        import random
        selected_twist = random.choice(twist_patterns)

        idea = CreativeIdea(
            idea_id=f"twist_{random.randint(1000, 9999)}",
            novel_id=0,
            idea_type=IdeaType.PLOT_TWIST,
            title="Plot Twist Suggestion",
            description=selected_twist,
            details=f"Consider this twist for your story: {selected_twist}",
            creativity_score=0.8,
            feasibility_score=0.7,
            source=InspirationSource.PATTERN_RECOGNITION
        )

        return idea

    async def generate_character_development(
        self,
        character: Dict[str, Any],
        current_state: str,
        desired_state: str
    ) -> CreativeIdea:
        """
        Generate character development idea

        Args:
            character: Character data
            current_state: Where character is now
            desired_state: Where character should be

        Returns:
            Character development idea
        """
        char_name = character.get("name", "Character")

        development_patterns = [
            f"{char_name} must face their greatest fear to grow",
            f"{char_name} loses everything and must rebuild",
            f"{char_name} discovers a hidden strength in crisis",
            f"{char_name} is forced to work with an enemy",
            f"{char_name} must make an impossible sacrifice",
            f"{char_name}'s beliefs are fundamentally challenged",
            f"{char_name} takes on a mentorship role",
            f"{char_name} confronts their past mistakes"
        ]

        import random
        selected_development = random.choice(development_patterns)

        idea = CreativeIdea(
            idea_id=f"chardev_{random.randint(1000, 9999)}",
            novel_id=0,
            idea_type=IdeaType.CHARACTER_DEVELOPMENT,
            title=f"Character Development for {char_name}",
            description=selected_development,
            details=f"Move {char_name} from '{current_state}' to '{desired_state}' through: {selected_development}",
            character_focus=character.get("id", 0),
            creativity_score=0.7,
            feasibility_score=0.8,
            source=InspirationSource.CHARACTER_ANALYSIS
        )

        return idea

    async def generate_scene_suggestion(
        self,
        chapter_context: str,
        previous_scene: str,
        next_scene_needed: bool
    ) -> CreativeIdea:
        """
        Generate scene suggestion

        Args:
            chapter_context: Current chapter context
            previous_scene: What happened in previous scene
            next_scene_needed: Whether this is for the next scene

        Returns:
            Scene suggestion
        """
        scene_patterns = [
            "A quiet conversation that reveals crucial information",
            "An action sequence that raises the stakes",
            "A moment of reflection that shows character growth",
            "A confrontation that changes relationships",
            "A discovery that advances the plot",
            "A setback that creates new obstacles",
            "A triumph that rewards character effort",
            "A revelation that shifts the story direction"
        ]

        import random
        selected_scene = random.choice(scene_patterns)

        idea = CreativeIdea(
            idea_id=f"scene_{random.randint(1000, 9999)}",
            novel_id=0,
            idea_type=IdeaType.SCENE_SUGGESTION,
            title="Scene Suggestion",
            description=selected_scene,
            details=f"Consider writing a scene where: {selected_scene}",
            creativity_score=0.6,
            feasibility_score=0.9,
            source=InspirationSource.PROMPT_LIBRARY
        )

        return idea

    async def generate_dialogue_prompt(
        self,
        characters: List[Dict[str, Any]],
        relationship: str,
        conflict: str
    ) -> CreativeIdea:
        """
        Generate dialogue prompt

        Args:
            characters: Characters in conversation
            relationship: Their relationship
            conflict: Source of tension

        Returns:
            Dialogue prompt
        """
        if len(characters) >= 2:
            char1 = characters[0].get("name", "Character 1")
            char2 = characters[1].get("name", "Character 2")

            prompt = f"Write a dialogue between {char1} and {char2} where they discuss {conflict}, revealing the tension in their {relationship} relationship."

            idea = CreativeIdea(
                idea_id=f"dialogue_{random.randint(1000, 9999)}",
                novel_id=0,
                idea_type=IdeaType.DIALOGUE_PROMPT,
                title=f"Dialogue: {char1} & {char2}",
                description=prompt,
                details=f"Focus on subtext and what remains unsaid about {conflict}",
                creativity_score=0.7,
                feasibility_score=0.9,
                source=InspirationSource.CHARACTER_ANALYSIS
            )

            return idea

        # Fallback
        return CreativeIdea(
            idea_id="dialogue_fallback",
            novel_id=0,
            idea_type=IdeaType.DIALOGUE_PROMPT,
            title="Dialogue Prompt",
            description="Write a conversation that advances the plot while revealing character",
            source=InspirationSource.PROMPT_LIBRARY
        )


class BlockAnalyzer:
    """
    Analyze and diagnose creative blocks

    Features:
    - Block type identification
    - Severity assessment
    - Cause analysis
    - Solution recommendation
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def diagnose_block(
        self,
        novel_id: int,
        symptoms: List[str],
        context: Dict[str, Any]
    ) -> BlockDiagnosis:
        """
        Diagnose creative block

        Args:
            novel_id: Novel ID
            symptoms: List of symptoms
            context: Additional context

        Returns:
            Block diagnosis
        """
        # Identify block type
        block_type = await self._identify_block_type(symptoms, context)

        # Determine severity
        severity = await self._assess_severity(symptoms, context)

        # Identify causes
        causes = await self._identify_causes(block_type, context)

        # Generate solutions
        solutions = await self._generate_solutions(block_type, causes)

        diagnosis = BlockDiagnosis(
            diagnosis_id=f"diagnosis_{novel_id}",
            novel_id=novel_id,
            block_type=block_type,
            severity=severity,
            description=self._describe_block(block_type),
            possible_causes=causes,
            suggested_solutions=solutions,
            exercises=await self._suggest_exercises(block_type)
        )

        return diagnosis

    async def _identify_block_type(
        self,
        symptoms: List[str],
        context: Dict[str, Any]
    ) -> BlockType:
        """Identify type of creative block"""
        symptom_lower = " ".join(symptoms).lower()

        if "start" in symptom_lower or "beginning" in symptom_lower:
            return BlockType.BLANK_PAGE
        elif "stuck" in symptom_lower or "blocked" in symptom_lower:
            return BlockType.CHARACTER_STUCK
        elif "middle" in symptom_lower or "momentum" in symptom_lower:
            return BlockType.MID_NARRATIVE_SLUMP
        elif "end" in symptom_lower or "conclusion" in symptom_lower:
            return BlockType.ENDING_PROBLEMS
        elif "ideas" in symptom_lower or "inspiration" in symptom_lower:
            return BlockType.INSPIRATION_DRY
        else:
            return BlockType.PLOT_HOLE

    async def _assess_severity(
        self,
        symptoms: List[str],
        context: Dict[str, Any]
    ) -> str:
        """Assess block severity"""
        # Count severity indicators
        severe_indicators = ["completely", "totally", "unable", "stuck", "blocked"]
        symptom_text = " ".join(symptoms).lower()

        severe_count = sum(1 for ind in severe_indicators if ind in symptom_text)

        if severe_count >= 3:
            return "critical"
        elif severe_count >= 2:
            return "high"
        elif severe_count >= 1:
            return "medium"
        else:
            return "low"

    async def _identify_causes(
        self,
        block_type: BlockType,
        context: Dict[str, Any]
    ) -> List[str]:
        """Identify possible causes"""
        causes = []

        if block_type == BlockType.BLANK_PAGE:
            causes = [
                "Fear of starting imperfectly",
                "Too many options",
                "Lack of clear direction",
                "Perfectionism"
            ]
        elif block_type == BlockType.MID_NARRATIVE_SLUMP:
            causes = [
                "Lost track of main conflict",
                "Characters not driving plot",
                "Running out of ideas",
                "Story complexity overwhelming"
            ]
        elif block_type == BlockType.ENDING_PROBLEMS:
            causes = [
                "Too many plot threads to resolve",
                "Unclear character goals",
                "Fear of disappointing readers",
                "Haven't planned the ending"
            ]
        else:
            causes = [
                "Need fresh perspective",
                "Story has gone off track",
                "Characters not behaving consistently",
                "Plot holes creating confusion"
            ]

        return causes

    async def _generate_solutions(
        self,
        block_type: BlockType,
        causes: List[str]
    ) -> List[str]:
        """Generate solution suggestions"""
        solutions = []

        if block_type == BlockType.BLANK_PAGE:
            solutions = [
                "Start with dialogue - it's easier to hear characters speak",
                "Write the scene you're most excited about first",
                "Use a prompt from the library to get started",
                "Set a timer for 10 minutes and write without stopping"
            ]
        elif block_type == BlockType.MID_NARRATIVE_SLUMP:
            solutions = [
                "Reintroduce the main conflict",
                "Have a character make an unexpected choice",
                "Add a new complication or obstacle",
                "Skip to the next important scene and come back"
            ]
        elif block_type == BlockType.ENDING_PROBLEMS:
            solutions = [
                "List all unresolved plot threads",
                "Identify each character's ultimate goal",
                "Consider what themes you want to resolve",
                "Write multiple ending options and choose the best"
            ]
        else:
            solutions = [
                "Take a break and come back with fresh eyes",
                "Brainstorm with the idea generator",
                "Review your outline and original vision",
                "Ask for feedback from other writers"
            ]

        return solutions

    async def _suggest_exercises(
        self,
        block_type: BlockType
    ) -> List[str]:
        """Suggest writing exercises"""
        exercises = [
            "Write for 15 minutes without editing",
            "List 10 possible next plot developments",
            "Write from a minor character's perspective",
            "What's the worst thing that could happen now? Write it.",
            "Rewrite the last scene from a different POV"
        ]

        return exercises

    def _describe_block(self, block_type: BlockType) -> str:
        """Describe the block type"""
        descriptions = {
            BlockType.BLANK_PAGE: "Difficulty starting to write",
            BlockType.PLOT_HOLE: "Story inconsistency or problem",
            BlockType.CHARACTER_STUCK: "Character not progressing",
            BlockType.SCENE_TRANSITION: "Can't connect scenes effectively",
            BlockType.DIALOGUE_BLOCKED: "Don't know what characters should say",
            BlockType.MID_NARRATIVE_SLUMP: "Lost momentum in the middle",
            BlockType.ENDING_PROBLEMS: "Struggling to conclude the story",
            BlockType.INSPIRATION_DRY: "Running out of new ideas",
            BlockType.MOTIVATION_LOW: "Lacking motivation to write"
        }

        return descriptions.get(block_type, "Unknown block type")


class PromptLibrary:
    """
    Library of writing prompts

    Features:
    - Categorized prompts
    - Genre-specific prompts
    - Difficulty levels
    """

    def __init__(self, db: AsyncSession):
        self.db = db
        self.prompts = self._initialize_prompts()

    def _initialize_prompts(self) -> Dict[str, List[WritingPrompt]]:
        """Initialize built-in prompts"""
        prompts = defaultdict(list)

        # Plot development prompts
        prompts["plot"].extend([
            WritingPrompt(
                prompt_id="plot_1",
                category="plot",
                title="Inciting Incident",
                prompt_text="Write a scene where your protagonist's ordinary life is disrupted by an unexpected event.",
                constraints=["Must happen in the first chapter", "Should raise questions"],
                difficulty="easy",
                estimated_time="30 minutes",
                expected_output="500-1000 words"
            ),
            WritingPrompt(
                prompt_id="plot_2",
                category="plot",
                title="Rising Action",
                prompt_text="Write a scene where complications arise and the stakes are raised.",
                constraints=["Must advance the plot", "Should create tension"],
                difficulty="medium",
                estimated_time="45 minutes",
                expected_output="800-1200 words"
            )
        ])

        # Character prompts
        prompts["character"].extend([
            WritingPrompt(
                prompt_id="char_1",
                category="character",
                title="Character Interview",
                prompt_text="Interview your protagonist as if they were a real person. Ask them about their fears, dreams, and motivations.",
                constraints=["Use first-person POV", "Reveal inner thoughts"],
                difficulty="easy",
                estimated_time="30 minutes",
                expected_output="600-1000 words"
            ),
            WritingPrompt(
                prompt_id="char_2",
                category="character",
                title="Character Under Pressure",
                prompt_text="Place your character in a high-pressure situation where they must make an impossible choice.",
                constraints=["Must reveal character's true nature", "Show, don't tell"],
                difficulty="medium",
                estimated_time="45 minutes",
                expected_output="800-1200 words"
            )
        ])

        # Dialogue prompts
        prompts["dialogue"].extend([
            WritingPrompt(
                prompt_id="dialogue_1",
                category="dialogue",
                title="Subtext Conversation",
                prompt_text="Write a conversation where two characters discuss something mundane while actually talking about something else entirely.",
                constraints=["Focus on subtext", "Minimal dialogue tags"],
                difficulty="hard",
                estimated_time="45 minutes",
                expected_output="600-1000 words"
            )
        ])

        return dict(prompts)

    async def get_prompts(
        self,
        category: str,
        difficulty: Optional[str] = None
    ) -> List[WritingPrompt]:
        """Get prompts by category"""
        prompts = self.prompts.get(category, [])

        if difficulty:
            prompts = [p for p in prompts if p.difficulty == difficulty]

        return prompts

    async def get_random_prompt(self) -> WritingPrompt:
        """Get a random prompt"""
        import random
        all_prompts = []

        for category_prompts in self.prompts.values():
            all_prompts.extend(category_prompts)

        return random.choice(all_prompts)


class CreativeWritingAssistant:
    """
    Main creative writing assistant

    Features:
    - Idea generation
    - Block diagnosis
    - Prompt library
    - Inspiration management
    """

    def __init__(self, db: AsyncSession):
        self.db = db
        self.idea_generator = IdeaGenerator(db)
        self.block_analyzer = BlockAnalyzer(db)
        self.prompt_library = PromptLibrary(db)

    async def start_idea_session(
        self,
        novel_id: int,
        focus_area: str,
        context: Dict[str, Any]
    ) -> IdeaGenerationSession:
        """Start new idea generation session"""
        session = IdeaGenerationSession(
            session_id=f"session_{novel_id}_{datetime.utcnow().timestamp()}",
            novel_id=novel_id,
            focus_area=focus_area,
            current_chapter=context.get("current_chapter", 0),
            current_problem=context.get("problem", "")
        )

        return session

    async def generate_ideas(
        self,
        session: IdeaGenerationSession,
        count: int = 5
    ) -> List[CreativeIdea]:
        """Generate creative ideas for session"""
        ideas = []

        for _ in range(count):
            if session.focus_area == "plot":
                idea = await self.idea_generator.generate_plot_twist(
                    session.current_problem,
                    []
                )
            elif session.focus_area == "character":
                idea = await self.idea_generator.generate_character_development(
                    {},
                    "current state",
                    "desired state"
                )
            elif session.focus_area == "scene":
                idea = await self.idea_generator.generate_scene_suggestion(
                    session.current_problem,
                    "",
                    True
                )
            elif session.focus_area == "dialogue":
                idea = await self.idea_generator.generate_dialogue_prompt(
                    [],
                    "relationship",
                    "conflict"
                )
            else:
                # Generate random idea type
                import random
                idea = await self.idea_generator.generate_plot_twist(
                    session.current_problem,
                    []
                )

            ideas.append(idea)

        session.ideas_generated = ideas
        return ideas

    async def diagnose_creative_block(
        self,
        novel_id: int,
        symptoms: List[str],
        context: Dict[str, Any]
    ) -> BlockDiagnosis:
        """Diagnose creative block"""
        return await self.block_analyzer.diagnose_block(
            novel_id, symptoms, context
        )

    async def get_writing_prompts(
        self,
        category: str,
        difficulty: Optional[str] = None
    ) -> List[WritingPrompt]:
        """Get writing prompts"""
        return await self.prompt_library.get_prompts(category, difficulty)

    async def get_random_prompt(self) -> WritingPrompt:
        """Get random writing prompt"""
        return await self.prompt_library.get_random_prompt()

    async def provide_instant_inspiration(
        self,
        novel_id: int,
        current_context: str
    ) -> List[str]:
        """Provide instant inspiration suggestions"""
        suggestions = [
            "Skip to the next scene you're excited to write",
            "Write from a different character's perspective",
            "Introduce a new complication immediately",
            "Have a character reveal a secret",
            "Jump ahead in time and write a future scene",
            "Rewrite the last scene with opposite emotions",
            "Kill a darling - remove a scene you're attached to",
            "Write a scene that answers 'what if the opposite happened?'"
        ]

        return suggestions
