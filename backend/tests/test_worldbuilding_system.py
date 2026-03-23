"""Tests for Worldbuilding System"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from unittest.mock import AsyncMock
from app.services.worldbuilding_system import LoreEntry, LoreType, WorldbuildingSystem


@pytest.mark.asyncio
async def test_create_lore_entry():
    system = WorldbuildingSystem(AsyncMock())
    lore = await system.create_lore_entry(
        novel_id="novel_1",
        title="Magic System Rules",
        lore_type=LoreType.MAGIC_SYSTEM,
        content="Magic works by..."
    )
    assert lore.title == "Magic System Rules"
