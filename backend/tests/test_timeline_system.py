"""Tests for Timeline System"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from unittest.mock import AsyncMock
from app.services.timeline_system import (
    TimelineEventType,
    TimelineUnit,
    TimelineEvent,
    CharacterTimeline,
    StoryTimeline,
    TimeConflict,
    TimelineVisualization,
    TimelineSystem
)
from datetime import date


class TestTimelineEventType:
    def test_all_types(self):
        assert TimelineEventType.PLOT_EVENT == "plot_event"
        assert TimelineEventType.CHARACTER_BIRTH == "character_birth"
        assert TimelineEventType.CHARACTER_DEATH == "character_death"
        assert TimelineEventType.WORLD_EVENT == "world_event"
        assert TimelineEventType.BACKSTORY == "backstory"
        assert TimelineEventType.FLASHBACK == "flashback"
        assert TimelineEventType.FLASHFORWARD == "flashforward"
        assert TimelineEventType.PARALLEL_EVENT == "parallel_event"


class TestTimelineUnit:
    def test_all_units(self):
        assert TimelineUnit.YEAR == "year"
        assert TimelineUnit.MONTH == "month"
        assert TimelineUnit.WEEK == "week"
        assert TimelineUnit.DAY == "day"
        assert TimelineUnit.HOUR == "hour"
        assert TimelineUnit.MINUTE == "minute"
        assert TimelineUnit.RELATIVE == "relative"


class TestTimelineEvent:
    def test_create_event(self):
        event = TimelineEvent(
            event_id="event_1",
            novel_id="novel_1",
            event_type=TimelineEventType.PLOT_EVENT,
            title="Battle of Red Cliff"
        )
        assert event.novel_id == "novel_1"
        assert event.title == "Battle of Red Cliff"
        assert event.verified is False


class TestCharacterTimeline:
    def test_create_character_timeline(self):
        timeline = CharacterTimeline(
            timeline_id="char_timeline_1",
            character_id="char_1",
            novel_id="novel_1"
        )
        assert timeline.character_id == "char_1"
        assert timeline.age_at_start == 0


class TestStoryTimeline:
    def test_create_story_timeline(self):
        timeline = StoryTimeline(
            timeline_id="timeline_1",
            novel_id="novel_1"
        )
        assert timeline.novel_id == "novel_1"
        assert timeline.has_parallel_timelines is False


class TestTimeConflict:
    def test_create_conflict(self):
        conflict = TimeConflict(
            conflict_id="conflict_1",
            novel_id="novel_1",
            conflict_type="age_mismatch"
        )
        assert conflict.novel_id == "novel_1"
        assert conflict.resolved is False


class TestTimelineVisualization:
    def test_create_viz(self):
        viz = TimelineVisualization(
            viz_id="viz_1",
            novel_id="novel_1"
        )
        assert viz.novel_id == "novel_1"
        assert viz.timeline_type == "linear"


# Async tests

@pytest.mark.asyncio
async def test_create_event():
    system = TimelineSystem(AsyncMock())
    event = await system.create_event(
        "novel_1",
        TimelineEventType.PLOT_EVENT,
        "Great Battle",
        date(2025, 1, 15),
        "Epic battle scene"
    )
    assert event.novel_id == "novel_1"
    assert event.title == "Great Battle"


@pytest.mark.asyncio
async def test_update_event():
    system = TimelineSystem(AsyncMock())
    event = await system.update_event("event_1", {"title": "Updated Title"})
    assert event.event_id == "event_1"


@pytest.mark.asyncio
async def test_delete_event():
    system = TimelineSystem(AsyncMock())
    result = await system.delete_event("event_1")
    assert result is True


@pytest.mark.asyncio
async def test_get_events_in_range():
    system = TimelineSystem(AsyncMock())
    events = await system.get_events_in_range(
        "novel_1",
        date(2025, 1, 1),
        date(2025, 12, 31)
    )
    assert isinstance(events, list)


@pytest.mark.asyncio
async def test_get_events_for_chapter():
    system = TimelineSystem(AsyncMock())
    events = await system.get_events_for_chapter("novel_1", 5)
    assert isinstance(events, list)


@pytest.mark.asyncio
async def test_detect_time_conflicts():
    system = TimelineSystem(AsyncMock())
    conflicts = await system.detect_time_conflicts("novel_1")
    assert isinstance(conflicts, list)


@pytest.mark.asyncio
async def test_resolve_conflict():
    system = TimelineSystem(AsyncMock())
    conflict = await system.resolve_conflict("conflict_1", "Adjust dates")
    assert conflict.resolved is True


@pytest.mark.asyncio
async def test_create_character_timeline():
    system = TimelineSystem(AsyncMock())
    timeline = await system.create_character_timeline(
        "char_1",
        "novel_1",
        date(2000, 1, 1)
    )
    assert timeline.character_id == "char_1"


@pytest.mark.asyncio
async def test_update_character_age():
    system = TimelineSystem(AsyncMock())
    timeline = await system.update_character_age(
        "char_1",
        "novel_1",
        date(2025, 1, 1),
        25
    )
    assert timeline.character_id == "char_1"


@pytest.mark.asyncio
async def test_get_character_age_at_event():
    system = TimelineSystem(AsyncMock())
    age = await system.get_character_age_at_event("char_1", "event_1")
    assert age == 25


@pytest.mark.asyncio
async def test_create_parallel_timeline():
    system = TimelineSystem(AsyncMock())
    timeline = await system.create_parallel_timeline(
        "novel_1",
        "Alternate Timeline",
        date(2025, 1, 1)
    )
    assert timeline.novel_id == "novel_1"


@pytest.mark.asyncio
async def test_merge_timelines():
    system = TimelineSystem(AsyncMock())
    timeline = await system.merge_timelines("timeline_1", "timeline_2")
    assert timeline.timeline_id.startswith("merged_")


@pytest.mark.asyncio
async def test_add_flashback():
    system = TimelineSystem(AsyncMock())
    event = await system.add_flashback(
        "novel_1",
        5,
        date(2020, 1, 1),
        "Childhood memory",
        "Protagonist remembers their past"
    )
    assert event.event_type == TimelineEventType.FLASHBACK


@pytest.mark.asyncio
async def test_add_flashforward():
    system = TimelineSystem(AsyncMock())
    event = await system.add_flashforward(
        "novel_1",
        10,
        date(2030, 1, 1),
        "Future vision",
        "Glimpse of what's to come"
    )
    assert event.event_type == TimelineEventType.FLASHFORWARD


@pytest.mark.asyncio
async def test_generate_timeline_visualization():
    system = TimelineSystem(AsyncMock())
    viz = await system.generate_timeline_visualization("novel_1", "linear")
    assert viz.novel_id == "novel_1"
    assert viz.timeline_type == "linear"


@pytest.mark.asyncio
async def test_export_timeline():
    system = TimelineSystem(AsyncMock())
    data = await system.export_timeline("novel_1", "json")
    assert isinstance(data, str)


@pytest.mark.asyncio
async def test_import_timeline():
    system = TimelineSystem(AsyncMock())
    result = await system.import_timeline("novel_1", "{}", "json")
    assert result is True


@pytest.mark.asyncio
async def test_calculate_time_span():
    system = TimelineSystem(AsyncMock())
    duration, unit = await system.calculate_time_span("novel_1")
    assert isinstance(duration, int)
    assert isinstance(unit, str)


@pytest.mark.asyncio
async def test_get_event_sequence():
    system = TimelineSystem(AsyncMock())
    events = await system.get_event_sequence("novel_1", "event_1", "event_10")
    assert isinstance(events, list)


@pytest.mark.asyncio
async def test_suggest_timeline_fixes():
    system = TimelineSystem(AsyncMock())
    fixes = await system.suggest_timeline_fixes("novel_1")
    assert isinstance(fixes, list)


@pytest.mark.asyncio
async def test_verify_timeline_consistency():
    system = TimelineSystem(AsyncMock())
    consistent, conflicts = await system.verify_timeline_consistency("novel_1")
    assert isinstance(consistent, bool)
    assert isinstance(conflicts, list)


@pytest.mark.asyncio
async def test_get_timeline_summary():
    system = TimelineSystem(AsyncMock())
    summary = await system.get_timeline_summary("novel_1")
    assert isinstance(summary, dict)


@pytest.mark.asyncio
async def test_link_events():
    system = TimelineSystem(AsyncMock())
    result = await system.link_events("event_1", "event_2", "causes")
    assert result is True


@pytest.mark.asyncio
async def test_unlink_events():
    system = TimelineSystem(AsyncMock())
    result = await system.unlink_events("event_1", "event_2")
    assert result is True


@pytest.mark.asyncio
async def test_create_timeline_era():
    system = TimelineSystem(AsyncMock())
    era_id = await system.create_timeline_era(
        "novel_1",
        "The War Years",
        date(2025, 1, 1),
        date(2025, 12, 31),
        "Period of great conflict"
    )
    assert isinstance(era_id, str)


@pytest.mark.asyncio
async def test_get_era_events():
    system = TimelineSystem(AsyncMock())
    events = await system.get_era_events("era_1")
    assert isinstance(events, list)


@pytest.mark.asyncio
async def test_reorder_events():
    system = TimelineSystem(AsyncMock())
    result = await system.reorder_events(["event_1", "event_2", "event_3"])
    assert result is True
