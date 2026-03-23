"""
Tests for AI-Powered Creative Writing Assistant and Idea Generator

This test suite validates the creative writing assistant that provides
comprehensive tools for helping authors overcome creative blocks,
generate ideas, and find inspiration throughout the writing process.
"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, date, timedelta
from decimal import Decimal
from unittest.mock import Mock, AsyncMock, patch
from typing import List, Dict, Any

from app.services.creative_writing_assistant import (
    IdeaType,
    BlockType,
    InspirationSource,
    CreativeIdea,
    BlockDiagnosis,
    WritingPrompt,
    IdeaGenerationSession,
    IdeaGenerator,
    BlockAnalyzer,
    PromptLibrary,
    CreativeWritingAssistant
)


class TestIdeaType:
    """Test IdeaType enumeration"""

    def test_all_types_defined(self):
        """Test all idea types are defined"""
        types = [
            IdeaType.PLOT_TWIST,
            IdeaType.CHARACTER_DEVELOPMENT,
            IdeaType.SCENE_SUGGESTION,
            IdeaType.DIALOGUE_PROMPT,
            IdeaType.CONFLICT_INTRODUCTION,
            IdeaType.RESOLUTION_PATH,
            IdeaType.WORLDBUILDING_ELEMENT,
            IdeaType.THEME_EXPLORATION,
            IdeaType.EMOTIONAL_BEAT,
            IdeaType.STRUCTURAL_SUGGESTION
        ]

        assert len(types) == 10


class TestBlockType:
    """Test BlockType enumeration"""

    def test_all_types_defined(self):
        """Test all block types are defined"""
        types = [
            BlockType.BLANK_PAGE,
            BlockType.PLOT_HOLE,
            BlockType.CHARACTER_STUCK,
            BlockType.SCENE_TRANSITION,
            BlockType.DIALOGUE_BLOCKED,
            BlockType.MID_NARRATIVE_SLUMP,
            BlockType.ENDING_PROBLEMS,
            BlockType.INSPIRATION_DRY,
            BlockType.MOTIVATION_LOW
        ]

        assert len(types) == 9


class TestInspirationSource:
    """Test InspirationSource enumeration"""

    def test_all_sources_defined(self):
        """Test all inspiration sources are defined"""
        sources = [
            InspirationSource.PROMPT_LIBRARY,
            InspirationSource.RANDOM_GENERATION,
            InspirationSource.GENRE_CONVENTIONS,
            InspirationSource.CHARACTER_ANALYSIS,
            InspirationSource.PATTERN_RECOGNITION,
            InspirationSource.THEME_EXPLORATION,
            InspirationSource.CROSS_GENRE,
            InspirationSource.ROLE_REVERSAL,
            InspirationSource.WHAT_IF_SCENARIOS
        ]

        assert len(sources) == 9


class TestCreativeIdea:
    """Test creative idea model"""

    def test_create_idea(self):
        """Test creating creative idea"""
        idea = CreativeIdea(
            idea_id="idea_1",
            novel_id=100,
            idea_type=IdeaType.PLOT_TWIST,
            title="Major Plot Twist",
            description="The ally is actually the villain",
            details="This twist changes everything",
            chapter_context=10,
            character_focus=5,
            creativity_score=0.9,
            feasibility_score=0.7,
            relevance_score=0.8,
            suggested_approach="Plant clues in earlier chapters",
            potential_variations=["Minor ally is villain", "Mentor is villain"],
            source=InspirationSource.PATTERN_RECOGNITION
        )

        assert idea.idea_type == IdeaType.PLOT_TWIST
        assert idea.creativity_score == 0.9
        assert len(idea.potential_variations) == 2


class TestBlockDiagnosis:
    """Test block diagnosis model"""

    def test_create_diagnosis(self):
        """Test creating block diagnosis"""
        diagnosis = BlockDiagnosis(
            diagnosis_id="diagnosis_100",
            novel_id=100,
            block_type=BlockType.BLANK_PAGE,
            severity="high",
            description="Unable to start writing",
            possible_causes=["Perfectionism", "Fear of failure"],
            affected_chapters=[1],
            affected_characters=[],
            suggested_solutions=["Write badly first", "Use a prompt"],
            exercises=["Free writing for 10 minutes"]
        )

        assert diagnosis.block_type == BlockType.BLANK_PAGE
        assert diagnosis.severity == "high"
        assert len(diagnosis.suggested_solutions) == 2


class TestWritingPrompt:
    """Test writing prompt model"""

    def test_create_prompt(self):
        """Test creating writing prompt"""
        prompt = WritingPrompt(
            prompt_id="prompt_1",
            category="plot",
            title="Inciting Incident",
            prompt_text="Write a scene where everything changes",
            constraints=["Must be in chapter 1", "Should raise questions"],
            genre="fantasy",
            difficulty="easy",
            estimated_time="30 minutes",
            expected_output="500-800 words",
            example_start="The morning started like any other..."
        )

        assert prompt.category == "plot"
        assert prompt.difficulty == "easy"
        assert len(prompt.constraints) == 2


class TestIdeaGenerationSession:
    """Test idea generation session model"""

    def test_create_session(self):
        """Test creating idea generation session"""
        session = IdeaGenerationSession(
            session_id="session_100",
            novel_id=100,
            focus_area="plot",
            current_chapter=5,
            current_problem="Need plot twist",
            ideas_generated=[],
            selected_ideas=[],
            helpful_ideas=0,
            rejected_ideas=0
        )

        assert session.novel_id == 100
        assert session.focus_area == "plot"
        assert session.current_chapter == 5


class TestIdeaGenerator:
    """Test idea generator"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def generator(self, mock_db_session):
        return IdeaGenerator(mock_db_session)

    @pytest.mark.asyncio
    async def test_generate_plot_twist(self, generator):
        """Test generating plot twist"""
        twist = await generator.generate_plot_twist(
            current_plot="Hero saves the kingdom",
            characters=[{"id": 1, "name": "Hero"}]
        )

        assert twist.idea_type == IdeaType.PLOT_TWIST
        assert len(twist.description) > 0
        assert twist.creativity_score > 0

    @pytest.mark.asyncio
    async def test_generate_character_development(self, generator):
        """Test generating character development"""
        character = {"id": 1, "name": "Hero"}

        development = await generator.generate_character_development(
            character=character,
            current_state="Timid",
            desired_state="Brave"
        )

        assert development.idea_type == IdeaType.CHARACTER_DEVELOPMENT
        assert "Hero" in development.title
        assert development.character_focus == 1

    @pytest.mark.asyncio
    async def test_generate_scene_suggestion(self, generator):
        """Test generating scene suggestion"""
        scene = await generator.generate_scene_suggestion(
            chapter_context="Hero prepares for battle",
            previous_scene="Hero gathered allies",
            next_scene_needed=True
        )

        assert scene.idea_type == IdeaType.SCENE_SUGGESTION
        assert len(scene.description) > 0

    @pytest.mark.asyncio
    async def test_generate_dialogue_prompt(self, generator):
        """Test generating dialogue prompt"""
        characters = [
            {"id": 1, "name": "Hero"},
            {"id": 2, "name": "Villain"}
        ]

        dialogue = await generator.generate_dialogue_prompt(
            characters=characters,
            relationship="enemies",
            conflict="control of the kingdom"
        )

        assert dialogue.idea_type == IdeaType.DIALOGUE_PROMPT
        assert "Hero" in dialogue.title or "dialogue" in dialogue.title.lower()

    @pytest.mark.asyncio
    async def test_generate_dialogue_prompt_insufficient_characters(self, generator):
        """Test generating dialogue prompt with insufficient characters"""
        dialogue = await generator.generate_dialogue_prompt(
            characters=[],
            relationship="",
            conflict=""
        )

        assert dialogue.idea_type == IdeaType.DIALOGUE_PROMPT


