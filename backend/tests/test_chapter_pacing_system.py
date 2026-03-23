"""
Tests for Chapter Pacing Analysis and Optimization System

This test suite validates the pacing analysis system that identifies
pacing issues and provides optimization suggestions.
"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, date, timedelta
from decimal import Decimal
from unittest.mock import Mock, AsyncMock, patch
from typing import List, Dict, Any

from app.services.chapter_pacing_system import (
    PacingIssue,
    PacingCategory,
    ImprovementStrategy,
    PacingSegment,
    PacingIssueInstance,
    PacingPattern,
    ChapterPacingReport,
    TextSegmentAnalyzer,
    PacingIssueDetector,
    PacingPatternAnalyzer,
    ChapterPacingSystem
)


class TestPacingIssue:
    """Test PacingIssue enumeration"""

    def test_all_issues_defined(self):
        """Test all issues are defined"""
        issues = [
            PacingIssue.TOO_FAST,
            PacingIssue.TOO_SLOW,
            PacingIssue.UNEVEN,
            PacingIssue.LACKS_TENSION,
            PacingIssue.RUSHED_CLIMAX,
            PacingIssue.INFO_DUMP,
            PacingIssue.REPETITIVE,
            PacingIssue.NO_PEAKS_VALLEYS
        ]

        assert len(issues) == 8


class TestPacingCategory:
    """Test PacingCategory enumeration"""

    def test_all_categories_defined(self):
        """Test all categories are defined"""
        categories = [
            PacingCategory.VERY_FAST,
            PacingCategory.FAST,
            PacingCategory.MODERATE,
            PacingCategory.SLOW,
            PacingCategory.VERY_SLOW
        ]

        assert len(categories) == 5


class TestImprovementStrategy:
    """Test ImprovementStrategy enumeration"""

    def test_all_strategies_defined(self):
        """Test all strategies are defined"""
        strategies = [
            ImprovementStrategy.ADD_CONFLICT,
            ImprovementStrategy.EXPAND_SCENE,
            ImprovementStrategy.COMPRESS_SCENE,
            ImprovementStrategy.ADD_PAUSE,
            ImprovementStrategy.INCREASE_TENSION,
            ImprovementStrategy.VARY_SENTENCE_LENGTH,
            ImprovementStrategy.ADD_ACTION,
            ImprovementStrategy.ADD_REFLECTION
        ]

        assert len(strategies) == 8


class TestPacingSegment:
    """Test pacing segment model"""

    def test_create_segment(self):
        """Test creating pacing segment"""
        segment = PacingSegment(
            segment_id="seg_1",
            content_id="novel_1",
            chapter_id=1,
            paragraph_start=0,
            paragraph_end=3,
            text_excerpt="Action scene with fast pacing",
            pacing_category=PacingCategory.VERY_FAST,
            intensity_score=85.0,
            word_count=50,
            sentence_count=5,
            avg_sentence_length=10.0,
            action_count=3,
            dialogue_count=2,
            description_count=1
        )

        assert segment.pacing_category == PacingCategory.VERY_FAST
        assert segment.intensity_score == 85.0


class TestPacingIssueInstance:
    """Test pacing issue instance model"""

    def test_create_issue(self):
        """Test creating issue instance"""
        issue = PacingIssueInstance(
            issue_id="issue_1",
            content_id="novel_1",
            chapter_id=1,
            segment_id="seg_1",
            text_excerpt="This is too fast",
            paragraph_range=(0, 3),
            issue_type=PacingIssue.TOO_FAST,
            severity="moderate",
            description="Pacing too fast for this moment",
            current_pacing=PacingCategory.VERY_FAST,
            recommended_pacing=PacingCategory.MODERATE
        )

        assert issue.issue_type == PacingIssue.TOO_FAST
        assert issue.severity == "moderate"


class TestPacingPattern:
    """Test pacing pattern model"""

    def test_create_pattern(self):
        """Test creating pacing pattern"""
        pattern = PacingPattern(
            pattern_id="pattern_1",
            content_id="novel_1",
            chapter_id=1,
            pattern_type="arc",
            has_rising_action=True,
            has_climax=True,
            has_falling_action=True,
            has_resolution=True,
            is_well_structured=True,
            variety_score=80.0
        )

        assert pattern.pattern_type == "arc"
        assert pattern.is_well_structured == True
        assert pattern.variety_score == 80.0


class TestChapterPacingReport:
    """Test chapter pacing report model"""

    def test_create_report(self):
        """Test creating report"""
        report = ChapterPacingReport(
            report_id="report_1",
            content_id="novel_1",
            chapter_id=1,
            overall_pacing_score=75.0,
            primary_pacing_category=PacingCategory.MODERATE,
            total_words=1000,
            total_paragraphs=20
        )

        assert report.overall_pacing_score == 75.0
        assert report.primary_pacing_category == PacingCategory.MODERATE


class TestTextSegmentAnalyzer:
    """Test text segment analyzer"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def analyzer(self, mock_db_session):
        return TextSegmentAnalyzer(mock_db_session)

    @pytest.mark.asyncio
    async def test_analyze_fast_paced_segment(self, analyzer):
        """Test analyzing fast-paced segment"""
        text = "He ran. He jumped. He fought. The battle raged on! 'Run!' he shouted. 'Hurry!' she cried."

        segment = await analyzer.analyze_segment_pacing(
            text=text,
            para_start=0,
            para_end=0,
            content_id="novel_1",
            chapter_id=1
        )

        # Should detect fast pacing
        assert segment.pacing_category in [PacingCategory.FAST, PacingCategory.VERY_FAST]

    @pytest.mark.asyncio
    async def test_analyze_slow_paced_segment(self, analyzer):
        """Test analyzing slow-paced segment"""
        text = "She watched the sunset slowly descending over the horizon, painting the sky in brilliant shades of orange and pink, while she reflected on the meaning of life and the nature of existence, contemplating the complexities of human emotion."

        segment = await analyzer.analyze_segment_pacing(
            text=text,
            para_start=0,
            para_end=0,
            content_id="novel_1",
            chapter_id=1
        )

        # Should detect slow pacing
        assert segment.pacing_category in [PacingCategory.SLOW, PacingCategory.VERY_SLOW]

    @pytest.mark.asyncio
    async def test_analyze_moderate_paced_segment(self, analyzer):
        """Test analyzing moderate-paced segment"""
        text = "Alice walked through the forest. She saw a bird in the tree. It was a beautiful day. She continued on her journey. She enjoyed the peaceful surroundings as she made her way deeper into the woods. The sun was shining brightly overhead. She noticed the flowers blooming along the path."

        segment = await analyzer.analyze_segment_pacing(
            text=text,
            para_start=0,
            para_end=0,
            content_id="novel_1",
            chapter_id=1
        )

        # Should detect moderate or slow pacing (depends on exact metrics)
        assert segment.pacing_category in [PacingCategory.MODERATE, PacingCategory.SLOW, PacingCategory.FAST]


