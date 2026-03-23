"""Tests for Character Name System"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from unittest.mock import AsyncMock
from app.services.character_name_system import (
    CharacterName,
    NameUsage,
    NameInconsistency,
    CharacterNameProfile,
    NameType,
    CharacterNameSystem
)


class TestNameType:
    def test_all_types(self):
        assert NameType.FULL_NAME == "full_name"
        assert NameType.FIRST_NAME == "first_name"
        assert NameType.LAST_NAME == "last_name"
        assert NameType.NICKNAME == "nickname"
        assert NameType.TITLE == "title"
        assert NameType.ALIAS == "alias"
        assert NameType.MAIDEN_NAME == "maiden_name"


class TestCharacterName:
    def test_create_name(self):
        name = CharacterName(
            name_id="name_1",
            character_id="char_1",
            novel_id="novel_1",
            name="John Smith",
            name_type=NameType.FULL_NAME,
            is_primary=True
        )
        assert name.name == "John Smith"
        assert name.is_primary is True


class TestNameUsage:
    def test_create_usage(self):
        usage = NameUsage(
            usage_id="usage_1",
            character_id="char_1",
            name_used="John",
            chapter_number=5,
            context="Casual conversation"
        )
        assert usage.name_used == "John"
        assert usage.chapter_number == 5


class TestNameInconsistency:
    def test_create_inconsistency(self):
        inconsistency = NameInconsistency(
            inconsistency_id="inc_1",
            novel_id="novel_1",
            character_id="char_1",
            severity="minor",
            description="Name switched from John to Johnny",
            chapter_number=10
        )
        assert inconsistency.severity == "minor"


class TestCharacterNameProfile:
    def test_create_profile(self):
        profile = CharacterNameProfile(
            profile_id="profile_1",
            character_id="char_1",
            novel_id="novel_1",
            primary_name="John Smith",
            all_names=["John Smith", "John"],
            consistency_score=1.0
        )
        assert profile.primary_name == "John Smith"
        assert profile.consistency_score == 1.0


@pytest.mark.asyncio
async def test_register_character_name():
    system = CharacterNameSystem(AsyncMock())
    name = await system.register_character_name(
        novel_id="novel_1",
        character_id="char_1",
        name="John Smith",
        name_type=NameType.FULL_NAME,
        is_primary=True
    )
    assert name.name == "John Smith"
    assert name.is_primary is True


@pytest.mark.asyncio
async def test_register_nickname():
    system = CharacterNameSystem(AsyncMock())
    name = await system.register_character_name(
        novel_id="novel_1",
        character_id="char_1",
        name="Johnny",
        name_type=NameType.NICKNAME,
        is_primary=False
    )
    assert name.name_type == NameType.NICKNAME
    assert name.is_primary is False


@pytest.mark.asyncio
async def test_record_name_usage():
    system = CharacterNameSystem(AsyncMock())
    usage = await system.record_name_usage(
        character_id="char_1",
        name_used="John",
        chapter_number=5,
        context="Talking to friend"
    )
    assert usage.name_used == "John"
    assert usage.chapter_number == 5


@pytest.mark.asyncio
async def test_get_all_names():
    system = CharacterNameSystem(AsyncMock())
    names = await system.get_all_names(
        character_id="char_1",
        novel_id="novel_1"
    )
    assert isinstance(names, list)


@pytest.mark.asyncio
async def test_analyze_consistency():
    system = CharacterNameSystem(AsyncMock())
    profile = await system.analyze_consistency(
        character_id="char_1",
        novel_id="novel_1"
    )
    assert profile.primary_name == "John Smith"
    assert profile.consistency_score == 0.95


@pytest.mark.asyncio
async def test_detect_inconsistencies():
    system = CharacterNameSystem(AsyncMock())
    inconsistencies = await system.detect_inconsistencies(
        character_id="char_1",
        novel_id="novel_1"
    )
    assert isinstance(inconsistencies, list)


@pytest.mark.asyncio
async def test_suggest_primary_name():
    system = CharacterNameSystem(AsyncMock())
    name = await system.suggest_primary_name(
        character_id="char_1",
        novel_id="novel_1"
    )
    # Returns None if no clear suggestion
    assert name is None


@pytest.mark.asyncio
async def test_get_name_usage_by_chapter():
    system = CharacterNameSystem(AsyncMock())
    usages = await system.get_name_usage_by_chapter(
        character_id="char_1",
        chapter_number=5
    )
    assert isinstance(usages, list)


@pytest.mark.asyncio
async def test_check_name_introduction():
    system = CharacterNameSystem(AsyncMock())
    introduced = await system.check_name_introduction(
        character_id="char_1",
        chapter_number=3
    )
    assert introduced is True


@pytest.mark.asyncio
async def test_find_name_conflicts():
    system = CharacterNameSystem(AsyncMock())
    conflicts = await system.find_name_conflicts(novel_id="novel_1")
    assert isinstance(conflicts, list)


@pytest.mark.asyncio
async def test_generate_name_report():
    system = CharacterNameSystem(AsyncMock())
    report = await system.generate_name_report(novel_id="novel_1")
    assert "total_characters" in report
    assert report["total_characters"] == 10
    assert report["overall_consistency_score"] == 0.92


@pytest.mark.asyncio
async def test_standardize_names():
    system = CharacterNameSystem(AsyncMock())
    result = await system.standardize_names(
        character_id="char_1",
        primary_name="John Smith",
        allowed_aliases=["John", "Johnny"]
    )
    assert result is True


@pytest.mark.asyncio
async def test_get_character_by_name():
    system = CharacterNameSystem(AsyncMock())
    character_id = await system.get_character_by_name(
        novel_id="novel_1",
        name="John Smith"
    )
    # Returns None if not found
    assert character_id is None
