"""
Intelligent Content Moderation and Quality Control System

This system provides automated content moderation, quality scoring,
spam detection, and community management tools.
"""

from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from datetime import datetime, date, timedelta
from enum import Enum
import json
import random
import re

from sqlalchemy.ext.asyncio import AsyncSession


class ContentType(str, Enum):
    """Types of content to moderate"""
    NOVEL = "novel"
    CHAPTER = "chapter"
    COMMENT = "comment"
    REVIEW = "review"
    DISCUSSION = "discussion"
    MESSAGE = "message"
    PROFILE = "profile"


class FlagReason(str, Enum):
    """Reasons for flagging content"""
    SPAM = "spam"
    INAPPROPRIATE = "inappropriate"
    HARASSMENT = "harassment"
    HATE_SPEECH = "hate_speech"
    PLAGIARISM = "plagiarism"
    MISLEADING = "misleading"
    OFF_TOPIC = "off_topic"
    LOW_QUALITY = "low_quality"
    OTHER = "other"


class ModerationAction(str, Enum):
    """Actions moderators can take"""
    APPROVED = "approved"
    IGNORED = "ignored"
    WARNING = "warning"
    HIDDEN = "hidden"
    REMOVED = "removed"
    USER_BANNED = "user_banned"
    USER_SUSPENDED = "user_suspended"


class ReportStatus(str, Enum):
    """Status of moderation reports"""
    PENDING = "pending"
    UNDER_REVIEW = "under_review"
    RESOLVED = "resolved"
    REJECTED = "rejected"
    APPEALED = "appealed"


@dataclass
class ContentQuality:
    """Quality score for content"""
    quality_id: str
    content_id: str
    content_type: ContentType

    # Scores (0-100)
    grammar_score: float = 0.0
    readability_score: float = 0.0
    originality_score: float = 0.0
    engagement_score: float = 0.0
    overall_quality: float = 0.0

    # Flags
    has_spam: bool = False
    has_inappropriate: bool = False
    needs_review: bool = False

    # Metadata
    scored_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class ContentFlag:
    """A content flag/report"""
    flag_id: str
    content_id: str
    content_type: ContentType

    # Reporter
    reporter_id: str
    reporter_name: str = ""

    # Reason
    reason: FlagReason = FlagReason.OTHER
    description: str = ""

    # Status
    status: ReportStatus = ReportStatus.PENDING

    # Priority
    priority: str = "normal"  # low, normal, high, urgent

    # Moderation
    reviewed_by: Optional[str] = None
    reviewed_at: Optional[datetime] = None
    action_taken: Optional[ModerationAction] = None
    notes: str = ""

    # Appeal
    appeal_reason: str = ""
    appeal_status: str = ""  # pending, approved, rejected

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class SpamDetection:
    """Spam detection result"""
    detection_id: str
    content_id: str
    content_type: ContentType

    # Detection
    is_spam: bool = False
    spam_probability: float = 0.0  # 0-1

    # Indicators
    has_repetitive_text: bool = False
    has_suspicious_links: bool = False
    has_excessive_caps: bool = False
    has_excessive_punctuation: bool = False
    is_duplicate: bool = False

    # Score
    spam_score: float = 0.0  # 0-100

    # Metadata
    detected_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class ModerationQueue:
    """Item in moderation queue"""
    queue_id: str
    content_id: str
    content_type: ContentType

    # Priority
    priority: int = 0  # Higher = more urgent
    category: str = ""  # spam, inappropriate, harassment

    # Content preview
    content_preview: str = ""
    author_id: str = ""
    author_name: str = ""

    # Flags
    flag_count: int = 0

    # Status
    status: ReportStatus = ReportStatus.PENDING

    # Assignment
    assigned_to: Optional[str] = None
    assigned_at: Optional[datetime] = None

    # SLA
    sla_deadline: Optional[datetime] = None

    # Metadata
    queued_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class ModeratorAction:
    """Action taken by moderator"""
    action_id: str
    moderator_id: str
    content_id: str

    # Action
    action: ModerationAction
    reason: str = ""

    # Details
    notes: str = ""
    duration: Optional[int] = None  # For suspensions (days)

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class UserModerationStatus:
    """User's moderation status"""
    status_id: str
    user_id: str

    # Status
    is_banned: bool = False
    is_suspended: bool = False
    suspension_until: Optional[datetime] = None
    warning_count: int = 0

    # Trust score
    trust_score: float = 100.0  # 0-100

    # Violations
    violation_count: int = 0
    last_violation: Optional[datetime] = None

    # Metadata
    updated_at: datetime = field(default_factory=datetime.utcnow)


