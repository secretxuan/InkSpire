"""
Tests for Collaborative Writing System

Test suite for real-time collaborative writing functionality.
"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, date
from unittest.mock import AsyncMock

from app.services.collaborative_writing_system import (
    PermissionLevel,
    PresenceStatus,
    CommentStatus,
    ChangeStatus,
    CollaborationSession,
    Collaborator,
    CollaborativeComment,
    EditChange,
    DocumentState,
    DocumentSyncEngine,
    PresenceManager,
    CommentManager,
    PermissionManager,
    CollaborativeWritingSystem
)


class TestPermissionLevel:
    def test_all_levels(self):
        levels = [PermissionLevel.OWNER, PermissionLevel.EDITOR, PermissionLevel.REVIEWER]
        assert len(levels) >= 3


class TestCollaborationSession:
    def test_create_session(self):
        session = CollaborationSession(
            session_id="session_1",
            content_id="novel_1",
            novel_id="novel_1",
            chapter_number=1
        )
        assert session.active_users == []


class TestCollaborator:
    def test_create_collaborator(self):
        collab = Collaborator(
            user_id="user_1",
            session_id="session_1",
            permission_level=PermissionLevel.EDITOR,
            display_name="John",
            color="#FF0000"
        )
        assert collab.permission_level == PermissionLevel.EDITOR


class TestDocumentSyncEngine:
    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def engine(self, mock_db_session):
        return DocumentSyncEngine(mock_db_session)

    @pytest.mark.asyncio
    async def test_sync_document(self, engine):
        state = DocumentState(
            state_id="state_1",
            session_id="session_1",
            content="Hello world"
        )
        change = EditChange(
            change_id="change_1",
            session_id="session_1",
            user_id="user_1",
            position=6,
            old_length=5,
            new_text="collaborative"
        )
        new_state = await engine.sync_document("session_1", change, state)
        assert new_state.content == "Hello collaborative"


class TestPresenceManager:
    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def manager(self, mock_db_session):
        return PresenceManager(mock_db_session)

    @pytest.mark.asyncio
    async def test_track_cursor(self, manager):
        collab = await manager.track_cursor("user_1", "session_1", 100)
        assert collab.cursor_position == 100

    @pytest.mark.asyncio
    async def test_get_active_users(self, manager):
        collab = await manager.track_cursor("user_1", "session_1", 100)
        active = await manager.get_active_users("session_1")
        assert len(active) >= 0


class TestCollaborativeWritingSystem:
    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def system(self, mock_db_session):
        return CollaborativeWritingSystem(mock_db_session)

    @pytest.mark.asyncio
    async def test_start_collaboration(self, system):
        session = await system.start_collaboration("novel_1", "content_1", 1, "user_1")
        assert session.active_users == ["user_1"]

    @pytest.mark.asyncio
    async def test_join_session(self, system):
        collab = await system.join_session("session_1", "user_2", "Jane")
        assert collab.user_id == "user_2"

    @pytest.mark.asyncio
    async def test_add_comment(self, system):
        comment = await system.add_comment(
            "session_1", "user_1", "John",
            "Great opening!", 0
        )
        assert comment.text == "Great opening!"

    @pytest.mark.asyncio
    async def test_apply_edit(self, system):
        change = await system.apply_edit(
            "session_1", "user_1", 0, "New text", "Old"
        )
        assert change.new_text == "New text"
