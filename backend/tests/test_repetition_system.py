"""Tests for Repetition System"""
import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from unittest.mock import AsyncMock
from app.services.repetition_system import RepetitionSystem, Repetition, RepetitionType

class TestRepetitionType:
    def test_all_types(self):
        assert RepetitionType.WORD == "word"
        assert RepetitionType.PHRASE == "phrase"
        assert RepetitionType.SENTENCE_STRUCTURE == "sentence_structure"

@pytest.mark.asyncio
async def test_detect_repetitions():
    system = RepetitionSystem(AsyncMock())
    repetitions = await system.detect_repetitions(1, "Text with repetitions...")
    assert isinstance(repetitions, list)

@pytest.mark.asyncio
async def test_analyze_word_frequency():
    system = RepetitionSystem(AsyncMock())
    frequency = await system.analyze_word_frequency("test text here test word")
    assert isinstance(frequency, dict)

@pytest.mark.asyncio
async def test_detect_sentence_repetition():
    system = RepetitionSystem(AsyncMock())
    repetitions = await system.detect_sentence_repetition("Test. Test again.")
    assert isinstance(repetitions, list)

@pytest.mark.asyncio
async def test_suggest_variety():
    system = RepetitionSystem(AsyncMock())
    suggestions = await system.suggest_variety([])
    assert isinstance(suggestions, list)