class QualityAnalyzer:
    """Analyze content quality"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def analyze_quality(
        self,
        content_id: str,
        content_type: ContentType,
        text: str
    ) -> ContentQuality:
        """Analyze content quality"""

        quality = ContentQuality(
            quality_id=f"quality_{random.randint(1000, 9999)}",
            content_id=content_id,
            content_type=content_type
        )

        # Calculate scores (simplified)
        quality.grammar_score = self._check_grammar(text)
        quality.readability_score = self._check_readability(text)
        quality.originality_score = self._check_originality(text)
        quality.engagement_score = random.uniform(0, 100)

        quality.overall_quality = (
            quality.grammar_score * 0.3 +
            quality.readability_score * 0.3 +
            quality.originality_score * 0.2 +
            quality.engagement_score * 0.2
        )

        # Check if needs review
        quality.needs_review = quality.overall_quality < 30

        return quality

    def _check_grammar(self, text: str) -> float:
        """Check grammar (simplified)"""
        # In production, would use language tool
        return random.uniform(60, 100)

    def _check_readability(self, text: str) -> float:
        """Check readability"""
        word_count = len(text.split())
        if word_count == 0:
            return 0.0

        # Simple readability score
        avg_sentence_length = word_count / max(text.count('.'), 1)
        if avg_sentence_length < 15:
            return 90.0
        elif avg_sentence_length < 25:
            return 70.0
        else:
            return 50.0

    def _check_originality(self, text: str) -> float:
        """Check originality"""
        # In production, would check against database
        return random.uniform(70, 100)


class SpamDetector:
    """Detect spam content"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def detect_spam(
        self,
        content_id: str,
        content_type: ContentType,
        text: str,
        author_id: str
    ) -> SpamDetection:
        """Detect if content is spam"""

        detection = SpamDetection(
            detection_id=f"spam_{random.randint(1000, 9999)}",
            content_id=content_id,
            content_type=content_type
        )

        # Check spam indicators
        detection.has_repetitive_text = self._check_repetition(text)
        detection.has_suspicious_links = self._check_links(text)
        detection.has_excessive_caps = self._check_caps(text)
        detection.has_excessive_punctuation = self._check_punctuation(text)

        # Calculate spam score
        spam_indicators = sum([
            detection.has_repetitive_text,
            detection.has_suspicious_links,
            detection.has_excessive_caps,
            detection.has_excessive_punctuation
        ])

        detection.spam_score = spam_indicators * 25
        detection.spam_probability = spam_indicators / 4.0
        detection.is_spam = detection.spam_score >= 50

        return detection

    def _check_repetition(self, text: str) -> bool:
        """Check for repetitive text"""
        words = text.lower().split()
        if len(words) < 10:
            return False

        # Check for repeated words
        word_counts = {}
        for word in words:
            word_counts[word] = word_counts.get(word, 0) + 1

        # If any word appears more than 30% of text
        for word, count in word_counts.items():
            if count / len(words) > 0.3:
                return True

        return False

    def _check_links(self, text: str) -> bool:
        """Check for suspicious links"""
        # Count URLs
        url_pattern = r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+'
        urls = re.findall(url_pattern, text)

        # More than 3 URLs is suspicious
        return len(urls) > 3

    def _check_caps(self, text: str) -> bool:
        """Check for excessive caps"""
        if len(text) < 20:
            return False

        caps = sum(1 for c in text if c.isupper())
        caps_ratio = caps / len(text)

        return caps_ratio > 0.5

    def _check_punctuation(self, text: str) -> bool:
        """Check for excessive punctuation"""
        # Check for repeated punctuation
        if '!!!' in text or '???' in text or '...' in text:
            return True

        return False


