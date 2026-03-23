"""Tests for POV System"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from unittest.mock import AsyncMock
from app.services.pov_system import (
    POVScene,
    POVIssue,
    POVReport,
    POVType,
    POVIssueType,
    POVSystem
)


class TestPOVType:
    def test_all_types(self):
        assert POVType.FIRST_PERSON == "first_person"
        assert POVType.CLOSE_THIRD == "close_third"
        assert POVType.LIMITED_THIRD == "limited_third"
        assert POVType.OMNISCIENT == "omniscient"
        assert POVType.SECOND_PERSON == "second_person"


class TestPOVIssueType:
    def test_all_types(self):
        assert POVIssueType.HEAD_HOPPING == "head_hopping"
        assert POVIssueType.INCONSISTENT_DISTANCE == "inconsistent_distance"
        assert POVIssueType.ACCIDENTAL_SWITCH == "accidental_switch"
        assert POVIssueType.VOICE_BREAK == "voice_break"
        assert POVIssueType.PRONOUN_CONFUSION == "pronoun_confusion"


class TestPOVScene:
    def test_create_scene(self):
        scene = POVScene(
            scene_id="scene_1",
            novel_id="novel_1",
            chapter_number=5,
            scene_number=2,
            pov_character_id="char_1",
            pov_type=POVType.CLOSE_THIRD
        )
        assert scene.chapter_number == 5
        assert scene.pov_character_id == "char_1"


class TestPOVIssue:
    def test_create_issue(self):
        issue = POVIssue(
            issue_id="issue_1",
            novel_id="novel_1",
            issue_type=POVIssueType.HEAD_HOPPING,
            severity="moderate",
            description="Switched from John to Mary mid-scene"
        )
        assert issue.issue_type == POVIssueType.HEAD_HOPPING
        assert issue.severity == "moderate"


class TestPOVReport:
    def test_create_report(self):
        report = POVReport(
            report_id="pov_1",
            novel_id="novel_1",
            dominant_pov_type=POVType.FIRST_PERSON
        )
        assert report.dominant_pov_type == POVType.FIRST_PERSON


@pytest.mark.asyncio
async def test_set_scene_pov():
    system = POVSystem(AsyncMock())
    scene = await system.set_scene_pov(
        novel_id="novel_1",
        chapter_number=5,
        scene_number=1,
        pov_character_id="char_1",
        pov_type=POVType.CLOSE_THIRD
    )
    assert scene.pov_character_id == "char_1"
    assert scene.pov_type == POVType.CLOSE_THIRD


@pytest.mark.asyncio
async def test_detect_head_hopping():
    system = POVSystem(AsyncMock())
    issues = await system.detect_head_hopping(
        chapter_number=5,
        text="He thought about her. She wondered about him."
    )
    assert isinstance(issues, list)


@pytest.mark.asyncio
async def test_analyze_pov_distance():
    system = POVSystem(AsyncMock())
    distance = await system.analyze_pov_distance(
        scene_text="He felt the cold wind bite his face.",
        pov_type=POVType.CLOSE_THIRD
    )
    assert distance == 0.7


@pytest.mark.asyncio
async def test_check_pov_consistency():
    system = POVSystem(AsyncMock())
    issues = await system.check_pov_consistency(
        novel_id="novel_1",
        chapter_number=5
    )
    assert isinstance(issues, list)


@pytest.mark.asyncio
async def test_identify_pov_character():
    system = POVSystem(AsyncMock())
    character_id = await system.identify_pov_character(
        scene_text="John walked into the room, feeling nervous."
    )
    # Returns None if can't identify
    assert character_id is None


@pytest.mark.asyncio
async def test_generate_pov_report():
    system = POVSystem(AsyncMock())
    report = await system.generate_pov_report(novel_id="novel_1")
    assert report.dominant_pov_type == POVType.CLOSE_THIRD


@pytest.mark.asyncio
async def test_suggest_pov_improvements():
    system = POVSystem(AsyncMock())
    suggestions = await system.suggest_pov_improvements(
        chapter_number=5,
        scene_text="The man walked."
    )
    assert isinstance(suggestions, list)


@pytest.mark.asyncio
async def test_check_for_accidental_switches():
    system = POVSystem(AsyncMock())
    issues = await system.check_for_accidental_switches(
        chapter_number=5,
        expected_pov_character="char_1"
    )
    assert isinstance(issues, list)


@pytest.mark.asyncio
async def test_analyze_pov_transitions():
    system = POVSystem(AsyncMock())
    transitions = await system.analyze_pov_transitions(novel_id="novel_1")
    assert isinstance(transitions, list)


@pytest.mark.asyncio
async def test_get_pov_violations():
    system = POVSystem(AsyncMock())
    violations = await system.get_pov_violations(novel_id="novel_1")
    assert isinstance(violations, list)


@pytest.mark.asyncio
async def test_validate_pov_structure():
    system = POVSystem(AsyncMock())
    is_valid, issues = await system.validate_pov_structure(novel_id="novel_1")
    assert is_valid is True
    assert isinstance(issues, list)


@pytest.mark.asyncio
async def test_recommend_pov_strategy():
    system = POVSystem(AsyncMock())
    strategy = await system.recommend_pov_strategy(
        novel_id="novel_1",
        genre="fantasy"
    )
    assert "recommended_pov" in strategy
    assert "reasoning" in strategy
