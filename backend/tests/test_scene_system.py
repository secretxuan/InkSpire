"""Tests for Scene Management System"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from unittest.mock import AsyncMock
from app.services.scene_system import (
    SceneType,
    Atmosphere,
    SensoryDetailType,
    Scene,
    SensoryDetail,
    SceneTransition,
    SceneAnalysis,
    Location,
    SceneTemplate,
    SceneManagementSystem
)


class TestSceneType:
    def test_all_types(self):
        assert SceneType.ACTION == "action"
        assert SceneType.DIALOGUE == "dialogue"
        assert SceneType.DESCRIPTION == "description"
        assert SceneType.REFLECTION == "reflection"
        assert SceneType.TRANSITION == "transition"
        assert SceneType.CLIMAX == "climax"
        assert SceneType.INTRODUCTION == "introduction"
        assert SceneType.CONCLUSION == "conclusion"


class TestAtmosphere:
    def test_all_atmospheres(self):
        assert Atmosphere.TENSE == "tense"
        assert Atmosphere.PEACEFUL == "peaceful"
        assert Atmosphere.MYSTERIOUS == "mysterious"
        assert Atmosphere.ROMANTIC == "romantic"
        assert Atmosphere.HORROR == "horror"
        assert Atmosphere.JOYFUL == "joyful"
        assert Atmosphere.MELANCHOLY == "melancholy"
        assert Atmosphere.SUSPENSEFUL == "suspenseful"
        assert Atmosphere.EPIC == "epic"
        assert Atmosphere.INTIMATE == "intimate"


class TestSensoryDetailEnum:
    def test_all_types(self):
        assert SensoryDetailType.VISUAL == "visual"
        assert SensoryDetailType.AUDITORY == "auditory"
        assert SensoryDetailType.OLFACTORY == "olfactory"
        assert SensoryDetailType.TACTILE == "tactile"
        assert SensoryDetailType.GUSTATORY == "gustatory"


class TestScene:
    def test_create_scene(self):
        scene = Scene(
            scene_id="scene_1",
            novel_id="novel_1",
            chapter_number=5,
            title="Battle Scene",
            scene_type=SceneType.ACTION
        )
        assert scene.novel_id == "novel_1"
        assert scene.scene_type == SceneType.ACTION


class TestSensoryDetail:
    def test_create_sensory_detail(self):
        detail = SensoryDetail(
            detail_id="detail_1",
            scene_id="scene_1",
            sensory_type=SensoryDetailType.VISUAL
        )
        assert detail.scene_id == "scene_1"


class TestSceneTransition:
    def test_create_transition(self):
        transition = SceneTransition(
            transition_id="trans_1",
            from_scene_id="scene_1",
            to_scene_id="scene_2"
        )
        assert transition.from_scene_id == "scene_1"
        assert transition.to_scene_id == "scene_2"


class TestSceneAnalysis:
    def test_create_analysis(self):
        analysis = SceneAnalysis(
            analysis_id="analysis_1",
            scene_id="scene_1"
        )
        assert analysis.scene_id == "scene_1"


class TestLocation:
    def test_create_location(self):
        location = Location(
            location_id="loc_1",
            novel_id="novel_1",
            name="Castle"
        )
        assert location.name == "Castle"


class TestSceneTemplate:
    def test_create_template(self):
        template = SceneTemplate(
            template_id="template_1",
            name="Action Scene",
            scene_type=SceneType.ACTION
        )
        assert template.name == "Action Scene"


# Async tests

@pytest.mark.asyncio
async def test_create_scene():
    system = SceneManagementSystem(AsyncMock())
    scene = await system.create_scene(
        "novel_1",
        5,
        "Final Battle",
        SceneType.CLIMAX,
        "Throne Room"
    )
    assert scene.novel_id == "novel_1"
    assert scene.scene_type == SceneType.CLIMAX


@pytest.mark.asyncio
async def test_update_scene():
    system = SceneManagementSystem(AsyncMock())
    scene = await system.update_scene("scene_1", {"title": "Updated"})
    assert scene.scene_id == "scene_1"


@pytest.mark.asyncio
async def test_delete_scene():
    system = SceneManagementSystem(AsyncMock())
    result = await system.delete_scene("scene_1")
    assert result is True


@pytest.mark.asyncio
async def test_get_scenes_in_chapter():
    system = SceneManagementSystem(AsyncMock())
    scenes = await system.get_scenes_in_chapter("novel_1", 5)
    assert isinstance(scenes, list)


@pytest.mark.asyncio
async def test_analyze_scene():
    system = SceneManagementSystem(AsyncMock())
    analysis = await system.analyze_scene("scene_1")
    assert analysis.scene_id == "scene_1"


@pytest.mark.asyncio
async def test_add_sensory_detail():
    system = SceneManagementSystem(AsyncMock())
    detail = await system.add_sensory_detail(
        "scene_1",
        SensoryDetailType.VISUAL,
        "Golden sunlight filtered through leaves",
        0.8
    )
    assert detail.scene_id == "scene_1"


@pytest.mark.asyncio
async def test_get_sensory_details():
    system = SceneManagementSystem(AsyncMock())
    details = await system.get_sensory_details("scene_1")
    assert isinstance(details, list)


@pytest.mark.asyncio
async def test_check_sensory_balance():
    system = SceneManagementSystem(AsyncMock())
    balance = await system.check_sensory_balance("scene_1")
    assert isinstance(balance, dict)


@pytest.mark.asyncio
async def test_suggest_sensory_enhancements():
    system = SceneManagementSystem(AsyncMock())
    suggestions = await system.suggest_sensory_enhancements("scene_1")
    assert isinstance(suggestions, list)


@pytest.mark.asyncio
async def test_create_transition():
    system = SceneManagementSystem(AsyncMock())
    transition = await system.create_transition(
        "scene_1",
        "scene_2",
        "fade",
        "Slow fade to black"
    )
    assert transition.from_scene_id == "scene_1"


@pytest.mark.asyncio
async def test_analyze_transition():
    system = SceneManagementSystem(AsyncMock())
    score, comment = await system.analyze_transition("trans_1")
    assert score == 0.8


@pytest.mark.asyncio
async def test_suggest_transition():
    system = SceneManagementSystem(AsyncMock())
    suggestion = await system.suggest_transition("scene_1", "scene_2")
    assert isinstance(suggestion, str)


@pytest.mark.asyncio
async def test_create_location():
    system = SceneManagementSystem(AsyncMock())
    location = await system.create_location(
        "novel_1",
        "Ancient Temple",
        "indoor",
        "Stone pillars covered in moss"
    )
    assert location.name == "Ancient Temple"


@pytest.mark.asyncio
async def test_get_locations():
    system = SceneManagementSystem(AsyncMock())
    locations = await system.get_locations("novel_1")
    assert isinstance(locations, list)


@pytest.mark.asyncio
async def test_link_scene_to_location():
    system = SceneManagementSystem(AsyncMock())
    result = await system.link_scene_to_location("scene_1", "loc_1")
    assert result is True


@pytest.mark.asyncio
async def test_set_scene_atmosphere():
    system = SceneManagementSystem(AsyncMock())
    scene = await system.set_scene_atmosphere(
        "scene_1",
        Atmosphere.TENSE,
        "Anticipation builds"
    )
    assert scene.atmosphere == Atmosphere.TENSE


@pytest.mark.asyncio
async def test_analyze_scene_atmosphere():
    system = SceneManagementSystem(AsyncMock())
    atmosphere, confidence = await system.analyze_scene_atmosphere("scene_1")
    assert atmosphere == Atmosphere.PEACEFUL


@pytest.mark.asyncio
async def test_suggest_atmosphere_techniques():
    system = SceneManagementSystem(AsyncMock())
    techniques = await system.suggest_atmosphere_techniques("scene_1", Atmosphere.HORROR)
    assert isinstance(techniques, list)


@pytest.mark.asyncio
async def test_get_scene_sequence():
    system = SceneManagementSystem(AsyncMock())
    scenes = await system.get_scene_sequence("novel_1", 5)
    assert isinstance(scenes, list)


@pytest.mark.asyncio
async def test_reorder_scenes():
    system = SceneManagementSystem(AsyncMock())
    result = await system.reorder_scenes(["scene_1", "scene_2", "scene_3"])
    assert result is True


@pytest.mark.asyncio
async def test_create_scene_from_template():
    system = SceneManagementSystem(AsyncMock())
    scene = await system.create_scene_from_template(
        "template_1",
        "novel_1",
        5,
        "Opening Scene"
    )
    assert scene.chapter_number == 5


@pytest.mark.asyncio
async def test_generate_scene_summary():
    system = SceneManagementSystem(AsyncMock())
    summary = await system.generate_scene_summary("scene_1")
    assert isinstance(summary, str)


@pytest.mark.asyncio
async def test_compare_scenes():
    system = SceneManagementSystem(AsyncMock())
    comparison = await system.compare_scenes("scene_1", "scene_2")
    assert isinstance(comparison, dict)


@pytest.mark.asyncio
async def test_find_similar_scenes():
    system = SceneManagementSystem(AsyncMock())
    scenes = await system.find_similar_scenes("scene_1", "novel_1")
    assert isinstance(scenes, list)


@pytest.mark.asyncio
async def test_export_scene_map():
    system = SceneManagementSystem(AsyncMock())
    scene_map = await system.export_scene_map("novel_1")
    assert isinstance(scene_map, dict)


@pytest.mark.asyncio
async def test_visualize_scene_flow():
    system = SceneManagementSystem(AsyncMock())
    viz = await system.visualize_scene_flow("novel_1")
    assert isinstance(viz, dict)
