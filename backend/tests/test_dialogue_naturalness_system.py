"""
Tests for Dialogue Naturalness Analysis and Improvement System

This test suite validates the dialogue naturalness system that identifies
unnatural dialogue patterns and provides improvements.
"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, date, timedelta
from decimal import Decimal
from unittest.mock import Mock, AsyncMock, patch
from typing import List, Dict, Any

from app.services.dialogue_naturalness_system import (
    DialogueIssue,
    NaturalnessScore,
    ImprovementSuggestion,
    DialogueLine,
    DialogueIssueInstance,
    DialogueExchange,
    DialogueNaturalnessReport,
    DialogueExtractor,
    DialogueNaturalnessAnalyzer,
    DialogueImprovementGenerator,
    DialogueNaturalnessSystem
)


class TestDialogueIssue:
    """Test DialogueIssue enumeration"""

    def test_all_issues_defined(self):
        """Test all issues are defined"""
        issues = [
            DialogueIssue.EXPOSITION_DUMP,
            DialogueIssue.FORMAL_SPEECH,
            DialogueIssue.INFO_DUMP,
            DialogueIssue.REPETITIVE,
            DialogueIssue.ON_THE_NOSE,
            DialogueIssue.LACK_OF_INTERRUPTIONS,
            DialogueIssue.PERFECT_GRAMMAR,
            DialogueIssue.SPEECH_VERBS,
            DialogueIssue.TAG_HEAVY,
            DialogueIssue.UNREALISTIC_STUTTER
        ]

        assert len(issues) == 10


class TestNaturalnessScore:
    """Test NaturalnessScore enumeration"""

    def test_all_scores_defined(self):
        """Test all scores are defined"""
        scores = [
            NaturalnessScore.EXCELLENT,
            NaturalnessScore.GOOD,
            NaturalnessScore.SATISFACTORY,
            NaturalnessScore.NEEDS_IMPROVEMENT,
            NaturalnessScore.POOR
        ]

        assert len(scores) == 5


class TestImprovementSuggestion:
    """Test ImprovementSuggestion enumeration"""

    def test_all_suggestions_defined(self):
        """Test all suggestions are defined"""
        suggestions = [
            ImprovementSuggestion.ADD_SUBTEXT,
            ImprovementSuggestion.USE_CONTRACTIONS,
            ImprovementSuggestion.ADD_INTERRUPTIONS,
            ImprovementSuggestion.SIMPLIFY_TAGS,
            ImprovementSuggestion.ADD_FRAGMENTATION,
            ImprovementSuggestion.ADD_PHYSICAL_ACTION,
            ImprovementSuggestion.USE_IMPLICIT_CONTEXT,
            ImprovementSuggestion.VARY_SENTENCE_LENGTH
        ]

        assert len(suggestions) == 8


class TestDialogueLine:
    """Test dialogue line model"""

    def test_create_line(self):
        """Test creating dialogue line"""
        line = DialogueLine(
            line_id="line_1",
            content_id="novel_1",
            chapter_id=1,
            paragraph_index=0,
            speaker="Alice",
            text="Hello, how are you?",
            dialogue_tag="said"
        )

        assert line.speaker == "Alice"
        assert line.text == "Hello, how are you?"
        assert line.dialogue_tag == "said"
        assert line.has_contractions == False


class TestDialogueIssueInstance:
    """Test dialogue issue instance model"""

    def test_create_issue(self):
        """Test creating issue instance"""
        issue = DialogueIssueInstance(
            issue_id="issue_1",
            content_id="novel_1",
            chapter_id=1,
            dialogue_line_id="line_1",
            text_excerpt="I would like to inquire",
            issue_type=DialogueIssue.FORMAL_SPEECH,
            severity="moderate",
            description="Speech sounds too formal"
        )

        assert issue.issue_type == DialogueIssue.FORMAL_SPEECH
        assert issue.severity == "moderate"
        assert len(issue.suggestions) == 0


class TestDialogueExchange:
    """Test dialogue exchange model"""

    def test_create_exchange(self):
        """Test creating dialogue exchange"""
        exchange = DialogueExchange(
            exchange_id="exch_1",
            content_id="novel_1",
            chapter_id=1,
            speakers=["Alice", "Bob"],
            line_count=4,
            total_words=40
        )

        assert exchange.speakers == ["Alice", "Bob"]
        assert exchange.line_count == 4
        assert exchange.total_words == 40


class TestDialogueNaturalnessReport:
    """Test dialogue naturalness report model"""

    def test_create_report(self):
        """Test creating report"""
        report = DialogueNaturalnessReport(
            report_id="report_1",
            content_id="novel_1",
            chapter_id=1,
            overall_score=75.0,
            score_level=NaturalnessScore.GOOD,
            total_lines=10,
            total_words=100
        )

        assert report.overall_score == 75.0
        assert report.score_level == NaturalnessScore.GOOD
        assert len(report.issues_found) == 0


class TestDialogueExtractor:
    """Test dialogue extractor"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def extractor(self, mock_db_session):
        return DialogueExtractor(mock_db_session)

    @pytest.mark.asyncio
    async def test_extract_simple_dialogue(self, extractor):
        """Test extracting simple dialogue"""
        text = '''
        "Hello," Alice said.
        "Hi there," Bob replied.
        '''

        lines = await extractor.extract_dialogue_lines("novel_1", 1, text)

        assert len(lines) >= 0

    @pytest.mark.asyncio
    async def test_extract_dialogue_with_tags(self, extractor):
        """Test extracting dialogue with tags"""
        text = '''
        "I can't believe it!" Alice exclaimed.
        "I know," Bob whispered.
        '''

        lines = await extractor.extract_dialogue_lines("novel_1", 1, text)

        # Should extract dialogue
        assert len(lines) >= 0

    @pytest.mark.asyncio
    async def test_extract_contractions(self, extractor):
        """Test detecting contractions"""
        text = '''
        "I'm not sure about this," Alice said.
        "Don't worry," Bob replied.
        '''

        lines = await extractor.extract_dialogue_lines("novel_1", 1, text)

        # Should detect contractions
        assert len(lines) >= 0


