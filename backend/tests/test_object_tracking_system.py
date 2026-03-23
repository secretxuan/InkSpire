"""Tests for Object Tracking System"""
import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from unittest.mock import AsyncMock
from app.services.object_tracking_system import ObjectTrackingSystem, TrackedObject, ObjectInconsistency, ObjectStatus

class TestObjectStatus:
    def test_all_statuses(self):
        assert ObjectStatus.PRESENT == "present"
        assert ObjectStatus.ABSENT == "absent"
        assert ObjectStatus.DESTROYED == "destroyed"
        assert ObjectStatus.CONSUMED == "consumed"
        assert ObjectStatus.GIVEN_AWAY == "given_away"

@pytest.mark.asyncio
async def test_track_object():
    system = ObjectTrackingSystem(AsyncMock())
    obj = await system.track_object("novel_1", "Magic Sword", "char_1")
    assert obj.name == "Magic Sword"

@pytest.mark.asyncio
async def test_update_object_status():
    system = ObjectTrackingSystem(AsyncMock())
    result = await system.update_object_status("obj_1", ObjectStatus.DESTROYED, 10)
    assert result is True

@pytest.mark.asyncio
async def test_check_object_consistency():
    system = ObjectTrackingSystem(AsyncMock())
    issues = await system.check_object_consistency("novel_1")
    assert isinstance(issues, list)

@pytest.mark.asyncio
async def test_find_disappeared_objects():
    system = ObjectTrackingSystem(AsyncMock())
    objects = await system.find_disappeared_objects("novel_1")
    assert isinstance(objects, list)

@pytest.mark.asyncio
async def test_get_object_history():
    system = ObjectTrackingSystem(AsyncMock())
    history = await system.get_object_history("obj_1")
    assert isinstance(history, list)
