"""Tests for Smart Chapter Splitting System"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from unittest.mock import AsyncMock
from app.services.smart_chapter_split_system import (
    SplitCriteria,
    SplitPoint,
    SplitSuggestion,
    ChapterMetrics,
    SmartChapterSplitSystem
)


class TestSplitCriteria:
    def test_all_criteria(self):
        assert SplitCriteria.WORD_COUNT == "word_count"
        assert SplitCriteria.SCENE_CHANGE == "scene_change"
        assert SplitCriteria.TIME_JUMP == "time_jump"
        assert SplitCriteria.POV_SHIFT == "pov_shift"
        assert SplitCriteria.NARRATIVE_BEAT == "narrative_beat"
        assert SplitCriteria.NATURAL_BREAK == "natural_break"


class TestSplitPoint:
    def test_create_split_point(self):
        point = SplitPoint(
            point_id="point_1",
            chapter_id="chapter_1",
            position=1000
        )
        assert point.chapter_id == "chapter_1"
        assert point.position == 1000
        assert point.confidence == 0.0
        assert point.criteria == SplitCriteria.SCENE_CHANGE


class TestSplitSuggestion:
    def test_create_suggestion(self):
        suggestion = SplitSuggestion(
            suggestion_id="suggest_1",
            chapter_id="chapter_1"
        )
        assert suggestion.chapter_id == "chapter_1"
        assert suggestion.split_points == []
        assert suggestion.new_chapters_count == 0
        assert suggestion.split_quality_score == 0.0


class TestChapterMetrics:
    def test_create_metrics(self):
        metrics = ChapterMetrics(
            metrics_id="metrics_1",
            chapter_id="chapter_1"
        )
        assert metrics.chapter_id == "chapter_1"
        assert metrics.word_count == 0
        assert metrics.scene_count == 0
        assert metrics.pov_shifts == 0


# Async tests

@pytest.mark.asyncio
async def test_analyze_chapter():
    system = SmartChapterSplitSystem(AsyncMock())
    metrics = await system.analyze_chapter("chapter_1", "Chapter content here")
    assert metrics.chapter_id == "chapter_1"


@pytest.mark.asyncio
async def test_suggest_splits():
    system = SmartChapterSplitSystem(AsyncMock())
    suggestion = await system.suggest_splits("chapter_1", 3)
    assert suggestion.chapter_id == "chapter_1"
    assert suggestion.new_chapters_count == 3


@pytest.mark.asyncio
async def test_suggest_splits_default():
    system = SmartChapterSplitSystem(AsyncMock())
    suggestion = await system.suggest_splits("chapter_1")
    assert suggestion.chapter_id == "chapter_1"
    assert suggestion.new_chapters_count == 2


@pytest.mark.asyncio
async def test_find_split_points():
    system = SmartChapterSplitSystem(AsyncMock())
    points = await system.find_split_points(
        "chapter_1",
        [SplitCriteria.SCENE_CHANGE, SplitCriteria.TIME_JUMP]
    )
    assert isinstance(points, list)


@pytest.mark.asyncio
async def test_split_chapter():
    system = SmartChapterSplitSystem(AsyncMock())
    new_chapters = await system.split_chapter("chapter_1", [1000, 2000])
    assert isinstance(new_chapters, list)


@pytest.mark.asyncio
async def test_validate_split():
    system = SmartChapterSplitSystem(AsyncMock())
    valid, reason = await system.validate_split("chapter_1", 1000)
    assert valid is True
    assert reason == ""


@pytest.mark.asyncio
async def test_auto_split_chapter():
    system = SmartChapterSplitSystem(AsyncMock())
    new_chapters = await system.auto_split_chapter("chapter_1", 3000)
    assert isinstance(new_chapters, list)


@pytest.mark.asyncio
async def test_merge_chapters():
    system = SmartChapterSplitSystem(AsyncMock())
    merged_id = await system.merge_chapters(["chapter_1", "chapter_2", "chapter_3"])
    assert "merged_" in merged_id


@pytest.mark.asyncio
async def test_get_optimal_chapter_length():
    system = SmartChapterSplitSystem(AsyncMock())
    length = await system.get_optimal_chapter_length("novel_1", "fantasy")
    assert length == 3000


@pytest.mark.asyncio
async def test_preview_split_result():
    system = SmartChapterSplitSystem(AsyncMock())
    preview = await system.preview_split_result("chapter_1", 1000)
    assert isinstance(preview, dict)
    assert "chapter_1_preview" in preview
    assert "chapter_2_preview" in preview
    assert "transition_quality" in preview


@pytest.mark.asyncio
async def test_analyze_transition_quality():
    system = SmartChapterSplitSystem(AsyncMock())
    quality = await system.analyze_transition_quality("chapter_1", 1000)
    assert quality == 0.8


@pytest.mark.asyncio
async def test_suggest_chapter_breaks():
    system = SmartChapterSplitSystem(AsyncMock())
    breaks = await system.suggest_chapter_breaks("novel_1")
    assert isinstance(breaks, dict)
