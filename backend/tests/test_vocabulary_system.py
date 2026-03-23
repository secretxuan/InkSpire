"""Tests for Vocabulary System"""
import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from unittest.mock import AsyncMock
from app.services.vocabulary_system import VocabularySystem

@pytest.mark.asyncio
async def test_suggest_improvements():
    system = VocabularySystem(AsyncMock())
    suggestions = await system.suggest_improvements("Good story here")
    assert isinstance(suggestions, list)
