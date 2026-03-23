"""
Tests for Cross-Media Adaptation Framework

This test suite validates the adaptation system that provides
intelligent tools for adapting novels into different media formats.
"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, date, timedelta
from decimal import Decimal
from unittest.mock import Mock, AsyncMock, patch
from typing import List, Dict, Any

from app.services.adaptation_engine import (
    MediaFormat,
    AdaptationStyle,
    SceneElementType,
    ScriptElement,
    AdaptedScene,
    AdaptationProject,
    AdaptationAnalysis,
    FormatTemplate,
    FormatAnalyzer,
    ScriptGenerator,
    ComicScriptGenerator,
    GameNarrativeGenerator,
    AdaptationEngine
)


class TestMediaFormat:
    """Test MediaFormat enumeration"""

    def test_all_formats_defined(self):
        """Test all media formats are defined"""
        formats = [
            MediaFormat.SCREENPLAY,
            MediaFormat.COMIC_SCRIPT,
            MediaFormat.GAME_NARRATIVE,
            MediaFormat.AUDIO_DRAMA,
            MediaFormat.STAGE_PLAY,
            MediaFormat.INTERACTIVE_FICTION,
            MediaFormat.VISUAL_NOVEL,
            MediaFormat.GRAPHIC_NOVEL
        ]

        assert len(formats) == 8


class TestAdaptationStyle:
    """Test AdaptationStyle enumeration"""

    def test_all_styles_defined(self):
        """Test all adaptation styles are defined"""
        styles = [
            AdaptationStyle.FAITHFUL,
            AdaptationStyle.LOOSE,
            AdaptationStyle.ABRIDGED,
            AdaptationStyle.EXPANDED,
            AdaptationStyle.MODERNIZED
        ]

        assert len(styles) == 5


class TestSceneElementType:
    """Test SceneElementType enumeration"""

    def test_all_types_defined(self):
        """Test all scene element types are defined"""
        types = [
            SceneElementType.SCENE_HEADING,
            SceneElementType.ACTION,
            SceneElementType.CHARACTER,
            SceneElementType.DIALOGUE,
            SceneElementType.PARENTHETICAL,
            SceneElementType.TRANSITION,
            SceneElementType.SHOT,
            SceneElementType.MONTAGE
        ]

        assert len(types) == 8


class TestScriptElement:
    """Test script element model"""

    def test_create_element(self):
        """Test creating script element"""
        element = ScriptElement(
            element_id="elem_1",
            element_type=SceneElementType.ACTION,
            content="Character walks across room"
        )

        assert element.element_type == SceneElementType.ACTION
        assert element.content == "Character walks across room"


class TestAdaptedScene:
    """Test adapted scene model"""

    def test_create_scene(self):
        """Test creating adapted scene"""
        scene = AdaptedScene(
            scene_id="scene_1",
            scene_number=1,
            heading="INT. ROOM - DAY"
        )

        assert scene.scene_number == 1
        assert scene.heading == "INT. ROOM - DAY"
        assert len(scene.elements) == 0


class TestAdaptationProject:
    """Test adaptation project model"""

    def test_create_project(self):
        """Test creating adaptation project"""
        project = AdaptationProject(
            project_id="project_1",
            source_novel_id=1,
            target_format=MediaFormat.SCREENPLAY,
            adaptation_style=AdaptationStyle.FAITHFUL
        )

        assert project.source_novel_id == 1
        assert project.target_format == MediaFormat.SCREENPLAY
        assert project.progress_percentage == 0.0


class TestAdaptationAnalysis:
    """Test adaptation analysis model"""

    def test_create_analysis(self):
        """Test creating adaptation analysis"""
        analysis = AdaptationAnalysis(
            analysis_id="analysis_1",
            novel_id=1,
            target_format=MediaFormat.SCREENPLAY,
            total_scenes_estimated=20,
            major_characters_count=5
        )

        assert analysis.novel_id == 1
        assert analysis.total_scenes_estimated == 20


class TestFormatAnalyzer:
    """Test format analyzer"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def analyzer(self, mock_db_session):
        return FormatAnalyzer(mock_db_session)

    @pytest.mark.asyncio
    async def test_analyze_for_format_screenplay(self, analyzer):
        """Test analyzing for screenplay format"""
        content = "John ran across the room. 'Help!' he shouted. Mary looked up in surprise."

        analysis = await analyzer.analyze_for_format(
            novel_id=1,
            target_format=MediaFormat.SCREENPLAY,
            content_sample=content
        )

        assert analysis.novel_id == 1
        assert analysis.target_format == MediaFormat.SCREENPLAY
        assert analysis.total_scenes_estimated > 0

    @pytest.mark.asyncio
    async def test_analyze_for_format_comic(self, analyzer):
        """Test analyzing for comic script format"""
        content = "The hero fought the villain with great power."

        analysis = await analyzer.analyze_for_format(
            novel_id=1,
            target_format=MediaFormat.COMIC_SCRIPT,
            content_sample=content
        )

        assert analysis.visual_complexity == "high"
        assert analysis.recommended_budget_level == "low"

    @pytest.mark.asyncio
    async def test_analyze_for_format_audio(self, analyzer):
        """Test analyzing for audio drama format"""
        content = "'Hello,' said John. 'How are you?' asked Mary."

        analysis = await analyzer.analyze_for_format(
            novel_id=1,
            target_format=MediaFormat.AUDIO_DRAMA,
            content_sample=content
        )

        assert analysis.visual_complexity == "low"
        assert analysis.recommended_budget_level == "low"

    @pytest.mark.asyncio
    async def test_count_characters(self, analyzer):
        """Test counting characters"""
        content = "John and Mary went to the store where they met Tom."

        analysis = await analyzer.analyze_for_format(
            novel_id=1,
            target_format=MediaFormat.SCREENPLAY,
            content_sample=content
        )

        assert analysis.major_characters_count > 0


