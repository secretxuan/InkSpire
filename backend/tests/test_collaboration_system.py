"""Tests for Collaboration System"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from unittest.mock import AsyncMock
from app.services.collaboration_system import (
    CollaborationRole,
    PermissionLevel,
    ChangeStatus,
    Collaborator,
    EditSuggestion,
    Comment,
    ReviewSession,
    ChangeRequest,
    VersionConflict,
    ActivityLog,
    CollaborationSystem
)


class TestCollaborationRole:
    def test_all_roles(self):
        assert CollaborationRole.OWNER == "owner"
        assert CollaborationRole.CO_AUTHOR == "co_author"
        assert CollaborationRole.EDITOR == "editor"
        assert CollaborationRole.BETA_READER == "beta_reader"
        assert CollaborationRole.PROOFREADER == "proofreader"
        assert CollaborationRole.REVIEWER == "reviewer"
        assert CollaborationRole.OBSERVER == "observer"


class TestPermissionLevel:
    def test_all_levels(self):
        assert PermissionLevel.READ == "read"
        assert PermissionLevel.COMMENT == "comment"
        assert PermissionLevel.SUGGEST == "suggest"
        assert PermissionLevel.EDIT == "edit"
        assert PermissionLevel.DELETE == "delete"
        assert PermissionLevel.ADMIN == "admin"


class TestChangeStatus:
    def test_all_statuses(self):
        assert ChangeStatus.PENDING == "pending"
        assert ChangeStatus.ACCEPTED == "accepted"
        assert ChangeStatus.REJECTED == "rejected"
        assert ChangeStatus.CONFLICT == "conflict"


class TestCollaborator:
    def test_create_collaborator(self):
        collab = Collaborator(
            collaborator_id="collab_1",
            novel_id="novel_1",
            user_id="user_1",
            role=CollaborationRole.CO_AUTHOR
        )
        assert collab.novel_id == "novel_1"
        assert collab.role == CollaborationRole.CO_AUTHOR
        assert collab.status == "pending"


class TestEditSuggestion:
    def test_create_suggestion(self):
        suggestion = EditSuggestion(
            suggestion_id="suggest_1",
            novel_id="novel_1",
            chapter_number=5,
            suggested_by="user_1"
        )
        assert suggestion.novel_id == "novel_1"
        assert suggestion.chapter_number == 5
        assert suggestion.status == ChangeStatus.PENDING


class TestCommentModel:
    def test_create_comment(self):
        comment = Comment(
            comment_id="comment_1",
            novel_id="novel_1",
            chapter_number=5,
            author_id="user_1",
            content="Great scene!"
        )
        assert comment.novel_id == "novel_1"
        assert comment.chapter_number == 5
        assert comment.resolved is False


class TestReviewSession:
    def test_create_review_session(self):
        session = ReviewSession(
            session_id="review_1",
            novel_id="novel_1",
            reviewer_id="user_1"
        )
        assert session.novel_id == "novel_1"
        assert session.status == "in_progress"


class TestChangeRequest:
    def test_create_change_request(self):
        request = ChangeRequest(
            request_id="change_1",
            novel_id="novel_1",
            requested_by="user_1",
            request_type="edit"
        )
        assert request.novel_id == "novel_1"
        assert request.status == ChangeStatus.PENDING


class TestVersionConflict:
    def test_create_conflict(self):
        conflict = VersionConflict(
            conflict_id="conflict_1",
            novel_id="novel_1",
            chapter_number=5
        )
        assert conflict.novel_id == "novel_1"
        assert conflict.status == ChangeStatus.CONFLICT


class TestActivityLog:
    def test_create_activity_log(self):
        log = ActivityLog(
            log_id="activity_1",
            novel_id="novel_1",
            user_id="user_1",
            action="edited",
            target_type="chapter",
            target_id="chapter_5"
        )
        assert log.novel_id == "novel_1"
        assert log.action == "edited"


# Async tests for system methods

@pytest.mark.asyncio
async def test_invite_collaborator():
    system = CollaborationSystem(AsyncMock())
    collab = await system.invite_collaborator(
        "novel_1",
        "user_2",
        "user2@example.com",
        CollaborationRole.EDITOR,
        PermissionLevel.EDIT,
        "user_1"
    )
    assert collab.novel_id == "novel_1"
    assert collab.role == CollaborationRole.EDITOR


@pytest.mark.asyncio
async def test_accept_invitation():
    system = CollaborationSystem(AsyncMock())
    collab = await system.accept_invitation("collab_1")
    assert collab.status == "accepted"


@pytest.mark.asyncio
async def test_decline_invitation():
    system = CollaborationSystem(AsyncMock())
    result = await system.decline_invitation("collab_1")
    assert result is True


@pytest.mark.asyncio
async def test_remove_collaborator():
    system = CollaborationSystem(AsyncMock())
    result = await system.remove_collaborator("novel_1", "user_2")
    assert result is True


@pytest.mark.asyncio
async def test_update_collaborator_role():
    system = CollaborationSystem(AsyncMock())
    collab = await system.update_collaborator_role(
        "collab_1",
        CollaborationRole.EDITOR,
        PermissionLevel.EDIT
    )
    assert collab.role == CollaborationRole.EDITOR


@pytest.mark.asyncio
async def test_get_collaborators():
    system = CollaborationSystem(AsyncMock())
    collabs = await system.get_collaborators("novel_1")
    assert isinstance(collabs, list)


@pytest.mark.asyncio
async def test_suggest_edit():
    system = CollaborationSystem(AsyncMock())
    suggestion = await system.suggest_edit(
        "novel_1",
        5,
        "user_1",
        100,
        150,
        "New text here",
        "Better flow"
    )
    assert suggestion.novel_id == "novel_1"
    assert suggestion.chapter_number == 5


@pytest.mark.asyncio
async def test_accept_suggestion():
    system = CollaborationSystem(AsyncMock())
    suggestion = await system.accept_suggestion("suggest_1", "user_1")
    assert suggestion.status == ChangeStatus.ACCEPTED


@pytest.mark.asyncio
async def test_reject_suggestion():
    system = CollaborationSystem(AsyncMock())
    suggestion = await system.reject_suggestion("suggest_1", "user_1", "Not needed")
    assert suggestion.status == ChangeStatus.REJECTED


@pytest.mark.asyncio
async def test_add_comment():
    system = CollaborationSystem(AsyncMock())
    comment = await system.add_comment(
        "novel_1",
        5,
        "user_1",
        "Great scene!",
        100,
        150,
        "style"
    )
    assert comment.novel_id == "novel_1"
    assert comment.chapter_number == 5


@pytest.mark.asyncio
async def test_reply_to_comment():
    system = CollaborationSystem(AsyncMock())
    reply = await system.reply_to_comment("comment_1", "I agree!", "user_2")
    assert reply.content == "I agree!"


@pytest.mark.asyncio
async def test_resolve_comment():
    system = CollaborationSystem(AsyncMock())
    comment = await system.resolve_comment("comment_1", "user_1")
    assert comment.resolved is True
    assert comment.resolved_by == "user_1"


@pytest.mark.asyncio
async def test_start_review_session():
    system = CollaborationSystem(AsyncMock())
    session = await system.start_review_session(
        "novel_1",
        "user_1",
        [1, 2, 3],
        ["plot", "character"]
    )
    assert session.novel_id == "novel_1"
    assert session.chapter_numbers == [1, 2, 3]


@pytest.mark.asyncio
async def test_submit_review():
    system = CollaborationSystem(AsyncMock())
    session = await system.submit_review("review_1", "Excellent work!", 5.0)
    assert session.status == "completed"
    assert session.overall_rating == 5.0


@pytest.mark.asyncio
async def test_request_change():
    system = CollaborationSystem(AsyncMock())
    request = await system.request_change(
        "novel_1",
        "user_1",
        "edit",
        "Rewrite this chapter",
        5,
        "high"
    )
    assert request.novel_id == "novel_1"
    assert request.priority == "high"


@pytest.mark.asyncio
async def test_approve_change_request():
    system = CollaborationSystem(AsyncMock())
    request = await system.approve_change_request("change_1", "user_1")
    assert request.status == ChangeStatus.ACCEPTED


@pytest.mark.asyncio
async def test_reject_change_request():
    system = CollaborationSystem(AsyncMock())
    request = await system.reject_change_request("change_1", "user_1", "Not feasible")
    assert request.status == ChangeStatus.REJECTED


@pytest.mark.asyncio
async def test_detect_conflicts():
    system = CollaborationSystem(AsyncMock())
    conflicts = await system.detect_conflicts("novel_1", 5)
    assert isinstance(conflicts, list)


@pytest.mark.asyncio
async def test_resolve_conflict():
    system = CollaborationSystem(AsyncMock())
    conflict = await system.resolve_conflict("conflict_1", "user_1", "Resolved text")
    assert conflict.status == ChangeStatus.ACCEPTED
    assert conflict.resolved_by == "user_1"


@pytest.mark.asyncio
async def test_get_activity_log():
    system = CollaborationSystem(AsyncMock())
    log = await system.get_activity_log("novel_1", 50)
    assert isinstance(log, list)


@pytest.mark.asyncio
async def test_track_activity():
    system = CollaborationSystem(AsyncMock())
    log = await system.track_activity(
        "novel_1",
        "user_1",
        "edited",
        "chapter",
        "chapter_5",
        "Fixed typo"
    )
    assert log.action == "edited"


@pytest.mark.asyncio
async def test_get_pending_suggestions():
    system = CollaborationSystem(AsyncMock())
    suggestions = await system.get_pending_suggestions("novel_1")
    assert isinstance(suggestions, list)


@pytest.mark.asyncio
async def test_get_unresolved_comments():
    system = CollaborationSystem(AsyncMock())
    comments = await system.get_unresolved_comments("novel_1")
    assert isinstance(comments, list)


@pytest.mark.asyncio
async def test_get_active_review_sessions():
    system = CollaborationSystem(AsyncMock())
    sessions = await system.get_active_review_sessions("novel_1")
    assert isinstance(sessions, list)


@pytest.mark.asyncio
async def test_assign_reviewer():
    system = CollaborationSystem(AsyncMock())
    session = await system.assign_reviewer("novel_1", "user_1", [1, 2, 3])
    assert session.novel_id == "novel_1"


@pytest.mark.asyncio
async def test_get_collaborator_stats():
    system = CollaborationSystem(AsyncMock())
    stats = await system.get_collaborator_stats("novel_1")
    assert isinstance(stats, dict)


@pytest.mark.asyncio
async def test_export_collaboration_report():
    system = CollaborationSystem(AsyncMock())
    report = await system.export_collaboration_report("novel_1")
    assert isinstance(report, dict)


@pytest.mark.asyncio
async def test_notify_collaborators():
    system = CollaborationSystem(AsyncMock())
    count = await system.notify_collaborators("novel_1", "update", "New changes available")
    assert isinstance(count, int)


@pytest.mark.asyncio
async def test_get_user_permissions():
    system = CollaborationSystem(AsyncMock())
    permissions = await system.get_user_permissions("novel_1", "user_1")
    assert isinstance(permissions, list)


@pytest.mark.asyncio
async def test_check_permission():
    system = CollaborationSystem(AsyncMock())
    has_permission = await system.check_permission("novel_1", "user_1", PermissionLevel.EDIT)
    assert has_permission is True


@pytest.mark.asyncio
async def test_merge_edits():
    system = CollaborationSystem(AsyncMock())
    success, conflicts = await system.merge_edits("novel_1", 5, ["user_1", "user_2"])
    assert success is True
    assert isinstance(conflicts, list)


@pytest.mark.asyncio
async def test_create_discussion_thread():
    system = CollaborationSystem(AsyncMock())
    thread_id = await system.create_discussion_thread(
        "novel_1",
        "Plot discussion",
        "Let's discuss the ending",
        "user_1"
    )
    assert isinstance(thread_id, str)


@pytest.mark.asyncio
async def test_get_all_pending_requests():
    system = CollaborationSystem(AsyncMock())
    requests = await system.get_all_pending_requests("novel_1")
    assert isinstance(requests, list)


@pytest.mark.asyncio
async def test_bulk_accept_suggestions():
    system = CollaborationSystem(AsyncMock())
    suggestions = await system.bulk_accept_suggestions(["s1", "s2"], "user_1")
    assert isinstance(suggestions, list)


@pytest.mark.asyncio
async def test_get_revision_history():
    system = CollaborationSystem(AsyncMock())
    history = await system.get_revision_history("novel_1", 5)
    assert isinstance(history, list)


@pytest.mark.asyncio
async def test_compare_versions():
    system = CollaborationSystem(AsyncMock())
    comparison = await system.compare_versions("novel_1", 5, 1, 2)
    assert isinstance(comparison, dict)
    assert "additions" in comparison
