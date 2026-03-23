"""
Tests for Notification System

Test suite for multi-channel notification delivery and management.
"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, timedelta
from unittest.mock import AsyncMock

from app.services.notification_system import (
    NotificationType,
    NotificationPriority,
    DeliveryChannel,
    NotificationStatus,
    Notification,
    NotificationPreference,
    NotificationGroup,
    NotificationTemplate,
    NotificationQueue,
    NotificationTemplateEngine,
    NotificationSender,
    NotificationManager,
    NotificationGrouper,
    NotificationSystem
)


class TestNotificationType:
    def test_all_types(self):
        types = [
            NotificationType.COMMENT,
            NotificationType.COMMENT_REPLY,
            NotificationType.REVIEW,
            NotificationType.RATING,
            NotificationType.FOLLOW,
            NotificationType.COLLABORATION_INVITE,
            NotificationType.COLLABORATION_JOINED,
            NotificationType.CHAPTER_PUBLISHED,
            NotificationType.MENTION,
            NotificationType.ACHIEVEMENT,
            NotificationType.GOAL_REMINDER,
            NotificationType.SYSTEM_ANNOUNCEMENT,
            NotificationType.EXPORT_READY,
            NotificationType.WEEKLY_DIGEST
        ]
        assert len(types) >= 14


class TestNotificationPriority:
    def test_all_priorities(self):
        priorities = [
            NotificationPriority.URGENT,
            NotificationPriority.HIGH,
            NotificationPriority.NORMAL,
            NotificationPriority.LOW,
            NotificationPriority.BATCH
        ]
        assert len(priorities) >= 5


class TestDeliveryChannel:
    def test_all_channels(self):
        channels = [
            DeliveryChannel.IN_APP,
            DeliveryChannel.EMAIL,
            DeliveryChannel.PUSH,
            DeliveryChannel.SMS,
            DeliveryChannel.WEBHOOK
        ]
        assert len(channels) >= 5


class TestNotificationStatus:
    def test_all_statuses(self):
        statuses = [
            NotificationStatus.PENDING,
            NotificationStatus.SENT,
            NotificationStatus.DELIVERED,
            NotificationStatus.READ,
            NotificationStatus.FAILED,
            NotificationStatus.DISMISSED
        ]
        assert len(statuses) >= 6


class TestNotification:
    def test_create_notification(self):
        notification = Notification(
            notification_id="notif_1",
            user_id="user_1",
            notification_type=NotificationType.COMMENT,
            title="New comment",
            body="Someone commented on your novel"
        )
        assert notification.title == "New comment"
        assert notification.status == NotificationStatus.PENDING

    def test_notification_with_source(self):
        notification = Notification(
            notification_id="notif_2",
            user_id="user_1",
            notification_type=NotificationType.COMMENT,
            title="New comment",
            body="John commented on your novel",
            source_user_id="user_2",
            source_user_name="John",
            content_id="novel_1",
            content_title="My Novel"
        )
        assert notification.source_user_name == "John"
        assert notification.content_title == "My Novel"

    def test_notification_with_expiration(self):
        expires_at = datetime.utcnow() + timedelta(hours=24)
        notification = Notification(
            notification_id="notif_3",
            user_id="user_1",
            notification_type=NotificationType.COLLABORATION_INVITE,
            title="Collaboration invite",
            body="Join our session",
            expires_at=expires_at
        )
        assert notification.expires_at is not None


class TestNotificationPreference:
    def test_create_preference(self):
        pref = NotificationPreference(
            preference_id="pref_1",
            user_id="user_1"
        )
        assert pref.enable_in_app is True
        assert pref.enable_email is True
        assert pref.enable_push is False

    def test_preference_with_quiet_hours(self):
        pref = NotificationPreference(
            preference_id="pref_2",
            user_id="user_1",
            quiet_hours_enabled=True,
            quiet_hours_start=22,
            quiet_hours_end=8
        )
        assert pref.quiet_hours_enabled is True
        assert pref.quiet_hours_start == 22

    def test_preference_with_digest(self):
        pref = NotificationPreference(
            preference_id="pref_3",
            user_id="user_1",
            digest_enabled=True,
            digest_frequency="daily",
            digest_time=9
        )
        assert pref.digest_enabled is True
        assert pref.digest_frequency == "daily"


class TestNotificationGroup:
    def test_create_group(self):
        group = NotificationGroup(
            group_id="group_1",
            user_id="user_1",
            notification_type=NotificationType.COMMENT,
            content_id="novel_1"
        )
        assert group.count == 0
        assert group.notification_ids == []

    def test_group_with_notifications(self):
        group = NotificationGroup(
            group_id="group_2",
            user_id="user_1",
            notification_type=NotificationType.COMMENT,
            content_id="novel_1",
            notification_ids=["notif_1", "notif_2", "notif_3"],
            count=3,
            preview_users=["John", "Jane", "Bob"]
        )
        assert group.count == 3
        assert len(group.preview_users) == 3


class TestNotificationTemplate:
    def test_create_template(self):
        template = NotificationTemplate(
            template_id="template_1",
            name="Comment Template",
            notification_type=NotificationType.COMMENT,
            subject_template="{{source_user_name}} commented",
            body_template="{{source_user_name}} said: {{comment_text}}",
            action_label_template="View"
        )
        assert template.notification_type == NotificationType.COMMENT
        assert template.default_priority == NotificationPriority.NORMAL


class TestNotificationTemplateEngine:
    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def engine(self, mock_db_session):
        return NotificationTemplateEngine(mock_db_session)

    @pytest.mark.asyncio
    async def test_get_template(self, engine):
        template = await engine.get_template(NotificationType.COMMENT)
        assert template is not None
        assert template.notification_type == NotificationType.COMMENT

    @pytest.mark.asyncio
    async def test_get_nonexistent_template(self, engine):
        template = await engine.get_template(NotificationType.SYSTEM_ANNOUNCEMENT)
        # Nonexistent templates return None
        assert template is None

    @pytest.mark.asyncio
    async def test_render_template(self, engine):
        template = await engine.get_template(NotificationType.COMMENT)
        subject, body = await engine.render_template(template, {
            "source_user_name": "John",
            "comment_text": "Great chapter!"
        })
        assert "John" in subject
        assert "Great chapter!" in body


class TestNotificationSender:
    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def sender(self, mock_db_session):
        return NotificationSender(mock_db_session)

    @pytest.mark.asyncio
    async def test_send_in_app(self, sender):
        notification = Notification(
            notification_id="notif_1",
            user_id="user_1",
            notification_type=NotificationType.COMMENT,
            title="Test",
            body="Test body"
        )
        result = await sender.send_in_app(notification)
        assert result is True
        assert notification.status == NotificationStatus.SENT
        assert DeliveryChannel.IN_APP in notification.sent_channels

    @pytest.mark.asyncio
    async def test_send_email(self, sender):
        notification = Notification(
            notification_id="notif_1",
            user_id="user_1",
            notification_type=NotificationType.COMMENT,
            title="Test",
            body="Test body"
        )
        result = await sender.send_email(notification, "user@example.com")
        assert result is True
        assert DeliveryChannel.EMAIL in notification.sent_channels


class TestNotificationManager:
    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def manager(self, mock_db_session):
        return NotificationManager(mock_db_session)

    @pytest.mark.asyncio
    async def test_get_preferences(self, manager):
        pref = await manager.get_preferences("user_1")
        assert pref.user_id == "user_1"
        assert pref.enable_in_app is True

    @pytest.mark.asyncio
    async def test_update_preferences(self, manager):
        updated = await manager.update_preferences("user_1", {
            "enable_push": True,
            "quiet_hours_enabled": True
        })
        assert updated.enable_push is True
        assert updated.quiet_hours_enabled is True

    @pytest.mark.asyncio
    async def test_should_send_notification_enabled(self, manager):
        should_send = await manager.should_send_notification(
            "user_1",
            NotificationType.COMMENT,
            DeliveryChannel.IN_APP
        )
        assert should_send is True

    @pytest.mark.asyncio
    async def test_should_not_send_push_disabled(self, manager):
        # Push is disabled by default
        should_send = await manager.should_send_notification(
            "user_1",
            NotificationType.COMMENT,
            DeliveryChannel.PUSH
        )
        assert should_send is False


class TestNotificationGrouper:
    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def grouper(self, mock_db_session):
        return NotificationGrouper(mock_db_session)

    @pytest.mark.asyncio
    async def test_get_or_create_group(self, grouper):
        group = await grouper.get_or_create_group(
            user_id="user_1",
            notification_type=NotificationType.COMMENT,
            content_id="novel_1"
        )
        assert group.user_id == "user_1"
        assert group.notification_type == NotificationType.COMMENT

    @pytest.mark.asyncio
    async def test_add_to_group(self, grouper):
        notification = Notification(
            notification_id="notif_1",
            user_id="user_1",
            notification_type=NotificationType.COMMENT,
            title="Test",
            body="Test",
            content_id="novel_1",
            source_user_name="John"
        )
        group = await grouper.add_to_group(notification)
        assert group is not None
        assert group.count == 1
        assert "John" in group.preview_users

    @pytest.mark.asyncio
    async def test_should_group_comment(self, grouper):
        should_group = await grouper.should_group(NotificationType.COMMENT)
        assert should_group is True

    @pytest.mark.asyncio
    async def test_should_not_group_urgent(self, grouper):
        should_group = await grouper.should_group(NotificationType.COLLABORATION_INVITE)
        assert should_group is False


class TestNotificationSystem:
    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def system(self, mock_db_session):
        return NotificationSystem(mock_db_session)

    @pytest.mark.asyncio
    async def test_create_notification(self, system):
        notification = await system.create_notification(
            user_id="user_1",
            notification_type=NotificationType.COMMENT,
            title="New comment",
            body="Someone commented"
        )
        assert notification.user_id == "user_1"
        assert notification.notification_type == NotificationType.COMMENT

    @pytest.mark.asyncio
    async def test_create_notification_with_expiration(self, system):
        notification = await system.create_notification(
            user_id="user_1",
            notification_type=NotificationType.COLLABORATION_INVITE,
            title="Invite",
            body="Join us",
            expires_after_hours=24
        )
        assert notification.expires_at is not None
        assert notification.expires_at > datetime.utcnow()

    @pytest.mark.asyncio
    async def test_send_notification(self, system):
        notification = await system.create_notification(
            user_id="user_1",
            notification_type=NotificationType.COMMENT,
            title="New comment",
            body="Test"
        )
        result = await system.send_notification(notification)
        assert result is True
        assert notification.status == NotificationStatus.SENT

    @pytest.mark.asyncio
    async def test_create_and_send_from_template(self, system):
        notification = await system.create_and_send(
            user_id="user_1",
            notification_type=NotificationType.COMMENT,
            context={
                "source_user_name": "John",
                "comment_text": "Great chapter!",
                "content_id": "novel_1"
            }
        )
        assert notification.user_id == "user_1"
        assert notification.status == NotificationStatus.SENT
        assert "John" in notification.title or "John" in notification.body

    @pytest.mark.asyncio
    async def test_mark_as_read(self, system):
        result = await system.mark_as_read("notif_1")
        assert result is True

    @pytest.mark.asyncio
    async def test_mark_all_as_read(self, system):
        result = await system.mark_all_as_read("user_1")
        assert result is True

    @pytest.mark.asyncio
    async def test_get_notifications(self, system):
        notifications = await system.get_notifications("user_1")
        assert isinstance(notifications, list)

    @pytest.mark.asyncio
    async def test_get_unread_count(self, system):
        count = await system.get_unread_count("user_1")
        assert count >= 0


class TestNotificationIntegration:
    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def system(self, mock_db_session):
        return NotificationSystem(mock_db_session)

    @pytest.mark.asyncio
    async def test_full_notification_flow(self, system):
        # Create notification for new comment
        notification = await system.create_and_send(
            user_id="author_1",
            notification_type=NotificationType.COMMENT,
            context={
                "source_user_name": "reader_1",
                "comment_text": "Loved this chapter!",
                "content_id": "novel_1",
                "content_title": "My Novel",
                "action_url": "/novels/novel_1/comments"
            }
        )

        assert notification.status == NotificationStatus.SENT
        assert len(notification.sent_channels) > 0

        # Mark as read
        result = await system.mark_as_read(notification.notification_id)
        assert result is True

    @pytest.mark.asyncio
    async def test_collaboration_invite_flow(self, system):
        notification = await system.create_and_send(
            user_id="user_2",
            notification_type=NotificationType.COLLABORATION_INVITE,
            context={
                "source_user_name": "user_1",
                "content_title": "Epic Novel",
                "action_url": "/collaborate/accept/invite_123"
            }
        )

        assert notification.priority == NotificationPriority.HIGH
        assert notification.status == NotificationStatus.SENT

    @pytest.mark.asyncio
    async def test_achievement_notification(self, system):
        notification = await system.create_and_send(
            user_id="author_1",
            notification_type=NotificationType.ACHIEVEMENT,
            context={
                "achievement_name": "First Chapter Complete",
                "action_url": "/achievements"
            }
        )

        assert notification.notification_type == NotificationType.ACHIEVEMENT
        # Achievement notifications only go in-app by default
        assert DeliveryChannel.IN_APP in notification.sent_channels
