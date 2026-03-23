"""
Tests for User Behavior Analytics System

Round 178: 用户行为分析系统
"""

import pytest
from datetime import datetime, timedelta
from app.services.user_behavior_analytics import (
    UserBehaviorAnalytics,
    UserEvent,
    UserSession,
    EventType,
    DeviceType,
    FunnelStep,
    UserMetrics,
    ABTest,
    ABTestVariant
)


class TestEventType:
    """Test EventType enum"""

    def test_all_event_types(self):
        """Test all event types are defined"""
        assert EventType.NOVEL_CREATED == "novel_created"
        assert EventType.CHAPTER_GENERATED == "chapter_generated"
        assert EventType.SESSION_START == "session_start"
        assert EventType.PAGE_VIEW == "page_view"


class TestDeviceType:
    """Test DeviceType enum"""

    def test_all_device_types(self):
        """Test all device types are defined"""
        assert DeviceType.DESKTOP == "desktop"
        assert DeviceType.MOBILE == "mobile"
        assert DeviceType.TABLET == "tablet"
        assert DeviceType.UNKNOWN == "unknown"


class TestUserEvent:
    """Test UserEvent dataclass"""

    def test_create_user_event(self):
        """Test creating a user event"""
        event = UserEvent(
            event_type=EventType.NOVEL_CREATED,
            user_id=1,
            novel_id=5
        )

        assert event.event_type == EventType.NOVEL_CREATED
        assert event.user_id == 1
        assert event.novel_id == 5
        assert event.device_type == DeviceType.UNKNOWN

    def test_create_user_event_with_properties(self):
        """Test creating event with properties"""
        event = UserEvent(
            event_type=EventType.CHAPTER_GENERATED,
            user_id=1,
            novel_id=5,
            chapter_number=3,
            properties={"word_count": 3000, "model": "claude"}
        )

        assert event.properties["word_count"] == 3000
        assert event.properties["model"] == "claude"


class TestUserSession:
    """Test UserSession dataclass"""

    def test_create_user_session(self):
        """Test creating a user session"""
        session = UserSession(
            session_id="test_session",
            user_id=1,
            start_time=datetime.now()
        )

        assert session.session_id == "test_session"
        assert session.user_id == 1
        assert session.events_count == 0
        assert session.bounce is False


