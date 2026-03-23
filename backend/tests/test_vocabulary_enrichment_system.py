"""
Tests for Vocabulary Richness Analysis and Enhancement System

Test suite for vocabulary analysis and enhancement features.
"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime
from unittest.mock import AsyncMock
from typing import List, Dict, Any

from app.services.vocabulary_enrichment_system import (
    VocabularyIssue,
    WordStrength,
    EnhancementType,
    VocabularyRichnessReport,
    VocabularyAnalyzer,
    VocabularyEnhancer,
    VocabularyEnrichmentSystem
)


class TestVocabularyIssue:
    """Test VocabularyIssue enumeration"""

    def test_all_issues_defined(self):
        issues = [
            VocabularyIssue.REPETITIVE_WORDS,
            VocabularyIssue.WEAK_WORDS,
            VocabularyIssue.PASSIVE_VERBS,
            VocabularyIssue.ADVERB_OVERUSE
        ]
        assert len(issues) >= 4


class TestWordStrength:
    """Test WordStrength enumeration"""

    def test_all_strengths_defined(self):
        strengths = [
            WordStrength.STRONG,
            WordStrength.MODERATE,
            WordStrength.WEAK
        ]
        assert len(strengths) == 3


class TestEnhancementType:
    """Test EnhancementType enumeration"""

    def test_all_types_defined(self):
        types = [
            EnhancementType.STRONGER_VERB,
            EnhancementType.MORE_SPECIFIC_ADJECTIVE,
            EnhancementType.REMOVE_ADVERB
        ]
        assert len(types) >= 3


class TestVocabularyRichnessReport:
    """Test vocabulary richness report model"""

    def test_create_report(self):
        report = VocabularyRichnessReport(
            report_id="report_1",
            content_id="novel_1",
            chapter_id=1,
            richness_score=75.0,
            unique_word_count=200,
            total_word_count=500,
            vocabulary_diversity=0.4
        )

        assert report.richness_score == 75.0
        assert report.vocabulary_diversity == 0.4


class TestVocabularyAnalyzer:
    """Test vocabulary analyzer"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def analyzer(self, mock_db_session):
        return VocabularyAnalyzer(mock_db_session)

    @pytest.mark.asyncio
    async def test_analyze_rich_vocabulary(self, analyzer):
        """Test analyzing rich vocabulary"""
        text = "The magnificent elephant ambled gracefully through the verdant jungle. Its colossal trunk investigated exotic blossoms."

        report = await analyzer.analyze_vocabulary_richness("novel_1", 1, text)

        assert report.content_id == "novel_1"
        assert report.richness_score > 50

    @pytest.mark.asyncio
    async def test_analyze_weak_vocabulary(self, analyzer):
        """Test analyzing weak vocabulary"""
        text = "He went to the place. It was very good. He did a thing. He got a stuff. He saw a thing."

        report = await analyzer.analyze_vocabulary_richness("novel_1", 1, text)

        # Should detect weak words
        assert report.weak_word_percentage > 10
        assert len(report.weak_words_used) > 0

    @pytest.mark.asyncio
    async def test_detect_repetitive_words(self, analyzer):
        """Test detecting repetitive words"""
        text = "The handsome prince walked through the beautiful forest. The handsome prince saw a magnificent castle. The handsome prince entered the magnificent castle. The handsome prince met the beautiful princess. The handsome prince danced with the beautiful princess. The handsome prince married the beautiful princess. The handsome prince lived happily with the beautiful princess."

        report = await analyzer.analyze_vocabulary_richness("novel_1", 1, text)

        # Should detect repetitive words (handsome, beautiful, magnificent appear 6+ times and are >3 letters)
        assert any(issue.issue_type == VocabularyIssue.REPETITIVE_WORDS for issue in report.vocabulary_issues)


