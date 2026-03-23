"""Tests for Chapter Reorder System"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from unittest.mock import AsyncMock
from app.services.chapter_reorder_system import (
    ReorderImpact,
    ChapterOrder,
    ReorderConflict,
    ChapterReference,
    ReorderPreview,
    ReorderHistory,
    ChapterReorderSystem
)


class TestReorderImpact:
    def test_all_impacts(self):
        assert ReorderImpact.CHAPTER_REFERENCE == "chapter_reference"
        assert ReorderImpact.TIMELINE_CONFLICT == "timeline_conflict"
        assert ReorderImpact.PLOT_HOLE == "plot_hole"
        assert ReorderImpact.CHARACTER_ARC == "character_arc"
        assert ReorderImpact.NARRATIVE_FLOW == "narrative_flow"


class TestChapterOrder:
    def test_create_order(self):
        order = ChapterOrder(
            order_id="order_1",
            novel_id="novel_1",
            chapter_order=[1, 2, 3, 4, 5]
        )
        assert order.chapter_order == [1, 2, 3, 4, 5]


class TestReorderConflict:
    def test_create_conflict(self):
        conflict = ReorderConflict(
            conflict_id="conflict_1",
            novel_id="novel_1",
            conflict_type=ReorderImpact.CHAPTER_REFERENCE
        )
        assert conflict.conflict_type == ReorderImpact.CHAPTER_REFERENCE


class TestChapterReference:
    def test_create_reference(self):
        ref = ChapterReference(
            reference_id="ref_1",
            novel_id="novel_1",
            from_chapter=5,
            to_chapter=3
        )
        assert ref.from_chapter == 5


class TestReorderPreview:
    def test_create_preview(self):
        preview = ReorderPreview(
            preview_id="preview_1",
            novel_id="novel_1",
            new_order=[5, 3, 1, 2, 4]
        )
        assert preview.new_order == [5, 3, 1, 2, 4]


class TestReorderHistory:
    def test_create_history(self):
        history = ReorderHistory(
            history_id="history_1",
            novel_id="novel_1",
            old_order=[1, 2, 3],
            new_order=[3, 2, 1]
        )
        assert history.old_order == [1, 2, 3]


# Async tests

@pytest.mark.asyncio
async def test_get_current_order():
    system = ChapterReorderSystem(AsyncMock())
    order = await system.get_current_order("novel_1")
    assert isinstance(order, list)


@pytest.mark.asyncio
async def test_reorder_chapters():
    system = ChapterReorderSystem(AsyncMock())
    order = await system.reorder_chapters("novel_1", [5, 3, 1, 2, 4], "user_1", "Better flow")
    assert order.chapter_order == [5, 3, 1, 2, 4]


@pytest.mark.asyncio
async def test_preview_reorder():
    system = ChapterReorderSystem(AsyncMock())
    preview = await system.preview_reorder("novel_1", [5, 4, 3, 2, 1])
    assert preview.new_order == [5, 4, 3, 2, 1]


@pytest.mark.asyncio
async def test_detect_conflicts():
    system = ChapterReorderSystem(AsyncMock())
    conflicts = await system.detect_conflicts("novel_1", [5, 3, 1, 2, 4])
    assert isinstance(conflicts, list)


@pytest.mark.asyncio
async def test_find_chapter_references():
    system = ChapterReorderSystem(AsyncMock())
    refs = await system.find_chapter_references("novel_1", 3)
    assert isinstance(refs, list)


@pytest.mark.asyncio
async def test_update_references():
    system = ChapterReorderSystem(AsyncMock())
    count = await system.update_references("novel_1", 3, 5)
    assert count == 0


@pytest.mark.asyncio
async def test_renumber_chapters():
    system = ChapterReorderSystem(AsyncMock())
    result = await system.renumber_chapters("novel_1", 1)
    assert result is True


@pytest.mark.asyncio
async def test_validate_timeline_consistency():
    system = ChapterReorderSystem(AsyncMock())
    valid, issues = await system.validate_timeline_consistency("novel_1", [5, 3, 1, 2, 4])
    assert valid is True


@pytest.mark.asyncio
async def test_suggest_optimal_order():
    system = ChapterReorderSystem(AsyncMock())
    order = await system.suggest_optimal_order("novel_1")
    assert isinstance(order, list)


@pytest.mark.asyncio
async def test_create_reorder_snapshot():
    system = ChapterReorderSystem(AsyncMock())
    snapshot_id = await system.create_reorder_snapshot("novel_1")
    assert isinstance(snapshot_id, str)


@pytest.mark.asyncio
async def test_rollback_reorder():
    system = ChapterReorderSystem(AsyncMock())
    result = await system.rollback_reorder("novel_1", "snapshot_1")
    assert result is True


@pytest.mark.asyncio
async def test_batch_reorder():
    system = ChapterReorderSystem(AsyncMock())
    order = await system.batch_reorder("novel_1", [(1, 5), (2, 3)])
    assert order.novel_id == "novel_1"


@pytest.mark.asyncio
async def test_swap_chapters():
    system = ChapterReorderSystem(AsyncMock())
    order = await system.swap_chapters("novel_1", 3, 7)
    assert order.novel_id == "novel_1"


@pytest.mark.asyncio
async def test_move_chapter():
    system = ChapterReorderSystem(AsyncMock())
    order = await system.move_chapter("novel_1", 5, 2)
    assert order.novel_id == "novel_1"


@pytest.mark.asyncio
async def test_reverse_order():
    system = ChapterReorderSystem(AsyncMock())
    order = await system.reverse_order("novel_1")
    assert order.novel_id == "novel_1"


@pytest.mark.asyncio
async def test_shuffle_chapters():
    system = ChapterReorderSystem(AsyncMock())
    order = await system.shuffle_chapters("novel_1", 42)
    assert order.novel_id == "novel_1"


@pytest.mark.asyncio
async def test_group_chapters():
    system = ChapterReorderSystem(AsyncMock())
    order = await system.group_chapters("novel_1", [[1,2,3], [4,5], [6,7,8,9,10]])
    assert order.novel_id == "novel_1"


@pytest.mark.asyncio
async def test_analyze_narrative_flow():
    system = ChapterReorderSystem(AsyncMock())
    analysis = await system.analyze_narrative_flow("novel_1", [1, 2, 3, 4, 5])
    assert isinstance(analysis, dict)


@pytest.mark.asyncio
async def test_get_reorder_history():
    system = ChapterReorderSystem(AsyncMock())
    history = await system.get_reorder_history("novel_1", 10)
    assert isinstance(history, list)


@pytest.mark.asyncio
async def test_export_chapter_order():
    system = ChapterReorderSystem(AsyncMock())
    data = await system.export_chapter_order("novel_1", "json")
    assert isinstance(data, str)


@pytest.mark.asyncio
async def test_import_chapter_order():
    system = ChapterReorderSystem(AsyncMock())
    order = await system.import_chapter_order("novel_1", "[1,2,3]", "json")
    assert order.novel_id == "novel_1"


@pytest.mark.asyncio
async def test_suggest_split_point():
    system = ChapterReorderSystem(AsyncMock())
    points = await system.suggest_split_point("novel_1", 5)
    assert isinstance(points, list)


@pytest.mark.asyncio
async def test_merge_chapters():
    system = ChapterReorderSystem(AsyncMock())
    result = await system.merge_chapters("novel_1", [1, 2, 3])
    assert result is True


@pytest.mark.asyncio
async def test_get_reorder_statistics():
    system = ChapterReorderSystem(AsyncMock())
    stats = await system.get_reorder_statistics("novel_1")
    assert isinstance(stats, dict)


@pytest.mark.asyncio
async def test_validate_reorder():
    system = ChapterReorderSystem(AsyncMock())
    valid, errors, warnings = await system.validate_reorder("novel_1", [5, 3, 1, 2, 4])
    assert valid is True


@pytest.mark.asyncio
async def test_auto_fix_references():
    system = ChapterReorderSystem(AsyncMock())
    count = await system.auto_fix_references("novel_1", [1, 2, 3], [3, 2, 1])
    assert count == 0


@pytest.mark.asyncio
async def test_compare_orders():
    system = ChapterReorderSystem(AsyncMock())
    comparison = await system.compare_orders("novel_1", [1, 2, 3], [3, 2, 1])
    assert isinstance(comparison, dict)


@pytest.mark.asyncio
async def test_get_chapter_dependencies():
    system = ChapterReorderSystem(AsyncMock())
    deps = await system.get_chapter_dependencies("novel_1")
    assert isinstance(deps, dict)
