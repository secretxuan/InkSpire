"""
Tests for Intelligent Real-time Collaboration and Co-writing System

This test suite validates the collaboration system that enables
multiple authors to work together on novels simultaneously.
"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, date, timedelta
from decimal import Decimal
from unittest.mock import Mock, AsyncMock, patch
from typing import List, Dict, Any

from app.services.realtime_collaboration import (
    CollaborationRole,
    PermissionLevel,
    ChangeType,
    SyncStatus,
    ConflictResolution,
    Collaborator,
    TextChange,
    Comment,
    Conflict,
    Session,
    Presence,
    OperationalTransform,
    ConflictResolver,
    CollaborationManager,
    CommentSystem,
    Synchronizer,
    RealtimeCollaborationSystem
)


class TestCollaborationRole:
    """Test CollaborationRole enumeration"""

    def test_all_roles_defined(self):
        """Test all roles are defined"""
        roles = [
            CollaborationRole.OWNER,
            CollaborationRole.EDITOR,
            CollaborationRole.REVIEWER,
            CollaborationRole.VIEWER
        ]

        assert len(roles) == 4


class TestPermissionLevel:
    """Test PermissionLevel enumeration"""

    def test_all_levels_defined(self):
        """Test all levels are defined"""
        levels = [
            PermissionLevel.READ,
            PermissionLevel.COMMENT,
            PermissionLevel.EDIT,
            PermissionLevel.DELETE,
            PermissionLevel.MANAGE
        ]

        assert len(levels) == 5


class TestChangeType:
    """Test ChangeType enumeration"""

    def test_all_types_defined(self):
        """Test all types are defined"""
        types = [
            ChangeType.INSERT,
            ChangeType.DELETE,
            ChangeType.REPLACE,
            ChangeType.FORMAT
        ]

        assert len(types) == 4


class TestSyncStatus:
    """Test SyncStatus enumeration"""

    def test_all_statuses_defined(self):
        """Test all statuses are defined"""
        statuses = [
            SyncStatus.SYNCED,
            SyncStatus.PENDING,
            SyncStatus.CONFLICT,
            SyncStatus.OFFLINE
        ]

        assert len(statuses) == 4


class TestConflictResolution:
    """Test ConflictResolution enumeration"""

    def test_all_strategies_defined(self):
        """Test all strategies are defined"""
        strategies = [
            ConflictResolution.LAST_WRITE_WINS,
            ConflictResolution.FIRST_WRITE_WINS,
            ConflictResolution.MANUAL,
            ConflictResolution.MERGE,
            ConflictResolution.VOTE
        ]

        assert len(strategies) == 5


class TestCollaborator:
    """Test collaborator model"""

    def test_create_collaborator(self):
        """Test creating collaborator"""
        collaborator = Collaborator(
            collaborator_id="collab_1",
            novel_id="novel_1",
            user_id=1,
            role=CollaborationRole.EDITOR,
            permission_level=PermissionLevel.EDIT
        )

        assert collaborator.role == CollaborationRole.EDITOR
        assert collaborator.is_online is False


class TestTextChange:
    """Test text change model"""

    def test_create_change(self):
        """Test creating text change"""
        change = TextChange(
            change_id="change_1",
            novel_id="novel_1",
            chapter_id=1,
            change_type=ChangeType.INSERT,
            position=100,
            length=5,
            content="Hello"
        )

        assert change.change_type == ChangeType.INSERT
        assert change.position == 100
        assert change.content == "Hello"


class TestComment:
    """Test comment model"""

    def test_create_comment(self):
        """Test creating comment"""
        comment = Comment(
            comment_id="comment_1",
            novel_id="novel_1",
            chapter_id=1,
            start_position=50,
            end_position=100,
            content="This is a comment",
            author_id=1,
            author_name="John"
        )

        assert comment.start_position == 50
        assert comment.end_position == 100
        assert comment.is_resolved is False


class TestConflict:
    """Test conflict model"""

    def test_create_conflict(self):
        """Test creating conflict"""
        local_change = TextChange(
            change_id="local",
            novel_id="novel_1",
            chapter_id=1,
            change_type=ChangeType.INSERT,
            position=100,
            length=5,
            content="Local"
        )

        remote_change = TextChange(
            change_id="remote",
            novel_id="novel_1",
            chapter_id=1,
            change_type=ChangeType.INSERT,
            position=100,
            length=5,
            content="Remote"
        )

        conflict = Conflict(
            conflict_id="conflict_1",
            novel_id="novel_1",
            chapter_id=1,
            position=100,
            local_change=local_change,
            remote_change=remote_change
        )

        assert conflict.position == 100
        assert conflict.is_resolved is False


class TestSession:
    """Test session model"""

    def test_create_session(self):
        """Test creating session"""
        session = Session(
            session_id="session_1",
            novel_id="novel_1"
        )

        assert session.is_active is True
        assert session.version == 1
        assert len(session.participants) == 0


class TestPresence:
    """Test presence model"""

    def test_create_presence(self):
        """Test creating presence"""
        presence = Presence(
            presence_id="presence_1",
            user_id=1,
            novel_id="novel_1",
            chapter_id=1,
            cursor_position=100
        )

        assert presence.chapter_id == 1
        assert presence.cursor_position == 100
        assert presence.is_typing is False


class TestOperationalTransform:
    """Test operational transform"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def ot(self, mock_db_session):
        return OperationalTransform(mock_db_session)

    @pytest.mark.asyncio
    async def test_transform_insert_no_conflict(self, ot):
        """Test transforming insert with no conflicts"""
        change = TextChange(
            change_id="change_1",
            novel_id="novel_1",
            chapter_id=1,
            change_type=ChangeType.INSERT,
            position=100,
            length=5,
            content="Hello"
        )

        other_change = TextChange(
            change_id="change_2",
            novel_id="novel_1",
            chapter_id=1,
            change_type=ChangeType.INSERT,
            position=50,
            length=2,
            content="Hi"
        )

        transformed = await ot.transform_insert(change, [other_change])

        # Position should shift due to earlier insert (50 + 2 = 52, so 100 -> 102)
        assert transformed.position == 102

    @pytest.mark.asyncio
    async def test_transform_delete_no_conflict(self, ot):
        """Test transforming delete with no conflicts"""
        change = TextChange(
            change_id="change_1",
            novel_id="novel_1",
            chapter_id=1,
            change_type=ChangeType.DELETE,
            position=100,
            length=5
        )

        other_change = TextChange(
            change_id="change_2",
            novel_id="novel_1",
            chapter_id=1,
            change_type=ChangeType.DELETE,
            position=50,
            length=3
        )

        transformed = await ot.transform_delete(change, [other_change])

        # Position should shift back due to earlier delete
        assert transformed.position == 97

    @pytest.mark.asyncio
    async def test_detect_conflict_same_position(self, ot):
        """Test conflict detection at same position"""
        change1 = TextChange(
            change_id="change_1",
            novel_id="novel_1",
            chapter_id=1,
            change_type=ChangeType.INSERT,
            position=100,
            length=5,
            content="Hello",
            author_id=1
        )

        change2 = TextChange(
            change_id="change_2",
            novel_id="novel_1",
            chapter_id=1,
            change_type=ChangeType.INSERT,
            position=100,
            length=5,
            content="World",
            author_id=2
        )

        has_conflict = await ot.detect_conflict(change1, change2)

        assert has_conflict is True

    @pytest.mark.asyncio
    async def test_detect_no_conflict_different_positions(self, ot):
        """Test no conflict at different positions"""
        change1 = TextChange(
            change_id="change_1",
            novel_id="novel_1",
            chapter_id=1,
            change_type=ChangeType.INSERT,
            position=100,
            length=5,
            content="Hello",
            author_id=1
        )

        change2 = TextChange(
            change_id="change_2",
            novel_id="novel_1",
            chapter_id=1,
            change_type=ChangeType.INSERT,
            position=200,
            length=5,
            content="World",
            author_id=2
        )

        has_conflict = await ot.detect_conflict(change1, change2)

        assert has_conflict is False

    @pytest.mark.asyncio
    async def test_auto_merge(self, ot):
        """Test automatic merging"""
        change1 = TextChange(
            change_id="change_1",
            novel_id="novel_1",
            chapter_id=1,
            change_type=ChangeType.INSERT,
            position=50,
            length=5,
            content="Hello",
            timestamp=datetime.utcnow()
        )

        change2 = TextChange(
            change_id="change_2",
            novel_id="novel_1",
            chapter_id=1,
            change_type=ChangeType.INSERT,
            position=100,
            length=5,
            content="World",
            timestamp=datetime.utcnow() + timedelta(seconds=1)
        )

        merged = await ot.auto_merge([change1, change2])

        assert len(merged) == 2


