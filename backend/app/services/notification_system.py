"""
Intelligent Multi-Channel Notification and Alert System

This system manages notifications across multiple channels (in-app, email, push)
with smart grouping, preferences, and delivery management.
"""

from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
import json
import random

from sqlalchemy.ext.asyncio import AsyncSession


class NotificationType(str, Enum):
    """Types of notifications"""
    COMMENT = "comment"  # New comment on your novel
    COMMENT_REPLY = "comment_reply"  # Reply to your comment
    REVIEW = "review"  # New review on your novel
    RATING = "rating"  # New rating on your novel
    FOLLOW = "follow"  # Someone followed you
    COLLABORATION_INVITE = "collaboration_invite"  # Invitation to collaborate
    COLLABORATION_JOINED = "collaboration_joined"  # Someone joined your session
    CHAPTER_PUBLISHED = "chapter_published"  # Author you follow published
    MENTION = "mention"  # Someone mentioned you
    ACHIEVEMENT = "achievement"  # You earned an achievement
    GOAL_REMINDER = "goal_reminder"  # Writing goal reminder
    SYSTEM_ANNOUNCEMENT = "system_announcement"  # Platform announcement
    EXPORT_READY = "export_ready"  # Export job completed
    WEEKLY_DIGEST = "weekly_digest"  # Weekly summary


class NotificationPriority(str, Enum):
    """Priority levels for notifications"""
    URGENT = "urgent"  # Immediate attention needed
    HIGH = "high"  # Important, timely
    NORMAL = "normal"  # Regular priority
    LOW = "low"  # Can wait
    BATCH = "batch"  # Only in digest


class DeliveryChannel(str, Enum):
    """Delivery channels"""
    IN_APP = "in_app"  # Show in app
    EMAIL = "email"  # Send via email
    PUSH = "push"  # Push notification
    SMS = "sms"  # SMS message
    WEBHOOK = "webhook"  # Webhook callback


class NotificationStatus(str, Enum):
    """Status of notifications"""
    PENDING = "pending"  # Queued for delivery
    SENT = "sent"  # Delivered to user
    DELIVERED = "delivered"  # Confirmed delivery
    READ = "read"  # User read/acknowledged
    FAILED = "failed"  # Delivery failed
    DISMISSED = "dismissed"  # User dismissed


@dataclass
class Notification:
    """A notification"""
    notification_id: str
    user_id: str

    # Content
    notification_type: NotificationType
    title: str
    body: str

    # Source
    source_user_id: Optional[str] = None
    source_user_name: str = ""
    content_id: Optional[str] = None
    content_title: str = ""

    # Priority
    priority: NotificationPriority = NotificationPriority.NORMAL
    status: NotificationStatus = NotificationStatus.PENDING

    # Delivery
    channels: List[DeliveryChannel] = field(default_factory=list)
    sent_channels: List[DeliveryChannel] = field(default_factory=list)
    failed_channels: List[DeliveryChannel] = field(default_factory=list)

    # Actions
    action_url: str = ""
    action_label: str = ""

    # Grouping
    group_id: Optional[str] = None
    group_count: int = 1

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)
    sent_at: Optional[datetime] = None
    read_at: Optional[datetime] = None
    expires_at: Optional[datetime] = None

    # Data
    data: Dict[str, Any] = field(default_factory=dict)


@dataclass
class NotificationPreference:
    """User's notification preferences"""
    preference_id: str
    user_id: str

    # Channel preferences
    enable_in_app: bool = True
    enable_email: bool = True
    enable_push: bool = False
    enable_sms: bool = False

    # Type preferences (map of type -> enabled)
    type_preferences: Dict[str, bool] = field(default_factory=dict)

    # Quiet hours
    quiet_hours_enabled: bool = False
    quiet_hours_start: int = 22  # 10 PM
    quiet_hours_end: int = 8  # 8 AM
    timezone: str = "UTC"

    # Digest settings
    digest_enabled: bool = False
    digest_frequency: str = "daily"  # daily, weekly
    digest_time: int = 9  # 9 AM

    # Metadata
    updated_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class NotificationGroup:
    """Grouped notifications"""
    group_id: str
    user_id: str

    # Grouping
    notification_type: NotificationType
    content_id: Optional[str] = None

    # Notifications
    notification_ids: List[str] = field(default_factory=list)
    count: int = 0

    # Display
    title: str = ""
    summary: str = ""
    preview_users: List[str] = field(default_factory=list)

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class NotificationTemplate:
    """Notification template"""
    template_id: str
    name: str

    # Template
    notification_type: NotificationType
    subject_template: str = ""
    body_template: str = ""
    action_label_template: str = ""

    # Default settings
    default_priority: NotificationPriority = NotificationPriority.NORMAL
    default_channels: List[DeliveryChannel] = field(default_factory=list)
    expires_after_hours: Optional[int] = None

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class NotificationQueue:
    """Queue for sending notifications"""
    queue_id: str
    notification_id: str

    # Delivery info
    channel: DeliveryChannel
    priority: NotificationPriority
    scheduled_at: datetime
    retry_count: int = 0
    max_retries: int = 3

    # Status
    status: NotificationStatus = NotificationStatus.PENDING
    error_message: str = ""

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)
    sent_at: Optional[datetime] = None