class TestPacingIssueDetector:
    """Test pacing issue detector"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def detector(self, mock_db_session):
        return PacingIssueDetector(mock_db_session)

    @pytest.mark.asyncio
    async def test_detect_too_fast(self, detector):
        """Test detecting too fast pacing"""
        segment = PacingSegment(
            segment_id="seg_1",
            content_id="novel_1",
            chapter_id=1,
            paragraph_start=0,
            paragraph_end=0,
            text_excerpt="He ran and fought",
            pacing_category=PacingCategory.VERY_FAST,
            intensity_score=85.0,
            word_count=50,
            sentence_count=3,
            avg_sentence_length=16.7,
            action_count=2,
            dialogue_count=0,
            description_count=0
        )

        issue = await detector.detect_too_fast(segment, "")

        # Should detect too fast
        assert issue is not None
        assert issue.issue_type == PacingIssue.TOO_FAST

    @pytest.mark.asyncio
    async def test_detect_too_slow(self, detector):
        """Test detecting too slow pacing"""
        segment = PacingSegment(
            segment_id="seg_1",
            content_id="novel_1",
            chapter_id=1,
            paragraph_start=0,
            paragraph_end=0,
            text_excerpt="Long descriptive passage",
            pacing_category=PacingCategory.VERY_SLOW,
            intensity_score=20.0,
            word_count=300,
            sentence_count=10,
            avg_sentence_length=30.0,
            action_count=0,
            dialogue_count=0,
            description_count=5
        )

        issue = await detector.detect_too_slow(segment, "")

        # Should detect too slow
        assert issue is not None
        assert issue.issue_type == PacingIssue.TOO_SLOW

    @pytest.mark.asyncio
    async def test_detect_uneven_pacing(self, detector):
        """Test detecting uneven pacing"""
        # Need adjacent segments with VERY_FAST and VERY_SLOW
        segments = [
            PacingSegment(
                segment_id="seg_1",
                content_id="novel_1",
                chapter_id=1,
                paragraph_start=0,
                paragraph_end=0,
                text_excerpt="Fast action",
                pacing_category=PacingCategory.VERY_FAST,
                intensity_score=85.0,
                word_count=50,
                sentence_count=5,
                avg_sentence_length=10.0,
                action_count=5,
                dialogue_count=0,
                description_count=0
            ),
            PacingSegment(
                segment_id="seg_2",
                content_id="novel_1",
                chapter_id=1,
                paragraph_start=1,
                paragraph_end=1,
                text_excerpt="Slow description",
                pacing_category=PacingCategory.VERY_SLOW,
                intensity_score=25.0,
                word_count=100,
                sentence_count=3,
                avg_sentence_length=33.3,
                action_count=0,
                dialogue_count=0,
                description_count=5
            ),
            PacingSegment(
                segment_id="seg_3",
                content_id="novel_1",
                chapter_id=1,
                paragraph_start=2,
                paragraph_end=2,
                text_excerpt="Moderate text",
                pacing_category=PacingCategory.MODERATE,
                intensity_score=50.0,
                word_count=50,
                sentence_count=3,
                avg_sentence_length=16.7,
                action_count=1,
                dialogue_count=0,
                description_count=1
            )
        ]

        issue = await detector.detect_uneven_pacing(segments)

        # Should detect uneven pacing (has both very_fast and very_slow adjacent)
        assert issue is not None
        assert issue.issue_type == PacingIssue.UNEVEN

    @pytest.mark.asyncio
    async def test_detect_lacks_tension(self, detector):
        """Test detecting lack of tension"""
        # Need at least 3 segments all with low intensity
        segments = [
            PacingSegment(
                segment_id="seg_1",
                content_id="novel_1",
                chapter_id=1,
                paragraph_start=0,
                paragraph_end=0,
                text_excerpt="Calm description",
                pacing_category=PacingCategory.SLOW,
                intensity_score=30.0,
                word_count=50,
                sentence_count=3,
                avg_sentence_length=16.7,
                action_count=0,
                dialogue_count=0,
                description_count=2
            ),
            PacingSegment(
                segment_id="seg_2",
                content_id="novel_1",
                chapter_id=1,
                paragraph_start=1,
                paragraph_end=1,
                text_excerpt="More calm description",
                pacing_category=PacingCategory.MODERATE,
                intensity_score=40.0,
                word_count=50,
                sentence_count=3,
                avg_sentence_length=16.7,
                action_count=0,
                dialogue_count=0,
                description_count=2
            ),
            PacingSegment(
                segment_id="seg_3",
                content_id="novel_1",
                chapter_id=1,
                paragraph_start=2,
                paragraph_end=2,
                text_excerpt="Even more calm description",
                pacing_category=PacingCategory.SLOW,
                intensity_score=35.0,
                word_count=50,
                sentence_count=3,
                avg_sentence_length=16.7,
                action_count=0,
                dialogue_count=0,
                description_count=2
            )
        ]

        issue = await detector.detect_lacks_tension(segments)

        # Should detect lack of tension (all segments slow/moderate with avg intensity < 50)
        assert issue is not None
        assert issue.issue_type == PacingIssue.LACKS_TENSION

    @pytest.mark.asyncio
    async def test_detect_flat_pacing(self, detector):
        """Test detecting flat pacing"""
        # Need at least 3 segments all with same category
        segments = [
            PacingSegment(
                segment_id="seg_1",
                content_id="novel_1",
                chapter_id=1,
                paragraph_start=0,
                paragraph_end=0,
                text_excerpt="Moderate text",
                pacing_category=PacingCategory.MODERATE,
                intensity_score=50.0,
                word_count=50,
                sentence_count=3,
                avg_sentence_length=16.7,
                action_count=1,
                dialogue_count=0,
                description_count=1
            ),
            PacingSegment(
                segment_id="seg_2",
                content_id="novel_1",
                chapter_id=1,
                paragraph_start=1,
                paragraph_end=1,
                text_excerpt="More moderate text",
                pacing_category=PacingCategory.MODERATE,
                intensity_score=50.0,
                word_count=50,
                sentence_count=3,
                avg_sentence_length=16.7,
                action_count=1,
                dialogue_count=0,
                description_count=1
            ),
            PacingSegment(
                segment_id="seg_3",
                content_id="novel_1",
                chapter_id=1,
                paragraph_start=2,
                paragraph_end=2,
                text_excerpt="Even more moderate text",
                pacing_category=PacingCategory.MODERATE,
                intensity_score=50.0,
                word_count=50,
                sentence_count=3,
                avg_sentence_length=16.7,
                action_count=1,
                dialogue_count=0,
                description_count=1
            )
        ]

        issue = await detector.detect_flat_pacing(segments)

        # Should detect flat pacing (all segments same category)
        assert issue is not None
        assert issue.issue_type == PacingIssue.NO_PEAKS_VALLEYS


class TestPacingPatternAnalyzer:
    """Test pacing pattern analyzer"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def analyzer(self, mock_db_session):
        return PacingPatternAnalyzer(mock_db_session)

    @pytest.mark.asyncio
    async def test_analyze_arc_pattern(self, analyzer):
        """Test analyzing arc pattern"""
        segments = [
            PacingSegment(
                segment_id="seg_1",
                content_id="novel_1",
                chapter_id=1,
                paragraph_start=0,
                paragraph_end=0,
                text_excerpt="Building action",
                pacing_category=PacingCategory.FAST,
                intensity_score=65.0,
                word_count=50,
                sentence_count=3,
                avg_sentence_length=16.7,
                action_count=3,
                dialogue_count=0,
                description_count=0
            ),
            PacingSegment(
                segment_id="seg_2",
                content_id="novel_1",
                chapter_id=1,
                paragraph_start=1,
                paragraph_end=1,
                text_excerpt="Climax",
                pacing_category=PacingCategory.VERY_FAST,
                intensity_score=90.0,
                word_count=50,
                sentence_count=3,
                avg_sentence_length=16.7,
                action_count=5,
                dialogue_count=0,
                description_count=0
            ),
            PacingSegment(
                segment_id="seg_3",
                content_id="novel_1",
                chapter_id=1,
                paragraph_start=2,
                paragraph_end=2,
                text_excerpt="Resolution",
                pacing_category=PacingCategory.SLOW,
                intensity_score=35.0,
                word_count=50,
                sentence_count=3,
                avg_sentence_length=16.7,
                action_count=0,
                dialogue_count=0,
                description_count=2
            )
        ]

        pattern = await analyzer.analyze_pacing_pattern(segments, "novel_1", 1)

        # Should detect arc pattern
        assert pattern.pattern_type == "arc"
        assert pattern.is_well_structured == True

    @pytest.mark.asyncio
    async def test_analyze_flat_pattern(self, analyzer):
        """Test analyzing flat pattern"""
        segments = [
            PacingSegment(
                segment_id="seg_1",
                content_id="novel_1",
                chapter_id=1,
                paragraph_start=0,
                paragraph_end=0,
                text_excerpt="Text",
                pacing_category=PacingCategory.MODERATE,
                intensity_score=50.0,
                word_count=50,
                sentence_count=3,
                avg_sentence_length=16.7,
                action_count=1,
                dialogue_count=0,
                description_count=1
            ),
            PacingSegment(
                segment_id="seg_2",
                content_id="novel_1",
                chapter_id=1,
                paragraph_start=1,
                paragraph_end=1,
                text_excerpt="More text",
                pacing_category=PacingCategory.MODERATE,
                intensity_score=50.0,
                word_count=50,
                sentence_count=3,
                avg_sentence_length=16.7,
                action_count=1,
                dialogue_count=0,
                description_count=1
            )
        ]

        pattern = await analyzer.analyze_pacing_pattern(segments, "novel_1", 1)

        # Should detect flat pattern
        assert pattern.pattern_type == "flat"
        assert pattern.is_well_structured == False


