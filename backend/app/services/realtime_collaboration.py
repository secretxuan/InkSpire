"""
Intelligent Real-time Collaboration and Co-writing System

This system provides real-time collaboration features for multiple authors
to work together on novels simultaneously with conflict resolution and
synchronization.
"""

from typing import Dict, List, Optional, Any, Tuple, Set
from dataclasses import dataclass, field
from datetime import datetime, date, timedelta
from enum import Enum
import json
import re
import random
from collections import Counter, defaultdict
from decimal import Decimal

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, func, desc


class CollaborationRole(str, Enum):
    """Roles in collaboration"""
    OWNER = "owner"  # Owns the novel
    EDITOR = "editor"  # Can edit content
    REVIEWER = "reviewer"  # Can review and comment
    VIEWER = "viewer"  # Read-only access


class PermissionLevel(str, Enum):
    """Permission levels"""
    READ = "read"  # Can read
    COMMENT = "comment"  # Can add comments
    EDIT = "edit"  # Can edit
    DELETE = "delete"  # Can delete
    MANAGE = "manage"  # Can manage collaborators


class ChangeType(str, Enum):
    """Types of changes"""
    INSERT = "insert"  # Text inserted
    DELETE = "delete"  # Text deleted
    REPLACE = "replace"  # Text replaced
    FORMAT = "format"  # Formatting change


class SyncStatus(str, Enum):
    """Synchronization status"""
    SYNCED = "synced"  # Up to date
    PENDING = "pending"  # Awaiting sync
    CONFLICT = "conflict"  # Has conflicts
    OFFLINE = "offline"  # Working offline


class ConflictResolution(str, Enum):
    """Conflict resolution strategies"""
    LAST_WRITE_WINS = "last_write_wins"  # Most recent change wins
    FIRST_WRITE_WINS = "first_write_wins"  # Earliest change wins
    MANUAL = "manual"  # Require manual resolution
    MERGE = "merge"  # Attempt automatic merge
    VOTE = "vote"  # Collaborators vote


@dataclass
class Collaborator:
    """Collaborator on a novel"""
    collaborator_id: str
    novel_id: str
    user_id: int

    # Role and permissions
    role: CollaborationRole
    permission_level: PermissionLevel

    # Profile
    username: str = ""
    display_name: str = ""
    avatar_url: str = ""

    # Status
    is_online: bool = False
    last_seen: datetime = field(default_factory=datetime.utcnow)

    # Activity
    current_chapter: Optional[int] = None
    cursor_position: int = 0
    selection_start: int = 0
    selection_end: int = 0

    # Metadata
    joined_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class TextChange:
    """Text change operation"""
    change_id: str
    novel_id: str
    chapter_id: int

    # Change details
    change_type: ChangeType
    position: int  # Character position
    length: int  # Length of change (for delete/replace)
    content: str = ""  # New content (for insert/replace)

    # Author
    author_id: int = 0
    author_name: str = ""

    # Formatting
    is_bold: bool = False
    is_italic: bool = False

    # Metadata
    timestamp: datetime = field(default_factory=datetime.utcnow)
    is_applied: bool = False


@dataclass
class Comment:
    """Comment on content"""
    comment_id: str
    novel_id: str
    chapter_id: int

    # Position
    start_position: int
    end_position: int

    # Content
    content: str
    author_id: int
    author_name: str = ""

    # Status
    is_resolved: bool = False
    resolved_by: Optional[int] = None
    resolved_at: Optional[datetime] = None

    # Replies
    parent_id: Optional[str] = None  # If reply to another comment
    replies: List[str] = field(default_factory=list)  # List of reply IDs

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class Conflict:
    """Merge conflict"""
    conflict_id: str
    novel_id: str
    chapter_id: int

    # Conflict details
    position: int
    local_change: TextChange
    remote_change: TextChange

    # Resolution
    resolution_strategy: ConflictResolution = ConflictResolution.MANUAL
    is_resolved: bool = False
    resolved_by: Optional[int] = None
    resolved_at: Optional[datetime] = None

    # Metadata
    detected_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class Session:
    """Collaboration session"""
    session_id: str
    novel_id: str

    # Participants
    participants: List[int] = field(default_factory=list)  # List of user IDs
    active_users: Dict[int, Collaborator] = field(default_factory=dict)

    # State
    is_active: bool = True
    chapter_id: Optional[int] = None

    # Synchronization
    version: int = 1
    last_sync: datetime = field(default_factory=datetime.utcnow)

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)
    ended_at: Optional[datetime] = None


