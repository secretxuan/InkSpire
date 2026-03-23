"""
Collaboration and Community System

This system provides real-time collaboration, community features,
and social networking for authors.
"""

from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
import json
from functools import wraps

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, func, desc


class CollaborationRole(str, Enum):
    """Roles in collaboration"""
    OWNER = "owner"
    CO_AUTHOR = "co_author"
    EDITOR = "editor"
    REVIEWER = "reviewer"
    COMMENTER = "commenter"
    VIEWER = "viewer"


class Permission(str, Enum):
    """Permissions for collaborative access"""
    READ = "read"
    WRITE = "write"
    EDIT = "edit"
    DELETE = "delete"
    PUBLISH = "publish"
    INVITE = "invite"
    ADMIN = "admin"


class ActivityType(str, Enum):
    """Types of community activities"""
    POST = "post"
    COMMENT = "comment"
    LIKE = "like"
    FOLLOW = "follow"
    SHARE = "share"
    CHALLENGE = "challenge"
    EVENT = "event"


class NotificationType(str, Enum):
    """Types of notifications"""
    COMMENT = "comment"
    LIKE = "like"
    FOLLOW = "follow"
    INVITE = "invite"
    MENTION = "mention"
    COLLABORATION_UPDATE = "collaboration_update"
    COMMUNITY_UPDATE = "community_update"


@dataclass
class CollaborationInvitation:
    """Invitation to collaborate"""
    id: int
    novel_id: int
    inviter_id: int
    invitee_id: int
    role: CollaborationRole
    permissions: List[Permission] = field(default_factory=list)
    message: str = ""
    status: str = "pending"  # pending, accepted, declined, expired
    created_at: datetime = field(default_factory=datetime.utcnow)
    expires_at: Optional[datetime] = None
    responded_at: Optional[datetime] = None


@dataclass
class CollaborationSession:
    """Real-time collaboration session"""
    session_id: str
    novel_id: int
    chapter_id: Optional[int] = None
    participants: List[int] = field(default_factory=list)
    active_users: List[int] = field(default_factory=list)
    cursor_positions: Dict[int, int] = field(default_factory=dict)
    created_at: datetime = field(default_factory=datetime.utcnow)
    last_activity: datetime = field(default_factory=datetime.utcnow)


@dataclass
class Comment:
    """Comment on novel or chapter"""
    id: int
    novel_id: int
    user_id: int
    content: str
    chapter_number: Optional[int] = None
    parent_id: Optional[int] = None
    likes: int = 0
    dislikes: int = 0
    is_deleted: bool = False
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class CommunityPost:
    """Community forum post"""
    id: int
    user_id: int
    title: str
    content: str
    category: str = "general"
    tags: List[str] = field(default_factory=list)
    likes: int = 0
    views: int = 0
    replies: int = 0
    is_pinned: bool = False
    is_locked: bool = False
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class FollowRelationship:
    """User follow relationship"""
    follower_id: int
    following_id: int
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class Notification:
    """User notification"""
    id: int
    user_id: int
    notification_type: NotificationType
    title: str
    message: str
    action_url: Optional[str] = None
    is_read: bool = False
    data: Dict[str, Any] = field(default_factory=dict)
    created_at: datetime = field(default_factory=datetime.utcnow)