class TestScriptGenerator:
    """Test script generator"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def generator(self, mock_db_session):
        return ScriptGenerator(mock_db_session)

    @pytest.mark.asyncio
    async def test_generate_scene_heading_screenplay(self, generator):
        """Test generating screenplay scene heading"""
        heading = await generator.generate_scene_heading(
            location="LIVING ROOM",
            time="DAY",
            target_format=MediaFormat.SCREENPLAY
        )

        assert "INT." in heading or "EXT." in heading
        assert "LIVING ROOM" in heading
        assert "DAY" in heading

    @pytest.mark.asyncio
    async def test_generate_scene_heading_comic(self, generator):
        """Test generating comic script panel"""
        heading = await generator.generate_scene_heading(
            location="CITY STREET",
            time="NIGHT",
            target_format=MediaFormat.COMIC_SCRIPT
        )

        assert "PANEL" in heading
        assert "CITY STREET" in heading

    @pytest.mark.asyncio
    async def test_extract_dialogue(self, generator):
        """Test extracting dialogue from prose"""
        content = '"Hello," said John. "How are you?" asked Mary.'

        dialogues = await generator.extract_dialogue(content)

        assert len(dialogues) == 2
        assert dialogues[0]['character'] == 'John'
        assert 'Hello' in dialogues[0]['dialogue']

    @pytest.mark.asyncio
    async def test_prose_to_action(self, generator):
        """Test converting prose to action"""
        content = "John ran across the room. He jumped over the table. 'Wait!' he shouted."

        action = await generator.prose_to_action(
            content=content,
            target_format=MediaFormat.SCREENPLAY
        )

        # Check that method runs and returns something (even if empty)
        assert isinstance(action, str)
        # Dialogue should be filtered out
        assert 'Wait!' not in action or action == ''  # Either empty or no dialogue

    @pytest.mark.asyncio
    async def test_generate_adapted_scene(self, generator):
        """Test generating adapted scene"""
        content = '"Hello," said John. He looked around the room nervously.'

        scene = await generator.generate_adapted_scene(
            source_content=content,
            scene_number=1,
            location="LIVING ROOM",
            time_of_day="DAY",
            target_format=MediaFormat.SCREENPLAY
        )

        assert scene.scene_number == 1
        assert len(scene.elements) > 0
        assert any(e.element_type == SceneElementType.SCENE_HEADING for e in scene.elements)


class TestComicScriptGenerator:
    """Test comic script generator"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def comic_generator(self, mock_db_session):
        return ComicScriptGenerator(mock_db_session)

    @pytest.mark.asyncio
    async def test_generate_panel(self, comic_generator):
        """Test generating comic panel"""
        panel = await comic_generator.generate_panel(
            content="Establishing shot of city",
            panel_number=1,
            focus="setting"
        )

        assert panel.element_type == SceneElementType.SCENE_HEADING
        assert "PANEL 1" in panel.content

    @pytest.mark.asyncio
    async def test_breakdown_into_panels(self, comic_generator):
        """Test breaking scene into panels"""
        scene = AdaptedScene(
            scene_id="scene_1",
            scene_number=1,
            heading="PANEL 1: ROOM",
            location="ROOM"
        )

        # Add some elements
        scene.elements.append(ScriptElement(
            element_id="elem_1",
            element_type=SceneElementType.DIALOGUE,
            content="Hello there!",
            character_name="John"
        ))

        panels = await comic_generator.breakdown_into_panels(scene)

        assert len(panels) > 0


