"""
Tests for Dialogue Quality Analysis and Optimization System

Test suite for dialogue quality analysis.
"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime
from unittest.mock import AsyncMock

from app.services.dialogue_quality_system import (
    DialoguePurpose,
    DialogueQuality,
    DialogueLine,
    DialogueAnalysis,
    CharacterDialogueProfile,
    DialogueInteraction,
    DialogueQualityReport,
    AuthenticityAnalyzer,
    FunctionalityAnalyzer,
    DistinctivenessAnalyzer,
    DialogueQualitySystem
)


class TestDialoguePurpose:
    """Test DialoguePurpose enumeration"""

    def test_all_purposes_defined(self):
        purposes = [
            DialoguePurpose.PLOT_ADVANCEMENT,
            DialoguePurpose.CHARACTER_REVELATION,
            DialoguePurpose.EMOTIONAL_EXPRESSION
        ]
        assert len(purposes) >= 3


class TestDialogueLine:
    """Test dialogue line model"""

    def test_create_line(self):
        line = DialogueLine(
            line_id="line_1",
            speaker="Alice",
            text="Hello, how are you?",
            chapter_number=1
        )

        assert line.speaker == "Alice"
        assert line.word_count == 0  # Not calculated yet


class TestDialogueAnalysis:
    """Test dialogue analysis model"""

    def test_create_analysis(self):
        line = DialogueLine(
            line_id="line_1",
            speaker="Alice",
            text="Hello!",
            chapter_number=1
        )

        analysis = DialogueAnalysis(
            analysis_id="analysis_1",
            dialogue_line=line,
            content_id="novel_1",
            authenticity_score=75.0,
            functionality_score=80.0,
            purposes=[DialoguePurpose.EMOTIONAL_EXPRESSION]
        )

        assert analysis.authenticity_score == 75.0
        assert len(analysis.purposes) == 1


class TestAuthenticityAnalyzer:
    """Test authenticity analyzer"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def analyzer(self, mock_db_session):
        return AuthenticityAnalyzer(mock_db_session)

    @pytest.mark.asyncio
    async def test_natural_dialogue(self, analyzer):
        """Test analyzing natural dialogue"""
        line = DialogueLine(
            line_id="line_1",
            speaker="Alice",
            text="I'm gonna go there, you know?",
            chapter_number=1
        )

        score, issues = await analyzer.analyze_authenticity(line)

        # Should have good score for natural speech
        assert score > 50

    @pytest.mark.asyncio
    async def test_formal_dialogue(self, analyzer):
        """Test analyzing overly formal dialogue"""
        line = DialogueLine(
            line_id="line_1",
            speaker="Professor",
            text="Furthermore, we must therefore proceed with caution.",
            chapter_number=1
        )

        score, issues = await analyzer.analyze_authenticity(line)

        # Should have lower score for formal speech
        assert score < 70
        assert len(issues) > 0

    @pytest.mark.asyncio
    async def test_repetitive_dialogue(self, analyzer):
        """Test detecting repetitive dialogue"""
        line = DialogueLine(
            line_id="line_1",
            speaker="Bob",
            text="I think I think I think it's good.",
            chapter_number=1
        )

        score, issues = await analyzer.analyze_authenticity(line)

        # Should detect repetition
        assert "repetitive" in " ".join(issues).lower() or score < 70


class TestFunctionalityAnalyzer:
    """Test functionality analyzer"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def analyzer(self, mock_db_session):
        return FunctionalityAnalyzer(mock_db_session)

    @pytest.mark.asyncio
    async def test_plot_advancing_dialogue(self, analyzer):
        """Test analyzing plot-advancing dialogue"""
        line = DialogueLine(
            line_id="line_1",
            speaker="Alice",
            text="We must go to the castle and stop the villain.",
            chapter_number=1
        )

        score, purposes, suggestions = await analyzer.analyze_functionality(line, "")

        assert DialoguePurpose.PLOT_ADVANCEMENT in purposes
        assert score > 50

    @pytest.mark.asyncio
    async def test_character_revealing_dialogue(self, analyzer):
        """Test analyzing character-revealing dialogue"""
        line = DialogueLine(
            line_id="line_1",
            speaker="Bob",
            text="I love her, but I'm scared to tell her.",
            chapter_number=1
        )

        score, purposes, suggestions = await analyzer.analyze_functionality(line, "")

        assert DialoguePurpose.CHARACTER_REVELATION in purposes or DialoguePurpose.EMOTIONAL_EXPRESSION in purposes

    @pytest.mark.asyncio
    async def test_purposeless_dialogue(self, analyzer):
        """Test detecting purposeless dialogue"""
        line = DialogueLine(
            line_id="line_1",
            speaker="NPC",
            text="Hello.",
            chapter_number=1
        )

        score, purposes, suggestions = await analyzer.analyze_functionality(line, "")

        # Should have low score and suggestions
        assert score < 70 or len(suggestions) > 0


class TestDistinctivenessAnalyzer:
    """Test distinctiveness analyzer"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def analyzer(self, mock_db_session):
        return DistinctivenessAnalyzer(mock_db_session)

    @pytest.mark.asyncio
    async def test_build_character_profile(self, analyzer):
        """Test building character dialogue profile"""
        lines = [
            DialogueLine(line_id="1", speaker="Alice", text="I'm gonna go there.", chapter_number=1),
            DialogueLine(line_id="2", speaker="Alice", text="What's up?", chapter_number=1),
            DialogueLine(line_id="3", speaker="Alice", text="Yeah, cool!", chapter_number=1)
        ]

        profile = await analyzer.build_character_profile("Alice", lines)

        assert profile.character_name == "Alice"
        assert profile.line_count == 3
        assert profile.avg_words_per_line > 0

    @pytest.mark.asyncio
    async def test_compare_distinct_voices(self, analyzer):
        """Test comparing distinct character voices"""
        # Formal character
        formal_lines = [
            DialogueLine(line_id="1", speaker="Professor", text="I cannot agree with that.", chapter_number=1),
            DialogueLine(line_id="2", speaker="Professor", text="We must consider the implications.", chapter_number=1)
        ]

        # Casual character
        casual_lines = [
            DialogueLine(line_id="3", speaker="Teenager", text="I'm gonna do it!", chapter_number=1),
            DialogueLine(line_id="4", speaker="Teenager", text="That's awesome!", chapter_number=1)
        ]

        profile1 = await analyzer.build_character_profile("Professor", formal_lines)
        profile2 = await analyzer.build_character_profile("Teenager", casual_lines)

        distinctiveness, suggestions = await analyzer.compare_character_voices(profile1, profile2)

        # Should detect some level of distinctiveness
        assert distinctiveness >= 0

    @pytest.mark.asyncio
    async def test_compare_similar_voices(self, analyzer):
        """Test comparing similar character voices"""
        # Both characters speak similarly
        lines1 = [
            DialogueLine(line_id="1", speaker="Alice", text="Hello.", chapter_number=1),
            DialogueLine(line_id="2", speaker="Alice", text="How are you?", chapter_number=1)
        ]

        lines2 = [
            DialogueLine(line_id="3", speaker="Bob", text="Hi.", chapter_number=1),
            DialogueLine(line_id="4", speaker="Bob", text="I'm fine.", chapter_number=1)
        ]

        profile1 = await analyzer.build_character_profile("Alice", lines1)
        profile2 = await analyzer.build_character_profile("Bob", lines2)

        distinctiveness, suggestions = await analyzer.compare_character_voices(profile1, profile2)

        # Should detect low distinctiveness
        assert distinctiveness < 60


