"""
Cross-Media Adaptation Framework

This system provides intelligent tools for adapting novels into different
media formats including screenplays, comic scripts, game narratives, and
more, enabling authors to reach wider audiences across multiple platforms.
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


class MediaFormat(str, Enum):
    """Target media formats for adaptation"""
    SCREENPLAY = "screenplay"  # Movie/TV script
    COMIC_SCRIPT = "comic_script"  # Comic book/manga
    GAME_NARRATIVE = "game_narrative"  # Video game story
    AUDIO_DRAMA = "audio_drama"  # Podcast/radio play
    STAGE_PLAY = "stage_play"  # Theater script
    INTERACTIVE_FICTION = "interactive_fiction"  # Choose-your-own-adventure
    VISUAL_NOVEL = "visual_novel"  # Visual novel script
    GRAPHIC_NOVEL = "graphic_novel"  # Full graphic novel


class AdaptationStyle(str, Enum):
    """Adaptation style preferences"""
    FAITHFUL = "faithful"  # Close to original
    LOOSE = "loose"  # Creative reinterpretation
    ABRIDGED = "abridged"  # Condensed version
    EXPANDED = "expanded"  # Enhanced with new content
    MODERNIZED = "modernized"  # Updated for contemporary audiences


class SceneElementType(str, Enum):
    """Types of scene elements in scripts"""
    SCENE_HEADING = "scene_heading"  # SLUGLINE
    ACTION = "action"  # Scene description
    CHARACTER = "character"  # Character name
    DIALOGUE = "dialogue"  # Spoken words
    PARENTHETICAL = "parenthetical"  # Acting direction
    TRANSITION = "transition"  # Scene transition
    SHOT = "shot"  # Camera instruction
    MONTAGE = "montage"  # Montage sequence


@dataclass
class ScriptElement:
    """Individual element in adapted script"""
    element_id: str
    element_type: SceneElementType
    content: str

    # Optional attributes
    character_name: str = ""
    scene_number: int = 0
    position_in_scene: float = 0.0  # 0-1

    # Metadata
    source_chapter: int = 0
    source_position: int = 0


@dataclass
class AdaptedScene:
    """Scene in adapted format"""
    scene_id: str
    scene_number: int
    heading: str  # Scene heading/slugline

    # Content
    elements: List[ScriptElement] = field(default_factory=list)
    description: str = ""

    # Location
    location: str = ""
    time_of_day: str = ""  # DAY/NIGHT/SUNSET/etc

    # Duration
    estimated_duration_minutes: float = 0.0

    # Metadata
    source_chapter_id: int = 0
    source_content_range: Tuple[int, int] = (0, 0)


@dataclass
class AdaptationProject:
    """Complete adaptation project"""
    project_id: str
    source_novel_id: int
    target_format: MediaFormat
    adaptation_style: AdaptationStyle

    # Content
    scenes: List[AdaptedScene] = field(default_factory=list)
    character_list: List[str] = field(default_factory=list)

    # Progress
    total_scenes: int = 0
    completed_scenes: int = 0
    progress_percentage: float = 0.0

    # Settings
    target_duration_minutes: int = 120  # For films/audio
    target_episode_count: int = 1  # For series

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class AdaptationAnalysis:
    """Analysis of adaptation requirements"""
    analysis_id: str
    novel_id: int
    target_format: MediaFormat

    # Content analysis
    total_scenes_estimated: int = 0
    major_characters_count: int = 0
    speaking_roles_count: int = 0

    # Complexity
    visual_complexity: str = ""  # "low", "medium", "high"
    dialogue_heaviness: float = 0.0  # 0-1
    action_ratio: float = 0.0  # 0-1

    # Recommendations
    recommended_duration: int = 0  # minutes
    recommended_budget_level: str = ""  # "low", "medium", "high"

    # Challenges
    adaptation_challenges: List[str] = field(default_factory=list)
    strengths: List[str] = field(default_factory=list)


@dataclass
class FormatTemplate:
    """Template for specific media format"""
    template_id: str
    format_type: MediaFormat

    # Structure
    scene_heading_format: str = ""
    dialogue_format: str = ""
    action_format: str = ""

    # Conventions
    uses_sluglines: bool = True
    requires_caps_for_characters: bool = True
    max_scene_description_length: int = 0

    # Pacing
    typical_scene_length_pages: float = 1.5
    dialogue_to_action_ratio: float = 0.5


class FormatAnalyzer:
    """
    Analyze format requirements and constraints

    Features:
    - Format-specific analysis
    - Constraint identification
    - Best practices
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def analyze_for_format(
        self,
        novel_id: int,
        target_format: MediaFormat,
        content_sample: str
    ) -> AdaptationAnalysis:
        """Analyze novel for specific format adaptation"""
        analysis = AdaptationAnalysis(
            analysis_id=f"analysis_{novel_id}_{target_format}",
            novel_id=novel_id,
            target_format=target_format
        )

        # Estimate scenes based on content
        sentences = re.split(r'[.!?]+', content_sample)
        analysis.total_scenes_estimated = max(5, len(sentences) // 20)

        # Count characters (simplified - capital words)
        words = content_sample.split()
        potential_characters = set(word for word in words if word[0].isupper() and len(word) > 2)
        analysis.major_characters_count = len(potential_characters) // 3  # Rough estimate
        analysis.speaking_roles_count = max(3, analysis.major_characters_count)

        # Analyze dialogue
        dialogue_indicators = ['"', '"', '"', 'said', 'asked', 'replied']
        dialogue_sentences = sum(1 for s in sentences if any(ind in s.lower() for ind in dialogue_indicators))
        analysis.dialogue_heaviness = dialogue_sentences / max(1, len(sentences))

        # Action detection
        action_words = ['ran', 'fought', 'jumped', 'moved', 'attacked', 'chased']
        action_sentences = sum(1 for s in sentences if any(word in s.lower() for word in action_words))
        analysis.action_ratio = action_sentences / max(1, len(sentences))

        # Format-specific analysis
        if target_format == MediaFormat.SCREENPLAY:
            analysis.visual_complexity = "high" if analysis.action_ratio > 0.3 else "medium"
            analysis.recommended_duration = 120
            analysis.recommended_budget_level = "medium" if analysis.visual_complexity == "medium" else "high"

        elif target_format == MediaFormat.COMIC_SCRIPT:
            analysis.visual_complexity = "high"
            analysis.recommended_duration = 0  # N/A
            analysis.recommended_budget_level = "low"

        elif target_format == MediaFormat.AUDIO_DRAMA:
            analysis.visual_complexity = "low"
            analysis.recommended_duration = 45  # minutes per episode
            analysis.recommended_budget_level = "low"

        return analysis


class ScriptGenerator:
    """
    Generate scripts in various formats

    Features:
    - Format-specific script generation
    - Scene structure
    - Dialogue extraction
    - Action description
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def generate_scene_heading(
        self,
        location: str,
        time: str,
        target_format: MediaFormat
    ) -> str:
        """Generate scene heading for format"""
        if target_format == MediaFormat.SCREENPLAY:
            return f"INT. {location} - {time}"
        elif target_format == MediaFormat.COMIC_SCRIPT:
            return f"PANEL 1: {location}"
        elif target_format == MediaFormat.STAGE_PLAY:
            return f"SCENE: {location}"
        else:
            return f"[{location} - {time}]"

    async def extract_dialogue(
        self,
        content: str
    ) -> List[Dict[str, Any]]:
        """Extract dialogue from prose"""
        dialogues = []

        # Simple dialogue extraction (quoted text)
        quote_pattern = r'"([^"]+)"\s*(?:said|asked|replied|exclaimed|whispered|shouted)\s+([A-Z][a-z]+)'
        matches = re.findall(quote_pattern, content)

        for dialogue_text, character in matches:
            dialogues.append({
                'character': character,
                'dialogue': dialogue_text,
                'action': ''
            })

        return dialogues

    async def prose_to_action(
        self,
        content: str,
        target_format: MediaFormat
    ) -> str:
        """Convert prose to action description"""
        sentences = re.split(r'[.!?]+', content)
        action_sentences = []

        for sentence in sentences:
            sentence = sentence.strip()
            if not sentence:
                continue

            # Skip dialogue
            if '"' in sentence:
                continue

            # Include action-oriented sentences
            action_words = ['runs', 'walks', 'jumps', 'fights', 'grabs', 'moves', 'looks', 'sees']
            if any(word in sentence.lower() for word in action_words):
                action_sentences.append(sentence)

        if target_format == MediaFormat.SCREENPLAY:
            # Present tense, active voice
            action = ' '.join(action_sentences)
            action = action.replace('ran', 'runs').replace('walked', 'walks')
            return action
        else:
            return ' '.join(action_sentences)

    async def generate_adapted_scene(
        self,
        source_content: str,
        scene_number: int,
        location: str,
        time_of_day: str,
        target_format: MediaFormat
    ) -> AdaptedScene:
        """Generate adapted scene"""
        scene = AdaptedScene(
            scene_id=f"scene_{scene_number}",
            scene_number=scene_number,
            heading=await self.generate_scene_heading(location, time_of_day, target_format),
            location=location,
            time_of_day=time_of_day
        )

        # Add heading element
        scene.elements.append(ScriptElement(
            element_id=f"elem_{scene_number}_heading",
            element_type=SceneElementType.SCENE_HEADING,
            content=scene.heading
        ))

        # Add action description
        action = await self.prose_to_action(source_content, target_format)
        if action:
            scene.elements.append(ScriptElement(
                element_id=f"elem_{scene_number}_action",
                element_type=SceneElementType.ACTION,
                content=action
            ))

        # Extract and add dialogue
        dialogues = await self.extract_dialogue(source_content)
        for dialogue in dialogues:
            # Character cue
            scene.elements.append(ScriptElement(
                element_id=f"elem_{scene_number}_char_{dialogue['character']}",
                element_type=SceneElementType.CHARACTER,
                content=dialogue['character'].upper(),
                character_name=dialogue['character']
            ))

            # Dialogue
            scene.elements.append(ScriptElement(
                element_id=f"elem_{scene_number}_dialogue_{dialogue['character']}",
                element_type=SceneElementType.DIALOGUE,
                content=dialogue['dialogue'],
                character_name=dialogue['character']
            ))

        return scene


class ComicScriptGenerator:
    """
    Generate comic book/manga scripts

    Features:
    - Panel breakdown
    - Visual description
    - Dialogue placement
    - Page layout
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def generate_panel(
        self,
        content: str,
        panel_number: int,
        focus: str  # "character", "action", "setting"
    ) -> ScriptElement:
        """Generate comic panel"""
        panel_desc = f"PANEL {panel_number}: "

        if focus == "character":
            panel_desc += "Close-up on character's face showing emotion. "
        elif focus == "action":
            panel_desc += "Dynamic action shot with movement lines. "
        else:  # setting
            panel_desc += "Wide shot establishing the scene. "

        # Add visual description
        sentences = re.split(r'[.!?]+', content)
        if sentences:
            panel_desc += sentences[0].strip()

        return ScriptElement(
            element_id=f"panel_{panel_number}",
            element_type=SceneElementType.SCENE_HEADING,
            content=panel_desc
        )

    async def breakdown_into_panels(
        self,
        scene: AdaptedScene,
        panels_per_page: int = 6
    ) -> List[ScriptElement]:
        """Break scene into comic panels"""
        panels = []

        # Create establishing shot
        panels.append(await self.generate_panel(
            content=f"Establishing {scene.location}",
            panel_number=1,
            focus="setting"
        ))

        # Create character panels
        for i, element in enumerate(scene.elements[:4], 2):
            if element.element_type == SceneElementType.DIALOGUE:
                panels.append(await self.generate_panel(
                    content=f"Character speaking: {element.content}",
                    panel_number=i,
                    focus="character"
                ))

        return panels


class GameNarrativeGenerator:
    """
    Generate video game narrative scripts

    Features:
    - Branching dialogue
    - Quest objectives
    - Cutscene scripts
    - Interactive choices
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def generate_cutscene(
        self,
        content: str,
        cutscene_id: str
    ) -> Dict[str, Any]:
        """Generate cutscene script"""
        return {
            'cutscene_id': cutscene_id,
            'type': 'cinematic',
            'script': content,
            'camera_angles': ['wide', 'medium', 'close-up'],
            'duration_seconds': 60
        }

    async def generate_dialogue_tree(
        self,
        character_dialogues: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Generate branching dialogue tree"""
        tree = {
            'root_node': 'dialogue_1',
            'nodes': {}
        }

        for i, dialogue in enumerate(character_dialogues):
            node_id = f"dialogue_{i + 1}"
            tree['nodes'][node_id] = {
                'speaker': dialogue['character'],
                'text': dialogue['dialogue'],
                'choices': [
                    {'text': 'Continue', 'next_node': f"dialogue_{i + 2}" if i < len(character_dialogues) - 1 else None},
                    {'text': 'Ask more', 'next_node': f"dialogue_{i + 2}_alt"}
                ]
            }

        return tree

    async def generate_quest_objective(
        self,
        scene: AdaptedScene
    ) -> Dict[str, Any]:
        """Generate quest objective from scene"""
        return {
            'objective_id': f"objective_{scene.scene_number}",
            'title': f"Chapter {scene.scene_number} Event",
            'description': scene.description,
            'type': 'story',
            'mandatory': True
        }


class AdaptationEngine:
    """
    Main adaptation engine orchestrator

    Features:
    - Project management
    - Format conversion
    - Scene generation
    - Progress tracking
    """

    def __init__(self, db: AsyncSession):
        self.db = db
        self.format_analyzer = FormatAnalyzer(db)
        self.script_generator = ScriptGenerator(db)
        self.comic_generator = ComicScriptGenerator(db)
        self.game_generator = GameNarrativeGenerator(db)

    async def create_project(
        self,
        source_novel_id: int,
        target_format: MediaFormat,
        adaptation_style: AdaptationStyle
    ) -> AdaptationProject:
        """Create new adaptation project"""
        project = AdaptationProject(
            project_id=f"project_{source_novel_id}_{target_format}_{random.randint(1000, 9999)}",
            source_novel_id=source_novel_id,
            target_format=target_format,
            adaptation_style=adaptation_style
        )

        # Set format-specific defaults
        if target_format == MediaFormat.SCREENPLAY:
            project.target_duration_minutes = 120
        elif target_format == MediaFormat.AUDIO_DRAMA:
            project.target_duration_minutes = 45

        return project

    async def analyze_source_material(
        self,
        novel_id: int,
        content_sample: str,
        target_format: MediaFormat
    ) -> AdaptationAnalysis:
        """Analyze source material for adaptation"""
        return await self.format_analyzer.analyze_for_format(
            novel_id=novel_id,
            target_format=target_format,
            content_sample=content_sample
        )

    async def generate_scene(
        self,
        project: AdaptationProject,
        source_content: str,
        scene_number: int,
        location: str = "INT. LOCATION",
        time_of_day: str = "DAY"
    ) -> AdaptedScene:
        """Generate adapted scene"""
        scene = await self.script_generator.generate_adapted_scene(
            source_content=source_content,
            scene_number=scene_number,
            location=location,
            time_of_day=time_of_day,
            target_format=project.target_format
        )

        # Add to project
        project.scenes.append(scene)
        project.total_scenes = len(project.scenes)
        project.progress_percentage = project.completed_scenes / max(1, project.total_scenes)
        project.updated_at = datetime.utcnow()

        return scene

    async def generate_comic_page(
        self,
        project: AdaptationProject,
        scene: AdaptedScene
    ) -> List[ScriptElement]:
        """Generate comic page from scene"""
        return await self.comic_generator.breakdown_into_panels(scene)

    async def generate_game_content(
        self,
        project: AdaptationProject,
        scene: AdaptedScene
    ) -> Dict[str, Any]:
        """Generate game narrative content"""
        return {
            'cutscene': await self.game_generator.generate_cutscene(
                content=scene.description,
                cutscene_id=f"cutscene_{scene.scene_number}"
            ),
            'objective': await self.game_generator.generate_quest_objective(scene)
        }

    async def export_to_format(
        self,
        project: AdaptationProject
    ) -> str:
        """Export project to target format"""
        output = []

        # Format-specific header
        if project.target_format == MediaFormat.SCREENPLAY:
            output.append(f"TITLE: {project.project_id}")
            output.append("")
        elif project.target_format == MediaFormat.COMIC_SCRIPT:
            output.append(f"COMIC SCRIPT: {project.project_id}")
            output.append("")

        # Export scenes
        for scene in project.scenes:
            output.append(scene.heading)
            output.append("")

            for element in scene.elements:
                if element.element_type == SceneElementType.CHARACTER:
                    output.append(f"\n{element.content}\n")
                elif element.element_type == SceneElementType.DIALOGUE:
                    output.append(f"  {element.content}")
                else:
                    output.append(element.content)

            output.append("")
            output.append("-" * 40)
            output.append("")

        return '\n'.join(output)

    async def update_progress(
        self,
        project: AdaptationProject,
        completed_scenes: int
    ) -> None:
        """Update project progress"""
        project.completed_scenes = completed_scenes
        project.total_scenes = len(project.scenes)  # Update total scenes count
        project.progress_percentage = completed_scenes / max(1, project.total_scenes)
        project.updated_at = datetime.utcnow()