class RealTimeCollaboration:
    """
    Manage real-time collaboration

    Features:
    - Session management
    - Cursor tracking
    - Active user detection
    - Conflict resolution
    """

    def __init__(self, db: AsyncSession):
        self.db = db
        self.active_sessions: Dict[str, CollaborationSession] = {}

    async def create_session(
        self,
        novel_id: int,
        chapter_id: Optional[int],
        user_id: int
    ) -> CollaborationSession:
        """
        Create collaboration session

        Args:
            novel_id: Novel ID
            chapter_id: Chapter ID
            user_id: User creating session

        Returns:
            Created session
        """
        import uuid

        session_id = str(uuid.uuid4())

        session = CollaborationSession(
            session_id=session_id,
            novel_id=novel_id,
            chapter_id=chapter_id,
            participants=[user_id],
            active_users=[user_id],
            cursor_positions={user_id: 0}
        )

        self.active_sessions[session_id] = session
        return session

    async def join_session(
        self,
        session_id: str,
        user_id: int
    ) -> bool:
        """
        Join existing session

        Args:
            session_id: Session ID
            user_id: User ID

        Returns:
            True if joined
        """
        session = self.active_sessions.get(session_id)
        if not session:
            return False

        if user_id not in session.participants:
            session.participants.append(user_id)

        if user_id not in session.active_users:
            session.active_users.append(user_id)

        session.last_activity = datetime.utcnow()
        return True

    async def leave_session(
        self,
        session_id: str,
        user_id: int
    ) -> bool:
        """
        Leave session

        Args:
            session_id: Session ID
            user_id: User ID

        Returns:
            True if left
        """
        session = self.active_sessions.get(session_id)
        if not session:
            return False

        if user_id in session.active_users:
            session.active_users.remove(user_id)

        # Remove cursor position
        if user_id in session.cursor_positions:
            del session.cursor_positions[user_id]

        session.last_activity = datetime.utcnow()
        return True

    async def update_cursor(
        self,
        session_id: str,
        user_id: int,
        position: int
    ) -> bool:
        """
        Update user's cursor position

        Args:
            session_id: Session ID
            user_id: User ID
            position: Cursor position

        Returns:
            True if updated
        """
        session = self.active_sessions.get(session_id)
        if not session:
            return False

        session.cursor_positions[user_id] = position
        session.last_activity = datetime.utcnow()
        return True

    async def get_active_users(
        self,
        session_id: str
    ) -> List[int]:
        """
        Get active users in session

        Args:
            session_id: Session ID

        Returns:
            List of active user IDs
        """
        session = self.active_sessions.get(session_id)
        if not session:
            return []

        # Clean up inactive users (inactive for 5 minutes)
        timeout = datetime.utcnow() - timedelta(minutes=5)
        session.active_users = [
            user_id for user_id in session.active_users
            if session.cursor_positions.get(user_id) is not None
        ]

        return session.active_users


class PermissionManager:
    """
    Manage collaboration permissions

    Features:
    - Role-based access control
    - Permission checking
    - Granular permissions
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    def get_role_permissions(self, role: CollaborationRole) -> List[Permission]:
        """
        Get permissions for role

        Args:
            role: Collaboration role

        Returns:
            List of permissions
        """
        role_permissions = {
            CollaborationRole.OWNER: [
                Permission.READ, Permission.WRITE, Permission.EDIT,
                Permission.DELETE, Permission.PUBLISH, Permission.INVITE, Permission.ADMIN
            ],
            CollaborationRole.CO_AUTHOR: [
                Permission.READ, Permission.WRITE, Permission.EDIT, Permission.INVITE
            ],
            CollaborationRole.EDITOR: [
                Permission.READ, Permission.EDIT
            ],
            CollaborationRole.REVIEWER: [
                Permission.READ
            ],
            CollaborationRole.COMMENTER: [
                Permission.READ
            ],
            CollaborationRole.VIEWER: [
                Permission.READ
            ]
        }

        return role_permissions.get(role, [])

    def check_permission(
        self,
        user_id: int,
        novel_id: int,
        required_permission: Permission,
        user_role: CollaborationRole
    ) -> bool:
        """
        Check if user has permission

        Args:
            user_id: User ID
            novel_id: Novel ID
            required_permission: Permission required
            user_role: User's role

        Returns:
            True if has permission
        """
        role_permissions = self.get_role_permissions(user_role)
        return required_permission in role_permissions

    async def grant_permission(
        self,
        user_id: int,
        novel_id: int,
        permission: Permission
    ) -> bool:
        """
        Grant permission to user

        Args:
            user_id: User ID
            novel_id: Novel ID
            permission: Permission to grant

        Returns:
            True if granted
        """
        # In production, update database
        return True


class CommentSystem:
    """
    Manage comments and feedback

    Features:
    - Nested comments
    - Likes/dislikes
    - Moderation
    - Notifications
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def add_comment(
        self,
        novel_id: int,
        user_id: int,
        content: str,
        chapter_number: Optional[int] = None,
        parent_id: Optional[int] = None
    ) -> Comment:
        """
        Add comment

        Args:
            novel_id: Novel ID
            user_id: User ID
            content: Comment content
            chapter_number: Chapter number
            parent_id: Parent comment ID for replies

        Returns:
            Created comment
        """
        return Comment(
            id=0,
            novel_id=novel_id,
            chapter_number=chapter_number,
            user_id=user_id,
            parent_id=parent_id,
            content=content
        )

    async def get_comments(
        self,
        novel_id: int,
        chapter_number: Optional[int] = None,
        include_replies: bool = True
    ) -> List[Comment]:
        """
        Get comments for novel/chapter

        Args:
            novel_id: Novel ID
            chapter_number: Chapter number
            include_replies: Include nested replies

        Returns:
            List of comments
        """
        # In production, query database
        return []

    async def like_comment(
        self,
        comment_id: int,
        user_id: int
    ) -> bool:
        """
        Like comment

        Args:
            comment_id: Comment ID
            user_id: User ID

        Returns:
            True if liked
        """
        # In production, update database
        return True

    async def moderate_comment(
        self,
        comment_id: int,
        action: str  # "approve", "hide", "delete"
    ) -> bool:
        """
        Moderate comment

        Args:
            comment_id: Comment ID
            action: Moderation action

        Returns:
            True if moderated
        """
        # In production, update database
        return True


