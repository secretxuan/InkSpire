"""Tests for Dialogue System"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from unittest.mock import AsyncMock
from app.services.dialogue_system import DialogueAnalysis, DialogueSystem


@pytest.mark.asyncio
async def test_analyze_dialogue():
    system = DialogueSystem(AsyncMock())
    analysis = await system.analyze_dialogue(chapter=1, text="Hello there!")
    assert analysis.chapter_number == 1
