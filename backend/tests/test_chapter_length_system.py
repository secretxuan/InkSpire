"""Tests for Chapter Length System"""
import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from unittest.mock import AsyncMock
from app.services.chapter_length_system import ChapterLengthSystem, ChapterLengthMetrics, LengthReport

@pytest.mark.asyncio
async def test_analyze_chapter_length():
    system = ChapterLengthSystem(AsyncMock())
    metrics = await system.analyze_chapter_length(1, "Chapter text", 3000)
    assert metrics.chapter_number == 1

@pytest.mark.asyncio
async def test_identify_inconsistent_chapters():
    system = ChapterLengthSystem(AsyncMock())
    inconsistent = await system.identify_inconsistent_chapters("novel_1")
    assert isinstance(inconsistent, list)

@pytest.mark.asyncio
async def test_suggest_target_length():
    system = ChapterLengthSystem(AsyncMock())
    target = await system.suggest_target_length("novel_1", "fantasy")
    assert target == 3000

@pytest.mark.asyncio
async def test_generate_length_report():
    system = ChapterLengthSystem(AsyncMock())
    report = await system.generate_length_report("novel_1")
    assert report.novel_id == "novel_1"