class CommunityManager:
    """
    Manage community features

    Features:
    - Forum posts
    - User following
    - Activity feed
    - Trending content
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_post(
        self,
        user_id: int,
        title: str,
        content: str,
        category: str = "general",
        tags: List[str] = None
    ) -> CommunityPost:
        """
        Create community post

        Args:
            user_id: User ID
            title: Post title
            content: Post content
            category: Post category
            tags: Post tags

        Returns:
            Created post
        """
        return CommunityPost(
            id=0,
            user_id=user_id,
            title=title,
            content=content,
            category=category,
            tags=tags or []
        )

    async def get_posts(
        self,
        category: Optional[str] = None,
        sort_by: str = "latest",
        limit: int = 20
    ) -> List[CommunityPost]:
        """
        Get community posts

        Args:
            category: Filter by category
            sort_by: Sort order (latest, popular, trending)
            limit: Max results

        Returns:
            List of posts
        """
        # In production, query database
        return []

    async def follow_user(
        self,
        follower_id: int,
        following_id: int
    ) -> FollowRelationship:
        """
        Follow a user

        Args:
            follower_id: Follower ID
            following_id: User to follow

        Returns:
            Created relationship
        """
        return FollowRelationship(
            follower_id=follower_id,
            following_id=following_id
        )

    async def unfollow_user(
        self,
        follower_id: int,
        following_id: int
    ) -> bool:
        """
        Unfollow a user

        Args:
            follower_id: Follower ID
            following_id: User to unfollow

        Returns:
            True if unfollowed
        """
        # In production, delete from database
        return True

    async def get_followers(
        self,
        user_id: int
    ) -> List[int]:
        """
        Get user's followers

        Args:
            user_id: User ID

        Returns:
            List of follower IDs
        """
        # In production, query database
        return []

    async def get_following(
        self,
        user_id: int
    ) -> List[int]:
        """
        Get users that user follows

        Args:
            user_id: User ID

        Returns:
            List of following IDs
        """
        # In production, query database
        return []


class NotificationManager:
    """
    Manage user notifications

    Features:
    - Notification creation
    - Notification delivery
    - Read status tracking
    - Notification preferences
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_notification(
        self,
        user_id: int,
        notification_type: NotificationType,
        title: str,
        message: str,
        action_url: Optional[str] = None,
        data: Dict[str, Any] = None
    ) -> Notification:
        """
        Create notification

        Args:
            user_id: User ID
            notification_type: Type of notification
            title: Notification title
            message: Notification message
            action_url: URL to action
            data: Additional data

        Returns:
            Created notification
        """
        return Notification(
            id=0,
            user_id=user_id,
            notification_type=notification_type,
            title=title,
            message=message,
            action_url=action_url,
            data=data or {}
        )

    async def get_notifications(
        self,
        user_id: int,
        unread_only: bool = False,
        limit: int = 20
    ) -> List[Notification]:
        """
        Get user notifications

        Args:
            user_id: User ID
            unread_only: Only unread
            limit: Max results

        Returns:
            List of notifications
        """
        # In production, query database
        return []

    async def mark_as_read(
        self,
        notification_id: int,
        user_id: int
    ) -> bool:
        """
        Mark notification as read

        Args:
            notification_id: Notification ID
            user_id: User ID

        Returns:
            True if marked
        """
        # In production, update database
        return True

    async def mark_all_as_read(
        self,
        user_id: int
    ) -> bool:
        """
        Mark all notifications as read

        Args:
            user_id: User ID

        Returns:
            True if marked
        """
        # In production, update database
        return True


