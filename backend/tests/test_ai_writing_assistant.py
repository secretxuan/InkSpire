"""Tests for AI Writing Assistant System"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from unittest.mock import AsyncMock
from app.services.ai_writing_assistant import (
    SuggestionType,
    SuggestionSeverity,
    WriterBlockType,
    WritingSuggestion,
    AutoCompletion,
    StyleAnalysis,
    ConsistencyIssue,
    WritingPrompt,
    PacingAnalysis,
    AssistantSession,
    AIWritingAssistantSystem
)
from datetime import datetime


class TestSuggestionType:
    def test_all_types(self):
        assert SuggestionType.GRAMMAR == "grammar"
        assert SuggestionType.SPELLING == "spelling"
        assert SuggestionType.STYLE == "style"
        assert SuggestionType.PLOT_HOLE == "plot_hole"
        assert SuggestionType.CHARACTER_CONSISTENCY == "character_consistency"
        assert SuggestionType.PACING == "pacing"
        assert SuggestionType.DIALOGUE == "dialogue"
        assert SuggestionType.WORD_CHOICE == "word_choice"
        assert SuggestionType.SENTENCE_STRUCTURE == "sentence_structure"
        assert SuggestionType.SHOW_TELL == "show_tell"


class TestSuggestionSeverity:
    def test_all_severities(self):
        assert SuggestionSeverity.INFO == "info"
        assert SuggestionSeverity.SUGGESTION == "suggestion"
        assert SuggestionSeverity.WARNING == "warning"
        assert SuggestionSeverity.ERROR == "error"


class TestWriterBlockType:
    def test_all_block_types(self):
        assert WriterBlockType.NO_IDEAS == "no_ideas"
        assert WriterBlockType.STUCK_ON_SCENE == "stuck_on_scene"
        assert WriterBlockType.CHARACTER_PROBLEM == "character_problem"
        assert WriterBlockType.PLOT_PROBLEM == "plot_problem"
        assert WriterBlockType.MOTIVATION == "motivation"
        assert WriterBlockType.BURNOUT == "burnout"


class TestWritingSuggestion:
    def test_create_suggestion(self):
        suggestion = WritingSuggestion(
            suggestion_id="suggest_1",
            novel_id="novel_1",
            chapter_number=5,
            suggestion_type=SuggestionType.GRAMMAR,
            severity=SuggestionSeverity.ERROR
        )
        assert suggestion.novel_id == "novel_1"
        assert suggestion.chapter_number == 5
        assert suggestion.accepted is False


class TestAutoCompletion:
    def test_create_completion(self):
        completion = AutoCompletion(
            completion_id="auto_1",
            novel_id="novel_1",
            chapter_number=5,
            text_so_far="The quick brown"
        )
        assert completion.novel_id == "novel_1"
        assert completion.text_so_far == "The quick brown"


class TestStyleAnalysis:
    def test_create_style_analysis(self):
        analysis = StyleAnalysis(
            analysis_id="style_1",
            novel_id="novel_1",
            chapter_number=5
        )
        assert analysis.novel_id == "novel_1"
        assert analysis.avg_sentence_length == 0.0


class TestConsistencyIssue:
    def test_create_consistency_issue(self):
        issue = ConsistencyIssue(
            issue_id="issue_1",
            novel_id="novel_1",
            issue_type="character"
        )
        assert issue.novel_id == "novel_1"
        assert issue.issue_type == "character"
        assert issue.resolved is False


class TestWritingPrompt:
    def test_create_writing_prompt(self):
        prompt = WritingPrompt(
            prompt_id="prompt_1",
            block_type=WriterBlockType.NO_IDEAS,
            prompt_type="question"
        )
        assert prompt.block_type == WriterBlockType.NO_IDEAS
        assert prompt.difficulty == "medium"


class TestPacingAnalysis:
    def test_create_pacing_analysis(self):
        analysis = PacingAnalysis(
            analysis_id="pacing_1",
            novel_id="novel_1",
            chapter_number=5
        )
        assert analysis.novel_id == "novel_1"
        assert analysis.pacing_score == 0.0


class TestAssistantSession:
    def test_create_assistant_session(self):
        session = AssistantSession(
            session_id="session_1",
            user_id="user_1",
            novel_id="novel_1",
            chapter_number=5
        )
        assert session.user_id == "user_1"
        assert session.suggestions_given == 0


# Async tests for system methods

@pytest.mark.asyncio
async def test_analyze_text():
    system = AIWritingAssistantSystem(AsyncMock())
    suggestions = await system.analyze_text(
        "novel_1",
        5,
        "Sample text to analyze",
        [SuggestionType.GRAMMAR, SuggestionType.STYLE]
    )
    assert isinstance(suggestions, list)


@pytest.mark.asyncio
async def test_check_grammar():
    system = AIWritingAssistantSystem(AsyncMock())
    suggestions = await system.check_grammar("The cat sat on the mat.", "novel_1", 5)
    assert isinstance(suggestions, list)


@pytest.mark.asyncio
async def test_suggest_style_improvements():
    system = AIWritingAssistantSystem(AsyncMock())
    suggestions = await system.suggest_style_improvements("The text was written by him.", "novel_1", 5)
    assert isinstance(suggestions, list)


@pytest.mark.asyncio
async def test_detect_plot_holes():
    system = AIWritingAssistantSystem(AsyncMock())
    suggestions = await system.detect_plot_holes("novel_1", 5)
    assert isinstance(suggestions, list)


@pytest.mark.asyncio
async def test_check_character_consistency():
    system = AIWritingAssistantSystem(AsyncMock())
    issues = await system.check_character_consistency("novel_1", 5)
    assert isinstance(issues, list)


@pytest.mark.asyncio
async def test_provide_auto_completion():
    system = AIWritingAssistantSystem(AsyncMock())
    completion = await system.provide_auto_completion("novel_1", 5, "The quick br", 10)
    assert completion.novel_id == "novel_1"
    assert completion.cursor_position == 10


@pytest.mark.asyncio
async def test_analyze_writing_style():
    system = AIWritingAssistantSystem(AsyncMock())
    analysis = await system.analyze_writing_style("novel_1", 5, "Sample text for analysis")
    assert analysis.novel_id == "novel_1"


@pytest.mark.asyncio
async def test_analyze_pacing():
    system = AIWritingAssistantSystem(AsyncMock())
    analysis = await system.analyze_pacing("novel_1", 5, "Action-packed scene text")
    assert analysis.novel_id == "novel_1"


@pytest.mark.asyncio
async def test_check_show_vs_tell():
    system = AIWritingAssistantSystem(AsyncMock())
    suggestions = await system.check_show_vs_tell("He was angry.", "novel_1", 5)
    assert isinstance(suggestions, list)


@pytest.mark.asyncio
async def test_improve_dialogue():
    system = AIWritingAssistantSystem(AsyncMock())
    suggestions = await system.improve_dialogue("Hello there!", "char_1", "novel_1", 5)
    assert isinstance(suggestions, list)


@pytest.mark.asyncio
async def test_suggest_word_choices():
    system = AIWritingAssistantSystem(AsyncMock())
    suggestions = await system.suggest_word_choices("The big dog ran.", "novel_1", 5)
    assert isinstance(suggestions, list)


@pytest.mark.asyncio
async def test_detect_repetition():
    system = AIWritingAssistantSystem(AsyncMock())
    suggestions = await system.detect_repetition("The cat saw the cat. The cat was happy.", "novel_1", 5)
    assert isinstance(suggestions, list)


@pytest.mark.asyncio
async def test_help_with_writers_block():
    system = AIWritingAssistantSystem(AsyncMock())
    prompts = await system.help_with_writers_block(WriterBlockType.NO_IDEAS, "novel_1", "Stuck on chapter 5")
    assert isinstance(prompts, list)


@pytest.mark.asyncio
async def test_generate_writing_prompt():
    system = AIWritingAssistantSystem(AsyncMock())
    prompt = await system.generate_writing_prompt("exercise", "easy")
    assert prompt.prompt_type == "exercise"
    assert prompt.difficulty == "easy"


@pytest.mark.asyncio
async def test_suggest_scene_ideas():
    system = AIWritingAssistantSystem(AsyncMock())
    ideas = await system.suggest_scene_ideas("novel_1", 5, "Hero enters a dark cave")
    assert isinstance(ideas, list)


@pytest.mark.asyncio
async def test_suggest_character_actions():
    system = AIWritingAssistantSystem(AsyncMock())
    actions = await system.suggest_character_actions("char_1", "facing a dragon", "novel_1")
    assert isinstance(actions, list)


@pytest.mark.asyncio
async def test_suggest_plot_twists():
    system = AIWritingAssistantSystem(AsyncMock())
    twists = await system.suggest_plot_twists("novel_1", 10, "Hero wins the battle")
    assert isinstance(twists, list)


@pytest.mark.asyncio
async def test_start_assistant_session():
    system = AIWritingAssistantSystem(AsyncMock())
    session = await system.start_assistant_session("user_1", "novel_1", 5)
    assert session.user_id == "user_1"
    assert session.novel_id == "novel_1"


@pytest.mark.asyncio
async def test_end_assistant_session():
    system = AIWritingAssistantSystem(AsyncMock())
    session = await system.end_assistant_session("session_1", 4.5)
    assert session.session_id == "session_1"
    assert session.helpful_rating == 4.5


@pytest.mark.asyncio
async def test_accept_suggestion():
    system = AIWritingAssistantSystem(AsyncMock())
    suggestion = await system.accept_suggestion("suggest_1")
    assert suggestion.accepted is True


@pytest.mark.asyncio
async def test_dismiss_suggestion():
    system = AIWritingAssistantSystem(AsyncMock())
    suggestion = await system.dismiss_suggestion("suggest_1")
    assert suggestion.dismissed is True


@pytest.mark.asyncio
async def test_get_session_stats():
    system = AIWritingAssistantSystem(AsyncMock())
    session = await system.get_session_stats("session_1")
    assert session.session_id == "session_1"


@pytest.mark.asyncio
async def test_provide_sentence_suggestions():
    system = AIWritingAssistantSystem(AsyncMock())
    suggestions = await system.provide_sentence_suggestions("The quick brown fox j", "novel_1", 5)
    assert isinstance(suggestions, list)


@pytest.mark.asyncio
async def test_suggest_paragraph_structure():
    system = AIWritingAssistantSystem(AsyncMock())
    suggestions = await system.suggest_paragraph_structure("Long paragraph text here...", "novel_1", 5)
    assert isinstance(suggestions, list)


@pytest.mark.asyncio
async def test_analyze_sentence_variety():
    system = AIWritingAssistantSystem(AsyncMock())
    analysis = await system.analyze_sentence_variety("Sample text. With multiple sentences! Of varying types?", "novel_1")
    assert isinstance(analysis, dict)


@pytest.mark.asyncio
async def test_suggest_transitions():
    system = AIWritingAssistantSystem(AsyncMock())
    transitions = await system.suggest_transitions("Scene 1 ending", "Scene 2 beginning", "novel_1")
    assert isinstance(transitions, list)


@pytest.mark.asyncio
async def test_detect_clichés():
    system = AIWritingAssistantSystem(AsyncMock())
    suggestions = await system.detect_clichés("It was a dark and stormy night.", "novel_1", 5)
    assert isinstance(suggestions, list)


@pytest.mark.asyncio
async def test_strengthen_verbs():
    system = AIWritingAssistantSystem(AsyncMock())
    suggestions = await system.strengthen_verbs("He went to the store quickly.", "novel_1", 5)
    assert isinstance(suggestions, list)


@pytest.mark.asyncio
async def test_improve_descriptions():
    system = AIWritingAssistantSystem(AsyncMock())
    improvements = await system.improve_descriptions("The room was nice.", "bedroom", "novel_1")
    assert isinstance(improvements, list)


@pytest.mark.asyncio
async def test_check_point_of_view():
    system = AIWritingAssistantSystem(AsyncMock())
    suggestions = await system.check_point_of_view("Sample text from first person POV", "novel_1", "first_person")
    assert isinstance(suggestions, list)


@pytest.mark.asyncio
async def test_suggest_sensory_details():
    system = AIWritingAssistantSystem(AsyncMock())
    details = await system.suggest_sensory_details("The forest scene", "ancient forest", "novel_1")
    assert isinstance(details, list)


@pytest.mark.asyncio
async def test_analyze_emotional_impact():
    system = AIWritingAssistantSystem(AsyncMock())
    analysis = await system.analyze_emotional_impact("Tear-jerking text here", "sadness")
    assert isinstance(analysis, dict)


@pytest.mark.asyncio
async def test_provide_feedback():
    system = AIWritingAssistantSystem(AsyncMock())
    feedback = await system.provide_feedback("Chapter text", "constructive", "novel_1")
    assert isinstance(feedback, list)
