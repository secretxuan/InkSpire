"""Tests for Paragraph System"""
import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from unittest.mock import AsyncMock
from app.services.paragraph_system import ParagraphSystem, ParagraphMetrics, RhythmReport

@pytest.mark.asyncio
async def test_analyze_paragraph_structure():
    system = ParagraphSystem(AsyncMock())
    metrics = await system.analyze_paragraph_structure(1, "Text here.")
    assert isinstance(metrics, list)

@pytest.mark.asyncio
async def test_detect_monotony():
    system = ParagraphSystem(AsyncMock())
    monotonous = await system.detect_monotony(5)
    assert isinstance(monotonous, list)

@pytest.mark.asyncio
async def test_suggest_rhythm_improvements():
    system = ParagraphSystem(AsyncMock())
    suggestions = await system.suggest_rhythm_improvements(5)
    assert isinstance(suggestions, list)

@pytest.mark.asyncio
async def test_generate_rhythm_report():
    system = ParagraphSystem(AsyncMock())
    report = await system.generate_rhythm_report("novel_1")
    assert report.novel_id == "novel_1"
