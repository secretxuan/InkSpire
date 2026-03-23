"""
Intelligent Real-Time Collaborative Writing System

This system enables multiple users to write together in real-time with
live cursor tracking, comments, suggestions, and conflict resolution.
"""

from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
import json
import random
from collections import defaultdict

from sqlalchemy.ext.asyncio import AsyncSession


class PermissionLevel(str, Enum):
    """Permission levels for collaborators"""
    OWNER = "owner"  # Full control
    EDITOR = "editor"  # Can edit content
    REVIEWER = "reviewer"  # Can view and comment
    COMMENTER = "commenter"  # Can only comment
    VIEWER = "viewer"  # Read-only


class PresenceStatus(str, Enum):
    """User presence status"""
    ONLINE = "online"
    IDLE = "idle"
    OFFLINE = "offline"
    TYPING = "typing"


class CommentStatus(str, Enum):
    """Status of comments"""
    ACTIVE = "active"
    RESOLVED = "resolved"
    ARCHIVED = "archived"


class ChangeStatus(str, Enum):
    """Status of edits"""
    PENDING = "pending"
    APPLIED = "applied"
    CONFLICT = "conflict"
    REJECTED = "rejected"


@dataclass
class CollaborationSession:
    """A collaborative writing session"""
    session_id: str
    content_id: str
    novel_id: str

    # Session details
    chapter_number: Optional[int] = None
    created_at: datetime = field(default_factory=datetime.utcnow)
    last_activity: datetime = field(default_factory=datetime.utcnow)

    # Participants
    active_users: List[str] = field(default_factory=list)
    max_collaborators: int = 10

    # Status
    is_active: bool = True

    # Metadata
    session_name: str = ""


@dataclass
class Collaborator:
    """A user in a collaborative session"""
    user_id: str
    session_id: str

    # Permissions
    permission_level: PermissionLevel

    # Presence
    status: PresenceStatus = PresenceStatus.ONLINE
    last_seen: datetime = field(default_factory=datetime.utcnow)

    # Cursor
    cursor_position: int = 0
    selection_start: int = 0
    selection_end: int = 0

    # Display
    display_name: str = ""
    color: str = ""  # For cursor highlighting

    # Metadata
    joined_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class CollaborativeComment:
    """A comment on the document"""
    comment_id: str
    content_id: str
    session_id: str

    # Comment details
    author_id: str
    author_name: str
    text: str

    # Position
    position: int = 0
    length: int = 0

    # Thread
    parent_comment_id: Optional[str] = None
    replies: List[str] = field(default_factory=list)

    # Status
    status: CommentStatus = CommentStatus.ACTIVE
    resolved_by: Optional[str] = None
    resolved_at: Optional[datetime] = None

    # Mentions
    mentions: List[str] = field(default_factory=list)

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: Optional[datetime] = None


@dataclass
class EditChange:
    """An edit change from a user"""
    change_id: str
    session_id: str
    user_id: str

    # Change details
    position: int = 0
    old_length: int = 0
    new_length: int = 0
    old_text: str = ""
    new_text: str = ""

    # Status
    status: ChangeStatus = ChangeStatus.PENDING

    # Conflict resolution
    conflict_with: Optional[str] = None
    resolution_strategy: str = ""

    # Metadata
    timestamp: datetime = field(default_factory=datetime.utcnow)
    applied_at: Optional[datetime] = None


@dataclass
class DocumentState:
    """Current document state with all changes"""
    state_id: str
    session_id: str

    # Content
    content: str = ""
    version: int = 0

    # Pending changes
    pending_changes: List[EditChange] = field(default_factory=list)

    # Metadata
    last_updated: datetime = field(default_factory=datetime.utcnow)


