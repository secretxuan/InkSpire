"""Tests for Location System"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from unittest.mock import AsyncMock
from app.services.location_system import (
    Location,
    CharacterLocation,
    LocationTransition,
    LocationInconsistency,
    LocationType,
    LocationSystem
)


class TestLocationType:
    def test_all_types(self):
        assert LocationType.INDOOR == "indoor"
        assert LocationType.OUTDOOR == "outdoor"
        assert LocationType.VEHICLE == "vehicle"
        assert LocationType.BUILDING == "building"
        assert LocationType.ROOM == "room"
        assert LocationType.CITY == "city"
        assert LocationType.NATURAL == "natural"
        assert LocationType.VIRTUAL == "virtual"


class TestLocation:
    def test_create_location(self):
        location = Location(
            location_id="loc_1",
            novel_id="novel_1",
            name="Grand Hall",
            location_type=LocationType.ROOM,
            description="A vast, ornate hall"
        )
        assert location.name == "Grand Hall"
        assert location.location_type == LocationType.ROOM


class TestCharacterLocation:
    def test_create_presence(self):
        presence = CharacterLocation(
            presence_id="presence_1",
            character_id="char_1",
            location_id="loc_1",
            chapter_number=5,
            scene_number=2,
            arrival_method="walked"
        )
        assert presence.character_id == "char_1"
        assert presence.arrival_method == "walked"


class TestLocationTransition:
    def test_create_transition(self):
        transition = LocationTransition(
            transition_id="trans_1",
            character_id="char_1",
            from_location_id="loc_1",
            to_location_id="loc_2",
            chapter_number=5,
            travel_method="walked",
            travel_time="5 minutes"
        )
        assert transition.from_location_id == "loc_1"
        assert transition.to_location_id == "loc_2"


class TestLocationInconsistency:
    def test_create_inconsistency(self):
        inconsistency = LocationInconsistency(
            inconsistency_id="inc_1",
            novel_id="novel_1",
            severity="moderate",
            description="Character moved too quickly between locations"
        )
        assert inconsistency.severity == "moderate"


@pytest.mark.asyncio
async def test_create_location():
    system = LocationSystem(AsyncMock())
    location = await system.create_location(
        novel_id="novel_1",
        name="Throne Room",
        location_type=LocationType.ROOM,
        description="The king's audience chamber"
    )
    assert location.name == "Throne Room"


@pytest.mark.asyncio
async def test_connect_locations():
    system = LocationSystem(AsyncMock())
    result = await system.connect_locations(
        location1_id="loc_1",
        location2_id="loc_2"
    )
    assert result is True


@pytest.mark.asyncio
async def test_record_character_presence():
    system = LocationSystem(AsyncMock())
    presence = await system.record_character_presence(
        character_id="char_1",
        location_id="loc_1",
        chapter_number=5,
        scene_number=1
    )
    assert presence.character_id == "char_1"
    assert presence.chapter_number == 5


@pytest.mark.asyncio
async def test_record_movement():
    system = LocationSystem(AsyncMock())
    transition = await system.record_movement(
        character_id="char_1",
        from_location_id="loc_1",
        to_location_id="loc_2",
        chapter_number=5,
        travel_method="walked"
    )
    assert transition.character_id == "char_1"
    assert transition.travel_method == "walked"


@pytest.mark.asyncio
async def test_get_character_location():
    system = LocationSystem(AsyncMock())
    location = await system.get_character_location(
        character_id="char_1",
        chapter_number=5
    )
    # Returns None if not found
    assert location is None


@pytest.mark.asyncio
async def test_get_location_occupants():
    system = LocationSystem(AsyncMock())
    occupants = await system.get_location_occupants(
        location_id="loc_1",
        chapter_number=5
    )
    assert isinstance(occupants, list)


@pytest.mark.asyncio
async def test_check_location_consistency():
    system = LocationSystem(AsyncMock())
    inconsistencies = await system.check_location_consistency(novel_id="novel_1")
    assert isinstance(inconsistencies, list)


@pytest.mark.asyncio
async def test_validate_travel_time():
    system = LocationSystem(AsyncMock())
    is_valid, message = await system.validate_travel_time(
        from_location="loc_1",
        to_location="loc_2",
        stated_time="5 minutes"
    )
    assert is_valid is True
    assert isinstance(message, str)


@pytest.mark.asyncio
async def test_get_location_hierarchy():
    system = LocationSystem(AsyncMock())
    hierarchy = await system.get_location_hierarchy(location_id="loc_1")
    assert "parent" in hierarchy
    assert "children" in hierarchy
    assert "siblings" in hierarchy


@pytest.mark.asyncio
async def test_generate_location_report():
    system = LocationSystem(AsyncMock())
    report = await system.generate_location_report(novel_id="novel_1")
    assert "total_locations" in report
    assert report["total_locations"] == 15


@pytest.mark.asyncio
async def test_suggest_location_details():
    system = LocationSystem(AsyncMock())
    suggestions = await system.suggest_location_details(location_id="loc_1")
    assert isinstance(suggestions, list)


@pytest.mark.asyncio
async def test_create_location_map():
    system = LocationSystem(AsyncMock())
    map_data = await system.create_location_map(novel_id="novel_1")
    assert "nodes" in map_data
    assert "edges" in map_data


@pytest.mark.asyncio
async def test_find_orphaned_locations():
    system = LocationSystem(AsyncMock())
    orphans = await system.find_orphaned_locations(novel_id="novel_1")
    assert isinstance(orphans, list)