class TestVocabularyEnhancer:
    """Test vocabulary enhancer"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def enhancer(self, mock_db_session):
        return VocabularyEnhancer(mock_db_session)

    @pytest.mark.asyncio
    async def test_suggest_stronger_verb_went(self, enhancer):
        """Test suggesting stronger verb for 'went'"""
        suggestions = await enhancer.suggest_stronger_verb("went", "")

        assert len(suggestions) > 0
        assert any(s in ['rushed', 'stormed', 'marched', 'strolled'] for s in suggestions)

    @pytest.mark.asyncio
    async def test_suggest_stronger_verb_said(self, enhancer):
        """Test suggesting stronger verb for 'said'"""
        suggestions = await enhancer.suggest_stronger_verb("said", "")

        assert len(suggestions) > 0
        assert any(s in ['whispered', 'shouted', 'muttered', 'exclaimed'] for s in suggestions)

    @pytest.mark.asyncio
    async def test_suggest_remove_adverb(self, enhancer):
        """Test suggesting adverb removal"""
        suggestions = await enhancer.suggest_remove_adverb("quickly ran")

        assert len(suggestions) > 0

    @pytest.mark.asyncio
    async def test_suggest_specific_adjective(self, enhancer):
        """Test suggesting specific adjectives"""
        suggestions = await enhancer.suggest_specific_adjective("good")

        assert len(suggestions) > 0
        assert any(s in ['excellent', 'outstanding', 'superb'] for s in suggestions)


class TestVocabularyEnrichmentSystem:
    """Test main vocabulary enrichment system"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def system(self, mock_db_session):
        return VocabularyEnrichmentSystem(mock_db_session)

    @pytest.mark.asyncio
    async def test_analyze_vocabulary(self, system):
        """Test analyzing vocabulary"""
        text = "The magnificent creature explored the vibrant landscape."

        report = await system.analyze_vocabulary("novel_1", 1, text)

        assert report.content_id == "novel_1"
        assert 0 <= report.richness_score <= 100

    @pytest.mark.asyncio
    async def test_get_enhancement_suggestions(self, system):
        """Test getting enhancement suggestions"""
        text = "He went to the place. It was very good. He quickly ran to the house."

        report = await system.analyze_vocabulary("novel_1", 1, text)
        suggestions = await system.get_enhancement_suggestions(report)

        assert isinstance(suggestions, list)

    @pytest.mark.asyncio
    async def test_generate_summary(self, system):
        """Test generating summary"""
        report = VocabularyRichnessReport(
            report_id="report_1",
            content_id="novel_1",
            chapter_id=1,
            richness_score=65.0,
            unique_word_count=150,
            total_word_count=400,
            vocabulary_diversity=0.375,
            weak_word_percentage=15.0,
            adverb_percentage=8.0,
            passive_voice_percentage=10.0,
            top_words=[("the", 20), ("he", 10)],
            weak_words_used=["went", "got", "did"],
            top_issues=["weak_words: 1"],
            recommendations=["Use stronger verbs"]
        )

        summary = await system.generate_summary(report)

        assert "65.0" in summary
        assert "weak_words" in summary
        assert "Recommendations" in summary


class TestIntegration:
    """Integration tests for vocabulary system"""

    @pytest.mark.asyncio
    async def test_full_analysis_workflow(self):
        """Test complete analysis workflow"""
        mock_db = AsyncMock(spec=AsyncSession)
        system = VocabularyEnrichmentSystem(mock_db)

        text = """
        The magnificent elephant ambled gracefully through the verdant jungle.
        She went to the place and saw a very big tree.
        It was a good day, so she felt happy.
        She quickly ran to her friends.
        """

        report = await system.analyze_vocabulary("novel_1", 1, text)

        assert report is not None
        assert report.content_id == "novel_1"
        assert 0 <= report.richness_score <= 100

    @pytest.mark.asyncio
    async def test_weak_vocabulary_detection(self):
        """Test detection of weak vocabulary"""
        mock_db = AsyncMock(spec=AsyncSession)
        system = VocabularyEnrichmentSystem(mock_db)

        text = "He went to the place. He got a thing. He did a stuff. He saw a thing. He was very happy. It was really good. It was quite nice."

        report = await system.analyze_vocabulary("novel_1", 1, text)

        # Should detect weak vocabulary
        assert report.weak_word_percentage > 10
        assert len(report.weak_words_used) > 0

    @pytest.mark.asyncio
    async def test_enhancement_generation_workflow(self):
        """Test enhancement generation workflow"""
        mock_db = AsyncMock(spec=AsyncSession)
        system = VocabularyEnrichmentSystem(mock_db)

        text = "He went to the house. She said hello. He quickly ran away."

        report = await system.analyze_vocabulary("novel_1", 1, text)
        suggestions = await system.get_enhancement_suggestions(report)
        summary = await system.generate_summary(report)

        assert report is not None
        assert isinstance(suggestions, list)
        assert len(summary) > 0
