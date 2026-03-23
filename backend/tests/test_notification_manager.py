"""
Tests for Real-time Notification System

Round 181: 实时通知系统
"""

import pytest
from datetime import datetime, timedelta
from app.services.notification_manager import (
    NotificationManager,
    NotificationType,
    NotificationChannel,
    NotificationPriority,
    Notification,
    NotificationPreference
)


class TestNotificationManager:
    """Test NotificationManager"""

    @pytest.fixture
    def manager(self):
        return NotificationManager()

    def test_init(self, manager):
        """Test initialization"""
        assert manager.templates is not None
        assert manager.preferences == {}
        assert len(manager.templates) > 0

    def test_create_notification(self, manager):
        """Test creating notification"""
        notification = manager.create_notification(
            user_id=1,
            notification_type=NotificationType.GENERATION_COMPLETED,
            data={"novel_title": "测试小说", "chapter_count": 10}
        )

        assert notification is not None
        assert notification.user_id == 1
        assert notification.title == "《测试小说》生成完成！"

    def test_get_user_notifications(self, manager):
        """Test getting user notifications"""
        manager.create_notification(1, NotificationType.GENERATION_COMPLETED, {"novel_title": "Novel 1"})
        manager.create_notification(2, NotificationType.GENERATION_COMPLETED, {"novel_title": "Novel 2"})

        notifications = manager.get_user_notifications(1)

        assert len(notifications) == 1

    def test_mark_as_read(self, manager):
        """Test marking notification as read"""
        notification = manager.create_notification(1, NotificationType.GENERATION_COMPLETED, {"novel_title": "Novel"})

        manager.mark_as_read(notification.notification_id)

        assert notification.read_at is not None

    def test_get_unread_count(self, manager):
        """Test getting unread count"""
        manager.create_notification(1, NotificationType.GENERATION_COMPLETED, {"novel_title": "Novel"})

        count = manager.get_unread_count(1)

        assert count == 1

    def test_disabled_notification(self, manager):
        """Test that disabled notifications are not created"""
        manager.set_user_preference(
            user_id=1,
            notification_type=NotificationType.LIKE_RECEIVED,
            enabled=False
        )

        notification = manager.create_notification(
            user_id=1,
            notification_type=NotificationType.LIKE_RECEIVED,
            data={"liker_name": "User", "novel_title": "Novel"}
        )

        assert notification is None

    def test_bulk_notifications(self, manager):
        """Test creating bulk notifications"""
        notifications = manager.create_bulk_notifications(
            user_ids=[1, 2, 3],
            notification_type=NotificationType.SYSTEM_ANNOUNCEMENT,
            data={"announcement_title": "系统公告", "announcement_content": "重要通知"}
        )

        assert len(notifications) == 3

    def test_all_notification_types_have_templates(self, manager):
        """Test all notification types have templates"""
        required_types = [
            NotificationType.GENERATION_STARTED,
            NotificationType.GENERATION_COMPLETED,
            NotificationType.GENERATION_FAILED,
            NotificationType.CHAPTER_GENERATED,
            NotificationType.COMMENT_POSTED,
            NotificationType.LIKE_RECEIVED
        ]

        for notification_type in required_types:
            assert notification_type in manager.templates


class TestIntegration:
    """Integration tests"""

    def test_complete_notification_workflow(self):
        """Test complete notification workflow"""
        manager = NotificationManager()

        # Create notification
        notification = manager.create_notification(
            user_id=1,
            notification_type=NotificationType.GENERATION_COMPLETED,
            data={"novel_title": "测试小说", "chapter_count": 10}
        )

        assert notification is not None

        # Check unread
        unread = manager.get_unread_count(1)
        assert unread == 1

        # Mark as read
        manager.mark_as_read(notification.notification_id)

        # Check again
        unread_after = manager.get_unread_count(1)
        assert unread_after == 0