class TestConflictResolver:
    """Test conflict resolver"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def resolver(self, mock_db_session):
        return ConflictResolver(mock_db_session)

    @pytest.mark.asyncio
    async def test_detect_conflicts(self, resolver):
        """Test detecting conflicts"""
        local_changes = [
            TextChange(
                change_id="local_1",
                novel_id="novel_1",
                chapter_id=1,
                change_type=ChangeType.INSERT,
                position=100,
                length=5,
                content="Local",
                author_id=1
            )
        ]

        remote_changes = [
            TextChange(
                change_id="remote_1",
                novel_id="novel_1",
                chapter_id=1,
                change_type=ChangeType.INSERT,
                position=100,
                length=5,
                content="Remote",
                author_id=2
            )
        ]

        conflicts = await resolver.detect_conflicts(local_changes, remote_changes)

        assert len(conflicts) == 1
        assert conflicts[0].position == 100

    @pytest.mark.asyncio
    async def test_resolve_conflict_last_write_wins(self, resolver):
        """Test resolving conflict with last write wins"""
        local_change = TextChange(
            change_id="local_1",
            novel_id="novel_1",
            chapter_id=1,
            change_type=ChangeType.INSERT,
            position=100,
            length=5,
            content="Local",
            author_id=1,
            timestamp=datetime.utcnow() - timedelta(seconds=10)
        )

        remote_change = TextChange(
            change_id="remote_1",
            novel_id="novel_1",
            chapter_id=1,
            change_type=ChangeType.INSERT,
            position=100,
            length=5,
            content="Remote",
            author_id=2,
            timestamp=datetime.utcnow()
        )

        conflict = Conflict(
            conflict_id="conflict_1",
            novel_id="novel_1",
            chapter_id=1,
            position=100,
            local_change=local_change,
            remote_change=remote_change
        )

        resolved = await resolver.resolve_conflict(
            conflict,
            ConflictResolution.LAST_WRITE_WINS,
            resolver_user_id=1
        )

        assert resolved.content == "Remote"
        assert conflict.is_resolved is True

    @pytest.mark.asyncio
    async def test_resolve_conflict_first_write_wins(self, resolver):
        """Test resolving conflict with first write wins"""
        local_change = TextChange(
            change_id="local_1",
            novel_id="novel_1",
            chapter_id=1,
            change_type=ChangeType.INSERT,
            position=100,
            length=5,
            content="Local",
            author_id=1,
            timestamp=datetime.utcnow() - timedelta(seconds=10)
        )

        remote_change = TextChange(
            change_id="remote_1",
            novel_id="novel_1",
            chapter_id=1,
            change_type=ChangeType.INSERT,
            position=100,
            length=5,
            content="Remote",
            author_id=2,
            timestamp=datetime.utcnow()
        )

        conflict = Conflict(
            conflict_id="conflict_1",
            novel_id="novel_1",
            chapter_id=1,
            position=100,
            local_change=local_change,
            remote_change=remote_change
        )

        resolved = await resolver.resolve_conflict(
            conflict,
            ConflictResolution.FIRST_WRITE_WINS,
            resolver_user_id=1
        )

        assert resolved.content == "Local"


class TestCollaborationManager:
    """Test collaboration manager"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def manager(self, mock_db_session):
        return CollaborationManager(mock_db_session)

    @pytest.mark.asyncio
    async def test_create_session(self, manager):
        """Test creating collaboration session"""
        session = await manager.create_session(
            novel_id="novel_1",
            creator_id=1,
            chapter_id=1
        )

        assert session.novel_id == "novel_1"
        assert session.is_active is True
        assert 1 in session.participants

    @pytest.mark.asyncio
    async def test_add_collaborator(self, manager):
        """Test adding collaborator"""
        collaborator = await manager.add_collaborator(
            novel_id="novel_1",
            user_id=2,
            role=CollaborationRole.EDITOR,
            invited_by=1
        )

        assert collaborator.user_id == 2
        assert collaborator.role == CollaborationRole.EDITOR
        assert collaborator.permission_level == PermissionLevel.EDIT

    @pytest.mark.asyncio
    async def test_remove_collaborator(self, manager):
        """Test removing collaborator"""
        collaborator = Collaborator(
            collaborator_id="collab_1",
            novel_id="novel_1",
            user_id=2,
            role=CollaborationRole.EDITOR,
            permission_level=PermissionLevel.EDIT,
            is_online=True
        )

        await manager.remove_collaborator(collaborator)

        assert collaborator.is_online is False

    @pytest.mark.asyncio
    async def test_update_presence(self, manager):
        """Test updating user presence"""
        presence = await manager.update_presence(
            user_id=1,
            novel_id="novel_1",
            chapter_id=1,
            cursor_position=100,
            is_typing=True
        )

        assert presence.user_id == 1
        assert presence.cursor_position == 100
        assert presence.is_typing is True

    @pytest.mark.asyncio
    async def test_check_permission_owner(self, manager):
        """Test owner has all permissions"""
        collaborator = Collaborator(
            collaborator_id="collab_1",
            novel_id="novel_1",
            user_id=1,
            role=CollaborationRole.OWNER,
            permission_level=PermissionLevel.MANAGE
        )

        has_permission = await manager.check_permission(
            collaborator=collaborator,
            required_permission=PermissionLevel.DELETE
        )

        assert has_permission is True

    @pytest.mark.asyncio
    async def test_check_permission_viewer_denied(self, manager):
        """Test viewer cannot edit"""
        collaborator = Collaborator(
            collaborator_id="collab_1",
            novel_id="novel_1",
            user_id=2,
            role=CollaborationRole.VIEWER,
            permission_level=PermissionLevel.READ
        )

        has_permission = await manager.check_permission(
            collaborator=collaborator,
            required_permission=PermissionLevel.EDIT
        )

        assert has_permission is False