class DocumentSyncEngine:
    """Handle real-time document synchronization"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def sync_document(
        self,
        session_id: str,
        change: EditChange,
        current_state: DocumentState
    ) -> DocumentState:
        """Synchronize a change to the document"""

        # Check for conflicts
        conflicts = await self._detect_conflicts(change, current_state)

        if conflicts:
            # Resolve conflicts
            resolved = await self._resolve_conflicts(change, conflicts, current_state)
            return resolved

        # Apply change
        new_content = (
            current_state.content[:change.position] +
            change.new_text +
            current_state.content[change.position + change.old_length:]
        )

        current_state.content = new_content
        current_state.version += 1
        change.status = ChangeStatus.APPLIED
        change.applied_at = datetime.utcnow()

        return current_state

    async def _detect_conflicts(
        self,
        change: EditChange,
        state: DocumentState
    ) -> List[EditChange]:
        """Detect conflicts with other pending changes"""

        conflicts = []

        for pending in state.pending_changes:
            # Check for overlapping edits
            change_end = change.position + change.new_length
            pending_end = pending.position + pending.new_length

            if (change.position < pending_end and change_end > pending.position):
                conflicts.append(pending)

        return conflicts

    async def _resolve_conflicts(
        self,
        change: EditChange,
        conflicts: List[EditChange],
        state: DocumentState
    ) -> DocumentState:
        """Resolve edit conflicts using OT"""

        # Simplified operational transformation
        # In production, would use proper OT algorithm

        for conflict in conflicts:
            # Adjust positions based on conflict
            if conflict.position < change.position:
                # Conflict comes before, no adjustment needed
                pass

        # Apply change
        return await self.sync_document(change.session_id, change, state)

    async def broadcast_change(
        self,
        session_id: str,
        change: EditChange,
        exclude_user: Optional[str] = None
    ) -> None:
        """Broadcast change to all connected users"""

        # In production, would use WebSocket to broadcast
        pass


class PresenceManager:
    """Manage user presence and cursors"""

    def __init__(self, db: AsyncSession):
        self.db = db
        self._presences: Dict[str, Collaborator] = {}

    async def track_cursor(
        self,
        user_id: str,
        session_id: str,
        cursor_position: int,
        selection_start: int = 0,
        selection_end: int = 0
    ) -> Collaborator:
        """Track user cursor position"""

        collaborator = await self._get_collaborator(user_id, session_id)
        collaborator.cursor_position = cursor_position
        collaborator.selection_start = selection_start
        collaborator.selection_end = selection_end
        collaborator.status = PresenceStatus.ONLINE
        collaborator.last_seen = datetime.utcnow()

        return collaborator

    async def update_presence(
        self,
        user_id: str,
        session_id: str,
        status: PresenceStatus
    ) -> Collaborator:
        """Update user presence status"""

        collaborator = await self._get_collaborator(user_id, session_id)
        collaborator.status = status
        collaborator.last_seen = datetime.utcnow()

        return collaborator

    async def get_active_users(
        self,
        session_id: str
    ) -> List[Collaborator]:
        """Get all active users in session"""

        return [
            collab for collab in self._presences.values()
            if collab.session_id == session_id
            and collab.status != PresenceStatus.OFFLINE
        ]

    async def broadcast_presence(
        self,
        session_id: str
    ) -> None:
        """Broadcast presence updates to all users"""

        # In production, would use WebSocket
        pass

    async def _get_collaborator(
        self,
        user_id: str,
        session_id: str
    ) -> Collaborator:
        """Get or create collaborator"""

        key = f"{session_id}:{user_id}"

        if key not in self._presences:
            self._presences[key] = Collaborator(
                user_id=user_id,
                session_id=session_id,
                permission_level=PermissionLevel.EDITOR,
                color=f"#{random.randint(0, 0xFFFFFF):06x}"
            )

        return self._presences[key]


class CommentManager:
    """Manage document comments"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def add_comment(
        self,
        content_id: str,
        session_id: str,
        author_id: str,
        author_name: str,
        text: str,
        position: int,
        length: int = 0,
        parent_id: Optional[str] = None,
        mentions: Optional[List[str]] = None
    ) -> CollaborativeComment:
        """Add a comment to the document"""

        comment = CollaborativeComment(
            comment_id=f"comment_{random.randint(1000, 9999)}",
            content_id=content_id,
            session_id=session_id,
            author_id=author_id,
            author_name=author_name,
            text=text,
            position=position,
            length=length,
            parent_comment_id=parent_id,
            mentions=mentions or []
        )

        return comment

    async def resolve_comment(
        self,
        comment_id: str,
        resolved_by: str
    ) -> CollaborativeComment:
        """Mark a comment as resolved"""

        comment = CollaborativeComment(
            comment_id=comment_id,
            content_id="",
            session_id="",
            author_id="",
            author_name="",
            text="",
            status=CommentStatus.RESOLVED,
            resolved_by=resolved_by,
            resolved_at=datetime.utcnow()
        )

        return comment

    async def reply_to_comment(
        self,
        parent_comment: CollaborativeComment,
        reply_text: str,
        author_id: str,
        author_name: str
    ) -> CollaborativeComment:
        """Reply to a comment"""

        reply = await self.add_comment(
            content_id=parent_comment.content_id,
            session_id=parent_comment.session_id,
            author_id=author_id,
            author_name=author_name,
            text=reply_text,
            position=parent_comment.position,
            parent_id=parent_comment.comment_id
        )

        return reply

    async def get_thread(
        self,
        comment_id: str
    ) -> List[CollaborativeComment]:
        """Get comment thread"""

        # In production, would fetch from DB
        return []


