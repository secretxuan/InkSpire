"""Tests for Writing Assistant System"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from unittest.mock import AsyncMock
from app.services.writing_assistant_system import (
    WritingSuggestion,
    ContinuationOption,
    WriterContext,
    SuggestionType,
    WritingAssistantSystem
)


class TestSuggestionType:
    def test_all_types(self):
        assert SuggestionType.CONTINUATION == "continuation"
        assert SuggestionType.DIALOGUE_IMPROVEMENT == "dialogue_improvement"
        assert SuggestionType.DESCRIPTIVE_ENHANCEMENT == "descriptive_enhancement"
        assert SuggestionType.PLOT_ADVANCEMENT == "plot_advancement"
        assert SuggestionType.CHARACTER_CONSISTENCY == "character_consistency"
        assert SuggestionType.GRAMMAR_FIX == "grammar_fix"
        assert SuggestionType.STYLE_IMPROVEMENT == "style_improvement"
        assert SuggestionType.PACING_ADJUSTMENT == "pacing_adjustment"


class TestWritingSuggestion:
    def test_create_suggestion(self):
        suggestion = WritingSuggestion(
            suggestion_id="sug_1",
            chapter_number=5,
            cursor_position=100,
            suggestion_type=SuggestionType.DIALOGUE_IMPROVEMENT,
            original_text="Hello",
            suggested_text="Hello, my dear friend",
            confidence=0.9
        )
        assert suggestion.suggestion_type == SuggestionType.DIALOGUE_IMPROVEMENT
        assert suggestion.confidence == 0.9


class TestContinuationOption:
    def test_create_option(self):
        option = ContinuationOption(
            option_id="cont_1",
            chapter_number=5,
            plot_option_1="Fight the dragon",
            plot_option_2="Run away",
            plot_option_3="Negotiate"
        )
        assert option.plot_option_1 == "Fight the dragon"


class TestWriterContext:
    def test_create_context(self):
        context = WriterContext(
            context_id="ctx_1",
            chapter_number=5,
            recent_text="The hero approached...",
            current_word_count=1500
        )
        assert context.chapter_number == 5


@pytest.mark.asyncio
async def test_analyze_current_context():
    system = WritingAssistantSystem(AsyncMock())
    context = await system.analyze_current_context(1, "Some text here...", 50)
    assert context.chapter_number == 1


@pytest.mark.asyncio
async def test_get_continuation_suggestions():
    system = WritingAssistantSystem(AsyncMock())
    options = await system.get_continuation_suggestions(1, "Current text", 3)
    assert options.chapter_number == 1


@pytest.mark.asyncio
async def test_improve_dialogue():
    system = WritingAssistantSystem(AsyncMock())
    suggestions = await system.improve_dialogue("Hi there", "char_1", "Meeting at cafe")
    assert isinstance(suggestions, list)


@pytest.mark.asyncio
async def test_enhance_description():
    system = WritingAssistantSystem(AsyncMock())
    suggestion = await system.enhance_description("The room was nice.", ["sight", "smell"])
    assert suggestion.suggestion_type == SuggestionType.DESCRIPTIVE_ENHANCEMENT


@pytest.mark.asyncio
async def test_check_character_consistency():
    system = WritingAssistantSystem(AsyncMock())
    issues = await system.check_character_consistency(5, "John walked quietly.", "char_1")
    assert isinstance(issues, list)


@pytest.mark.asyncio
async def test_suggest_scene_directions():
    system = WritingAssistantSystem(AsyncMock())
    directions = await system.suggest_scene_directions(5, "Hero enters the castle")
    assert isinstance(directions, list)


@pytest.mark.asyncio
async def test_fix_grammar_issues():
    system = WritingAssistantSystem(AsyncMock())
    fixes = await system.fix_grammar_issues("She don't know nothing.")
    assert isinstance(fixes, list)


@pytest.mark.asyncio
async def test_improve_writing_style():
    system = WritingAssistantSystem(AsyncMock())
    improvements = await system.improve_writing_style("He was angry. He shouted.", "show_dont_tell")
    assert isinstance(improvements, list)


@pytest.mark.asyncio
async def test_analyze_pacing_in_realtime():
    system = WritingAssistantSystem(AsyncMock())
    suggestion = await system.analyze_pacing_in_realtime(5, "Action scene text...")
    # Returns None if pacing is fine
    assert suggestion is None


@pytest.mark.asyncio
async def test_generate_plot_twist_ideas():
    system = WritingAssistantSystem(AsyncMock())
    twists = await system.generate_plot_twist_ideas(10, "Protagonist discovers ally is traitor")
    assert isinstance(twists, list)


@pytest.mark.asyncio
async def test_suggest_cliffhanger_endings():
    system = WritingAssistantSystem(AsyncMock())
    endings = await system.suggest_cliffhanger_endings(5, "Building to climax...")
    assert isinstance(endings, list)


@pytest.mark.asyncio
async def test_provide_alternative_phrasing():
    system = WritingAssistantSystem(AsyncMock())
    alternatives = await system.provide_alternative_phrasing("He ran quickly", "more_vivid")
    assert isinstance(alternatives, list)