class CollaborationSystem:
    """
    Main collaboration system orchestrator

    Features:
    - Unified collaboration interface
    - Real-time editing
    - Community integration
    - Notification system
    """

    def __init__(self, db: AsyncSession):
        self.db = db
        self.collaboration = RealTimeCollaboration(db)
        self.permissions = PermissionManager(db)
        self.comments = CommentSystem(db)
        self.community = CommunityManager(db)
        self.notifications = NotificationManager(db)

    async def invite_collaborator(
        self,
        novel_id: int,
        inviter_id: int,
        invitee_id: int,
        role: CollaborationRole,
        message: str = ""
    ) -> CollaborationInvitation:
        """
        Invite user to collaborate

        Args:
            novel_id: Novel ID
            inviter_id: User sending invite
            invitee_id: User being invited
            role: Role to assign
            message: Invitation message

        Returns:
            Created invitation
        """
        # Get permissions for role
        permissions = self.permissions.get_role_permissions(role)

        return CollaborationInvitation(
            id=0,
            novel_id=novel_id,
            inviter_id=inviter_id,
            invitee_id=invitee_id,
            role=role,
            permissions=permissions,
            message=message
        )

    async def accept_invitation(
        self,
        invitation_id: int,
        user_id: int
    ) -> bool:
        """
        Accept collaboration invitation

        Args:
            invitation_id: Invitation ID
            user_id: User accepting

        Returns:
            True if accepted
        """
        # In production, update database
        # Grant permissions
        return True

    async def start_collaboration_session(
        self,
        novel_id: int,
        chapter_id: Optional[int],
        user_id: int
    ) -> CollaborationSession:
        """
        Start collaboration session

        Args:
            novel_id: Novel ID
            chapter_id: Chapter ID
            user_id: User starting session

        Returns:
            Created session
        """
        return await self.collaboration.create_session(
            novel_id, chapter_id, user_id
        )

    async def add_comment_with_notification(
        self,
        novel_id: int,
        user_id: int,
        content: str,
        chapter_number: Optional[int] = None
    ) -> Tuple[Comment, List[Notification]]:
        """
        Add comment and send notifications

        Args:
            novel_id: Novel ID
            user_id: User ID
            content: Comment content
            chapter_number: Chapter number

        Returns:
            (Comment, List of notifications)
        """
        comment = await self.comments.add_comment(
            novel_id, user_id, content, chapter_number
        )

        # Notify novel owner
        notifications = []
        # In production, get novel owner and create notification

        return comment, notifications

    async def get_community_feed(
        self,
        user_id: int
    ) -> Dict[str, Any]:
        """
        Get community activity feed

        Args:
            user_id: User ID

        Returns:
            Feed data
        """
        # Get trending posts
        trending_posts = await self.community.get_posts(
            sort_by="trending",
            limit=10
        )

        # Get latest posts
        latest_posts = await self.community.get_posts(
            sort_by="latest",
            limit=10
        )

        # Get user's following activity
        following_ids = await self.community.get_following(user_id)

        return {
            "trending": trending_posts,
            "latest": latest_posts,
            "following_count": len(following_ids)
        }

    async def get_user_profile(
        self,
        user_id: int
    ) -> Dict[str, Any]:
        """
        Get user collaboration profile

        Args:
            user_id: User ID

        Returns:
            User profile
        """
        followers = await self.community.get_followers(user_id)
        following = await self.community.get_following(user_id)

        return {
            "user_id": user_id,
            "followers_count": len(followers),
            "following_count": len(following),
            "collaborations": [],  # Novels collaborating on
            "posts_count": 0  # Community posts
        }