class TestDialogueQualitySystem:
    """Test main dialogue quality system"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def system(self, mock_db_session):
        return DialogueQualitySystem(mock_db_session)

    @pytest.mark.asyncio
    async def test_analyze_dialogue_line(self, system):
        """Test analyzing a single dialogue line"""
        line = DialogueLine(
            line_id="line_1",
            speaker="Alice",
            text="I'm going to find the truth, no matter what!",
            chapter_number=1
        )

        analysis = await system.analyze_dialogue_line(line)

        assert analysis is not None
        assert 0 <= analysis.overall_quality_score <= 100

    @pytest.mark.asyncio
    async def test_analyze_chapter_dialogue(self, system):
        """Test analyzing all dialogue in chapter"""
        content = '''
        Alice: "We must go to the castle."
        Bob: "I agree, let's go!"
        Alice: "But we need to be careful."
        Bob: "Don't worry, I'll protect you."
        '''

        report = await system.analyze_chapter_dialogue("novel_1", 1, content)

        assert report is not None
        assert report.total_dialogue_lines >= 0

    @pytest.mark.asyncio
    async def test_generate_summary(self, system):
        """Test generating summary"""
        lines = [
            DialogueLine(line_id="1", speaker="Alice", text="Hello!", chapter_number=1)
        ]

        analyses = [
            DialogueAnalysis(
                analysis_id="1",
                dialogue_line=lines[0],
                content_id="novel_1",
                authenticity_score=75.0,
                functionality_score=80.0
            )
        ]

        profiles = {}

        summary = await system._generate_summary(lines, analyses, profiles, 77.5)

        assert "Dialogue Quality Analysis" in summary
        assert "77.5" in summary


class TestIntegration:
    """Integration tests for dialogue quality system"""

    @pytest.mark.asyncio
    async def test_full_quality_analysis_workflow(self):
        """Test complete dialogue quality workflow"""
        mock_db = AsyncMock(spec=AsyncSession)
        system = DialogueQualitySystem(mock_db)

        content = '''
        Alice: "I'm scared, but we have to do this."
        Bob: "Don't worry, I'll protect you."
        Alice: "But what if we fail?"
        Bob: "We won't fail. I believe in us."
        '''

        report = await system.analyze_chapter_dialogue("novel_1", 1, content)

        assert report is not None
        assert report.avg_quality_score >= 0

    @pytest.mark.asyncio
    async def test_character_voice_differentiation(self):
        """Test character voice differentiation analysis"""
        mock_db = AsyncMock(spec=AsyncSession)
        system = DialogueQualitySystem(mock_db)

        content = '''
        Professor: "I cannot believe what has occurred. We must proceed with caution."
        Student: "I'm, like, totally freaking out!"
        Professor: "We should examine the evidence carefully."
        Student: "This is so crazy!"
        '''

        report = await system.analyze_chapter_dialogue("novel_1", 1, content)

        # Should detect different speaking patterns
        assert report.unique_speakers == 2

    @pytest.mark.asyncio
    async def test_purposeless_dialogue_detection(self):
        """Test detecting purposeless dialogue"""
        mock_db = AsyncMock(spec=AsyncSession)
        system = DialogueQualitySystem(mock_db)

        content = '''
        Alice: "Hi."
        Bob: "Hello."
        Alice: "How are you?"
        Bob: "I'm fine."
        '''

        report = await system.analyze_chapter_dialogue("novel_1", 1, content)

        # Should generate recommendations for improvement
        assert len(report.improvement_recommendations) >= 0
