"""
User Behavior Analytics System

This module provides comprehensive tracking and analysis of user behavior
to understand how users interact with the novel generation platform.

Key features:
- Event tracking for user actions
- Session management and analysis
- Funnel analysis for conversion optimization
- A/B testing support
- User engagement metrics
- Churn prediction
- Usage pattern analysis

Round 178: 用户行为分析系统
"""

from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
import logging

logger = logging.getLogger(__name__)


class EventType(str, Enum):
    """Types of user events"""
    # Novel events
    NOVEL_CREATED = "novel_created"
    NOVEL_UPDATED = "novel_updated"
    NOVEL_DELETED = "novel_deleted"
    NOVEL_VIEWED = "novel_viewed"

    # Generation events
    OUTLINE_GENERATED = "outline_generated"
    CHAPTER_GENERATED = "chapter_generated"
    CHAPTER_REGENERATED = "chapter_regenerated"
    GENERATION_STARTED = "generation_started"
    GENERATION_COMPLETED = "generation_completed"
    GENERATION_FAILED = "generation_failed"
    GENERATION_CANCELLED = "generation_cancelled"

    # Edit events
    CHAPTER_EDITED = "chapter_edited"
    CHAPTER_SAVED = "chapter_saved"
    CHAPTER_DISCARDED = "chapter_discarded"
    VERSION_RESTORED = "version_restored"

    # Navigation events
    PAGE_VIEW = "page_view"
    NAVIGATION = "navigation"

    # Interaction events
    BUTTON_CLICK = "button_click"
    FORM_SUBMIT = "form_submit"
    SEARCH = "search"
    FILTER_APPLY = "filter_apply"

    # Session events
    SESSION_START = "session_start"
    SESSION_END = "session_end"
    LOGIN = "login"
    LOGOUT = "logout"
    REGISTER = "register"

    # Publication events
    NOVEL_PUBLISHED = "novel_published"
    COMMENT_POSTED = "comment_posted"
    LIKE = "like"
    SHARE = "share"


class DeviceType(str, Enum):
    """Device types"""
    DESKTOP = "desktop"
    MOBILE = "mobile"
    TABLET = "tablet"
    UNKNOWN = "unknown"


@dataclass
class UserEvent:
    """User event data"""
    event_type: EventType
    user_id: int
    timestamp: datetime = field(default_factory=datetime.now)
    session_id: Optional[str] = None
    novel_id: Optional[int] = None
    chapter_number: Optional[int] = None

    # Event metadata
    properties: Dict[str, Any] = field(default_factory=dict)
    device_type: DeviceType = DeviceType.UNKNOWN
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None

    # Performance metrics
    page_load_time: Optional[float] = None
    api_response_time: Optional[float] = None


@dataclass
class UserSession:
    """User session data"""
    session_id: str
    user_id: int
    start_time: datetime
    end_time: Optional[datetime] = None
    device_type: DeviceType = DeviceType.UNKNOWN
    ip_address: Optional[str] = None

    # Session metrics
    events_count: int = 0
    pages_viewed: int = 0
    novels_created: int = 0
    chapters_generated: int = 0
    chapters_edited: int = 0

    # Engagement
    time_spent: float = 0.0  # seconds
    active_time: float = 0.0  # seconds (excluding idle)
    bounce: bool = False  # only one page viewed

    # Conversion
    completed_outline: bool = False
    completed_chapter: bool = False
    published_novel: bool = False


@dataclass
class FunnelStep:
    """Funnel step for conversion analysis"""
    step_name: str
    step_order: int
    users_count: int = 0
    conversion_rate: float = 0.0
    dropoff_rate: float = 0.0
    avg_time_to_complete: float = 0.0


@dataclass
class UserMetrics:
    """Aggregated user metrics"""
    user_id: int
    period_start: datetime
    period_end: datetime

    # Activity metrics
    total_sessions: int = 0
    total_events: int = 0
    active_days: int = 0
    avg_session_duration: float = 0.0

    # Creation metrics
    novels_created: int = 0
    outlines_generated: int = 0
    chapters_generated: int = 0
    chapters_edited: int = 0

    # Engagement metrics
    pages_per_session: float = 0.0
    events_per_session: float = 0.0
    retention_rate: float = 0.0

    # Quality metrics
    completion_rate: float = 0.0  # percentage of novels with at least one chapter
    publication_rate: float = 0.0  # percentage of novels published


