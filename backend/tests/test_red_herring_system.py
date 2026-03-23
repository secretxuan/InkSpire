"""Tests for Red Herring System"""
import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from unittest.mock import AsyncMock
from app.services.red_herring_system import RedHerringSystem, RedHerring, RedHerringStatus

class TestRedHerringStatus:
    def test_all_statuses(self):
        assert RedHerringStatus.PLANTED == "planted"
        assert RedHerringStatus.DEVELOPED == "developed"
        assert RedHerringStatus.REVEALED == "revealed"
        assert RedHerringStatus.ABANDONED == "abandoned"

@pytest.mark.asyncio
async def test_plant_red_herring():
    system = RedHerringSystem(AsyncMock())
    herring = await system.plant_red_herring("novel_1", "Fake clue about the butler", 5)
    assert herring.plant_chapter == 5

@pytest.mark.asyncio
async def test_reveal_red_herring():
    system = RedHerringSystem(AsyncMock())
    result = await system.reveal_red_herring("rh_1", 15)
    assert result is True

@pytest.mark.asyncio
async def test_analyze_red_herring_effectiveness():
    system = RedHerringSystem(AsyncMock())
    effectiveness = await system.analyze_red_herring_effectiveness("rh_1")
    assert effectiveness == 0.8

@pytest.mark.asyncio
async def test_suggest_red_herrings():
    system = RedHerringSystem(AsyncMock())
    suggestions = await system.suggest_red_herrings("novel_1", 10)
    assert isinstance(suggestions, list)
