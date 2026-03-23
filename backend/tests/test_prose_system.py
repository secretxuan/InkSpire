"""Tests for Prose System"""
import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from unittest.mock import AsyncMock
from app.services.prose_system import ProseSystem, ProseMetrics

@pytest.mark.asyncio
async def test_analyze_prose_quality():
    system = ProseSystem(AsyncMock())
    metrics = await system.analyze_prose_quality(1, "The quick brown fox jumps over the lazy dog.")
    assert metrics.chapter_number == 1

@pytest.mark.asyncio
async def test_detect_passive_voice():
    system = ProseSystem(AsyncMock())
    passive = await system.detect_passive_voice("The ball was thrown by John.")
    assert isinstance(passive, list)

@pytest.mark.asyncio
async def test_identify_adverbs():
    system = ProseSystem(AsyncMock())
    adverbs = await system.identify_adverbs("He quickly ran to the door.")
    assert isinstance(adverbs, list)

@pytest.mark.asyncio
async def test_detect_cliches():
    system = ProseSystem(AsyncMock())
    cliches = await system.detect_cliches("It was a dark and stormy night.")
    assert isinstance(cliches, list)

@pytest.mark.asyncio
async def test_suggest_prose_improvements():
    system = ProseSystem(AsyncMock())
    suggestions = await system.suggest_prose_improvements(1)
    assert isinstance(suggestions, list)