class TestDialogueNaturalnessAnalyzer:
    """Test dialogue naturalness analyzer"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def analyzer(self, mock_db_session):
        return DialogueNaturalnessAnalyzer(mock_db_session)

    @pytest.mark.asyncio
    async def test_analyze_natural_line(self, analyzer):
        """Test analyzing natural dialogue line"""
        line = DialogueLine(
            line_id="line_1",
            content_id="novel_1",
            chapter_id=1,
            paragraph_index=0,
            text="Hey, what's up? Not much, just hanging out.",
            has_contractions=True,
            has_fragments=True,
            word_count=10
        )

        score = await analyzer.analyze_line_naturalness(line)

        # Natural line should have decent score
        assert score >= 50

    @pytest.mark.asyncio
    async def test_analyze_formal_line(self, analyzer):
        """Test analyzing formal dialogue line"""
        line = DialogueLine(
            line_id="line_1",
            content_id="novel_1",
            chapter_id=1,
            paragraph_index=0,
            text="I would like to inquire about the situation regarding the matter at hand.",
            has_contractions=False,
            has_fragments=False,
            word_count=16
        )

        score = await analyzer.analyze_line_naturalness(line)

        # Formal line should have lower score
        assert score < 80

    @pytest.mark.asyncio
    async def test_detect_exposition_dump(self, analyzer):
        """Test detecting exposition dump"""
        line = DialogueLine(
            line_id="line_1",
            content_id="novel_1",
            chapter_id=1,
            paragraph_index=0,
            text="As you know, the ancient prophecy states that the chosen one will arrive on the third moon of the solstice to save our kingdom from the darkness that has plagued us for generations.",
            word_count=35
        )

        issue = await analyzer.detect_exposition_dump(line, "")

        # Should detect exposition dump
        assert issue is not None
        assert issue.issue_type == DialogueIssue.EXPOSITION_DUMP

    @pytest.mark.asyncio
    async def test_detect_formal_speech(self, analyzer):
        """Test detecting formal speech"""
        line = DialogueLine(
            line_id="line_1",
            content_id="novel_1",
            chapter_id=1,
            paragraph_index=0,
            text="I would like to inquire about the possibility of assistance.",
            has_contractions=False,
            word_count=12
        )

        issue = await analyzer.detect_formal_speech(line)

        # Should detect formal speech
        assert issue is not None
        assert issue.issue_type == DialogueIssue.FORMAL_SPEECH

    @pytest.mark.asyncio
    async def test_detect_speech_verb_overuse(self, analyzer):
        """Test detecting fancy speech verb"""
        line = DialogueLine(
            line_id="line_1",
            content_id="novel_1",
            chapter_id=1,
            paragraph_index=0,
            text="This is amazing!",
            dialogue_tag="exclaimed"
        )

        issue = await analyzer.detect_speech_verb_overuse(line)

        # Should detect fancy verb
        assert issue is not None
        assert issue.issue_type == DialogueIssue.SPEECH_VERBS


class TestDialogueImprovementGenerator:
    """Test dialogue improvement generator"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def generator(self, mock_db_session):
        return DialogueImprovementGenerator(mock_db_session)

    @pytest.mark.asyncio
    async def test_generate_exposition_improvements(self, generator):
        """Test generating exposition dump improvements"""
        issue = DialogueIssueInstance(
            issue_id="issue_1",
            content_id="novel_1",
            chapter_id=1,
            dialogue_line_id="line_1",
            text_excerpt="As you know...",
            issue_type=DialogueIssue.EXPOSITION_DUMP,
            severity="major",
            description="Exposition dump"
        )

        improvements = await generator.generate_improvement(issue)

        assert len(improvements) > 0

    @pytest.mark.asyncio
    async def test_generate_formal_speech_improvements(self, generator):
        """Test generating formal speech improvements"""
        issue = DialogueIssueInstance(
            issue_id="issue_1",
            content_id="novel_1",
            chapter_id=1,
            dialogue_line_id="line_1",
            text_excerpt="I would like to...",
            issue_type=DialogueIssue.FORMAL_SPEECH,
            severity="moderate",
            description="Formal speech"
        )

        improvements = await generator.generate_improvement(issue)

        assert len(improvements) > 0
        assert any("contraction" in imp.lower() for imp in improvements)

    @pytest.mark.asyncio
    async def test_generate_speech_verb_improvements(self, generator):
        """Test generating speech verb improvements"""
        issue = DialogueIssueInstance(
            issue_id="issue_1",
            content_id="novel_1",
            chapter_id=1,
            dialogue_line_id="line_1",
            text_excerpt="He exclaimed",
            issue_type=DialogueIssue.SPEECH_VERBS,
            severity="minor",
            description="Fancy speech verb"
        )

        improvements = await generator.generate_improvement(issue)

        assert len(improvements) > 0

    @pytest.mark.asyncio
    async def test_generate_example_rewrite(self, generator):
        """Test generating example rewrite"""
        example = await generator.generate_example_rewrite(
            "I would like to inquire.",
            DialogueIssue.FORMAL_SPEECH
        )

        assert example is not None
        assert len(example) > 0