class NotificationTemplateEngine:
    """Manage notification templates"""

    def __init__(self, db: AsyncSession):
        self.db = db
        self._templates = self._load_default_templates()

    def _load_default_templates(self) -> Dict[NotificationType, NotificationTemplate]:
        """Load default notification templates"""

        templates = {
            NotificationType.COMMENT: NotificationTemplate(
                template_id="template_comment",
                name="New Comment",
                notification_type=NotificationType.COMMENT,
                subject_template="{{source_user_name}} commented on your novel",
                body_template="{{source_user_name}} commented: \"{{comment_text}}\"",
                action_label_template="View Comment",
                default_priority=NotificationPriority.NORMAL,
                default_channels=[DeliveryChannel.IN_APP, DeliveryChannel.EMAIL]
            ),
            NotificationType.COMMENT_REPLY: NotificationTemplate(
                template_id="template_comment_reply",
                name="Comment Reply",
                notification_type=NotificationType.COMMENT_REPLY,
                subject_template="{{source_user_name}} replied to your comment",
                body_template="{{source_user_name}} replied: \"{{reply_text}}\"",
                action_label_template="View Reply",
                default_priority=NotificationPriority.NORMAL,
                default_channels=[DeliveryChannel.IN_APP, DeliveryChannel.EMAIL]
            ),
            NotificationType.COLLABORATION_INVITE: NotificationTemplate(
                template_id="template_collab_invite",
                name="Collaboration Invite",
                notification_type=NotificationType.COLLABORATION_INVITE,
                subject_template="{{source_user_name}} invited you to collaborate",
                body_template="{{source_user_name}} invited you to collaborate on {{content_title}}",
                action_label_template="Accept Invite",
                default_priority=NotificationPriority.HIGH,
                default_channels=[DeliveryChannel.IN_APP, DeliveryChannel.EMAIL]
            ),
            NotificationType.ACHIEVEMENT: NotificationTemplate(
                template_id="template_achievement",
                name="Achievement",
                notification_type=NotificationType.ACHIEVEMENT,
                subject_template="Achievement Unlocked!",
                body_template="Congratulations! You earned the {{achievement_name}} achievement",
                action_label_template="View",
                default_priority=NotificationPriority.NORMAL,
                default_channels=[DeliveryChannel.IN_APP]
            ),
            NotificationType.GOAL_REMINDER: NotificationTemplate(
                template_id="template_goal_reminder",
                name="Goal Reminder",
                notification_type=NotificationType.GOAL_REMINDER,
                subject_template="Writing Goal Reminder",
                body_template="You're {{goal_progress}}% through your {{goal_type}} goal",
                action_label_template="Continue Writing",
                default_priority=NotificationPriority.LOW,
                default_channels=[DeliveryChannel.IN_APP, DeliveryChannel.EMAIL]
            )
        }

        return templates

    async def get_template(
        self,
        notification_type: NotificationType
    ) -> Optional[NotificationTemplate]:
        """Get template for notification type"""

        return self._templates.get(notification_type)

    async def render_template(
        self,
        template: NotificationTemplate,
        context: Dict[str, Any]
    ) -> Tuple[str, str]:
        """Render template with context"""

        # Simple template rendering (in production, use Jinja2)
        subject = template.subject_template
        body = template.body_template

        for key, value in context.items():
            # Try both formats: {{key}} and {{ key }}
            placeholder1 = f"{{{{ {key} }}}}"
            placeholder2 = f"{{{{{key}}}}}"
            subject = subject.replace(placeholder1, str(value))
            subject = subject.replace(placeholder2, str(value))
            body = body.replace(placeholder1, str(value))
            body = body.replace(placeholder2, str(value))

        return subject, body