@dataclass
class Presence:
    """User presence information"""
    presence_id: str
    user_id: int
    novel_id: str

    # Location
    chapter_id: int
    cursor_position: int

    # Selection
    selection_start: int = 0
    selection_end: int = 0

    # Status
    is_typing: bool = False
    last_activity: datetime = field(default_factory=datetime.utcnow)


class OperationalTransform:
    """
    Operational transformation for concurrent editing

    Features:
    - Transform operations
    - Conflict detection
    - Automatic merging
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def transform_insert(
        self,
        change: TextChange,
        other_changes: List[TextChange]
    ) -> TextChange:
        """Transform insert operation against other changes"""
        transformed = TextChange(
            change_id=change.change_id,
            novel_id=change.novel_id,
            chapter_id=change.chapter_id,
            change_type=change.change_type,
            position=change.position,
            length=change.length,
            content=change.content,
            author_id=change.author_id,
            author_name=change.author_name,
            timestamp=change.timestamp
        )

        for other in other_changes:
            if other.change_type == ChangeType.INSERT:
                if other.position <= transformed.position:
                    transformed.position += len(other.content)
            elif other.change_type == ChangeType.DELETE:
                if other.position < transformed.position:
                    transformed.position -= other.length

        return transformed

    async def transform_delete(
        self,
        change: TextChange,
        other_changes: List[TextChange]
    ) -> TextChange:
        """Transform delete operation against other changes"""
        transformed = TextChange(
            change_id=change.change_id,
            novel_id=change.novel_id,
            chapter_id=change.chapter_id,
            change_type=change.change_type,
            position=change.position,
            length=change.length,
            content=change.content,
            author_id=change.author_id,
            author_name=change.author_name,
            timestamp=change.timestamp
        )

        for other in other_changes:
            if other.change_type == ChangeType.INSERT:
                if other.position < transformed.position:
                    transformed.position += len(other.content)
            elif other.change_type == ChangeType.DELETE:
                if other.position < transformed.position:
                    transformed.position -= other.length
                    # Adjust length to avoid overlap
                    overlap = max(0, (other.position + other.length) - transformed.position)
                    transformed.length = max(0, transformed.length - overlap)

        return transformed

    async def detect_conflict(
        self,
        local_change: TextChange,
        remote_change: TextChange
    ) -> bool:
        """Detect if two changes conflict"""
        # Changes at same position by different authors
        if (abs(local_change.position - remote_change.position) < 10 and
            local_change.author_id != remote_change.author_id):
            return True

        # Overlapping changes
        if (local_change.change_type == ChangeType.DELETE and
            remote_change.change_type == ChangeType.DELETE):
            local_end = local_change.position + local_change.length
            remote_end = remote_change.position + remote_change.length
            if not (local_end <= remote_change.position or remote_end <= local_change.position):
                return True

        return False

    async def auto_merge(
        self,
        changes: List[TextChange]
    ) -> List[TextChange]:
        """Automatically merge non-conflicting changes"""
        if not changes:
            return []

        # Sort by timestamp
        sorted_changes = sorted(changes, key=lambda c: c.timestamp)

        merged = []
        for change in sorted_changes:
            # Transform against previous changes
            if change.change_type == ChangeType.INSERT:
                transformed = await self.transform_insert(change, merged)
            elif change.change_type == ChangeType.DELETE:
                transformed = await self.transform_delete(change, merged)
            else:
                transformed = change

            merged.append(transformed)

        return merged


class ConflictResolver:
    """
    Resolve merge conflicts

    Features:
    - Conflict detection
    - Resolution strategies
    - Manual resolution UI
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def detect_conflicts(
        self,
        local_changes: List[TextChange],
        remote_changes: List[TextChange]
    ) -> List[Conflict]:
        """Detect conflicts between local and remote changes"""
        conflicts = []
        ot = OperationalTransform(self.db)

        for local in local_changes:
            for remote in remote_changes:
                if await ot.detect_conflict(local, remote):
                    conflict = Conflict(
                        conflict_id=f"conflict_{random.randint(1000, 9999)}",
                        novel_id=local.novel_id,
                        chapter_id=local.chapter_id,
                        position=local.position,
                        local_change=local,
                        remote_change=remote
                    )
                    conflicts.append(conflict)

        return conflicts

    async def resolve_conflict(
        self,
        conflict: Conflict,
        strategy: ConflictResolution,
        resolver_user_id: int
    ) -> TextChange:
        """Resolve conflict using specified strategy"""
        if strategy == ConflictResolution.LAST_WRITE_WINS:
            # Use most recent change
            if conflict.remote_change.timestamp > conflict.local_change.timestamp:
                resolved = conflict.remote_change
            else:
                resolved = conflict.local_change

        elif strategy == ConflictResolution.FIRST_WRITE_WINS:
            # Use earliest change
            if conflict.local_change.timestamp < conflict.remote_change.timestamp:
                resolved = conflict.local_change
            else:
                resolved = conflict.remote_change

        elif strategy == ConflictResolution.MERGE:
            # Attempt to merge both changes
            resolved = conflict.local_change
            # Append remote content if different
            if conflict.remote_change.content and conflict.remote_change.content != conflict.local_change.content:
                resolved.content += " " + conflict.remote_change.content

        else:  # MANUAL or VOTE
            # Return local change as default, requires manual intervention
            resolved = conflict.local_change

        conflict.is_resolved = True
        conflict.resolved_by = resolver_user_id
        conflict.resolved_at = datetime.utcnow()

        return resolved