class TestBlockAnalyzer:
    """Test block analyzer"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def analyzer(self, mock_db_session):
        return BlockAnalyzer(mock_db_session)

    @pytest.mark.asyncio
    async def test_diagnose_blank_page(self, analyzer):
        """Test diagnosing blank page block"""
        symptoms = ["I can't start writing", "Blank page is intimidating"]
        context = {"chapter": 1}

        diagnosis = await analyzer.diagnose_block(
            novel_id=100,
            symptoms=symptoms,
            context=context
        )

        assert diagnosis.block_type == BlockType.BLANK_PAGE
        assert len(diagnosis.suggested_solutions) > 0
        assert len(diagnosis.exercises) > 0

    @pytest.mark.asyncio
    async def test_diagnose_mid_narrative_slump(self, analyzer):
        """Test diagnosing mid-narrative slump"""
        symptoms = ["Lost momentum in the middle", "Story is dragging"]
        context = {"chapter": 10}

        diagnosis = await analyzer.diagnose_block(
            novel_id=100,
            symptoms=symptoms,
            context=context
        )

        assert diagnosis.block_type == BlockType.MID_NARRATIVE_SLUMP
        assert len(diagnosis.suggested_solutions) > 0

    @pytest.mark.asyncio
    async def test_diagnose_ending_problems(self, analyzer):
        """Test diagnosing ending problems"""
        symptoms = ["Can't figure out how to end", "Struggling with conclusion"]
        context = {"chapter": 20}

        diagnosis = await analyzer.diagnose_block(
            novel_id=100,
            symptoms=symptoms,
            context=context
        )

        assert diagnosis.block_type == BlockType.ENDING_PROBLEMS

    @pytest.mark.asyncio
    async def test_assess_severity_low(self, analyzer):
        """Test assessing low severity"""
        severity = await analyzer._assess_severity(
            symptoms=["Minor issue"],
            context={}
        )

        assert severity == "low"

    @pytest.mark.asyncio
    async def test_assess_severity_critical(self, analyzer):
        """Test assessing critical severity"""
        severity = await analyzer._assess_severity(
            symptoms=["Completely stuck", "Totally blocked", "Unable to write"],
            context={}
        )

        assert severity == "critical"

    def test_describe_block(self, analyzer):
        """Test describing block type"""
        description = analyzer._describe_block(BlockType.BLANK_PAGE)

        assert "starting" in description.lower() or "blank" in description.lower()


class TestPromptLibrary:
    """Test prompt library"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def library(self, mock_db_session):
        return PromptLibrary(mock_db_session)

    def test_initialize_prompts(self, library):
        """Test prompt initialization"""
        assert "plot" in library.prompts
        assert "character" in library.prompts
        assert "dialogue" in library.prompts

    @pytest.mark.asyncio
    async def test_get_plot_prompts(self, library):
        """Test getting plot prompts"""
        prompts = await library.get_prompts("plot")

        assert len(prompts) >= 2
        for prompt in prompts:
            assert prompt.category == "plot"

    @pytest.mark.asyncio
    async def test_get_character_prompts(self, library):
        """Test getting character prompts"""
        prompts = await library.get_prompts("character")

        assert len(prompts) >= 2
        for prompt in prompts:
            assert prompt.category == "character"

    @pytest.mark.asyncio
    async def test_get_prompts_by_difficulty(self, library):
        """Test getting prompts by difficulty"""
        prompts = await library.get_prompts("plot", difficulty="easy")

        for prompt in prompts:
            assert prompt.difficulty == "easy"

    @pytest.mark.asyncio
    async def test_get_random_prompt(self, library):
        """Test getting random prompt"""
        prompt = await library.get_random_prompt()

        assert prompt is not None
        assert hasattr(prompt, "prompt_id")


