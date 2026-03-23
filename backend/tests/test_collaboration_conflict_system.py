"""Tests for Collaboration Conflict Resolution System"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from unittest.mock import AsyncMock
from app.services.collaboration_conflict_system import (
    ConflictType,
    ConflictSeverity,
    MergeStrategy,
    EditOperation,
    Conflict,
    ConflictResolution,
    MergeResult,
    ConflictPreview,
    CollaborationConflictSystem
)
from datetime import datetime


class TestConflictType:
    def test_all_types(self):
        assert ConflictType.SIMULTANEOUS_EDIT == "simultaneous_edit"
        assert ConflictType.OVERLAPPING_SELECTION == "overlapping_selection"
        assert ConflictType.VERSION_MISMATCH == "version_mismatch"
        assert ConflictType.CONTENT_CONFLICT == "content_conflict"
        assert ConflictType.STRUCTURE_CONFLICT == "structure_conflict"


class TestConflictSeverity:
    def test_all_severities(self):
        assert ConflictSeverity.LOW == "low"
        assert ConflictSeverity.MEDIUM == "medium"
        assert ConflictSeverity.HIGH == "high"
        assert ConflictSeverity.CRITICAL == "critical"


class TestMergeStrategy:
    def test_all_strategies(self):
        assert MergeStrategy.KEEP_BOTH == "keep_both"
        assert MergeStrategy.KEEP_MINE == "keep_mine"
        assert MergeStrategy.KEEP_THEIRS == "keep_theirs"
        assert MergeStrategy.MANUAL_MERGE == "manual_merge"
        assert MergeStrategy.AUTO_MERGE == "auto_merge"
        assert MergeStrategy.TIMESTAMP_BASED == "timestamp_based"
        assert MergeStrategy.INTELLIGENT_MERGE == "intelligent_merge"


class TestEditOperation:
    def test_create_edit_operation(self):
        edit = EditOperation(
            operation_id="op_1",
            user_id="user_1",
            content_id="content_1",
            chapter_number=5,
            operation_type="insert",
            start_position=100,
            end_position=200,
            new_content="New text"
        )
        assert edit.user_id == "user_1"
        assert edit.operation_type == "insert"
        assert edit.start_position == 100


class TestConflict:
    def test_create_conflict(self):
        my_edit = EditOperation(
            operation_id="op_1",
            user_id="user_1",
            content_id="content_1",
            chapter_number=5,
            operation_type="insert",
            start_position=100,
            end_position=200
        )

        their_edit = EditOperation(
            operation_id="op_2",
            user_id="user_2",
            content_id="content_1",
            chapter_number=5,
            operation_type="replace",
            start_position=150,
            end_position=250
        )

        conflict = Conflict(
            conflict_id="conflict_1",
            conflict_type=ConflictType.SIMULTANEOUS_EDIT,
            severity=ConflictSeverity.HIGH,
            content_id="content_1",
            chapter_number=5,
            position=150,
            my_edit=my_edit,
            their_edit=their_edit
        )

        assert conflict.conflict_type == ConflictType.SIMULTANEOUS_EDIT
        assert conflict.severity == ConflictSeverity.HIGH
        assert conflict.resolved is False


class TestConflictResolution:
    def test_create_resolution(self):
        resolution = ConflictResolution(
            resolution_id="res_1",
            conflict_id="conflict_1",
            resolved_by="user_1",
            merge_strategy=MergeStrategy.AUTO_MERGE,
            final_content="Merged content"
        )
        assert resolution.resolved_by == "user_1"
        assert resolution.merge_strategy == MergeStrategy.AUTO_MERGE


class TestMergeResult:
    def test_create_merge_result(self):
        result = MergeResult(
            merge_id="merge_1",
            success=True,
            merged_content="Successfully merged"
        )
        assert result.success is True
        assert result.merge_confidence == 0.0


class TestConflictPreview:
    def test_create_preview(self):
        preview = ConflictPreview(
            preview_id="preview_1",
            conflict_id="conflict_1"
        )
        assert preview.conflict_id == "conflict_1"
        assert preview.suggested_resolution == ""


# Async tests

@pytest.mark.asyncio
async def test_detect_conflict_overlapping():
    system = CollaborationConflictSystem(AsyncMock())

    my_edit = EditOperation(
        operation_id="op_1",
        user_id="user_1",
        content_id="content_1",
        chapter_number=5,
        operation_type="insert",
        start_position=100,
        end_position=200
    )

    their_edit = EditOperation(
        operation_id="op_2",
        user_id="user_2",
        content_id="content_1",
        chapter_number=5,
        operation_type="replace",
        start_position=150,
        end_position=250
    )

    conflict = await system.detect_conflict(my_edit, their_edit, "Base content")

    assert conflict is not None
    assert conflict.conflict_type == ConflictType.SIMULTANEOUS_EDIT
    assert conflict.content_id == "content_1"


@pytest.mark.asyncio
async def test_detect_conflict_no_overlap():
    system = CollaborationConflictSystem(AsyncMock())

    my_edit = EditOperation(
        operation_id="op_1",
        user_id="user_1",
        content_id="content_1",
        chapter_number=5,
        operation_type="insert",
        start_position=100,
        end_position=200
    )

    their_edit = EditOperation(
        operation_id="op_2",
        user_id="user_2",
        content_id="content_1",
        chapter_number=5,
        operation_type="replace",
        start_position=300,
        end_position=400
    )

    conflict = await system.detect_conflict(my_edit, their_edit, "Base content")

    assert conflict is None


@pytest.mark.asyncio
async def test_edits_overlap_true():
    system = CollaborationConflictSystem(AsyncMock())

    edit1 = EditOperation(
        operation_id="op_1",
        user_id="user_1",
        content_id="content_1",
        chapter_number=5,
        operation_type="insert",
        start_position=100,
        end_position=200
    )

    edit2 = EditOperation(
        operation_id="op_2",
        user_id="user_2",
        content_id="content_1",
        chapter_number=5,
        operation_type="replace",
        start_position=150,
        end_position=250
    )

    assert system._edits_overlap(edit1, edit2) is True


@pytest.mark.asyncio
async def test_edits_overlap_false():
    system = CollaborationConflictSystem(AsyncMock())

    edit1 = EditOperation(
        operation_id="op_1",
        user_id="user_1",
        content_id="content_1",
        chapter_number=5,
        operation_type="insert",
        start_position=100,
        end_position=200
    )

    edit2 = EditOperation(
        operation_id="op_2",
        user_id="user_2",
        content_id="content_1",
        chapter_number=5,
        operation_type="replace",
        start_position=200,
        end_position=300
    )

    assert system._edits_overlap(edit1, edit2) is False


@pytest.mark.asyncio
async def test_calculate_severity_critical():
    system = CollaborationConflictSystem(AsyncMock())

    edit1 = EditOperation(
        operation_id="op_1",
        user_id="user_1",
        content_id="content_1",
        chapter_number=5,
        operation_type="insert",
        start_position=100,
        end_position=300
    )

    edit2 = EditOperation(
        operation_id="op_2",
        user_id="user_2",
        content_id="content_1",
        chapter_number=5,
        operation_type="replace",
        start_position=150,
        end_position=350
    )

    severity = system._calculate_severity(edit1, edit2)
    assert severity == ConflictSeverity.CRITICAL


@pytest.mark.asyncio
async def test_calculate_severity_low():
    system = CollaborationConflictSystem(AsyncMock())

    edit1 = EditOperation(
        operation_id="op_1",
        user_id="user_1",
        content_id="content_1",
        chapter_number=5,
        operation_type="insert",
        start_position=100,
        end_position=120
    )

    edit2 = EditOperation(
        operation_id="op_2",
        user_id="user_2",
        content_id="content_1",
        chapter_number=5,
        operation_type="replace",
        start_position=115,
        end_position=135
    )

    severity = system._calculate_severity(edit1, edit2)
    assert severity == ConflictSeverity.LOW


@pytest.mark.asyncio
async def test_generate_merge_preview():
    system = CollaborationConflictSystem(AsyncMock())

    my_edit = EditOperation(
        operation_id="op_1",
        user_id="user_1",
        content_id="content_1",
        chapter_number=5,
        operation_type="insert",
        start_position=100,
        end_position=200
    )

    their_edit = EditOperation(
        operation_id="op_2",
        user_id="user_2",
        content_id="content_1",
        chapter_number=5,
        operation_type="replace",
        start_position=150,
        end_position=250
    )

    conflict = Conflict(
        conflict_id="conflict_1",
        conflict_type=ConflictType.SIMULTANEOUS_EDIT,
        severity=ConflictSeverity.HIGH,
        content_id="content_1",
        chapter_number=5,
        position=150,
        my_edit=my_edit,
        their_edit=their_edit,
        my_content="My content",
        their_content="Their content",
        base_content="Base content"
    )

    preview = await system.generate_merge_preview(conflict)

    assert preview.conflict_id == "conflict_1"
    assert isinstance(preview, ConflictPreview)


@pytest.mark.asyncio
async def test_auto_merge_keep_mine():
    system = CollaborationConflictSystem(AsyncMock())

    my_edit = EditOperation(
        operation_id="op_1",
        user_id="user_1",
        content_id="content_1",
        chapter_number=5,
        operation_type="insert",
        start_position=100,
        end_position=200
    )

    their_edit = EditOperation(
        operation_id="op_2",
        user_id="user_2",
        content_id="content_1",
        chapter_number=5,
        operation_type="replace",
        start_position=150,
        end_position=250
    )

    conflict = Conflict(
        conflict_id="conflict_1",
        conflict_type=ConflictType.SIMULTANEOUS_EDIT,
        severity=ConflictSeverity.HIGH,
        content_id="content_1",
        chapter_number=5,
        position=150,
        my_edit=my_edit,
        their_edit=their_edit,
        my_content="My content here",
        their_content="Their content here",
        base_content="Base content"
    )

    result = await system.auto_merge(conflict, MergeStrategy.KEEP_MINE)

    assert result.success is True
    assert result.merged_content == "My content here"


@pytest.mark.asyncio
async def test_auto_merge_keep_theirs():
    system = CollaborationConflictSystem(AsyncMock())

    my_edit = EditOperation(
        operation_id="op_1",
        user_id="user_1",
        content_id="content_1",
        chapter_number=5,
        operation_type="insert",
        start_position=100,
        end_position=200
    )

    their_edit = EditOperation(
        operation_id="op_2",
        user_id="user_2",
        content_id="content_1",
        chapter_number=5,
        operation_type="replace",
        start_position=150,
        end_position=250
    )

    conflict = Conflict(
        conflict_id="conflict_1",
        conflict_type=ConflictType.SIMULTANEOUS_EDIT,
        severity=ConflictSeverity.HIGH,
        content_id="content_1",
        chapter_number=5,
        position=150,
        my_edit=my_edit,
        their_edit=their_edit,
        my_content="My content",
        their_content="Their content",
        base_content="Base content"
    )

    result = await system.auto_merge(conflict, MergeStrategy.KEEP_THEIRS)

    assert result.success is True
    assert result.merged_content == "Their content"


@pytest.mark.asyncio
async def test_intelligent_merge_similar():
    system = CollaborationConflictSystem(AsyncMock())

    conflict = Conflict(
        conflict_id="conflict_1",
        conflict_type=ConflictType.SIMULTANEOUS_EDIT,
        severity=ConflictSeverity.HIGH,
        content_id="content_1",
        chapter_number=5,
        position=150,
        my_edit=EditOperation(
            operation_id="op_1",
            user_id="user_1",
            content_id="content_1",
            chapter_number=5,
            operation_type="insert",
            start_position=100,
            end_position=200
        ),
        their_edit=EditOperation(
            operation_id="op_2",
            user_id="user_2",
            content_id="content_1",
            chapter_number=5,
            operation_type="replace",
            start_position=150,
            end_position=250
        ),
        my_content="This is very similar content that is almost identical",
        their_content="This is very similar content that is almost identical with slight change",
        base_content="Base content"
    )

    merged = await system._intelligent_merge(conflict)

    assert merged is not None
    assert isinstance(merged, str)


@pytest.mark.asyncio
async def test_suggest_resolution():
    system = CollaborationConflictSystem(AsyncMock())

    my_edit = EditOperation(
        operation_id="op_1",
        user_id="user_1",
        content_id="content_1",
        chapter_number=5,
        operation_type="insert",
        start_position=100,
        end_position=200
    )

    their_edit = EditOperation(
        operation_id="op_2",
        user_id="user_2",
        content_id="content_1",
        chapter_number=5,
        operation_type="replace",
        start_position=150,
        end_position=250
    )

    conflict = Conflict(
        conflict_id="conflict_1",
        conflict_type=ConflictType.SIMULTANEOUS_EDIT,
        severity=ConflictSeverity.LOW,
        content_id="content_1",
        chapter_number=5,
        position=150,
        my_edit=my_edit,
        their_edit=their_edit,
        my_content="Similar content",
        their_content="Similar contents",
        base_content="Base content"
    )

    strategy, suggestion = await system.suggest_resolution(conflict)

    assert isinstance(strategy, MergeStrategy)
    assert isinstance(suggestion, str)


@pytest.mark.asyncio
async def test_apply_resolution():
    system = CollaborationConflictSystem(AsyncMock())

    my_edit = EditOperation(
        operation_id="op_1",
        user_id="user_1",
        content_id="content_1",
        chapter_number=5,
        operation_type="insert",
        start_position=100,
        end_position=200
    )

    their_edit = EditOperation(
        operation_id="op_2",
        user_id="user_2",
        content_id="content_1",
        chapter_number=5,
        operation_type="replace",
        start_position=150,
        end_position=250
    )

    conflict = Conflict(
        conflict_id="conflict_1",
        conflict_type=ConflictType.SIMULTANEOUS_EDIT,
        severity=ConflictSeverity.HIGH,
        content_id="content_1",
        chapter_number=5,
        position=150,
        my_edit=my_edit,
        their_edit=their_edit
    )

    resolution = ConflictResolution(
        resolution_id="res_1",
        conflict_id="conflict_1",
        resolved_by="user_1",
        merge_strategy=MergeStrategy.AUTO_MERGE,
        final_content="Resolved content"
    )

    result = await system.apply_resolution(conflict, resolution)

    assert result is True
    assert conflict.resolved is True


@pytest.mark.asyncio
async def test_detect_all_conflicts():
    system = CollaborationConflictSystem(AsyncMock())

    edit1 = EditOperation(
        operation_id="op_1",
        user_id="user_1",
        content_id="content_1",
        chapter_number=5,
        operation_type="insert",
        start_position=100,
        end_position=200
    )

    edit2 = EditOperation(
        operation_id="op_2",
        user_id="user_2",
        content_id="content_1",
        chapter_number=5,
        operation_type="replace",
        start_position=150,
        end_position=250
    )

    edit3 = EditOperation(
        operation_id="op_3",
        user_id="user_3",
        content_id="content_1",
        chapter_number=5,
        operation_type="insert",
        start_position=300,
        end_position=400
    )

    conflicts = await system.detect_all_conflicts([edit1, edit2, edit3], "Base content")

    assert isinstance(conflicts, list)


@pytest.mark.asyncio
async def test_create_three_way_merge():
    system = CollaborationConflictSystem(AsyncMock())

    result = await system.create_three_way_merge(
        my_content="My modified content",
        their_content="Their modified content",
        base_content="Original base content"
    )

    assert isinstance(result, MergeResult)


@pytest.mark.asyncio
async def test_get_conflict_statistics():
    system = CollaborationConflictSystem(AsyncMock())

    stats = await system.get_conflict_statistics("novel_1")

    assert isinstance(stats, dict)
    assert "total_conflicts" in stats


@pytest.mark.asyncio
async def test_get_user_conflict_history():
    system = CollaborationConflictSystem(AsyncMock())

    history = await system.get_user_conflict_history("user_1")

    assert isinstance(history, list)


@pytest.mark.asyncio
async def test_notify_conflict():
    system = CollaborationConflictSystem(AsyncMock())

    my_edit = EditOperation(
        operation_id="op_1",
        user_id="user_1",
        content_id="content_1",
        chapter_number=5,
        operation_type="insert",
        start_position=100,
        end_position=200
    )

    their_edit = EditOperation(
        operation_id="op_2",
        user_id="user_2",
        content_id="content_1",
        chapter_number=5,
        operation_type="replace",
        start_position=150,
        end_position=250
    )

    conflict = Conflict(
        conflict_id="conflict_1",
        conflict_type=ConflictType.SIMULTANEOUS_EDIT,
        severity=ConflictSeverity.HIGH,
        content_id="content_1",
        chapter_number=5,
        position=150,
        my_edit=my_edit,
        their_edit=their_edit
    )

    result = await system.notify_conflict(conflict, ["user_1", "user_2"])

    assert result is True


@pytest.mark.asyncio
async def test_lock_content_for_edit():
    system = CollaborationConflictSystem(AsyncMock())

    result = await system.lock_content_for_edit("content_1", "user_1", 300)

    assert result is True


@pytest.mark.asyncio
async def test_release_content_lock():
    system = CollaborationConflictSystem(AsyncMock())

    result = await system.release_content_lock("content_1", "user_1")

    assert result is True


@pytest.mark.asyncio
async def test_get_active_locks():
    system = CollaborationConflictSystem(AsyncMock())

    locks = await system.get_active_locks("content_1")

    assert isinstance(locks, list)


@pytest.mark.asyncio
async def test_suggest_edit_time():
    system = CollaborationConflictSystem(AsyncMock())

    suggestion = await system.suggest_edit_time("content_1")

    assert isinstance(suggestion, dict)
    assert "best_time" in suggestion


@pytest.mark.asyncio
async def test_create_conflict_report():
    system = CollaborationConflictSystem(AsyncMock())

    my_edit = EditOperation(
        operation_id="op_1",
        user_id="user_1",
        content_id="content_1",
        chapter_number=5,
        operation_type="insert",
        start_position=100,
        end_position=200
    )

    their_edit = EditOperation(
        operation_id="op_2",
        user_id="user_2",
        content_id="content_1",
        chapter_number=5,
        operation_type="replace",
        start_position=150,
        end_position=250
    )

    conflict = Conflict(
        conflict_id="conflict_1",
        conflict_type=ConflictType.SIMULTANEOUS_EDIT,
        severity=ConflictSeverity.HIGH,
        content_id="content_1",
        chapter_number=5,
        position=150,
        my_edit=my_edit,
        their_edit=their_edit
    )

    report = await system.create_conflict_report([conflict])

    assert isinstance(report, str)
    assert "1 conflicts" in report
