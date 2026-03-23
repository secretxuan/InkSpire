"""Tests for Emotional Arc System"""
import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from unittest.mock import AsyncMock
from app.services.emotional_arc_system import EmotionalArcSystem

@pytest.mark.asyncio
async def test_track_emotional_arc():
    system = EmotionalArcSystem(AsyncMock())
    arc = await system.track_emotional_arc("char_1", "novel_1")
    assert arc.character_id == "char_1"