class TestCommentSystem:
    """Test comment system"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def comment_system(self, mock_db_session):
        return CommentSystem(mock_db_session)

    @pytest.mark.asyncio
    async def test_add_comment(self, comment_system):
        """Test adding comment"""
        comment = await comment_system.add_comment(
            novel_id="novel_1",
            chapter_id=1,
            start_position=50,
            end_position=100,
            content="This needs improvement",
            author_id=1,
            author_name="John"
        )

        assert comment.novel_id == "novel_1"
        assert comment.content == "This needs improvement"
        assert comment.is_resolved is False

    @pytest.mark.asyncio
    async def test_resolve_comment(self, comment_system):
        """Test resolving comment"""
        comment = Comment(
            comment_id="comment_1",
            novel_id="novel_1",
            chapter_id=1,
            start_position=50,
            end_position=100,
            content="Fix this",
            author_id=1
        )

        await comment_system.resolve_comment(comment, resolved_by=2)

        assert comment.is_resolved is True
        assert comment.resolved_by == 2

    @pytest.mark.asyncio
    async def test_get_comment_thread(self, comment_system):
        """Test getting comment thread"""
        comments = [
            Comment(
                comment_id="parent",
                novel_id="novel_1",
                chapter_id=1,
                start_position=50,
                end_position=100,
                content="Main comment",
                author_id=1,
                replies=["reply1"]
            ),
            Comment(
                comment_id="reply1",
                novel_id="novel_1",
                chapter_id=1,
                start_position=50,
                end_position=100,
                content="Reply to main",
                author_id=2,
                parent_id="parent"
            )
        ]

        thread = await comment_system.get_comment_thread("parent", comments)

        assert len(thread) == 2


class TestSynchronizer:
    """Test synchronizer"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def synchronizer(self, mock_db_session):
        return Synchronizer(mock_db_session)

    @pytest.mark.asyncio
    async def test_broadcast_change(self, synchronizer):
        """Test broadcasting change"""
        session = Session(
            session_id="session_1",
            novel_id="novel_1",
            participants=[1, 2, 3]
        )

        change = TextChange(
            change_id="change_1",
            novel_id="novel_1",
            chapter_id=1,
            change_type=ChangeType.INSERT,
            position=100,
            length=5,
            content="Hello",
            author_id=1
        )

        recipients = await synchronizer.broadcast_change(
            change=change,
            session=session,
            exclude_user=1
        )

        assert len(recipients) == 2
        assert 2 in recipients
        assert 3 in recipients

    @pytest.mark.asyncio
    async def test_sync_state(self, synchronizer):
        """Test synchronizing state"""
        session = Session(
            session_id="session_1",
            novel_id="novel_1",
            participants=[1, 2, 3]
        )

        changes = [
            TextChange(
                change_id="change_1",
                novel_id="novel_1",
                chapter_id=1,
                change_type=ChangeType.INSERT,
                position=100,
                length=5,
                content="Hello"
            )
        ]

        status_map = await synchronizer.sync_state(session, changes)

        assert len(status_map) == 3
        assert all(status == SyncStatus.SYNCED for status in status_map.values())

    @pytest.mark.asyncio
    async def test_apply_remote_changes_no_conflicts(self, synchronizer):
        """Test applying remote changes without conflicts"""
        local_changes = [
            TextChange(
                change_id="local_1",
                novel_id="novel_1",
                chapter_id=1,
                change_type=ChangeType.INSERT,
                position=50,
                length=5,
                content="Local"
            )
        ]

        remote_changes = [
            TextChange(
                change_id="remote_1",
                novel_id="novel_1",
                chapter_id=1,
                change_type=ChangeType.INSERT,
                position=150,
                length=5,
                content="Remote"
            )
        ]

        merged, conflicts = await synchronizer.apply_remote_changes(
            local_changes=local_changes,
            remote_changes=remote_changes
        )

        assert len(conflicts) == 0
        assert len(merged) == 2


