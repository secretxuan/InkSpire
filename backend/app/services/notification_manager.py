"""
Real-time Notification System

This module provides comprehensive notification functionality to keep users
informed about important events and updates.

Key features:
- Multiple notification channels (in-app, email, push, WebSocket)
- Notification preferences and filtering
- Notification templates
- Scheduled notifications
- Notification history
- Read/unread status
- Notification aggregation
- Real-time delivery

Round 181: 实时通知系统
"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
import logging

logger = logging.getLogger(__name__)


class NotificationType(str, Enum):
    """Types of notifications"""
    # Generation events
    GENERATION_STARTED = "generation_started"
    GENERATION_PROGRESS = "generation_progress"
    GENERATION_COMPLETED = "generation_completed"
    GENERATION_FAILED = "generation_failed"
    CHAPTER_GENERATED = "chapter_generated"
    OUTLINE_GENERATED = "outline_generated"

    # Collaboration events
    COMMENT_POSTED = "comment_posted"
    REPLY_POSTED = "reply_posted"
    LIKE_RECEIVED = "like_received"
    MENTION = "mention"

    # System events
    SYSTEM_ANNOUNCEMENT = "system_announcement"
    FEATURE_UPDATE = "feature_update"
    MAINTENANCE_SCHEDULED = "maintenance_scheduled"

    # User activity
    NEW_FOLLOWER = "new_follower"
    NOVEL_PUBLISHED = "novel_published"
    ACHIEVEMENT_UNLOCKED = "achievement_unlocked"

    # Reminders
    DAILY_REMINDER = "daily_reminder"
    WEEKLY_DIGEST = "weekly_digest"


class NotificationChannel(str, Enum):
    """Notification delivery channels"""
    IN_APP = "in_app"  # Shown in app notification center
    EMAIL = "email"  # Sent via email
    PUSH = "push"  # Push notification
    WEBSOCKET = "websocket"  # Real-time via WebSocket
    SMS = "sms"  # SMS message


class NotificationPriority(str, Enum):
    """Notification priority levels"""
    LOW = "low"
    NORMAL = "normal"
    HIGH = "high"
    URGENT = "urgent"


@dataclass
class NotificationTemplate:
    """Template for notification messages"""
    template_id: str
    name: str
    notification_type: NotificationType
    title_template: str
    body_template: str
    default_priority: NotificationPriority = NotificationPriority.NORMAL
    default_channels: List[NotificationChannel] = field(default_factory=list)
    action_url: Optional[str] = None
    action_label: Optional[str] = None


@dataclass
class Notification:
    """A notification instance"""
    notification_id: str
    user_id: int
    notification_type: NotificationType
    title: str
    body: str
    priority: NotificationPriority = NotificationPriority.NORMAL
    channels: List[NotificationChannel] = field(default_factory=list)

    # Metadata
    created_at: datetime = field(default_factory=datetime.now)
    read_at: Optional[datetime] = None
    delivered: Dict[str, datetime] = field(default_factory=dict)  # channel -> delivered_at

    # Related entities
    related_novel_id: Optional[int] = None
    related_chapter_number: Optional[int] = None
    related_user_id: Optional[int] = None
    related_comment_id: Optional[int] = None

    # Action
    action_url: Optional[str] = None
    action_label: Optional[str] = None

    # Data
    data: Dict[str, Any] = field(default_factory=dict)


@dataclass
class NotificationPreference:
    """User's notification preferences"""
    user_id: int
    notification_type: NotificationType
    enabled: bool = True
    channels: List[NotificationChannel] = field(default_factory=list)

    # Timing preferences
    quiet_hours_start: Optional[str] = None  # HH:MM format
    quiet_hours_end: Optional[str] = None
    digest_frequency: str = "immediate"  # immediate, hourly, daily, weekly

    # Filtering
    min_priority: NotificationPriority = NotificationPriority.NORMAL