@dataclass
class ABTestVariant:
    """A/B test variant"""
    variant_id: str
    name: str
    description: str
    traffic_allocation: float  # 0.0 to 1.0
    users_count: int = 0
    conversion_rate: float = 0.0
    metrics: Dict[str, float] = field(default_factory=dict)


@dataclass
class ABTest:
    """A/B test configuration"""
    test_id: str
    name: str
    description: str
    start_date: datetime
    end_date: Optional[datetime] = None
    status: str = "running"  # running, completed, stopped
    variants: List[ABTestVariant] = field(default_factory=list)
    winner: Optional[str] = None
    significance: float = 0.0  # Statistical significance


class UserBehaviorAnalytics:
    """
    User behavior analytics system

    Tracks, analyzes, and reports on user behavior to optimize
    the platform and improve user experience.
    """

    def __init__(self):
        """Initialize UserBehaviorAnalytics"""
        # In production, these would connect to a database/warehouse
        self.events: List[UserEvent] = []
        self.sessions: Dict[str, UserSession] = {}
        self.ab_tests: Dict[str, ABTest] = {}

    def track_event(
        self,
        event_type: EventType,
        user_id: int,
        session_id: Optional[str] = None,
        novel_id: Optional[int] = None,
        chapter_number: Optional[int] = None,
        properties: Optional[Dict[str, Any]] = None,
        device_type: DeviceType = DeviceType.UNKNOWN,
        **kwargs
    ) -> UserEvent:
        """
        Track a user event

        Args:
            event_type: Type of event
            user_id: User ID
            session_id: Session ID
            novel_id: Associated novel ID
            chapter_number: Associated chapter number
            properties: Additional event properties
            device_type: Device type
            **kwargs: Additional fields

        Returns:
            Created UserEvent
        """
        event = UserEvent(
            event_type=event_type,
            user_id=user_id,
            session_id=session_id,
            novel_id=novel_id,
            chapter_number=chapter_number,
            properties=properties or {},
            device_type=device_type,
            **kwargs
        )

        self.events.append(event)

        # Update session if exists
        if session_id and session_id in self.sessions:
            self._update_session_from_event(session_id, event)

        logger.info(f"Tracked event: {event_type.value} for user {user_id}")
        return event

    def _update_session_from_event(self, session_id: str, event: UserEvent):
        """Update session metrics based on event"""
        session = self.sessions.get(session_id)
        if not session:
            return

        session.events_count += 1

        # Track specific event types
        if event.event_type == EventType.PAGE_VIEW:
            session.pages_viewed += 1
        elif event.event_type == EventType.NOVEL_CREATED:
            session.novels_created += 1
        elif event.event_type == EventType.CHAPTER_GENERATED:
            session.chapters_generated += 1
        elif event.event_type == EventType.CHAPTER_EDITED:
            session.chapters_edited += 1
        elif event.event_type == EventType.OUTLINE_GENERATED:
            session.completed_outline = True
        elif event.event_type == EventType.GENERATION_COMPLETED:
            session.completed_chapter = True
        elif event.event_type == EventType.NOVEL_PUBLISHED:
            session.published_novel = True

    def start_session(
        self,
        user_id: int,
        session_id: str,
        device_type: DeviceType = DeviceType.UNKNOWN,
        ip_address: Optional[str] = None
    ) -> UserSession:
        """
        Start a new user session

        Args:
            user_id: User ID
            session_id: Unique session ID
            device_type: Device type
            ip_address: IP address

        Returns:
            Created UserSession
        """
        session = UserSession(
            session_id=session_id,
            user_id=user_id,
            start_time=datetime.now(),
            device_type=device_type,
            ip_address=ip_address
        )

        self.sessions[session_id] = session

        # Track session start event
        self.track_event(
            EventType.SESSION_START,
            user_id,
            session_id,
            device_type=device_type
        )

        logger.info(f"Started session: {session_id} for user {user_id}")
        return session

    def end_session(self, session_id: str) -> Optional[UserSession]:
        """
        End a user session

        Args:
            session_id: Session ID

        Returns:
            Updated UserSession or None
        """
        session = self.sessions.get(session_id)
        if not session:
            return None

        session.end_time = datetime.now()
        session.time_spent = (session.end_time - session.start_time).total_seconds()

        # Determine if bounce (only one page viewed)
        session.bounce = session.pages_viewed <= 1

        logger.info(f"Ended session: {session_id}")
        return session

    def get_user_events(
        self,
        user_id: int,
        event_type: Optional[EventType] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        limit: int = 100
    ) -> List[UserEvent]:
        """
        Get events for a user

        Args:
            user_id: User ID
            event_type: Filter by event type
            start_date: Filter by start date
            end_date: Filter by end date
            limit: Maximum number of events

        Returns:
            List of UserEvent
        """
        events = [
            e for e in self.events
            if e.user_id == user_id
            and (event_type is None or e.event_type == event_type)
            and (start_date is None or e.timestamp >= start_date)
            and (end_date is None or e.timestamp <= end_date)
        ]

        # Sort by timestamp descending
        events.sort(key=lambda e: e.timestamp, reverse=True)

        return events[:limit]

    def calculate_user_metrics(
        self,
        user_id: int,
        period_start: datetime,
        period_end: datetime
    ) -> UserMetrics:
        """
        Calculate metrics for a user over a time period

        Args:
            user_id: User ID
            period_start: Start of period
            period_end: End of period

        Returns:
            UserMetrics
        """
        # Get events in period
        events = [
            e for e in self.events
            if e.user_id == user_id
            and period_start <= e.timestamp <= period_end
        ]

        # Get sessions in period
        sessions = [
            s for s in self.sessions.values()
            if s.user_id == user_id
            and period_start <= s.start_time <= period_end
        ]

        # Calculate metrics
        metrics = UserMetrics(
            user_id=user_id,
            period_start=period_start,
            period_end=period_end
        )

        metrics.total_sessions = len(sessions)
        metrics.total_events = len(events)

        # Active days
        active_days = set(e.timestamp.date() for e in events)
        metrics.active_days = len(active_days)

        # Avg session duration
        if sessions:
            total_duration = sum(
                s.time_spent for s in sessions
                if s.time_spent > 0
            )
            metrics.avg_session_duration = total_duration / len(sessions)

        # Creation metrics
        metrics.novels_created = sum(
            1 for e in events
            if e.event_type == EventType.NOVEL_CREATED
        )
        metrics.outlines_generated = sum(
            1 for e in events
            if e.event_type == EventType.OUTLINE_GENERATED
        )
        metrics.chapters_generated = sum(
            1 for e in events
            if e.event_type == EventType.CHAPTER_GENERATED
        )
        metrics.chapters_edited = sum(
            1 for e in events
            if e.event_type == EventType.CHAPTER_EDITED
        )

        # Engagement
        if sessions:
            metrics.pages_per_session = sum(
                s.pages_viewed for s in sessions
            ) / len(sessions)
            metrics.events_per_session = len(events) / len(sessions)

        # Completion rate (novels with at least one chapter)
        novels_with_chapters = set(
            e.novel_id for e in events
            if e.event_type == EventType.CHAPTER_GENERATED and e.novel_id
        )
        total_novels = sum(
            1 for e in events
            if e.event_type == EventType.NOVEL_CREATED
        )
        if total_novels > 0:
            metrics.completion_rate = len(novels_with_chapters) / total_novels

        # Publication rate
        published_novels = sum(
            1 for e in events
            if e.event_type == EventType.NOVEL_PUBLISHED
        )
        if total_novels > 0:
            metrics.publication_rate = published_novels / total_novels

        return metrics

    def analyze_funnel(
        self,
        steps: List[Tuple[str, List[EventType]]],
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None
    ) -> List[FunnelStep]:
        """
        Analyze conversion funnel

        Args:
            steps: List of (step_name, event_types) tuples
            start_date: Filter by start date
            end_date: Filter by end date

        Returns:
            List of FunnelStep
        """
        # Get events in period
        events = [
            e for e in self.events
            if (start_date is None or e.timestamp >= start_date)
            and (end_date is None or e.timestamp <= end_date)
        ]

        # Get unique users who started the funnel
        start_event_types = steps[0][1]
        starting_users = set(
            e.user_id for e in events
            if e.event_type in start_event_types
        )

        funnel_steps = []
        previous_users = starting_users

        for i, (step_name, event_types) in enumerate(steps):
            # Get users who completed this step
            step_users = set(
                e.user_id for e in events
                if e.event_type in event_types
            )

            # Calculate metrics
            users_count = len(step_users)
            conversion_rate = len(step_users) / len(starting_users) if starting_users else 0
            dropoff_rate = 1 - (len(step_users) / len(previous_users)) if previous_users else 0

            # Calculate avg time to complete
            step_events = [e for e in events if e.event_type in event_types]
            avg_time = 0.0
            if len(step_events) > 1:
                # Simple calculation: time between first and last event
                times = [e.timestamp for e in step_events]
                avg_time = (max(times) - min(times)).total_seconds() / len(step_events)

            funnel_step = FunnelStep(
                step_name=step_name,
                step_order=i,
                users_count=users_count,
                conversion_rate=conversion_rate,
                dropoff_rate=dropoff_rate,
                avg_time_to_complete=avg_time
            )

            funnel_steps.append(funnel_step)
            previous_users = step_users

        return funnel_steps

    def get_active_users(
        self,
        period: timedelta = timedelta(days=7),
        cutoff_date: Optional[datetime] = None
    ) -> List[int]:
        """
        Get list of active users within a period

        Args:
            period: Time period to look back
            cutoff_date: Cutoff date (default: now)

        Returns:
            List of user IDs
        """
        cutoff = cutoff_date or datetime.now()
        start = cutoff - period

        active_users = set(
            e.user_id for e in self.events
            if start <= e.timestamp <= cutoff
        )

        return list(active_users)

    def get_retention_rate(
        self,
        cohort_date: datetime,
        period_days: int = 7
    ) -> float:
        """
        Calculate retention rate for a cohort

        Args:
            cohort_date: Date of cohort (e.g., registration date)
            period_days: Days after cohort to check retention

        Returns:
            Retention rate (0.0 to 1.0)
        """
        # Get users from cohort (registered on cohort_date)
        cohort_users = set(
            e.user_id for e in self.events
            if e.event_type == EventType.REGISTER
            and e.timestamp.date() == cohort_date.date()
        )

        if not cohort_users:
            return 0.0

        # Check how many returned after period_days
        check_date = cohort_date + timedelta(days=period_days)
        retained_users = set(
            e.user_id for e in self.events
            if e.user_id in cohort_users
            and e.timestamp.date() == check_date.date()
        )

        return len(retained_users) / len(cohort_users)

    def predict_churn_risk(
        self,
        user_id: int,
        lookback_days: int = 30
    ) -> float:
        """
        Predict churn risk for a user

        Args:
            user_id: User ID
            lookback_days: Days to look back for activity

        Returns:
            Churn risk (0.0 to 1.0)
        """
        cutoff = datetime.now()
        start = cutoff - timedelta(days=lookback_days)

        # Get user events in lookback period
        events = [
            e for e in self.events
            if e.user_id == user_id
            and start <= e.timestamp <= cutoff
        ]

        if not events:
            # No activity = high churn risk
            return 0.9

        # Get last activity
        last_event = max(events, key=lambda e: e.timestamp)
        days_since_last = (cutoff - last_event.timestamp).days

        # Simple rule-based churn prediction
        if days_since_last >= 14:
            return 0.8
        elif days_since_last >= 7:
            return 0.5
        elif days_since_last >= 3:
            return 0.2
        else:
            return 0.1

    def create_ab_test(
        self,
        test_id: str,
        name: str,
        description: str,
        variants: List[Dict[str, Any]]
    ) -> ABTest:
        """
        Create a new A/B test

        Args:
            test_id: Unique test ID
            name: Test name
            description: Test description
            variants: List of variant configs with name, description, traffic_allocation

        Returns:
            Created ABTest
        """
        ab_variants = []
        for v in variants:
            ab_variants.append(ABTestVariant(
                variant_id=v.get("variant_id", f"{test_id}_{v['name']}"),
                name=v["name"],
                description=v.get("description", ""),
                traffic_allocation=v["traffic_allocation"]
            ))

        test = ABTest(
            test_id=test_id,
            name=name,
            description=description,
            start_date=datetime.now(),
            variants=ab_variants
        )

        self.ab_tests[test_id] = test
        logger.info(f"Created A/B test: {test_id}")
        return test

    def assign_ab_test_variant(
        self,
        test_id: str,
        user_id: int
    ) -> Optional[str]:
        """
        Assign a user to an A/B test variant

        Args:
            test_id: Test ID
            user_id: User ID

        Returns:
            Assigned variant ID or None
        """
        test = self.ab_tests.get(test_id)
        if not test or test.status != "running":
            return None

        # Simple hash-based assignment (consistent for same user)
        import hashlib
        hash_value = int(hashlib.md5(f"{test_id}_{user_id}".encode()).hexdigest(), 16)
        bucket = hash_value % 100

        # Assign based on traffic allocation
        cumulative = 0.0
        for variant in test.variants:
            cumulative += variant.traffic_allocation * 100
            if bucket < cumulative:
                variant.users_count += 1
                return variant.variant_id

        return None

    def get_platform_summary(
        self,
        period_start: datetime,
        period_end: datetime
    ) -> Dict[str, Any]:
        """
        Get platform-wide summary metrics

        Args:
            period_start: Start of period
            period_end: End of period

        Returns:
            Dictionary with platform metrics
        """
        # Get events in period
        events = [
            e for e in self.events
            if period_start <= e.timestamp <= period_end
        ]

        # Get sessions in period
        sessions = [
            s for s in self.sessions.values()
            if period_start <= s.start_time <= period_end
        ]

        # Get unique users
        unique_users = set(e.user_id for e in events)
        active_users = set(
            e.user_id for e in events
            if e.event_type in [EventType.SESSION_START, EventType.PAGE_VIEW]
        )

        # Calculate metrics
        summary = {
            "period": {
                "start": period_start.isoformat(),
                "end": period_end.isoformat()
            },
            "users": {
                "total": len(unique_users),
                "active": len(active_users)
            },
            "sessions": {
                "total": len(sessions),
                "avg_duration": sum(s.time_spent for s in sessions) / len(sessions) if sessions else 0,
                "bounce_rate": sum(1 for s in sessions if s.bounce) / len(sessions) if sessions else 0
            },
            "events": {
                "total": len(events),
                "by_type": {}
            },
            "creations": {
                "novels": sum(1 for e in events if e.event_type == EventType.NOVEL_CREATED),
                "outlines": sum(1 for e in events if e.event_type == EventType.OUTLINE_GENERATED),
                "chapters": sum(1 for e in events if e.event_type == EventType.CHAPTER_GENERATED)
            },
            "engagement": {
                "avg_events_per_session": len(events) / len(sessions) if sessions else 0,
                "avg_pages_per_session": sum(s.pages_viewed for s in sessions) / len(sessions) if sessions else 0
            }
        }

        # Count events by type
        for event_type in EventType:
            count = sum(1 for e in events if e.event_type == event_type)
            if count > 0:
                summary["events"]["by_type"][event_type.value] = count

        return summary

    def export_events(
        self,
        start_date: datetime,
        end_date: datetime,
        event_types: Optional[List[EventType]] = None
    ) -> List[Dict[str, Any]]:
        """
        Export events for analysis

        Args:
            start_date: Start date
            end_date: End date
            event_types: Filter by event types

        Returns:
            List of event dictionaries
        """
        events = [
            e for e in self.events
            if start_date <= e.timestamp <= end_date
            and (event_types is None or e.event_type in event_types)
        ]

        # Convert to dicts for export
        export_data = []
        for event in events:
            export_data.append({
                "event_type": event.event_type.value,
                "user_id": event.user_id,
                "timestamp": event.timestamp.isoformat(),
                "session_id": event.session_id,
                "novel_id": event.novel_id,
                "chapter_number": event.chapter_number,
                "properties": event.properties,
                "device_type": event.device_type.value
            })

        return export_data