class CollaborationManager:
    """
    Manage collaboration sessions

    Features:
    - Session management
    - Permission control
    - Presence tracking
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_session(
        self,
        novel_id: str,
        creator_id: int,
        chapter_id: Optional[int] = None
    ) -> Session:
        """Create collaboration session"""
        session = Session(
            session_id=f"session_{random.randint(1000, 9999)}",
            novel_id=novel_id,
            participants=[creator_id],
            is_active=True,
            chapter_id=chapter_id
        )

        return session

    async def add_collaborator(
        self,
        novel_id: str,
        user_id: int,
        role: CollaborationRole,
        invited_by: int
    ) -> Collaborator:
        """Add collaborator to novel"""
        collaborator = Collaborator(
            collaborator_id=f"collab_{random.randint(1000, 9999)}",
            novel_id=novel_id,
            user_id=user_id,
            role=role,
            permission_level=self._role_to_permission(role)
        )

        return collaborator

    async def remove_collaborator(
        self,
        collaborator: Collaborator
    ) -> None:
        """Remove collaborator from novel"""
        collaborator.is_online = False

    async def update_presence(
        self,
        user_id: int,
        novel_id: str,
        chapter_id: int,
        cursor_position: int,
        is_typing: bool = False
    ) -> Presence:
        """Update user presence"""
        presence = Presence(
            presence_id=f"presence_{user_id}",
            user_id=user_id,
            novel_id=novel_id,
            chapter_id=chapter_id,
            cursor_position=cursor_position,
            is_typing=is_typing
        )

        return presence

    async def get_active_users(
        self,
        novel_id: str,
        session: Session
    ) -> List[Collaborator]:
        """Get list of active users in session"""
        active = []
        for user_id in session.participants:
            if user_id in session.active_users:
                collab = session.active_users[user_id]
                if collab.is_online:
                    active.append(collab)

        return active

    async def check_permission(
        self,
        collaborator: Collaborator,
        required_permission: PermissionLevel
    ) -> bool:
        """Check if collaborator has required permission"""
        permission_order = {
            PermissionLevel.READ: 1,
            PermissionLevel.COMMENT: 2,
            PermissionLevel.EDIT: 3,
            PermissionLevel.DELETE: 4,
            PermissionLevel.MANAGE: 5
        }

        return permission_order.get(collaborator.permission_level, 0) >= permission_order.get(required_permission, 0)

    def _role_to_permission(self, role: CollaborationRole) -> PermissionLevel:
        """Map role to permission level"""
        mapping = {
            CollaborationRole.VIEWER: PermissionLevel.READ,
            CollaborationRole.REVIEWER: PermissionLevel.COMMENT,
            CollaborationRole.EDITOR: PermissionLevel.EDIT,
            CollaborationRole.OWNER: PermissionLevel.MANAGE
        }
        return mapping.get(role, PermissionLevel.READ)


class CommentSystem:
    """
    Manage comments and discussions

    Features:
    - Comment creation
    - Threaded replies
    - Resolution tracking
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def add_comment(
        self,
        novel_id: str,
        chapter_id: int,
        start_position: int,
        end_position: int,
        content: str,
        author_id: int,
        author_name: str,
        parent_id: Optional[str] = None
    ) -> Comment:
        """Add comment to content"""
        comment = Comment(
            comment_id=f"comment_{random.randint(1000, 9999)}",
            novel_id=novel_id,
            chapter_id=chapter_id,
            start_position=start_position,
            end_position=end_position,
            content=content,
            author_id=author_id,
            author_name=author_name,
            parent_id=parent_id
        )

        # If it's a reply, add to parent's replies list
        if parent_id:
            # In production, would update parent comment
            pass

        return comment

    async def resolve_comment(
        self,
        comment: Comment,
        resolved_by: int
    ) -> None:
        """Mark comment as resolved"""
        comment.is_resolved = True
        comment.resolved_by = resolved_by
        comment.resolved_at = datetime.utcnow()

    async def get_comment_thread(
        self,
        comment_id: str,
        all_comments: List[Comment]
    ) -> List[Comment]:
        """Get threaded discussion for comment"""
        thread = []
        comment_map = {c.comment_id: c for c in all_comments}

        if comment_id not in comment_map:
            return thread

        # Add main comment
        main_comment = comment_map[comment_id]
        thread.append(main_comment)

        # Add replies
        for reply_id in main_comment.replies:
            if reply_id in comment_map:
                thread.append(comment_map[reply_id])

        return thread