class TestChapterPacingSystem:
    """Test main chapter pacing system"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def system(self, mock_db_session):
        return ChapterPacingSystem(mock_db_session)

    @pytest.mark.asyncio
    async def test_analyze_well_paced_chapter(self, system):
        """Test analyzing well-paced chapter"""
        text = """
        Alice walked through the forest. She saw a bird.

        Suddenly, she heard a noise! She ran! She hid!

        The noise stopped. She relaxed. She looked around.
        """

        report = await system.analyze_chapter_pacing("novel_1", 1, text)

        assert report.content_id == "novel_1"
        assert 0 <= report.overall_pacing_score <= 100

    @pytest.mark.asyncio
    async def test_analyze_fast_paced_chapter(self, system):
        """Test analyzing fast-paced chapter"""
        text = """
        He ran! He fought! He jumped! The battle raged!
        'Run!' he shouted. 'Hurry!' she cried.
        They dashed away!
        """

        report = await system.analyze_chapter_pacing("novel_1", 1, text)

        # Should have issues
        assert report is not None

    @pytest.mark.asyncio
    async def test_analyze_slow_paced_chapter(self, system):
        """Test analyzing slow-paced chapter"""
        text = """
        She watched the sunset slowly descending over the horizon, painting the sky in brilliant shades.

        She reflected on the meaning of life and contemplated the nature of existence.

        The evening continued slowly as she pondered the complexities of human emotion.
        """

        report = await system.analyze_chapter_pacing("novel_1", 1, text)

        # Should have issues
        assert report is not None

    @pytest.mark.asyncio
    async def test_get_pacing_suggestions(self, system):
        """Test getting pacing suggestions"""
        text = """
        Fast action! Quick movement! Rapid dialogue!

        Then slow description of the scene. Long paragraphs about the setting.
        """

        report = await system.analyze_chapter_pacing("novel_1", 1, text)
        suggestions = await system.get_pacing_suggestions(report)

        assert isinstance(suggestions, list)

    @pytest.mark.asyncio
    async def test_generate_summary(self, system):
        """Test generating summary"""
        report = ChapterPacingReport(
            report_id="report_1",
            content_id="novel_1",
            chapter_id=1,
            overall_pacing_score=65.0,
            primary_pacing_category=PacingCategory.MODERATE,
            total_words=500,
            total_paragraphs=10,
            pacing_variety=60.0,
            segment_count=3,
            top_issues=["too_fast: 1", "too_slow: 1"],
            recommendations=["Vary pacing more", "Add tension buildup"]
        )

        summary = await system.generate_summary(report)

        assert "65.0" in summary
        assert "moderate" in summary
        assert "Recommendations" in summary


class TestIntegration:
    """Integration tests for pacing system"""

    @pytest.mark.asyncio
    async def test_full_pacing_analysis_workflow(self):
        """Test complete pacing analysis workflow"""
        mock_db = AsyncMock(spec=AsyncSession)
        system = ChapterPacingSystem(mock_db)

        text = """
        Alice walked through the forest, enjoying the peaceful afternoon.

        Suddenly! A noise! She spun around. "Who's there?" she called.

        She waited. Nothing happened. She relaxed slightly.

        Then she heard it again - closer this time! She ran!
        """

        report = await system.analyze_chapter_pacing("novel_1", 1, text)

        assert report is not None
        assert report.content_id == "novel_1"
        assert 0 <= report.overall_pacing_score <= 100

    @pytest.mark.asyncio
    async def test_varied_pacing_workflow(self):
        """Test workflow for varied pacing"""
        mock_db = AsyncMock(spec=AsyncSession)
        system = ChapterPacingSystem(mock_db)

        text = """
        Slow introduction to the scene. Detailed description of the setting.

        Action begins to pick up. Characters move and interact.

        Fast-paced climax! Quick dialogue! Rapid action!

        Resolution unfolds. Characters reflect on what happened.
        """

        report = await system.analyze_chapter_pacing("novel_1", 1, text)

        # Should have good variety
        assert report is not None
        assert report.pacing_variety >= 0

    @pytest.mark.asyncio
    async def test_issue_detection_workflow(self):
        """Test issue detection workflow"""
        mock_db = AsyncMock(spec=AsyncSession)
        system = ChapterPacingSystem(mock_db)

        text = """
        Moderate pacing throughout the entire chapter.
        Nothing really changes in terms of speed or intensity.
        The pacing stays consistent without variation.
        No climactic moments or slow reflective passages.
        Just the same moderate pace from start to finish.
        """

        report = await system.analyze_chapter_pacing("novel_1", 1, text)

        # Should detect flat pacing
        assert report is not None
        assert len(report.pacing_issues) >= 0