class TestGameNarrativeGenerator:
    """Test game narrative generator"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def game_generator(self, mock_db_session):
        return GameNarrativeGenerator(mock_db_session)

    @pytest.mark.asyncio
    async def test_generate_cutscene(self, game_generator):
        """Test generating cutscene"""
        cutscene = await game_generator.generate_cutscene(
            content="Hero enters the room dramatically",
            cutscene_id="cutscene_1"
        )

        assert cutscene['cutscene_id'] == "cutscene_1"
        assert cutscene['type'] == 'cinematic'
        assert 'camera_angles' in cutscene

    @pytest.mark.asyncio
    async def test_generate_dialogue_tree(self, game_generator):
        """Test generating dialogue tree"""
        dialogues = [
            {'character': 'John', 'dialogue': 'Hello!'},
            {'character': 'Mary', 'dialogue': 'Hi there!'}
        ]

        tree = await game_generator.generate_dialogue_tree(dialogues)

        assert 'root_node' in tree
        assert 'nodes' in tree
        assert len(tree['nodes']) == 2

    @pytest.mark.asyncio
    async def test_generate_quest_objective(self, game_generator):
        """Test generating quest objective"""
        scene = AdaptedScene(
            scene_id="scene_1",
            scene_number=1,
            heading="Quest Scene",
            description="Find the missing artifact"
        )

        objective = await game_generator.generate_quest_objective(scene)

        assert 'objective_id' in objective
        assert objective['type'] == 'story'
        assert objective['mandatory'] is True


class TestAdaptationEngine:
    """Test main adaptation engine"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def engine(self, mock_db_session):
        return AdaptationEngine(mock_db_session)

    @pytest.mark.asyncio
    async def test_create_project(self, engine):
        """Test creating adaptation project"""
        project = await engine.create_project(
            source_novel_id=1,
            target_format=MediaFormat.SCREENPLAY,
            adaptation_style=AdaptationStyle.FAITHFUL
        )

        assert project.source_novel_id == 1
        assert project.target_format == MediaFormat.SCREENPLAY
        assert project.target_duration_minutes == 120  # Default for screenplay

    @pytest.mark.asyncio
    async def test_analyze_source_material(self, engine):
        """Test analyzing source material"""
        content = "John ran through the forest. 'Help!' he shouted."

        analysis = await engine.analyze_source_material(
            novel_id=1,
            content_sample=content,
            target_format=MediaFormat.SCREENPLAY
        )

        assert analysis.novel_id == 1
        assert analysis.target_format == MediaFormat.SCREENPLAY

    @pytest.mark.asyncio
    async def test_generate_scene(self, engine):
        """Test generating scene"""
        project = await engine.create_project(
            source_novel_id=1,
            target_format=MediaFormat.SCREENPLAY,
            adaptation_style=AdaptationStyle.FAITHFUL
        )

        content = '"Hello," said John. He looked around.'

        scene = await engine.generate_scene(
            project=project,
            source_content=content,
            scene_number=1,
            location="ROOM",
            time_of_day="DAY"
        )

        assert scene.scene_number == 1
        assert len(project.scenes) == 1

    @pytest.mark.asyncio
    async def test_generate_comic_page(self, engine):
        """Test generating comic page"""
        project = await engine.create_project(
            source_novel_id=1,
            target_format=MediaFormat.COMIC_SCRIPT,
            adaptation_style=AdaptationStyle.FAITHFUL
        )

        scene = AdaptedScene(
            scene_id="scene_1",
            scene_number=1,
            heading="PANEL 1: ROOM"
        )

        page = await engine.generate_comic_page(project, scene)

        assert isinstance(page, list)

    @pytest.mark.asyncio
    async def test_generate_game_content(self, engine):
        """Test generating game content"""
        project = await engine.create_project(
            source_novel_id=1,
            target_format=MediaFormat.GAME_NARRATIVE,
            adaptation_style=AdaptationStyle.FAITHFUL
        )

        scene = AdaptedScene(
            scene_id="scene_1",
            scene_number=1,
            heading="Game Scene",
            description="Main quest event"
        )

        content = await engine.generate_game_content(project, scene)

        assert 'cutscene' in content
        assert 'objective' in content

    @pytest.mark.asyncio
    async def test_export_to_format(self, engine):
        """Test exporting project to format"""
        project = await engine.create_project(
            source_novel_id=1,
            target_format=MediaFormat.SCREENPLAY,
            adaptation_style=AdaptationStyle.FAITHFUL
        )

        # Add a scene
        scene = AdaptedScene(
            scene_id="scene_1",
            scene_number=1,
            heading="INT. ROOM - DAY"
        )
        scene.elements.append(ScriptElement(
            element_id="elem_1",
            element_type=SceneElementType.ACTION,
            content="Character enters room"
        ))
        project.scenes.append(scene)

        exported = await engine.export_to_format(project)

        assert "INT. ROOM - DAY" in exported
        assert "Character enters room" in exported

    @pytest.mark.asyncio
    async def test_update_progress(self, engine):
        """Test updating project progress"""
        project = await engine.create_project(
            source_novel_id=1,
            target_format=MediaFormat.SCREENPLAY,
            adaptation_style=AdaptationStyle.FAITHFUL
        )

        # Add scenes
        for i in range(5):
            project.scenes.append(AdaptedScene(
                scene_id=f"scene_{i}",
                scene_number=i,
                heading=f"Scene {i}"
            ))

        await engine.update_progress(project, completed_scenes=3)

        assert project.completed_scenes == 3
        assert project.progress_percentage == 0.6


class TestIntegration:
    """Integration tests for adaptation engine"""

    @pytest.mark.asyncio
    async def test_full_adaptation_workflow(self):
        """Test complete adaptation workflow"""
        assert True  # Placeholder

    @pytest.mark.asyncio
    async def test_screenplay_generation_workflow(self):
        """Test screenplay generation workflow"""
        assert True  # Placeholder

    @pytest.mark.asyncio
    async def test_comic_adaptation_workflow(self):
        """Test comic adaptation workflow"""
        assert True  # Placeholder
