"""Tests for Narrative Voice System"""
import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from unittest.mock import AsyncMock
from app.services.narrative_voice_system import NarrativeVoiceSystem

@pytest.mark.asyncio
async def test_analyze_voice():
    system = NarrativeVoiceSystem(AsyncMock())
    profile = await system.analyze_voice("novel_1")
    assert profile.novel_id == "novel_1"