class NotificationSender:
    """Send notifications through channels"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def send_in_app(
        self,
        notification: Notification
    ) -> bool:
        """Send in-app notification"""

        # In production, would save to database for real-time delivery
        notification.status = NotificationStatus.SENT
        notification.sent_at = datetime.utcnow()
        notification.sent_channels.append(DeliveryChannel.IN_APP)

        return True

    async def send_email(
        self,
        notification: Notification,
        email_address: str
    ) -> bool:
        """Send email notification"""

        # In production, would use email service
        notification.sent_channels.append(DeliveryChannel.EMAIL)

        return True

    async def send_push(
        self,
        notification: Notification,
        device_token: str
    ) -> bool:
        """Send push notification"""

        # In production, would use FCM/APNS
        notification.sent_channels.append(DeliveryChannel.PUSH)

        return True

    async def send_sms(
        self,
        notification: Notification,
        phone_number: str
    ) -> bool:
        """Send SMS notification"""

        # In production, would use SMS service
        notification.sent_channels.append(DeliveryChannel.SMS)

        return True


class NotificationManager:
    """Manage notification preferences"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_preferences(
        self,
        user_id: str
    ) -> NotificationPreference:
        """Get user's notification preferences"""

        # In production, would fetch from database
        return NotificationPreference(
            preference_id=f"pref_{random.randint(1000, 9999)}",
            user_id=user_id
        )

    async def update_preferences(
        self,
        user_id: str,
        preferences: Dict[str, Any]
    ) -> NotificationPreference:
        """Update user's notification preferences"""

        current = await self.get_preferences(user_id)

        # Update preferences
        for key, value in preferences.items():
            if hasattr(current, key):
                setattr(current, key, value)

        current.updated_at = datetime.utcnow()

        return current

    async def is_quiet_hours(
        self,
        user_id: str
    ) -> bool:
        """Check if current time is in quiet hours"""

        pref = await self.get_preferences(user_id)

        if not pref.quiet_hours_enabled:
            return False

        # Simple check (in production, would use timezone-aware time)
        now = datetime.utcnow()
        current_hour = now.hour

        # Check if current hour is in quiet period
        if pref.quiet_hours_start < pref.quiet_hours_end:
            # Normal case: 22:00 - 08:00
            return pref.quiet_hours_start <= current_hour or current_hour < pref.quiet_hours_end
        else:
            # Overnight case
            return current_hour >= pref.quiet_hours_start or current_hour < pref.quiet_hours_end

    async def should_send_notification(
        self,
        user_id: str,
        notification_type: NotificationType,
        channel: DeliveryChannel
    ) -> bool:
        """Check if notification should be sent"""

        pref = await self.get_preferences(user_id)

        # Check channel preference
        if channel == DeliveryChannel.IN_APP and not pref.enable_in_app:
            return False
        if channel == DeliveryChannel.EMAIL and not pref.enable_email:
            return False
        if channel == DeliveryChannel.PUSH and not pref.enable_push:
            return False
        if channel == DeliveryChannel.SMS and not pref.enable_sms:
            return False

        # Check type preference
        type_enabled = pref.type_preferences.get(notification_type.value, True)
        if not type_enabled:
            return False

        # Check quiet hours (skip for urgent)
        if await self.is_quiet_hours(user_id):
            # In production, would check priority
            pass

        return True


class NotificationGrouper:
    """Group related notifications"""

    def __init__(self, db: AsyncSession):
        self.db = db
        self._groups: Dict[str, NotificationGroup] = {}

    async def get_or_create_group(
        self,
        user_id: str,
        notification_type: NotificationType,
        content_id: Optional[str] = None
    ) -> NotificationGroup:
        """Get or create notification group"""

        group_key = f"{user_id}:{notification_type.value}:{content_id or 'general'}"

        if group_key not in self._groups:
            self._groups[group_key] = NotificationGroup(
                group_id=f"group_{random.randint(1000, 9999)}",
                user_id=user_id,
                notification_type=notification_type,
                content_id=content_id
            )

        return self._groups[group_key]

    async def add_to_group(
        self,
        notification: Notification
    ) -> Optional[NotificationGroup]:
        """Add notification to group"""

        if not notification.content_id:
            return None

        group = await self.get_or_create_group(
            notification.user_id,
            notification.notification_type,
            notification.content_id
        )

        group.notification_ids.append(notification.notification_id)
        group.count += 1
        group.updated_at = datetime.utcnow()

        if notification.source_user_name:
            group.preview_users.append(notification.source_user_name)

        return group

    async def should_group(
        self,
        notification_type: NotificationType
    ) -> bool:
        """Check if notification type should be grouped"""

        # Group comments and likes
        groupable_types = [
            NotificationType.COMMENT,
            NotificationType.RATING,
            NotificationType.FOLLOW
        ]

        return notification_type in groupable_types


