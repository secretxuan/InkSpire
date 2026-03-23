"""Tests for Chapter Hook System"""
import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from unittest.mock import AsyncMock
from app.services.chapter_hook_system import ChapterHookSystem, ChapterHook, ChapterEnding, HookType

@pytest.mark.asyncio
async def test_analyze_chapter_opening():
    system = ChapterHookSystem(AsyncMock())
    hook = await system.analyze_chapter_opening(1, "Suddenly, a shot rang out!")
    assert hook.chapter_number == 1

@pytest.mark.asyncio
async def test_analyze_chapter_ending():
    system = ChapterHookSystem(AsyncMock())
    ending = await system.analyze_chapter_ending(1, "To be continued...")
    assert ending.chapter_number == 1

@pytest.mark.asyncio
async def test_suggest_hook_improvements():
    system = ChapterHookSystem(AsyncMock())
    suggestions = await system.suggest_hook_improvements(1)
    assert isinstance(suggestions, list)

@pytest.mark.asyncio
async def test_suggest_ending_improvements():
    system = ChapterHookSystem(AsyncMock())
    suggestions = await system.suggest_ending_improvements(1)
    assert isinstance(suggestions, list)
