"""Tests for Foreshadowing System"""
import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from unittest.mock import AsyncMock
from app.services.foreshadowing_system import ForeshadowingSystem

@pytest.mark.asyncio
async def test_find_foreshadowing():
    system = ForeshadowingSystem(AsyncMock())
    foreshadowing = await system.find_foreshadowing("novel_1")
    assert isinstance(foreshadowing, list)
