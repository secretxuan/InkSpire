"""Tests for Inspiration System"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from unittest.mock import AsyncMock
from app.services.inspiration_system import (
    Inspiration,
    InspirationCluster,
    IdeaConnection,
    CreativityPrompt,
    InspirationType,
    InspirationStatus,
    InspirationSystem
)


class TestInspirationType:
    def test_all_types(self):
        assert InspirationType.PLOT_IDEA == "plot_idea"
        assert InspirationType.CHARACTER_CONCEPT == "character_concept"
        assert InspirationType.DIALOGUE_SNIPPET == "dialogue_snippet"
        assert InspirationType.SCENE_DESCRIPTION == "scene_description"
        assert InspirationType.TWIST_IDEA == "twist_idea"
        assert InspirationType.TITLE_IDEA == "title_idea"
        assert InspirationType.THEME_CONCEPT == "theme_concept"
        assert InspirationType.WORLD_BUILDING == "world_building"
        assert InspirationType.RANDOM_THOUGHT == "random_thought"


class TestInspirationStatus:
    def test_all_statuses(self):
        assert InspirationStatus.CAPTURED == "captured"
        assert InspirationStatus.REVIEWED == "reviewed"
        assert InspirationStatus.DEVELOPING == "developing"
        assert InspirationStatus.INTEGRATED == "integrated"
        assert InspirationStatus.DISCARDED == "discarded"


class TestInspiration:
    def test_create_inspiration(self):
        inspiration = Inspiration(
            inspiration_id="insp_1",
            user_id="user_1",
            novel_id="novel_1",
            inspiration_type=InspirationType.PLOT_IDEA,
            title="Hero's betrayal",
            content="What if the mentor betrays the hero?",
            tags=["plot", "twist"],
            priority="high"
        )
        assert inspiration.inspiration_type == InspirationType.PLOT_IDEA
        assert inspiration.priority == "high"


class TestInspirationCluster:
    def test_create_cluster(self):
        cluster = InspirationCluster(
            cluster_id="cluster_1",
            novel_id="novel_1",
            name="Betrayal Arc Ideas",
            description="All ideas related to the betrayal storyline"
        )
        assert cluster.name == "Betrayal Arc Ideas"


class TestIdeaConnection:
    def test_create_connection(self):
        connection = IdeaConnection(
            connection_id="conn_1",
            inspiration_1_id="insp_1",
            inspiration_2_id="insp_2",
            relationship_type="builds_on",
            description="First idea leads to second"
        )
        assert connection.relationship_type == "builds_on"


class TestCreativityPrompt:
    def test_create_prompt(self):
        prompt = CreativityPrompt(
            prompt_id="prompt_1",
            prompt_type=InspirationType.PLOT_IDEA,
            question="What if the villain is the hero's future self?",
            difficulty="hard"
        )
        assert prompt.prompt_type == InspirationType.PLOT_IDEA
        assert prompt.difficulty == "hard"


@pytest.mark.asyncio
async def test_capture_inspiration():
    system = InspirationSystem(AsyncMock())
    inspiration = await system.capture_inspiration(
        "user_1",
        "novel_1",
        "The hero discovers they have a secret sibling",
        InspirationType.PLOT_IDEA,
        "Secret Sibling"
    )
    assert inspiration.inspiration_type == InspirationType.PLOT_IDEA
    assert inspiration.title == "Secret Sibling"


@pytest.mark.asyncio
async def test_capture_voice_inspiration():
    system = InspirationSystem(AsyncMock())
    inspiration, transcription = await system.capture_voice_inspiration("user_1", "novel_1", "audio_data")
    assert inspiration.inspiration_type == InspirationType.RANDOM_THOUGHT
    assert isinstance(transcription, str)


@pytest.mark.asyncio
async def test_organize_inspirations():
    system = InspirationSystem(AsyncMock())
    clusters = await system.organize_inspirations("novel_1")
    assert isinstance(clusters, list)


@pytest.mark.asyncio
async def test_find_connections():
    system = InspirationSystem(AsyncMock())
    connections = await system.find_connections("insp_1")
    assert isinstance(connections, list)


@pytest.mark.asyncio
async def test_suggest_integration():
    system = InspirationSystem(AsyncMock())
    suggestions = await system.suggest_integration("insp_1")
    assert isinstance(suggestions, list)


@pytest.mark.asyncio
async def test_develop_inspiration():
    system = InspirationSystem(AsyncMock())
    inspiration = await system.develop_inspiration("insp_1", ["Expand on this", "Add dialogue"])
    assert inspiration.inspiration_id == "insp_1"


@pytest.mark.asyncio
async def test_mark_integrated():
    system = InspirationSystem(AsyncMock())
    result = await system.mark_integrated("insp_1", 5)
    assert result is True


@pytest.mark.asyncio
async def test_get_inspiration_by_tag():
    system = InspirationSystem(AsyncMock())
    inspirations = await system.get_inspiration_by_tag("novel_1", "plot")
    assert isinstance(inspirations, list)


@pytest.mark.asyncio
async def test_search_inspirations():
    system = InspirationSystem(AsyncMock())
    results = await system.search_inspirations("novel_1", "betrayal")
    assert isinstance(results, list)


@pytest.mark.asyncio
async def test_generate_creativity_prompts():
    system = InspirationSystem(AsyncMock())
    prompts = await system.generate_creativity_prompts("novel_1", InspirationType.CHARACTER_CONCEPT)
    assert isinstance(prompts, list)


@pytest.mark.asyncio
async def test_combine_inspirations():
    system = InspirationSystem(AsyncMock())
    combined = await system.combine_inspirations(["insp_1", "insp_2", "insp_3"])
    assert combined.inspiration_id.startswith("insp_")


@pytest.mark.asyncio
async def test_export_inspirations():
    system = InspirationSystem(AsyncMock())
    exported = await system.export_inspirations("novel_1", "markdown")
    assert isinstance(exported, str)


@pytest.mark.asyncio
async def test_get_abandoned_inspirations():
    system = InspirationSystem(AsyncMock())
    abandoned = await system.get_abandoned_inspirations("novel_1", 30)
    assert isinstance(abandoned, list)


@pytest.mark.asyncio
async def test_prioritize_inspirations():
    system = InspirationSystem(AsyncMock())
    prioritized = await system.prioritize_inspirations("novel_1")
    assert isinstance(prioritized, list)


@pytest.mark.asyncio
async def test_create_mind_map():
    system = InspirationSystem(AsyncMock())
    mind_map = await system.create_mind_map("novel_1")
    assert "nodes" in mind_map
    assert "edges" in mind_map


@pytest.mark.asyncio
async def test_track_inspiration_evolution():
    system = InspirationSystem(AsyncMock())
    evolution = await system.track_inspiration_evolution("insp_1")
    assert isinstance(evolution, list)


@pytest.mark.asyncio
async def test_suggest_next_steps():
    system = InspirationSystem(AsyncMock())
    steps = await system.suggest_next_steps("insp_1")
    assert isinstance(steps, list)


@pytest.mark.asyncio
async def test_random_inspiration_prompt():
    system = InspirationSystem(AsyncMock())
    prompt = await system.random_inspiration_prompt("novel_1")
    assert prompt.prompt_type == InspirationType.PLOT_IDEA
    assert isinstance(prompt.question, str)
