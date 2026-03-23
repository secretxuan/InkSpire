"""
Tests for Chapter Transition Analyzer

Round 175: 章节衔接分析系统
"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from unittest.mock import AsyncMock, Mock
from datetime import datetime

from app.services.chapter_transition_analyzer import (
    ChapterTransitionAnalyzer,
    ChapterTransition,
    TransitionMetrics,
    TransitionIssue,
    TransitionIssueType,
    TransitionQuality
)


@pytest.fixture
def db_session():
    session = AsyncMock()
    return session


@pytest.fixture
def analyzer(db_session):
    return ChapterTransitionAnalyzer(db_session)


class TestTransitionIssue:
    """Test TransitionIssue dataclass"""

    def test_create_transition_issue(self):
        issue = TransitionIssue(
            issue_id="test_1",
            issue_type=TransitionIssueType.ABRUPT_TRANSITION,
            severity="warning",
            description="Test issue",
            location="beginning"
        )
        assert issue.severity == "warning"


class TestChapterTransition:
    """Test ChapterTransition dataclass"""

    def test_create_chapter_transition(self):
        transition = ChapterTransition(
            from_chapter=1,
            to_chapter=2,
            from_content="Chapter 1",
            to_content="Chapter 2"
        )
        assert transition.from_chapter == 1
        assert transition.to_chapter == 2


class TestChapterTransitionAnalyzer:
    """Test ChapterTransitionAnalyzer"""

    def test_init(self, analyzer):
        assert analyzer.db is not None
        assert "continuation_markers" in analyzer.transition_patterns

    def test_extract_keywords(self, analyzer):
        text = "主角 张三 来到了 一个 神秘 的 地方"
        keywords = analyzer._extract_keywords(text)
        assert len(keywords) > 0
        assert "主角" in keywords

    def test_extract_temporal_markers(self, analyzer):
        text = "次日，主角来到了这里"
        markers = analyzer._extract_temporal_markers(text)
        assert "次日" in markers

    def test_check_continuity_good(self, analyzer):
        from_content = "第一章结束"
        to_content = "次日，主角继续前进。接着，他来到了新的地方。"
        score = analyzer._check_continuity(from_content, to_content)
        assert score >= 0.7

    def test_check_continuity_poor(self, analyzer):
        from_content = "第一章结束"
        to_content = "内容"
        score = analyzer._check_continuity(from_content, to_content)
        assert score < 0.7

    def test_check_coherence_with_overlap(self, analyzer):
        from_content = "主角张三正在探索"
        to_content = "张三继续深入探索"
        score = analyzer._check_coherence(from_content, to_content)
        assert score >= 0.5

    def test_check_narrative_flow(self, analyzer):
        from_content = "这是前一章的内容。"
        to_content = "这是后一章的内容。"
        score = analyzer._check_narrative_flow(from_content, to_content)
        assert 0.0 <= score <= 1.0

    def test_determine_overall_quality_excellent(self, analyzer):
        metrics = TransitionMetrics(
            overall_quality=TransitionQuality.FAIR,
            continuity_score=0.9,
            coherence_score=0.9,
            narrative_flow_score=0.9,
            temporal_consistency=0.9,
            character_consistency=0.9
        )
        quality = analyzer._determine_overall_quality(metrics)
        assert quality == TransitionQuality.EXCELLENT

    def test_determine_overall_quality_critical(self, analyzer):
        metrics = TransitionMetrics(
            overall_quality=TransitionQuality.FAIR,
            continuity_score=0.2,
            coherence_score=0.2,
            narrative_flow_score=0.2,
            temporal_consistency=0.2,
            character_consistency=0.2,
            issues=[
                TransitionIssue(
                    issue_id="test",
                    issue_type=TransitionIssueType.ABRUPT_TRANSITION,
                    severity="critical",
                    description="Test"
                )
            ]
        )
        quality = analyzer._determine_overall_quality(metrics)
        assert quality == TransitionQuality.CRITICAL

    def test_calculate_connection_strength(self, analyzer):
        from_content = "主角张三在这里"
        to_content = "接着，张三继续前进"
        strength = analyzer._calculate_connection_strength(from_content, to_content)
        assert 0.0 <= strength <= 1.0

    def test_identify_bridge_elements(self, analyzer):
        from_content = "主角张三在青云宗"
        to_content = "次日，张三离开了青云宗"
        bridges = analyzer._identify_bridge_elements(from_content, to_content)
        assert isinstance(bridges, list)

    def test_is_temporal_sequence_logical(self, analyzer):
        from_times = ["次日"]
        to_times = ["三天后"]
        assert analyzer._is_temporal_sequence_logical(from_times, to_times) is True

    @pytest.mark.asyncio
    async def test_analyze_transition(self, analyzer):
        # Mock chapter query
        mock_ch1 = Mock()
        mock_ch1.chapter_number = 1
        mock_ch1.content = "第一章内容"
        mock_ch2 = Mock()
        mock_ch2.chapter_number = 2
        mock_ch2.content = "次日，继续第二章内容。"

        mock_result = Mock()
        mock_result.scalars().all.return_value = [mock_ch1, mock_ch2]
        analyzer.db.execute = AsyncMock(return_value=mock_result)

        transition = await analyzer.analyze_transition(
            novel_id=1,
            from_chapter=1,
            to_chapter=2
        )

        assert transition.from_chapter == 1
        assert transition.to_chapter == 2
        assert isinstance(transition.metrics, TransitionMetrics)

    @pytest.mark.asyncio
    async def test_analyze_all_transitions(self, analyzer):
        # Mock chapters
        mock_chapters = [
            Mock(chapter_number=1, content="Ch1"),
            Mock(chapter_number=2, content="Ch2"),
            Mock(chapter_number=3, content="Ch3")
        ]

        mock_result = Mock()
        mock_result.scalars().all.return_value = mock_chapters
        analyzer.db.execute = AsyncMock(return_value=mock_result)

        # Mock analyze_transition
        with patch.object(analyzer, 'analyze_transition', return_value=Mock(
            metrics=TransitionMetrics(overall_quality=TransitionQuality.GOOD)
        )):
            transitions = await analyzer.analyze_all_transitions(novel_id=1)

            assert len(transitions) == 2  # 1→2, 2→3

    @pytest.mark.asyncio
    async def test_get_transition_summary(self, analyzer):
        transitions = [
            Mock(
                metrics=TransitionMetrics(
                    overall_quality=TransitionQuality.GOOD,
                    continuity_score=0.8,
                    coherence_score=0.8,
                    narrative_flow_score=0.8,
                    temporal_consistency=0.8,
                    character_consistency=0.8,
                    issues=[]
                )
            ),
            Mock(
                metrics=TransitionMetrics(
                    overall_quality=TransitionQuality.POOR,
                    continuity_score=0.4,
                    coherence_score=0.4,
                    narrative_flow_score=0.4,
                    temporal_consistency=0.4,
                    character_consistency=0.4,
                    issues=[
                        TransitionIssue(
                            issue_id="test",
                            issue_type=TransitionIssueType.ABRUPT_TRANSITION,
                            severity="warning",
                            description="Test"
                        )
                    ]
                )
            )
        ]

        summary = await analyzer.get_transition_summary(transitions)

        assert summary["total_transitions"] == 2
        assert "average_scores" in summary
        assert "issues" in summary
        assert summary["issues"]["total"] == 1


# Import patch for mocking
from unittest.mock import patch