class TestUserBehaviorAnalytics:
    """Test UserBehaviorAnalytics"""

    @pytest.fixture
    def analytics(self):
        return UserBehaviorAnalytics()

    def test_init(self, analytics):
        """Test initialization"""
        assert analytics.events == []
        assert analytics.sessions == {}
        assert analytics.ab_tests == {}

    def test_track_event(self, analytics):
        """Test tracking an event"""
        event = analytics.track_event(
            EventType.NOVEL_CREATED,
            user_id=1,
            novel_id=5
        )

        assert event in analytics.events
        assert event.event_type == EventType.NOVEL_CREATED
        assert event.user_id == 1

    def test_track_event_with_session(self, analytics):
        """Test tracking event with session"""
        # Start session first
        analytics.start_session(1, "session_1")

        event = analytics.track_event(
            EventType.PAGE_VIEW,
            user_id=1,
            session_id="session_1"
        )

        assert event.session_id == "session_1"
        session = analytics.sessions.get("session_1")
        assert session is not None
        assert session.events_count == 2  # SESSION_START + PAGE_VIEW

    def test_start_session(self, analytics):
        """Test starting a session"""
        session = analytics.start_session(
            user_id=1,
            session_id="session_1",
            device_type=DeviceType.DESKTOP
        )

        assert session.session_id == "session_1"
        assert session.user_id == 1
        assert session.device_type == DeviceType.DESKTOP
        assert session in analytics.sessions.values()

    def test_end_session(self, analytics):
        """Test ending a session"""
        # Start session
        analytics.start_session(1, "session_1")

        # Track some events
        analytics.track_event(EventType.PAGE_VIEW, 1, "session_1")
        analytics.track_event(EventType.PAGE_VIEW, 1, "session_1")

        # End session
        session = analytics.end_session("session_1")

        assert session.end_time is not None
        assert session.time_spent > 0
        assert session.bounce is False  # More than one page viewed
        assert session.pages_viewed == 2

    def test_end_session_bounce(self, analytics):
        """Test ending session with bounce"""
        # Start session
        analytics.start_session(1, "session_1")

        # Track only one page view
        analytics.track_event(EventType.PAGE_VIEW, 1, "session_1")

        # End session
        session = analytics.end_session("session_1")

        assert session.bounce is True  # Only one page viewed

    def test_get_user_events(self, analytics):
        """Test getting user events"""
        # Track events for user 1
        analytics.track_event(EventType.NOVEL_CREATED, 1, novel_id=5)
        analytics.track_event(EventType.CHAPTER_GENERATED, 1, novel_id=5)
        analytics.track_event(EventType.NOVEL_CREATED, 2, novel_id=6)

        # Get events for user 1
        events = analytics.get_user_events(1)

        assert len(events) == 2
        assert all(e.user_id == 1 for e in events)

    def test_get_user_events_filter_by_type(self, analytics):
        """Test filtering user events by type"""
        analytics.track_event(EventType.NOVEL_CREATED, 1, novel_id=5)
        analytics.track_event(EventType.CHAPTER_GENERATED, 1, novel_id=5)
        analytics.track_event(EventType.CHAPTER_EDITED, 1, novel_id=5)

        events = analytics.get_user_events(1, event_type=EventType.CHAPTER_GENERATED)

        assert len(events) == 1
        assert events[0].event_type == EventType.CHAPTER_GENERATED

    def test_calculate_user_metrics(self, analytics):
        """Test calculating user metrics"""
        # Setup
        now = datetime.now()
        analytics.start_session(1, "session_1")
        analytics.track_event(EventType.NOVEL_CREATED, 1, "session_1", novel_id=5)
        analytics.track_event(EventType.CHAPTER_GENERATED, 1, "session_1", novel_id=5)
        analytics.end_session("session_1")

        # Calculate metrics
        period_end = now + timedelta(days=1)
        metrics = analytics.calculate_user_metrics(1, now, period_end)

        assert metrics.user_id == 1
        assert metrics.total_sessions == 1
        assert metrics.novels_created == 1
        assert metrics.chapters_generated == 1

    def test_analyze_funnel(self, analytics):
        """Test funnel analysis"""
        # Setup: Track events for funnel
        # User 1 completes funnel
        analytics.track_event(EventType.NOVEL_CREATED, 1, novel_id=1)
        analytics.track_event(EventType.OUTLINE_GENERATED, 1, novel_id=1)
        analytics.track_event(EventType.CHAPTER_GENERATED, 1, novel_id=1)

        # User 2 drops off at outline
        analytics.track_event(EventType.NOVEL_CREATED, 2, novel_id=2)
        analytics.track_event(EventType.OUTLINE_GENERATED, 2, novel_id=2)

        # User 3 only creates novel
        analytics.track_event(EventType.NOVEL_CREATED, 3, novel_id=3)

        # Analyze funnel
        steps = [
            ("Create Novel", [EventType.NOVEL_CREATED]),
            ("Generate Outline", [EventType.OUTLINE_GENERATED]),
            ("Generate Chapter", [EventType.CHAPTER_GENERATED])
        ]

        funnel = analytics.analyze_funnel(steps)

        assert len(funnel) == 3
        assert funnel[0].users_count == 3  # All 3 created novels
        assert funnel[1].users_count == 2  # 2 generated outlines
        assert funnel[2].users_count == 1  # 1 generated chapter
        assert funnel[0].dropoff_rate == 0.0
        assert funnel[1].dropoff_rate > 0

    def test_get_active_users(self, analytics):
        """Test getting active users"""
        now = datetime.now()

        # Track events for different users
        analytics.track_event(EventType.PAGE_VIEW, 1)
        analytics.track_event(EventType.PAGE_VIEW, 2)

        # Get active users
        active = analytics.get_active_users(period=timedelta(days=1))

        assert 1 in active
        assert 2 in active

    def test_get_retention_rate(self, analytics):
        """Test retention rate calculation"""
        now = datetime.now()

        # User registers on day 0
        analytics.track_event(EventType.REGISTER, 1, timestamp=now)

        # User returns on day 7
        analytics.track_event(
            EventType.PAGE_VIEW,
            1,
            timestamp=now + timedelta(days=7)
        )

        # Calculate retention
        retention = analytics.get_retention_rate(now, period_days=7)

        assert retention == 1.0  # User returned

    def test_predict_churn_risk_no_activity(self, analytics):
        """Test churn prediction for inactive user"""
        # No activity tracked
        risk = analytics.predict_churn_risk(1, lookback_days=30)

        assert risk >= 0.8  # High risk

    def test_predict_churn_risk_active(self, analytics):
        """Test churn prediction for active user"""
        # Recent activity
        analytics.track_event(EventType.PAGE_VIEW, 1)

        risk = analytics.predict_churn_risk(1, lookback_days=30)

        assert risk <= 0.3  # Low risk

    def test_create_ab_test(self, analytics):
        """Test creating A/B test"""
        variants = [
            {
                "variant_id": "control",
                "name": "Control",
                "description": "Original design",
                "traffic_allocation": 0.5
            },
            {
                "variant_id": "treatment",
                "name": "Treatment",
                "description": "New design",
                "traffic_allocation": 0.5
            }
        ]

        test = analytics.create_ab_test(
            test_id="test_1",
            name="Homepage Design Test",
            description="Test new homepage layout",
            variants=variants
        )

        assert test.test_id == "test_1"
        assert len(test.variants) == 2
        assert test.status == "running"
        assert test in analytics.ab_tests.values()

    def test_assign_ab_test_variant(self, analytics):
        """Test assigning A/B test variant"""
        # Create test
        variants = [
            {"name": "Control", "traffic_allocation": 0.5},
            {"name": "Treatment", "traffic_allocation": 0.5}
        ]
        analytics.create_ab_test("test_1", "Test", "Description", variants)

        # Assign variant
        variant_id = analytics.assign_ab_test_variant("test_1", 1)

        assert variant_id is not None
        assert "test_1" in variant_id

    def test_assign_ab_test_consistent(self, analytics):
        """Test that same user always gets same variant"""
        variants = [
            {"name": "Control", "traffic_allocation": 0.5},
            {"name": "Treatment", "traffic_allocation": 0.5}
        ]
        analytics.create_ab_test("test_1", "Test", "Description", variants)

        # Assign variant multiple times for same user
        variant1 = analytics.assign_ab_test_variant("test_1", 1)
        variant2 = analytics.assign_ab_test_variant("test_1", 1)

        assert variant1 == variant2

    def test_get_platform_summary(self, analytics):
        """Test getting platform summary"""
        now = datetime.now()

        # Track various events
        analytics.start_session(1, "s1")
        analytics.start_session(2, "s2")
        analytics.track_event(EventType.NOVEL_CREATED, 1, "s1")
        analytics.track_event(EventType.CHAPTER_GENERATED, 1, "s1")
        analytics.track_event(EventType.PAGE_VIEW, 2, "s2")

        # Get summary
        summary = analytics.get_platform_summary(now, now + timedelta(days=1))

        assert "users" in summary
        assert "sessions" in summary
        assert "events" in summary
        assert summary["users"]["total"] == 2
        assert summary["sessions"]["total"] == 2

    def test_export_events(self, analytics):
        """Test exporting events"""
        now = datetime.now()

        # Track events
        analytics.track_event(
            EventType.NOVEL_CREATED,
            1,
            timestamp=now,
            novel_id=5
        )
        analytics.track_event(
            EventType.CHAPTER_GENERATED,
            1,
            timestamp=now + timedelta(hours=1),
            novel_id=5
        )

        # Export
        exported = analytics.export_events(
            now,
            now + timedelta(days=1)
        )

        assert len(exported) == 2
        assert exported[0]["event_type"] == "novel_created"
        assert exported[0]["user_id"] == 1
        assert exported[0]["novel_id"] == 5

    def test_export_events_filter_by_type(self, analytics):
        """Test exporting events filtered by type"""
        now = datetime.now()

        analytics.track_event(EventType.NOVEL_CREATED, 1, timestamp=now)
        analytics.track_event(EventType.CHAPTER_GENERATED, 1, timestamp=now)
        analytics.track_event(EventType.PAGE_VIEW, 1, timestamp=now)

        exported = analytics.export_events(
            now,
            now + timedelta(days=1),
            event_types=[EventType.NOVEL_CREATED]
        )

        assert len(exported) == 1
        assert exported[0]["event_type"] == "novel_created"

    def test_session_metrics_update(self, analytics):
        """Test that session metrics update correctly"""
        analytics.start_session(1, "s1")

        # Track various events
        analytics.track_event(EventType.PAGE_VIEW, 1, "s1")
        analytics.track_event(EventType.PAGE_VIEW, 1, "s1")
        analytics.track_event(EventType.NOVEL_CREATED, 1, "s1", novel_id=5)
        analytics.track_event(EventType.CHAPTER_GENERATED, 1, "s1", novel_id=5)
        analytics.track_event(EventType.CHAPTER_EDITED, 1, "s1", novel_id=5)

        session = analytics.sessions.get("s1")
        assert session.pages_viewed == 2
        assert session.novels_created == 1
        assert session.chapters_generated == 1
        assert session.chapters_edited == 1

    def test_session_completion_flags(self, analytics):
        """Test session completion flags"""
        analytics.start_session(1, "s1")

        analytics.track_event(EventType.OUTLINE_GENERATED, 1, "s1")
        analytics.track_event(EventType.GENERATION_COMPLETED, 1, "s1")
        analytics.track_event(EventType.NOVEL_PUBLISHED, 1, "s1")

        session = analytics.sessions.get("s1")
        assert session.completed_outline is True
        assert session.completed_chapter is True
        assert session.published_novel is True