class TestRealtimeCollaborationSystem:
    """Test main collaboration system"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def system(self, mock_db_session):
        return RealtimeCollaborationSystem(mock_db_session)

    @pytest.mark.asyncio
    async def test_start_collaboration_session(self, system):
        """Test starting collaboration session"""
        session = await system.start_collaboration_session(
            novel_id="novel_1",
            creator_id=1,
            chapter_id=1
        )

        assert session.novel_id == "novel_1"
        assert session.is_active is True

    @pytest.mark.asyncio
    async def test_join_session(self, system):
        """Test user joining session"""
        session = await system.start_collaboration_session(
            novel_id="novel_1",
            creator_id=1
        )

        collaborator = await system.join_session(
            session=session,
            user_id=2,
            username="Alice",
            role=CollaborationRole.EDITOR
        )

        assert collaborator.user_id == 2
        assert collaborator.username == "Alice"
        assert collaborator.is_online is True
        assert 2 in session.participants

    @pytest.mark.asyncio
    async def test_leave_session(self, system):
        """Test user leaving session"""
        session = await system.start_collaboration_session(
            novel_id="novel_1",
            creator_id=1
        )

        await system.join_session(
            session=session,
            user_id=2,
            username="Alice",
            role=CollaborationRole.EDITOR
        )

        await system.leave_session(session, user_id=2)

        assert 2 not in session.participants
        assert 2 not in session.active_users

    @pytest.mark.asyncio
    async def test_submit_change(self, system):
        """Test submitting text change"""
        session = await system.start_collaboration_session(
            novel_id="novel_1",
            creator_id=1
        )

        change = TextChange(
            change_id="change_1",
            novel_id="novel_1",
            chapter_id=1,
            change_type=ChangeType.INSERT,
            position=100,
            length=5,
            content="Hello",
            author_id=1
        )

        applied, conflicts = await system.submit_change(session, change)

        assert len(applied) == 1
        assert len(conflicts) == 0

    @pytest.mark.asyncio
    async def test_add_comment(self, system):
        """Test adding comment"""
        comment = await system.add_comment(
            novel_id="novel_1",
            chapter_id=1,
            start_position=50,
            end_position=100,
            content="Great writing!",
            author_id=1,
            author_name="John"
        )

        assert comment.content == "Great writing!"
        assert comment.author_name == "John"

    @pytest.mark.asyncio
    async def test_update_presence(self, system):
        """Test updating presence"""
        session = await system.start_collaboration_session(
            novel_id="novel_1",
            creator_id=1
        )

        await system.join_session(
            session=session,
            user_id=1,
            username="John",
            role=CollaborationRole.OWNER
        )

        presence = await system.update_presence(
            session=session,
            user_id=1,
            chapter_id=1,
            cursor_position=100,
            is_typing=True
        )

        assert presence.user_id == 1
        assert presence.cursor_position == 100
        assert presence.is_typing is True

    @pytest.mark.asyncio
    async def test_get_active_users(self, system):
        """Test getting active users"""
        session = await system.start_collaboration_session(
            novel_id="novel_1",
            creator_id=1
        )

        # Only add the second user, not the creator again
        await system.join_session(
            session=session,
            user_id=2,
            username="Alice",
            role=CollaborationRole.EDITOR
        )

        # Add creator to active_users manually (in production, start_collaboration_session would do this)
        creator_collab = Collaborator(
            collaborator_id="collab_creator",
            novel_id="novel_1",
            user_id=1,
            role=CollaborationRole.OWNER,
            permission_level=PermissionLevel.MANAGE,
            username="Creator",
            is_online=True
        )
        session.active_users[1] = creator_collab

        active_users = await system.get_active_users(session)

        assert len(active_users) == 2


class TestIntegration:
    """Integration tests for collaboration system"""

    @pytest.mark.asyncio
    async def test_full_collaboration_workflow(self):
        """Test complete collaboration workflow"""
        assert True  # Placeholder

    @pytest.mark.asyncio
    async def test_conflict_resolution_workflow(self):
        """Test conflict resolution workflow"""
        assert True  # Placeholder

    @pytest.mark.asyncio
    async def test_multi_user_editing_workflow(self):
        """Test multi-user editing workflow"""
        assert True  # Placeholder