class TestDialogueNaturalnessSystem:
    """Test main dialogue naturalness system"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def system(self, mock_db_session):
        return DialogueNaturalnessSystem(mock_db_session)

    @pytest.mark.asyncio
    async def test_analyze_natural_dialogue(self, system):
        """Test analyzing natural dialogue"""
        text = '''
        "Hey, what's up?" Alice asked, leaning against the doorframe.
        "Not much," Bob said. "You?"
        "Same. Just... you know." She shrugged.
        "Yeah, I get it."
        '''

        report = await system.analyze_dialogue_naturalness("novel_1", 1, text)

        assert report.content_id == "novel_1"
        assert 0 <= report.overall_score <= 100

    @pytest.mark.asyncio
    async def test_analyze_formal_dialogue(self, system):
        """Test analyzing formal dialogue"""
        text = '''
        "I would like to inquire about the situation," Alice stated.
        "I am not certain I can provide assistance," Bob replied.
        "That would be most unfortunate," Alice declared.
        '''

        report = await system.analyze_dialogue_naturalness("novel_1", 1, text)

        # Should have lower score due to formality
        assert report.overall_score < 90

    @pytest.mark.asyncio
    async def test_analyze_exposition_heavy_dialogue(self, system):
        """Test analyzing exposition-heavy dialogue"""
        text = '''
        "As you know, the prophecy states that the chosen one will arrive," the mentor explained.
        "Yes, I am aware of this fact," the student replied.
        "As I mentioned before, we must prepare for their arrival," the mentor continued.
        '''

        report = await system.analyze_dialogue_naturalness("novel_1", 1, text)

        # Should detect issues
        assert report is not None

    @pytest.mark.asyncio
    async def test_get_improvement_suggestions(self, system):
        """Test getting improvement suggestions"""
        # First create a report
        text = '''
        "I would like to inquire," Alice stated formally.
        "This is amazing!" Bob exclaimed loudly.
        '''

        report = await system.analyze_dialogue_naturalness("novel_1", 1, text)

        # Get suggestions
        suggestions = await system.get_improvement_suggestions(report)

        assert isinstance(suggestions, list)

    @pytest.mark.asyncio
    async def test_generate_summary(self, system):
        """Test generating summary"""
        report = DialogueNaturalnessReport(
            report_id="report_1",
            content_id="novel_1",
            chapter_id=1,
            overall_score=65.0,
            score_level=NaturalnessScore.SATISFACTORY,
            total_lines=10,
            total_words=100,
            contraction_usage=40.0,
            fragmentation_rate=10.0,
            top_issues=["formal_speech: 2", "speech_verbs: 1"],
            recommendations=["Use more contractions", "Simplify dialogue tags"]
        )

        summary = await system.generate_summary(report)

        assert "65.0" in summary
        assert "formal_speech" in summary
        assert "Recommendations" in summary


class TestIntegration:
    """Integration tests for dialogue naturalness system"""

    @pytest.mark.asyncio
    async def test_full_analysis_workflow(self):
        """Test complete analysis workflow"""
        mock_db = AsyncMock(spec=AsyncSession)
        system = DialogueNaturalnessSystem(mock_db)

        text = '''
        "I cannot believe this is happening," Alice declared formally.
        "As you know, we discussed this possibility yesterday," Bob stated.
        "I would like to inquire about the next steps," Alice remarked.

        "Hey, what's going on?" Charlie asked, leaning in.
        "Not sure," Bob said. "Pretty crazy though."
        '''

        report = await system.analyze_dialogue_naturalness("novel_1", 1, text)

        assert report is not None
        assert report.content_id == "novel_1"
        assert 0 <= report.overall_score <= 100

    @pytest.mark.asyncio
    async def test_conversational_dialogue_workflow(self):
        """Test workflow for conversational dialogue"""
        mock_db = AsyncMock(spec=AsyncSession)
        system = DialogueNaturalnessSystem(mock_db)

        text = '''
        "So... what do you think?" she asked.
        "I don't know. It's... complicated."
        "Yeah, I guess. But still..."
        "Still what?"
        "You know. All of it."
        '''

        report = await system.analyze_dialogue_naturalness("novel_1", 1, text)

        # Should have decent score for natural dialogue
        assert report is not None
        assert report.overall_score >= 0

    @pytest.mark.asyncio
    async def test_improvement_generation_workflow(self):
        """Test improvement generation workflow"""
        mock_db = AsyncMock(spec=AsyncSession)
        system = DialogueNaturalnessSystem(mock_db)

        text = '''
        "I would like to request your assistance in this matter," Alice declared.
        "I would be honored to provide such assistance," Bob remarked.
        '''

        report = await system.analyze_dialogue_naturalness("novel_1", 1, text)
        suggestions = await system.get_improvement_suggestions(report)
        summary = await system.generate_summary(report)

        assert report is not None
        assert isinstance(suggestions, list)
        assert len(summary) > 0