class PermissionManager:
    """Manage collaborator permissions"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def grant_access(
        self,
        content_id: str,
        user_id: str,
        permission_level: PermissionLevel,
        granted_by: str
    ) -> Collaborator:
        """Grant access to a user"""

        collaborator = Collaborator(
            user_id=user_id,
            session_id=f"session_{random.randint(1000, 9999)}",
            permission_level=permission_level
        )

        return collaborator

    async def revoke_access(
        self,
        content_id: str,
        user_id: str
    ) -> bool:
        """Revoke user access"""

        # In production, would update DB
        return True

    async def check_permission(
        self,
        user_id: str,
        content_id: str,
        required_permission: PermissionLevel
    ) -> bool:
        """Check if user has required permission"""

        # In production, would check against DB
        return True

    async def get_permissions(
        self,
        content_id: str
    ) -> List[Dict[str, Any]]:
        """Get all permissions for content"""

        return []


class CollaborativeWritingSystem:
    """Main collaborative writing system"""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.sync_engine = DocumentSyncEngine(db)
        self.presence_manager = PresenceManager(db)
        self.comment_manager = CommentManager(db)
        self.permission_manager = PermissionManager(db)

    async def start_collaboration(
        self,
        novel_id: str,
        content_id: str,
        chapter_number: Optional[int] = None,
        owner_id: str = ""
    ) -> CollaborationSession:
        """Start a collaborative writing session"""

        session = CollaborationSession(
            session_id=f"collab_{random.randint(1000, 9999)}",
            novel_id=novel_id,
            content_id=content_id,
            chapter_number=chapter_number,
            active_users=[owner_id] if owner_id else []
        )

        return session

    async def join_session(
        self,
        session_id: str,
        user_id: str,
        display_name: str,
        permission_level: PermissionLevel = PermissionLevel.EDITOR
    ) -> Collaborator:
        """User joins a collaborative session"""

        collaborator = Collaborator(
            user_id=user_id,
            session_id=session_id,
            permission_level=permission_level,
            display_name=display_name,
            color=f"#{random.randint(0, 0xFFFFFF):06x}"
        )

        return collaborator

    async def leave_session(
        self,
        session_id: str,
        user_id: str
    ) -> bool:
        """User leaves a session"""

        return True

    async def add_comment(
        self,
        session_id: str,
        user_id: str,
        user_name: str,
        text: str,
        position: int
    ) -> CollaborativeComment:
        """Add a comment"""

        return await self.comment_manager.add_comment(
            content_id="",
            session_id=session_id,
            author_id=user_id,
            author_name=user_name,
            text=text,
            position=position
        )

    async def apply_edit(
        self,
        session_id: str,
        user_id: str,
        position: int,
        new_text: str,
        old_text: str = ""
    ) -> EditChange:
        """Apply a user's edit to the document"""

        change = EditChange(
            change_id=f"change_{random.randint(1000, 9999)}",
            session_id=session_id,
            user_id=user_id,
            position=position,
            old_length=len(old_text),
            new_length=len(new_text),
            old_text=old_text,
            new_text=new_text
        )

        return change

    async def get_active_users(
        self,
        session_id: str
    ) -> List[Collaborator]:
        """Get all active users in session"""

        return await self.presence_manager.get_active_users(session_id)

    async def update_cursor(
        self,
        session_id: str,
        user_id: str,
        cursor_position: int
    ) -> Collaborator:
        """Update user's cursor position"""

        return await self.presence_manager.track_cursor(
            user_id=user_id,
            session_id=session_id,
            cursor_position=cursor_position
        )
