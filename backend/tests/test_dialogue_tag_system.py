"""Tests for Dialogue Tag System"""
import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from unittest.mock import AsyncMock
from app.services.dialogue_tag_system import DialogueTagSystem, DialogueTagUsage, DialogueTagReport

@pytest.mark.asyncio
async def test_analyze_dialogue_tags():
    system = DialogueTagSystem(AsyncMock())
    tags = await system.analyze_dialogue_tags(1, '"Hello," he said.')
    assert isinstance(tags, list)

@pytest.mark.asyncio
async def test_identify_overused_tags():
    system = DialogueTagSystem(AsyncMock())
    overused = await system.identify_overused_tags("novel_1")
    assert isinstance(overused, list)

@pytest.mark.asyncio
async def test_suggest_alternative_tags():
    system = DialogueTagSystem(AsyncMock())
    alternatives = await system.suggest_alternative_tags("said")
    assert isinstance(alternatives, list)

@pytest.mark.asyncio
async def test_generate_tag_report():
    system = DialogueTagSystem(AsyncMock())
    report = await system.generate_tag_report("novel_1")
    assert report.novel_id == "novel_1"

@pytest.mark.asyncio
async def test_suggest_tag_variety():
    system = DialogueTagSystem(AsyncMock())
    suggestions = await system.suggest_tag_variety(5)
    assert isinstance(suggestions, list)