class ModerationQueueManager:
    """Manage moderation queue"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def add_to_queue(
        self,
        content_id: str,
        content_type: ContentType,
        priority: int,
        category: str
    ) -> ModerationQueue:
        """Add item to moderation queue"""

        queue_item = ModerationQueue(
            queue_id=f"queue_{random.randint(1000, 9999)}",
            content_id=content_id,
            content_type=content_type,
            priority=priority,
            category=category
        )

        return queue_item

    async def get_queue_items(
        self,
        limit: int = 50
    ) -> List[ModerationQueue]:
        """Get items from queue"""

        return []

    async def assign_to_moderator(
        self,
        queue_id: str,
        moderator_id: str
    ) -> ModerationQueue:
        """Assign item to moderator"""

        queue_item = ModerationQueue(
            queue_id=queue_id,
            content_id="",
            content_type=ContentType.COMMENT,
            assigned_to=moderator_id,
            assigned_at=datetime.utcnow()
        )

        return queue_item


class ModerationSystem:
    """Main moderation system"""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.quality_analyzer = QualityAnalyzer(db)
        self.spam_detector = SpamDetector(db)
        self.queue_manager = ModerationQueueManager(db)

    async def analyze_content(
        self,
        content_id: str,
        content_type: ContentType,
        text: str
    ) -> ContentQuality:
        """Analyze content quality"""

        return await self.quality_analyzer.analyze_quality(
            content_id=content_id,
            content_type=content_type,
            text=text
        )

    async def check_spam(
        self,
        content_id: str,
        content_type: ContentType,
        text: str,
        author_id: str
    ) -> SpamDetection:
        """Check if content is spam"""

        return await self.spam_detector.detect_spam(
            content_id=content_id,
            content_type=content_type,
            text=text,
            author_id=author_id
        )

    async def flag_content(
        self,
        content_id: str,
        content_type: ContentType,
        reporter_id: str,
        reporter_name: str,
        reason: FlagReason,
        description: str = ""
    ) -> ContentFlag:
        """Flag content for moderation"""

        flag = ContentFlag(
            flag_id=f"flag_{random.randint(1000, 9999)}",
            content_id=content_id,
            content_type=content_type,
            reporter_id=reporter_id,
            reporter_name=reporter_name,
            reason=reason,
            description=description
        )

        # Add to queue if high priority
        if reason in [FlagReason.HARASSMENT, FlagReason.HATE_SPEECH]:
            await self.queue_manager.add_to_queue(
                content_id=content_id,
                content_type=content_type,
                priority=100,
                category=reason.value
            )

        return flag

    async def moderate_content(
        self,
        flag_id: str,
        moderator_id: str,
        action: ModerationAction,
        notes: str = ""
    ) -> ModeratorAction:
        """Take moderation action"""

        moderator_action = ModeratorAction(
            action_id=f"action_{random.randint(1000, 9999)}",
            moderator_id=moderator_id,
            content_id="",
            action=action,
            notes=notes
        )

        return moderator_action

    async def get_queue_items(
        self,
        limit: int = 50
    ) -> List[ModerationQueue]:
        """Get moderation queue"""

        return await self.queue_manager.get_queue_items(limit)

    async def get_user_status(
        self,
        user_id: str
    ) -> UserModerationStatus:
        """Get user's moderation status"""

        return UserModerationStatus(
            status_id=f"status_{random.randint(1000, 9999)}",
            user_id=user_id
        )

    async def ban_user(
        self,
        user_id: str,
        moderator_id: str,
        reason: str
    ) -> UserModerationStatus:
        """Ban user"""

        status = UserModerationStatus(
            status_id=f"status_{random.randint(1000, 9999)}",
            user_id=user_id,
            is_banned=True
        )

        return status

    async def suspend_user(
        self,
        user_id: str,
        moderator_id: str,
        duration_days: int,
        reason: str
    ) -> UserModerationStatus:
        """Suspend user"""

        status = UserModerationStatus(
            status_id=f"status_{random.randint(1000, 9999)}",
            user_id=user_id,
            is_suspended=True,
            suspension_until=datetime.utcnow() + timedelta(days=duration_days)
        )

        return status

    async def warn_user(
        self,
        user_id: str,
        moderator_id: str,
        reason: str
    ) -> UserModerationStatus:
        """Warn user"""

        status = await self.get_user_status(user_id)
        status.warning_count += 1

        return status

    async def auto_moderate(
        self,
        content_id: str,
        content_type: ContentType,
        text: str,
        author_id: str
    ) -> Tuple[bool, Optional[ModerationAction]]:
        """Auto-moderate content"""

        # Check spam
        spam_result = await self.check_spam(
            content_id=content_id,
            content_type=content_type,
            text=text,
            author_id=author_id
        )

        # Check quality
        quality_result = await self.analyze_content(
            content_id=content_id,
            content_type=content_type,
            text=text
        )

        # Take action if needed
        if spam_result.is_spam:
            return True, ModerationAction.REMOVED

        if quality_result.needs_review:
            await self.queue_manager.add_to_queue(
                content_id=content_id,
                content_type=content_type,
                priority=50,
                category="low_quality"
            )
            return True, None

        return False, None