class NotificationManager:
    """
    Real-time notification manager

    Handles creating, delivering, and managing notifications.
    """

    def __init__(self):
        """Initialize NotificationManager"""
        self.notifications: Dict[str, Notification] = []
        self.preferences: Dict[int, Dict[NotificationType, NotificationPreference]] = {}
        self.templates = self._initialize_templates()
        self.delivery_handlers: Dict[NotificationChannel, callable] = {}

    def _initialize_templates(self) -> Dict[NotificationType, NotificationTemplate]:
        """Initialize notification templates"""
        return {
            NotificationType.GENERATION_STARTED: NotificationTemplate(
                template_id="gen_started",
                name="Generation Started",
                notification_type=NotificationType.GENERATION_STARTED,
                title_template="开始生成《{{novel_title}}》",
                body_template="您的小说《{{novel_title}}》已经开始生成，预计需要{{estimated_time}}分钟。",
                default_priority=NotificationPriority.NORMAL,
                default_channels=[NotificationChannel.IN_APP, NotificationChannel.WEBSOCKET]
            ),
            NotificationType.GENERATION_COMPLETED: NotificationTemplate(
                template_id="gen_completed",
                name="Generation Completed",
                notification_type=NotificationType.GENERATION_COMPLETED,
                title_template="《{{novel_title}}》生成完成！",
                body_template="恭喜！您的小说《{{novel_title}}》已全部生成完成，共{{chapter_count}}章。",
                default_priority=NotificationPriority.HIGH,
                default_channels=[NotificationChannel.IN_APP, NotificationChannel.EMAIL, NotificationChannel.PUSH],
                action_url="/novels/{{novel_id}}",
                action_label="查看小说"
            ),
            NotificationType.GENERATION_FAILED: NotificationTemplate(
                template_id="gen_failed",
                name="Generation Failed",
                notification_type=NotificationType.GENERATION_FAILED,
                title_template="《{{novel_title}}》生成失败",
                body_template="抱歉，《{{novel_title}}》的生成过程中出现了问题。请重试或联系客服。",
                default_priority=NotificationPriority.HIGH,
                default_channels=[NotificationChannel.IN_APP, NotificationChannel.EMAIL],
                action_url="/novels/{{novel_id}}/regenerate",
                action_label="重新生成"
            ),
            NotificationType.CHAPTER_GENERATED: NotificationTemplate(
                template_id="chapter_gen",
                name="Chapter Generated",
                notification_type=NotificationType.CHAPTER_GENERATED,
                title_template="第{{chapter_number}}章已生成",
                body_template="《{{novel_title}}》的第{{chapter_number}}章《{{chapter_title}}》已生成完成。",
                default_priority=NotificationPriority.NORMAL,
                default_channels=[NotificationChannel.IN_APP, NotificationChannel.WEBSOCKET],
                action_url="/novels/{{novel_id}}/chapters/{{chapter_number}}"
            ),
            NotificationType.COMMENT_POSTED: NotificationTemplate(
                template_id="comment_posted",
                name="Comment Posted",
                notification_type=NotificationType.COMMENT_POSTED,
                title_template="新评论：{{commenter_name}}",
                body_template="{{commenter_name}}评论了您的小说《{{novel_title}}》：{{comment_preview}}",
                default_priority=NotificationPriority.NORMAL,
                default_channels=[NotificationChannel.IN_APP, NotificationChannel.EMAIL],
                action_url="/novels/{{novel_id}}/comments/{{comment_id}}"
            ),
            NotificationType.LIKE_RECEIVED: NotificationTemplate(
                template_id="like_received",
                name="Like Received",
                notification_type=NotificationType.LIKE_RECEIVED,
                title_template="收到新点赞",
                body_template="{{liker_name}}赞了您的小说《{{novel_title}}》",
                default_priority=NotificationPriority.LOW,
                default_channels=[NotificationChannel.IN_APP]
            ),
            NotificationType.MENTION: NotificationTemplate(
                template_id="mention",
                name="Mention",
                notification_type=NotificationType.MENTION,
                title_template="{{mentioner_name}}提到了您",
                body_template="{{mentioner_name}}在评论中提到了您：{{comment_preview}}",
                default_priority=NotificationPriority.NORMAL,
                default_channels=[NotificationChannel.IN_APP, NotificationChannel.EMAIL],
                action_url="/novels/{{novel_id}}/comments/{{comment_id}}"
            ),
            NotificationType.NOVEL_PUBLISHED: NotificationTemplate(
                template_id="novel_published",
                name="Novel Published",
                notification_type=NotificationType.NOVEL_PUBLISHED,
                title_template="小说已发布",
                body_template="您的小说《{{novel_title}}》已成功发布，现在可以被其他读者阅读！",
                default_priority=NotificationPriority.HIGH,
                default_channels=[NotificationChannel.IN_APP, NotificationChannel.EMAIL, NotificationChannel.PUSH],
                action_url="/novels/{{novel_id}}"
            ),
            NotificationType.DAILY_REMINDER: NotificationTemplate(
                template_id="daily_reminder",
                name="Daily Reminder",
                notification_type=NotificationType.DAILY_REMINDER,
                title_template="每日写作提醒",
                body_template="该继续创作《{{novel_title}}》了！距离上次更新已过去{{days_since_update}}天。",
                default_priority=NotificationPriority.LOW,
                default_channels=[NotificationChannel.IN_APP, NotificationChannel.PUSH]
            ),
            NotificationType.SYSTEM_ANNOUNCEMENT: NotificationTemplate(
                template_id="sys_announce",
                name="System Announcement",
                notification_type=NotificationType.SYSTEM_ANNOUNCEMENT,
                title_template="{{announcement_title}}",
                body_template="{{announcement_content}}",
                default_priority=NotificationPriority.HIGH,
                default_channels=[NotificationChannel.IN_APP, NotificationChannel.EMAIL]
            )
        }

    def create_notification(
        self,
        user_id: int,
        notification_type: NotificationType,
        data: Dict[str, Any],
        priority: Optional[NotificationPriority] = None,
        channels: Optional[List[NotificationChannel]] = None,
        action_url: Optional[str] = None,
        action_label: Optional[str] = None,
        related_novel_id: Optional[int] = None,
        related_chapter_number: Optional[int] = None,
        related_user_id: Optional[int] = None,
        related_comment_id: Optional[int] = None
    ) -> Optional[Notification]:
        """
        Create a new notification

        Args:
            user_id: User ID
            notification_type: Type of notification
            data: Data for template rendering
            priority: Notification priority
            channels: Delivery channels
            action_url: URL for action button
            action_label: Label for action button
            related_novel_id: Related novel ID
            related_chapter_number: Related chapter number
            related_user_id: Related user ID
            related_comment_id: Related comment ID

        Returns:
            Created Notification or None if user has disabled this type
        """
        # Check user preferences
        user_pref = self._get_user_preference(user_id, notification_type)
        if user_pref and not user_pref.enabled:
            return None  # User has disabled this notification type

        # Get template
        template = self.templates.get(notification_type)
        if not template:
            logger.warning(f"No template found for notification type: {notification_type}")
            return None

        # Render title and body
        title = self._render_template(template.title_template, data)
        body = self._render_template(template.body_template, data)

        # Determine priority
        final_priority = priority or template.default_priority
        if user_pref and user_pref.min_priority:
            # Filter by user's minimum priority preference
            priority_levels = {
                NotificationPriority.LOW: 0,
                NotificationPriority.NORMAL: 1,
                NotificationPriority.HIGH: 2,
                NotificationPriority.URGENT: 3
            }
            if priority_levels[final_priority] < priority_levels[user_pref.min_priority]:
                return None  # Below user's minimum priority

        # Determine channels
        final_channels = channels or template.default_channels
        if user_pref and user_pref.channels:
            # Use user's channel preferences
            final_channels = [c for c in final_channels if c in user_pref.channels]

        if not final_channels:
            return None  # No channels to deliver to

        # Check quiet hours
        if user_pref and self._is_quiet_hours(user_pref):
            # Only deliver urgent notifications during quiet hours
            if final_priority != NotificationPriority.URGENT:
                return None

        # Create notification
        import uuid
        notification_id = str(uuid.uuid4())

        notification = Notification(
            notification_id=notification_id,
            user_id=user_id,
            notification_type=notification_type,
            title=title,
            body=body,
            priority=final_priority,
            channels=final_channels,
            related_novel_id=related_novel_id,
            related_chapter_number=related_chapter_number,
            related_user_id=related_user_id,
            related_comment_id=related_comment_id,
            action_url=action_url or template.action_url,
            action_label=action_label or template.action_label,
            data=data
        )

        self.notifications.append(notification)

        logger.info(f"Created notification {notification_id} for user {user_id}")
        return notification

    def deliver_notification(self, notification: Notification) -> bool:
        """
        Deliver notification through all configured channels

        Args:
            notification: Notification to deliver

        Returns:
            True if delivery succeeded for at least one channel
        """
        success = False

        for channel in notification.channels:
            try:
                delivered = self._deliver_to_channel(notification, channel)
                if delivered:
                    notification.delivered[channel.value] = datetime.now()
                    success = True
            except Exception as e:
                logger.error(f"Failed to deliver notification via {channel}: {str(e)}")

        return success

    def _deliver_to_channel(self, notification: Notification, channel: NotificationChannel) -> bool:
        """
        Deliver notification to specific channel

        Args:
            notification: Notification to deliver
            channel: Delivery channel

        Returns:
            True if delivered successfully
        """
        # In production, this would call actual delivery services
        # For now, simulate successful delivery
        if channel == NotificationChannel.IN_APP:
            # Store in notification center
            return True
        elif channel == NotificationChannel.EMAIL:
            # Send email via email service
            return True
        elif channel == NotificationChannel.PUSH:
            # Send push notification
            return True
        elif channel == NotificationChannel.WEBSOCKET:
            # Send via WebSocket
            return True
        elif channel == NotificationChannel.SMS:
            # Send SMS
            return True
        else:
            return False

    def get_user_notifications(
        self,
        user_id: int,
        unread_only: bool = False,
        limit: int = 50
    ) -> List[Notification]:
        """
        Get notifications for a user

        Args:
            user_id: User ID
            unread_only: Only return unread notifications
            limit: Maximum number of notifications

        Returns:
            List of Notification, sorted by created_at descending
        """
        user_notifications = [
            n for n in self.notifications
            if n.user_id == user_id
            and (not unread_only or n.read_at is None)
        ]

        # Sort by created_at descending
        user_notifications.sort(key=lambda n: n.created_at, reverse=True)

        return user_notifications[:limit]

    def mark_as_read(self, notification_id: str) -> bool:
        """
        Mark notification as read

        Args:
            notification_id: Notification ID

        Returns:
            True if marked, False if not found
        """
        notification = next(
            (n for n in self.notifications if n.notification_id == notification_id),
            None
        )

        if not notification:
            return False

        notification.read_at = datetime.now()
        return True

    def mark_all_as_read(self, user_id: int) -> int:
        """
        Mark all notifications as read for a user

        Args:
            user_id: User ID

        Returns:
            Number of notifications marked as read
        """
        count = 0
        for notification in self.notifications:
            if notification.user_id == user_id and notification.read_at is None:
                notification.read_at = datetime.now()
                count += 1

        return count

    def get_unread_count(self, user_id: int) -> int:
        """
        Get count of unread notifications

        Args:
            user_id: User ID

        Returns:
            Number of unread notifications
        """
        return sum(
            1 for n in self.notifications
            if n.user_id == user_id and n.read_at is None
        )

    def set_user_preference(
        self,
        user_id: int,
        notification_type: NotificationType,
        enabled: bool = True,
        channels: Optional[List[NotificationChannel]] = None,
        quiet_hours_start: Optional[str] = None,
        quiet_hours_end: Optional[str] = None,
        digest_frequency: str = "immediate",
        min_priority: NotificationPriority = NotificationPriority.NORMAL
    ) -> NotificationPreference:
        """
        Set user notification preferences

        Args:
            user_id: User ID
            notification_type: Notification type
            enabled: Whether notification is enabled
            channels: Preferred channels
            quiet_hours_start: Quiet hours start (HH:MM)
            quiet_hours_end: Quiet hours end (HH:MM)
            digest_frequency: Digest frequency
            min_priority: Minimum priority

        Returns:
            Created/updated NotificationPreference
        """
        pref = NotificationPreference(
            user_id=user_id,
            notification_type=notification_type,
            enabled=enabled,
            channels=channels or [],
            quiet_hours_start=quiet_hours_start,
            quiet_hours_end=quiet_hours_end,
            digest_frequency=digest_frequency,
            min_priority=min_priority
        )

        if user_id not in self.preferences:
            self.preferences[user_id] = {}

        self.preferences[user_id][notification_type] = pref

        logger.info(f"Set preference for user {user_id}, type {notification_type}")
        return pref

    def get_user_preferences(self, user_id: int) -> Dict[NotificationType, NotificationPreference]:
        """
        Get all notification preferences for a user

        Args:
            user_id: User ID

        Returns:
            Dictionary of notification type -> preference
        """
        return self.preferences.get(user_id, {})

    def _get_user_preference(
        self,
        user_id: int,
        notification_type: NotificationType
    ) -> Optional[NotificationPreference]:
        """Get user preference for specific notification type"""
        user_prefs = self.preferences.get(user_id, {})
        return user_prefs.get(notification_type)

    def _render_template(self, template: str, data: Dict[str, Any]) -> str:
        """
        Render template with data

        Args:
            template: Template string with {{placeholders}}
            data: Data to fill in

        Returns:
            Rendered string
        """
        result = template
        for key, value in data.items():
            placeholder = "{{" + key + "}}"
            if placeholder in result:
                result = result.replace(placeholder, str(value))

        return result

    def _is_quiet_hours(self, pref: NotificationPreference) -> bool:
        """Check if current time is within user's quiet hours"""
        if not pref.quiet_hours_start or not pref.quiet_hours_end:
            return False

        current_time = datetime.now().strftime("%H:%M")

        # Handle overnight quiet hours (e.g., 22:00 to 06:00)
        if pref.quiet_hours_start > pref.quiet_hours_end:
            # Quiet period spans midnight
            return current_time >= pref.quiet_hours_start or current_time <= pref.quiet_hours_end
        else:
            # Normal quiet period within same day
            return pref.quiet_hours_start <= current_time <= pref.quiet_hours_end

    def create_bulk_notifications(
        self,
        user_ids: List[int],
        notification_type: NotificationType,
        data: Dict[str, Any],
        **kwargs
    ) -> List[Notification]:
        """
        Create notifications for multiple users

        Args:
            user_ids: List of user IDs
            notification_type: Type of notification
            data: Template data (same for all users)
            **kwargs: Additional arguments passed to create_notification

        Returns:
            List of created Notification
        """
        notifications = []

        for user_id in user_ids:
            notification = self.create_notification(
                user_id=user_id,
                notification_type=notification_type,
                data=data,
                **kwargs
            )

            if notification:
                notifications.append(notification)

        return notifications

    def delete_notification(self, notification_id: str) -> bool:
        """
        Delete a notification

        Args:
            notification_id: Notification ID

        Returns:
            True if deleted, False if not found
        """
        for i, notification in enumerate(self.notifications):
            if notification.notification_id == notification_id:
                del self.notifications[i]
                return True

        return False

    def clear_old_notifications(self, user_id: int, keep_days: int = 30) -> int:
        """
        Clear old notifications for a user

        Args:
            user_id: User ID
            keep_days: Days to keep notifications

        Returns:
            Number of notifications cleared
        """
        cutoff_date = datetime.now() - timedelta(days=keep_days)

        to_delete = [
            n for n in self.notifications
            if n.user_id == user_id
            and n.created_at < cutoff_date
        ]

        for notification in to_delete:
            self.notifications.remove(notification)

        logger.info(f"Cleared {len(to_delete)} old notifications for user {user_id}")
        return len(to_delete)

    def get_notification_statistics(self, user_id: int) -> Dict[str, Any]:
        """
        Get notification statistics for a user

        Args:
            user_id: User ID

        Returns:
            Dictionary with statistics
        """
        user_notifications = [
            n for n in self.notifications
            if n.user_id == user_id
        ]

        total = len(user_notifications)
        unread = sum(1 for n in user_notifications if n.read_at is None)

        # Count by type
        by_type: Dict[str, int] = {}
        for notification in user_notifications:
            type_name = notification.notification_type.value
            by_type[type_name] = by_type.get(type_name, 0) + 1

        # Count by priority
        by_priority: Dict[str, int] = {}
        for notification in user_notifications:
            priority_name = notification.priority.value
            by_priority[priority_name] = by_priority.get(priority_name, 0) + 1

        return {
            "total": total,
            "unread": unread,
            "read": total - unread,
            "by_type": by_type,
            "by_priority": by_priority
        }

    def send_digest(
        self,
        user_id: int,
        digest_frequency: str = "daily"
    ) -> Optional[Notification]:
        """
        Send digest notification

        Args:
            user_id: User ID
            digest_frequency: Frequency of digest

        Returns:
            Created digest notification or None
        """
        # Get unread notifications that would be in digest
        cutoff_time = datetime.now()
        if digest_frequency == "daily":
            cutoff_time = cutoff_time - timedelta(days=1)
        elif digest_frequency == "weekly":
            cutoff_time = cutoff_time - timedelta(weeks=1)
        elif digest_frequency == "hourly":
            cutoff_time = cutoff_time - timedelta(hours=1)
        else:
            return None

        digest_notifications = [
            n for n in self.notifications
            if n.user_id == user_id
            and n.created_at >= cutoff_time
            and n.read_at is None
        ]

        if not digest_notifications:
            return None

        # Create digest notification
        return self.create_notification(
            user_id=user_id,
            notification_type=NotificationType.SYSTEM_ANNOUNCEMENT,
            data={
                "announcement_title": f"您的{digest_frequency}汇总",
                "announcement_content": f"您有{len(digest_notifications)}条未读通知。"
            },
            priority=NotificationPriority.LOW,
            channels=[NotificationChannel.IN_APP]
        )
