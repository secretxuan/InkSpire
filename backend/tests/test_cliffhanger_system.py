"""Tests for Cliffhanger System"""
import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from unittest.mock import AsyncMock
from app.services.cliffhanger_system import CliffhangerSystem, Cliffhanger, CliffhangerReport, CliffhangerType

class TestCliffhangerType:
    def test_all_types(self):
        assert CliffhangerType.LIFE_THREAT == "life_threat"
        assert CliffhangerType.REVELATION == "revelation"
        assert CliffhangerType.UNRESOLVED_CONFLICT == "unresolved_conflict"

@pytest.mark.asyncio
async def test_identify_cliffhanger():
    system = CliffhangerSystem(AsyncMock())
    cliffhanger = await system.identify_cliffhanger(5, "And then, everything changed...")
    assert cliffhanger.chapter_number == 5

@pytest.mark.asyncio
async def test_analyze_cliffhanger_effectiveness():
    system = CliffhangerSystem(AsyncMock())
    effectiveness = await system.analyze_cliffhanger_effectiveness("cliff_1")
    assert effectiveness == 0.7

@pytest.mark.asyncio
async def test_check_cliffhanger_resolution():
    system = CliffhangerSystem(AsyncMock())
    resolved = await system.check_cliffhanger_resolution("cliff_1", "Next chapter text")
    assert resolved is True

@pytest.mark.asyncio
async def test_generate_cliffhanger_report():
    system = CliffhangerSystem(AsyncMock())
    report = await system.generate_cliffhanger_report("novel_1")
    assert report.novel_id == "novel_1"