class TestIntegration:
    """Integration tests for user behavior analytics"""

    def test_complete_user_journey(self):
        """Test tracking complete user journey"""
        analytics = UserBehaviorAnalytics()
        now = datetime.now()

        # User registers
        analytics.track_event(EventType.REGISTER, 1, timestamp=now)

        # User starts session
        session = analytics.start_session(1, "session_1")

        # User creates novel
        analytics.track_event(EventType.NOVEL_CREATED, 1, "session_1", novel_id=5)

        # User generates outline
        analytics.track_event(EventType.OUTLINE_GENERATED, 1, "session_1", novel_id=5)

        # User generates chapter
        analytics.track_event(EventType.CHAPTER_GENERATED, 1, "session_1", novel_id=5, chapter_number=1)

        # User edits chapter
        analytics.track_event(EventType.CHAPTER_EDITED, 1, "session_1", novel_id=5, chapter_number=1)

        # User ends session
        analytics.end_session("session_1")

        # Verify metrics
        metrics = analytics.calculate_user_metrics(
            1,
            now,
            now + timedelta(days=1)
        )

        assert metrics.novels_created == 1
        assert metrics.outlines_generated == 1
        assert metrics.chapters_generated == 1
        assert metrics.chapters_edited == 1

    def test_funnel_analysis_multi_user(self):
        """Test funnel analysis with multiple users"""
        analytics = UserBehaviorAnalytics()

        # User 1: Complete funnel
        analytics.track_event(EventType.NOVEL_CREATED, 1, novel_id=1)
        analytics.track_event(EventType.OUTLINE_GENERATED, 1, novel_id=1)
        analytics.track_event(EventType.CHAPTER_GENERATED, 1, novel_id=1)
        analytics.track_event(EventType.NOVEL_PUBLISHED, 1, novel_id=1)

        # User 2: Partial funnel
        analytics.track_event(EventType.NOVEL_CREATED, 2, novel_id=2)
        analytics.track_event(EventType.OUTLINE_GENERATED, 2, novel_id=2)

        # User 3: Partial funnel
        analytics.track_event(EventType.NOVEL_CREATED, 3, novel_id=3)

        # Analyze
        steps = [
            ("Create Novel", [EventType.NOVEL_CREATED]),
            ("Generate Outline", [EventType.OUTLINE_GENERATED]),
            ("Generate Chapter", [EventType.CHAPTER_GENERATED]),
            ("Publish Novel", [EventType.NOVEL_PUBLISHED])
        ]

        funnel = analytics.analyze_funnel(steps)

        assert len(funnel) == 4
        assert funnel[0].users_count == 3
        assert funnel[1].users_count == 2
        assert funnel[2].users_count == 1
        assert funnel[3].users_count == 1

    def test_ab_test_with_multiple_users(self):
        """Test A/B test with multiple users"""
        analytics = UserBehaviorAnalytics()

        variants = [
            {"name": "Control", "traffic_allocation": 0.5},
            {"name": "Treatment", "traffic_allocation": 0.5}
        ]
        analytics.create_ab_test("test_1", "Test", "Description", variants)

        # Assign variants to multiple users
        assignments = {}
        for user_id in range(1, 101):  # 100 users
            variant = analytics.assign_ab_test_variant("test_1", user_id)
            assignments[variant] = assignments.get(variant, 0) + 1

        # Should have roughly 50/50 split
        assert len(assignments) == 2  # Both variants assigned
        # Each variant should have around 50 users (± tolerance)
        for count in assignments.values():
            assert 40 <= count <= 60  # Allow some variance

    def test_platform_aggregation(self):
        """Test platform-wide aggregation"""
        analytics = UserBehaviorAnalytics()
        now = datetime.now()

        # Multiple users with various activities
        for user_id in range(1, 11):
            analytics.start_session(user_id, f"session_{user_id}")
            analytics.track_event(EventType.NOVEL_CREATED, user_id, f"session_{user_id}")
            analytics.track_event(EventType.CHAPTER_GENERATED, user_id, f"session_{user_id}")
            analytics.end_session(f"session_{user_id}")

        # Get platform summary
        summary = analytics.get_platform_summary(now, now + timedelta(days=1))

        assert summary["users"]["total"] == 10
        assert summary["sessions"]["total"] == 10
        assert summary["creations"]["novels"] == 10
        assert summary["creations"]["chapters"] == 10