class Synchronizer:
    """
    Synchronize changes across clients

    Features:
    - Change broadcasting
    - State synchronization
    - Offline support
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def broadcast_change(
        self,
        change: TextChange,
        session: Session,
        exclude_user: Optional[int] = None
    ) -> List[int]:
        """Broadcast change to all session participants"""
        recipients = []
        for user_id in session.participants:
            if exclude_user and user_id == exclude_user:
                continue
            recipients.append(user_id)

        return recipients

    async def sync_state(
        self,
        session: Session,
        changes: List[TextChange]
    ) -> Dict[int, SyncStatus]:
        """Synchronize state across all clients"""
        status_map = {}

        for user_id in session.participants:
            # In production, would check each client's sync status
            status_map[user_id] = SyncStatus.SYNCED

        return status_map

    async def apply_remote_changes(
        self,
        local_changes: List[TextChange],
        remote_changes: List[TextChange]
    ) -> Tuple[List[TextChange], List[Conflict]]:
        """Apply remote changes to local state"""
        ot = OperationalTransform(self.db)
        resolver = ConflictResolver(self.db)

        # Detect conflicts
        conflicts = await resolver.detect_conflicts(local_changes, remote_changes)

        # Transform and merge non-conflicting changes
        all_changes = local_changes + remote_changes
        merged = await ot.auto_merge(all_changes)

        return merged, conflicts


class RealtimeCollaborationSystem:
    """
    Main real-time collaboration system

    Features:
    - Multi-user editing
    - Conflict resolution
    - Comments and discussions
    - Presence tracking
    - Permission management
    """

    def __init__(self, db: AsyncSession):
        self.db = db
        self.collaboration_manager = CollaborationManager(db)
        self.ot = OperationalTransform(db)
        self.conflict_resolver = ConflictResolver(db)
        self.comment_system = CommentSystem(db)
        self.synchronizer = Synchronizer(db)

    async def start_collaboration_session(
        self,
        novel_id: str,
        creator_id: int,
        chapter_id: Optional[int] = None
    ) -> Session:
        """Start collaboration session"""
        return await self.collaboration_manager.create_session(
            novel_id=novel_id,
            creator_id=creator_id,
            chapter_id=chapter_id
        )

    async def join_session(
        self,
        session: Session,
        user_id: int,
        username: str,
        role: CollaborationRole
    ) -> Collaborator:
        """User joins collaboration session"""
        collaborator = await self.collaboration_manager.add_collaborator(
            novel_id=session.novel_id,
            user_id=user_id,
            role=role,
            invited_by=session.participants[0] if session.participants else user_id
        )

        collaborator.username = username
        collaborator.display_name = username
        collaborator.is_online = True

        session.participants.append(user_id)
        session.active_users[user_id] = collaborator

        return collaborator

    async def leave_session(
        self,
        session: Session,
        user_id: int
    ) -> None:
        """User leaves collaboration session"""
        if user_id in session.active_users:
            collaborator = session.active_users[user_id]
            await self.collaboration_manager.remove_collaborator(collaborator)
            del session.active_users[user_id]

        if user_id in session.participants:
            session.participants.remove(user_id)

    async def submit_change(
        self,
        session: Session,
        change: TextChange
    ) -> Tuple[List[TextChange], List[Conflict]]:
        """Submit text change to session"""
        # Broadcast to other users
        recipients = await self.synchronizer.broadcast_change(
            change=change,
            session=session,
            exclude_user=change.author_id
        )

        # Apply operational transformation
        other_changes = [c for c in session.active_users.values() if c.user_id != change.author_id]
        # In production, would get pending changes from other users

        return [change], []

    async def add_comment(
        self,
        novel_id: str,
        chapter_id: int,
        start_position: int,
        end_position: int,
        content: str,
        author_id: int,
        author_name: str,
        parent_id: Optional[str] = None
    ) -> Comment:
        """Add comment to content"""
        return await self.comment_system.add_comment(
            novel_id=novel_id,
            chapter_id=chapter_id,
            start_position=start_position,
            end_position=end_position,
            content=content,
            author_id=author_id,
            author_name=author_name,
            parent_id=parent_id
        )

    async def resolve_comment(
        self,
        comment: Comment,
        resolved_by: int
    ) -> None:
        """Resolve comment"""
        await self.comment_system.resolve_comment(comment, resolved_by)

    async def update_presence(
        self,
        session: Session,
        user_id: int,
        chapter_id: int,
        cursor_position: int,
        is_typing: bool = False
    ) -> Presence:
        """Update user presence in session"""
        presence = await self.collaboration_manager.update_presence(
            user_id=user_id,
            novel_id=session.novel_id,
            chapter_id=chapter_id,
            cursor_position=cursor_position,
            is_typing=is_typing
        )

        if user_id in session.active_users:
            collab = session.active_users[user_id]
            collab.current_chapter = chapter_id
            collab.cursor_position = cursor_position
            collab.last_seen = datetime.utcnow()

        return presence

    async def get_active_users(
        self,
        session: Session
    ) -> List[Collaborator]:
        """Get list of active users"""
        return await self.collaboration_manager.get_active_users(
            novel_id=session.novel_id,
            session=session
        )

    async def check_permission(
        self,
        collaborator: Collaborator,
        required_permission: PermissionLevel
    ) -> bool:
        """Check if collaborator has permission"""
        return await self.collaboration_manager.check_permission(
            collaborator=collaborator,
            required_permission=required_permission
        )

    async def sync_changes(
        self,
        session: Session,
        local_changes: List[TextChange],
        remote_changes: List[TextChange]
    ) -> Tuple[List[TextChange], List[Conflict]]:
        """Synchronize local and remote changes"""
        return await self.synchronizer.apply_remote_changes(
            local_changes=local_changes,
            remote_changes=remote_changes
        )