class NotificationSystem:
    """Main notification system"""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.template_engine = NotificationTemplateEngine(db)
        self.sender = NotificationSender(db)
        self.preference_manager = NotificationManager(db)
        self.grouper = NotificationGrouper(db)

    async def create_notification(
        self,
        user_id: str,
        notification_type: NotificationType,
        title: str,
        body: str,
        source_user_id: Optional[str] = None,
        source_user_name: str = "",
        content_id: Optional[str] = None,
        content_title: str = "",
        action_url: str = "",
        action_label: str = "",
        priority: NotificationPriority = NotificationPriority.NORMAL,
        expires_after_hours: Optional[int] = None,
        data: Optional[Dict[str, Any]] = None
    ) -> Notification:
        """Create a notification"""

        notification = Notification(
            notification_id=f"notif_{random.randint(1000, 9999)}",
            user_id=user_id,
            notification_type=notification_type,
            title=title,
            body=body,
            source_user_id=source_user_id,
            source_user_name=source_user_name,
            content_id=content_id,
            content_title=content_title,
            priority=priority,
            action_url=action_url,
            action_label=action_label,
            data=data or {}
        )

        # Set expiration
        if expires_after_hours:
            notification.expires_at = datetime.utcnow() + timedelta(hours=expires_after_hours)

        return notification

    async def send_notification(
        self,
        notification: Notification
    ) -> bool:
        """Send notification through preferred channels"""

        # Determine channels
        if not notification.channels:
            template = await self.template_engine.get_template(notification.notification_type)
            if template:
                notification.channels = template.default_channels
            else:
                notification.channels = [DeliveryChannel.IN_APP]

        # Send through each channel
        for channel in notification.channels:
            # Check if should send
            if not await self.preference_manager.should_send_notification(
                notification.user_id,
                notification.notification_type,
                channel
            ):
                continue

            # Send
            if channel == DeliveryChannel.IN_APP:
                await self.sender.send_in_app(notification)
            elif channel == DeliveryChannel.EMAIL:
                await self.sender.send_email(notification, "user@example.com")
            elif channel == DeliveryChannel.PUSH:
                await self.sender.send_push(notification, "device_token")

        notification.status = NotificationStatus.SENT
        notification.sent_at = datetime.utcnow()

        return True

    async def create_and_send(
        self,
        user_id: str,
        notification_type: NotificationType,
        context: Dict[str, Any]
    ) -> Notification:
        """Create and send notification from template"""

        # Get template
        template = await self.template_engine.get_template(notification_type)

        if not template:
            # Fallback to basic notification
            notification = await self.create_notification(
                user_id=user_id,
                notification_type=notification_type,
                title=context.get("title", ""),
                body=context.get("body", ""),
                source_user_id=context.get("source_user_id"),
                source_user_name=context.get("source_user_name", ""),
                content_id=context.get("content_id"),
                content_title=context.get("content_title", ""),
                action_url=context.get("action_url", ""),
                action_label=context.get("action_label", "")
            )
        else:
            # Render template
            title, body = await self.template_engine.render_template(template, context)

            notification = await self.create_notification(
                user_id=user_id,
                notification_type=notification_type,
                title=title,
                body=body,
                source_user_id=context.get("source_user_id"),
                source_user_name=context.get("source_user_name", ""),
                content_id=context.get("content_id"),
                content_title=context.get("content_title", ""),
                action_url=context.get("action_url", ""),
                action_label=template.action_label_template,
                priority=template.default_priority,
                expires_after_hours=template.expires_after_hours
            )

        # Send
        await self.send_notification(notification)

        return notification

    async def mark_as_read(
        self,
        notification_id: str
    ) -> bool:
        """Mark notification as read"""

        # In production, would update database
        return True

    async def mark_all_as_read(
        self,
        user_id: str
    ) -> bool:
        """Mark all notifications as read for user"""

        # In production, would update database
        return True

    async def get_notifications(
        self,
        user_id: str,
        unread_only: bool = False,
        limit: int = 50
    ) -> List[Notification]:
        """Get notifications for user"""

        # In production, would fetch from database
        return []

    async def get_unread_count(
        self,
        user_id: str
    ) -> int:
        """Get count of unread notifications"""

        # In production, would count from database
        return 0
