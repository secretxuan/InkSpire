"""Tests for Multi-POV System"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from unittest.mock import AsyncMock
from app.services.multi_pov_system import (
    POVType,
    VoiceStyle,
    POVCharacter,
    POVShift,
    InformationGap,
    POVConsistencyIssue,
    OverlappingScene,
    MultiPOVSystem
)


class TestPOVType:
    def test_all_types(self):
        assert POVType.FIRST_PERSON == "first_person"
        assert POVType.THIRD_PERSON_LIMITED == "third_person_limited"
        assert POVType.THIRD_PERSON_OMNISCIENT == "third_person_omniscient"
        assert POVType.SECOND_PERSON == "second_person"


class TestVoiceStyle:
    def test_all_styles(self):
        assert VoiceStyle.FORMAL == "formal"
        assert VoiceStyle.CASUAL == "casual"
        assert VoiceStyle.ARCHAIC == "archaic"
        assert VoiceStyle.TECHNICAL == "technical"
        assert VoiceStyle.POETIC == "poetic"
        assert VoiceStyle.ABRUPT == "abrupt"
        assert VoiceStyle.FLOWERY == "flowery"
        assert VoiceStyle.MINIMALIST == "minimalist"


class TestPOVCharacter:
    def test_create_pov_character(self):
        pov = POVCharacter(
            pov_id="pov_1",
            character_id="char_1",
            novel_id="novel_1",
            pov_type=POVType.FIRST_PERSON
        )
        assert pov.pov_type == POVType.FIRST_PERSON


class TestPOVShift:
    def test_create_shift(self):
        shift = POVShift(
            shift_id="shift_1",
            novel_id="novel_1",
            chapter_number=5,
            from_pov="char_1",
            to_pov="char_2"
        )
        assert shift.chapter_number == 5


class TestInformationGap:
    def test_create_gap(self):
        gap = InformationGap(
            gap_id="gap_1",
            novel_id="novel_1",
            character_id="char_1",
            information="Secret identity"
        )
        assert gap.information == "Secret identity"


class TestPOVConsistencyIssue:
    def test_create_issue(self):
        issue = POVConsistencyIssue(
            issue_id="issue_1",
            novel_id="novel_1",
            issue_type="head_hopping"
        )
        assert issue.issue_type == "head_hopping"


class TestOverlappingScene:
    def test_create_overlap(self):
        overlap = OverlappingScene(
            scene_id="overlap_1",
            novel_id="novel_1",
            primary_chapter=5
        )
        assert overlap.primary_chapter == 5


# Async tests

@pytest.mark.asyncio
async def test_create_pov_character():
    system = MultiPOVSystem(AsyncMock())
    pov = await system.create_pov_character(
        "char_1",
        "novel_1",
        POVType.FIRST_PERSON,
        VoiceStyle.CASUAL
    )
    assert pov.character_id == "char_1"


@pytest.mark.asyncio
async def test_assign_pov_chapter():
    system = MultiPOVSystem(AsyncMock())
    result = await system.assign_pov_chapter("char_1", 5)
    assert result is True


@pytest.mark.asyncio
async def test_create_pov_shift():
    system = MultiPOVSystem(AsyncMock())
    shift = await system.create_pov_shift(
        "novel_1",
        10,
        "char_1",
        "char_2",
        "smooth_transition"
    )
    assert shift.from_pov == "char_1"


@pytest.mark.asyncio
async def test_analyze_voice_consistency():
    system = MultiPOVSystem(AsyncMock())
    score, issues = await system.analyze_voice_consistency("char_1")
    assert score == 0.85


@pytest.mark.asyncio
async def test_detect_head_hopping():
    system = MultiPOVSystem(AsyncMock())
    issues = await system.detect_head_hopping("novel_1", 5)
    assert isinstance(issues, list)


@pytest.mark.asyncio
async def test_check_knowledge_consistency():
    system = MultiPOVSystem(AsyncMock())
    issues = await system.check_knowledge_consistency("char_1", 5)
    assert isinstance(issues, list)


@pytest.mark.asyncio
async def test_create_information_gap():
    system = MultiPOVSystem(AsyncMock())
    gap = await system.create_information_gap(
        "novel_1",
        "char_1",
        "Villain is hero's brother",
        15
    )
    assert gap.chapter_revealed == 15


@pytest.mark.asyncio
async def test_analyze_scene_overlap():
    system = MultiPOVSystem(AsyncMock())
    overlap = await system.analyze_scene_overlap("novel_1", "scene_1")
    assert overlap.novel_id == "novel_1"


@pytest.mark.asyncio
async def test_suggest_pov_structure():
    system = MultiPOVSystem(AsyncMock())
    suggestion = await system.suggest_pov_structure("novel_1")
    assert isinstance(suggestion, dict)


@pytest.mark.asyncio
async def test_compare_povs():
    system = MultiPOVSystem(AsyncMock())
    comparison = await system.compare_povs("novel_1", 10, "char_1", "char_2")
    assert isinstance(comparison, dict)


@pytest.mark.asyncio
async def test_generate_voice_profile():
    system = MultiPOVSystem(AsyncMock())
    profile = await system.generate_voice_profile("char_1")
    assert isinstance(profile, dict)


@pytest.mark.asyncio
async def test_check_pov_balance():
    system = MultiPOVSystem(AsyncMock())
    balance = await system.check_pov_balance("novel_1")
    assert isinstance(balance, dict)


@pytest.mark.asyncio
async def test_suggest_pov_shifts():
    system = MultiPOVSystem(AsyncMock())
    shifts = await system.suggest_pov_shifts("novel_1", 10)
    assert isinstance(shifts, list)


@pytest.mark.asyncio
async def test_analyze_information_flow():
    system = MultiPOVSystem(AsyncMock())
    flow = await system.analyze_information_flow("novel_1")
    assert isinstance(flow, dict)


@pytest.mark.asyncio
async def test_create_overlapping_scene():
    system = MultiPOVSystem(AsyncMock())
    overlap = await system.create_overlapping_scene(
        "novel_1",
        5,
        "emotional_impact"
    )
    assert overlap.overlap_purpose == "emotional_impact"


@pytest.mark.asyncio
async def test_detect_voice_bleed():
    system = MultiPOVSystem(AsyncMock())
    bleed = await system.detect_voice_bleed("novel_1")
    assert isinstance(bleed, list)


@pytest.mark.asyncio
async def test_suggest_voice_distinction():
    system = MultiPOVSystem(AsyncMock())
    suggestions = await system.suggest_voice_distinction("char_1", "char_2")
    assert isinstance(suggestions, list)


@pytest.mark.asyncio
async def test_analyze_pov_effectiveness():
    system = MultiPOVSystem(AsyncMock())
    score, comment = await system.analyze_pov_effectiveness("char_1", 5)
    assert score == 0.8


@pytest.mark.asyncio
async def test_generate_pov_timeline():
    system = MultiPOVSystem(AsyncMock())
    timeline = await system.generate_pov_timeline("novel_1")
    assert isinstance(timeline, dict)


@pytest.mark.asyncio
async def test_check_reveal_timing():
    system = MultiPOVSystem(AsyncMock())
    optimal, reason = await system.check_reveal_timing("info_1", "char_1")
    assert optimal is True


@pytest.mark.asyncio
async def test_suggest_pov_chapters():
    system = MultiPOVSystem(AsyncMock())
    chapters = await system.suggest_pov_chapters("char_1", 5)
    assert isinstance(chapters, list)


@pytest.mark.asyncio
async def test_analyze_reader_experience():
    system = MultiPOVSystem(AsyncMock())
    experience = await system.analyze_reader_experience("novel_1")
    assert isinstance(experience, dict)


@pytest.mark.asyncio
async def test_find_optimal_reveal_chapter():
    system = MultiPOVSystem(AsyncMock())
    chapter = await system.find_optimal_reveal_chapter("novel_1", "Secret identity")
    assert isinstance(chapter, int)


@pytest.mark.asyncio
async def test_create_pov_comparison_matrix():
    system = MultiPOVSystem(AsyncMock())
    matrix = await system.create_pov_comparison_matrix("novel_1")
    assert isinstance(matrix, dict)