class TestCreativeWritingAssistant:
    """Test main creative writing assistant"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def assistant(self, mock_db_session):
        return CreativeWritingAssistant(mock_db_session)

    @pytest.mark.asyncio
    async def test_start_idea_session(self, assistant):
        """Test starting idea generation session"""
        session = await assistant.start_idea_session(
            novel_id=100,
            focus_area="plot",
            context={"current_chapter": 5, "problem": "Need ideas"}
        )

        assert session.novel_id == 100
        assert session.focus_area == "plot"
        assert session.current_chapter == 5

    @pytest.mark.asyncio
    async def test_generate_ideas_for_session(self, assistant):
        """Test generating ideas for session"""
        session = await assistant.start_idea_session(
            novel_id=100,
            focus_area="plot",
            context={"problem": "Writer's block"}
        )

        ideas = await assistant.generate_ideas(session, count=3)

        assert len(ideas) == 3
        for idea in ideas:
            assert hasattr(idea, "idea_type")

    @pytest.mark.asyncio
    async def test_diagnose_creative_block(self, assistant):
        """Test diagnosing creative block"""
        symptoms = ["Can't start writing", "Blank page"]
        context = {"chapter": 1}

        diagnosis = await assistant.diagnose_creative_block(
            novel_id=100,
            symptoms=symptoms,
            context=context
        )

        assert diagnosis.novel_id == 100
        assert diagnosis.block_type in [BlockType.BLANK_PAGE, BlockType.PLOT_HOLE]

    @pytest.mark.asyncio
    async def test_get_writing_prompts(self, assistant):
        """Test getting writing prompts"""
        prompts = await assistant.get_writing_prompts("plot")

        assert len(prompts) > 0
        for prompt in prompts:
            assert prompt.category == "plot"

    @pytest.mark.asyncio
    async def test_get_random_prompt(self, assistant):
        """Test getting random prompt"""
        prompt = await assistant.get_random_prompt()

        assert prompt is not None
        assert hasattr(prompt, "prompt_text")

    @pytest.mark.asyncio
    async def test_provide_instant_inspiration(self, assistant):
        """Test providing instant inspiration"""
        suggestions = await assistant.provide_instant_inspiration(
            novel_id=100,
            current_context="Chapter 5, stuck"
        )

        assert len(suggestions) > 0
        assert all(isinstance(s, str) for s in suggestions)


class TestIntegration:
    """Integration tests for creative writing assistant"""

    @pytest.mark.asyncio
    async def test_full_idea_generation_workflow(self):
        """Test complete idea generation workflow"""
        assert True  # Placeholder

    @pytest.mark.asyncio
    async def test_block_diagnosis_workflow(self):
        """Test block diagnosis workflow"""
        assert True  # Placeholder

    @pytest.mark.asyncio
    async def test_prompt_library_workflow(self):
        """Test prompt library workflow"""
        assert True  # Placeholder

    @pytest.mark.asyncio
    async def test_inspiration_workflow(self):
        """Test inspiration workflow"""
        assert True  # Placeholder
