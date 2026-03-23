"""
Intelligent Publication and Version Management System

This system provides comprehensive publication management with multi-platform
sync, version control, scheduling, and preview capabilities.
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


class PublicationStatus(str, Enum):
    """Status of publication"""
    DRAFT = "draft"  # Not yet published
    SCHEDULED = "scheduled"  # Scheduled for future
    PENDING_REVIEW = "pending_review"  # Awaiting review
    APPROVED = "approved"  # Approved for publication
    PUBLISHED = "published"  # Currently published
    UNPUBLISHED = "unpublished"  # Taken down
    ARCHIVED = "archived"  # Archived


class PlatformType(str, Enum):
    """Types of publication platforms"""
    WEB = "web"  # Web platform
    MOBILE_APP = "mobile_app"  # Mobile application
    EBOOK_STORE = "ebook_store"  # eBook store
    PRINT_ON_DEMAND = "print_on_demand"  # Print on demand
    AUDIO_PLATFORM = "audio_platform"  # Audio platform
    THIRD_PARTY = "third_party"  # Third-party platforms


class PublishAction(str, Enum):
    """Types of publish actions"""
    PUBLISH = "publish"  # Initial publication
    UPDATE = "update"  # Update existing content
    ROLLBACK = "rollback"  # Rollback to previous version
    UNPUBLISH = "unpublish"  # Take down content
    REPUBLISH = "republish"  # Republish unpublished content


@dataclass
class PublicationRecord:
    """Record of publication action"""
    record_id: str
    content_id: str
    version: int
    action: PublishAction

    # Platforms
    platforms: List[str] = field(default_factory=list)

    # Status
    status: PublicationStatus = PublicationStatus.DRAFT

    # Metadata
    published_at: Optional[datetime] = None
    scheduled_for: Optional[datetime] = None
    published_by: int = 0  # User ID

    # Version info
    changelog: str = ""
    previous_version: Optional[int] = None

    # Results
    success: bool = False
    error_message: str = ""
    platform_results: Dict[str, bool] = field(default_factory=dict)

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class PublicationPreview:
    """Preview of publication before publishing"""
    preview_id: str
    content_id: str
    version: int

    # Preview data
    preview_url: str = ""
    preview_html: str = ""
    preview_text: str = ""

    # Platform-specific previews
    platform_previews: Dict[str, str] = field(default_factory=dict)

    # Validation
    validation_errors: List[str] = field(default_factory=list)
    validation_warnings: List[str] = field(default_factory=list)
    is_valid: bool = True

    # Metadata
    generated_at: datetime = field(default_factory=datetime.utcnow)
    expires_at: Optional[datetime] = None


@dataclass
class PublicationSchedule:
    """Scheduled publication"""
    schedule_id: str
    content_id: str

    # Schedule details
    scheduled_at: datetime
    platforms: List[str] = field(default_factory=list)
    timezone: str = "UTC"

    # Status
    is_active: bool = True
    is_completed: bool = False

    # Notifications
    notify_author: bool = True
    notify_followers: bool = False

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)
    created_by: int = 0


@dataclass
class VersionHistory:
    """Version history entry"""
    history_id: str
    content_id: str
    version: int

    # Changes
    change_description: str = ""
    changed_chapters: List[int] = field(default_factory=list)
    word_count: int = 0

    # Author
    changed_by: int = 0
    change_reason: str = ""

    # Timestamps
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class PlatformConfig:
    """Configuration for publication platform"""
    platform_id: str
    platform_name: str
    platform_type: PlatformType

    # Connection
    api_endpoint: str = ""
    api_key: str = ""
    is_active: bool = True

    # Capabilities
    supports_scheduling: bool = False
    supports_updates: bool = True
    supports_unpublish: bool = False
    max_content_length: int = 1000000

    # Format requirements
    required_format: str = "markdown"
    supports_html: bool = False
    supports_images: bool = False

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)


class PublicationPublisher:
    """
    Publish content to platforms

    Features:
    - Multi-platform publishing
    - Status tracking
    - Error handling
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def publish_content(
        self,
        content_id: str,
        version: int,
        platforms: List[str],
        content: str,
        metadata: Dict[str, Any],
        author_id: int = 0
    ) -> PublicationRecord:
        """Publish content to platforms"""
        record = PublicationRecord(
            record_id=f"pub_{random.randint(1000, 9999)}",
            content_id=content_id,
            version=version,
            action=PublishAction.PUBLISH,
            platforms=platforms,
            status=PublicationStatus.PENDING_REVIEW,
            published_by=author_id
        )

        # Simulate publishing to platforms
        platform_results = {}
        for platform in platforms:
            success = await self._publish_to_platform(
                platform=platform,
                content=content,
                metadata=metadata
            )
            platform_results[platform] = success

        record.platform_results = platform_results
        record.success = all(platform_results.values())

        if record.success:
            record.status = PublicationStatus.PUBLISHED
            record.published_at = datetime.utcnow()
        else:
            failed_platforms = [p for p, s in platform_results.items() if not s]
            record.error_message = f"Failed to publish to: {', '.join(failed_platforms)}"
            record.status = PublicationStatus.APPROVED  # Approved but not fully published

        return record

    async def _publish_to_platform(
        self,
        platform: str,
        content: str,
        metadata: Dict[str, Any]
    ) -> bool:
        """Publish to single platform (simulated)"""
        # In production, this would make actual API calls
        # For now, simulate success
        return random.random() > 0.1  # 90% success rate

    async def unpublish_content(
        self,
        content_id: str,
        platforms: List[str],
        reason: str = "",
        author_id: int = 0
    ) -> PublicationRecord:
        """Unpublish content from platforms"""
        record = PublicationRecord(
            record_id=f"unpub_{random.randint(1000, 9999)}",
            content_id=content_id,
            version=0,
            action=PublishAction.UNPUBLISH,
            platforms=platforms,
            status=PublicationStatus.PENDING_REVIEW,
            published_by=author_id,
            changelog=reason
        )

        # Simulate unpublishing
        platform_results = {}
        for platform in platforms:
            # Unpublishing usually succeeds
            platform_results[platform] = True

        record.platform_results = platform_results
        record.success = all(platform_results.values())

        if record.success:
            record.status = PublicationStatus.UNPUBLISHED

        return record

    async def update_content(
        self,
        content_id: str,
        version: int,
        platforms: List[str],
        content: str,
        changes: str,
        author_id: int = 0
    ) -> PublicationRecord:
        """Update published content"""
        record = PublicationRecord(
            record_id=f"update_{random.randint(1000, 9999)}",
            content_id=content_id,
            version=version,
            action=PublishAction.UPDATE,
            platforms=platforms,
            status=PublicationStatus.PENDING_REVIEW,
            published_by=author_id,
            changelog=changes
        )

        # Simulate updating
        platform_results = {}
        for platform in platforms:
            success = await self._publish_to_platform(platform, content, {})
            platform_results[platform] = success

        record.platform_results = platform_results
        record.success = all(platform_results.values())

        if record.success:
            record.status = PublicationStatus.PUBLISHED

        return record


class VersionManager:
    """
    Manage content versions

    Features:
    - Version tracking
    - Rollback support
    - Change history
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_version(
        self,
        content_id: str,
        content: str,
        change_description: str,
        changed_chapters: List[int],
        author_id: int
    ) -> VersionHistory:
        """Create new version"""
        # Calculate version number
        version = await self._get_next_version(content_id)

        history = VersionHistory(
            history_id=f"ver_{random.randint(1000, 9999)}",
            content_id=content_id,
            version=version,
            change_description=change_description,
            changed_chapters=changed_chapters,
            word_count=len(content.split()),
            changed_by=author_id,
            change_reason=change_description
        )

        return history

    async def _get_next_version(self, content_id: str) -> int:
        """Get next version number"""
        # In production, would query database
        # For now, return random version
        return random.randint(1, 10)

    async def rollback_version(
        self,
        content_id: str,
        target_version: int,
        author_id: int
    ) -> PublicationRecord:
        """Rollback to previous version"""
        record = PublicationRecord(
            record_id=f"rollback_{random.randint(1000, 9999)}",
            content_id=content_id,
            version=target_version,
            action=PublishAction.ROLLBACK,
            platforms=[],  # Rollback affects all platforms
            status=PublicationStatus.PENDING_REVIEW,
            published_by=author_id,
            changelog=f"Rollback to version {target_version}",
            previous_version=target_version
        )

        # Simulate rollback
        record.success = True
        record.status = PublicationStatus.PUBLISHED

        return record

    async def get_version_history(
        self,
        content_id: str,
        limit: int = 10
    ) -> List[VersionHistory]:
        """Get version history for content"""
        # In production, would query database
        # For now, return mock data
        versions = []
        for i in range(min(limit, 5)):
            version = VersionHistory(
                history_id=f"ver_{i}",
                content_id=content_id,
                version=i + 1,
                change_description=f"Changes in version {i + 1}",
                word_count=50000 + i * 1000
            )
            versions.append(version)

        return versions


class PreviewGenerator:
    """
    Generate publication previews

    Features:
    - Preview generation
    - Platform-specific formatting
    - Validation
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def generate_preview(
        self,
        content_id: str,
        version: int,
        content: str,
        platforms: List[str],
        metadata: Dict[str, Any]
    ) -> PublicationPreview:
        """Generate publication preview"""
        preview = PublicationPreview(
            preview_id=f"preview_{random.randint(1000, 9999)}",
            content_id=content_id,
            version=version
        )

        # Generate text preview
        preview.preview_text = content[:500] + "..." if len(content) > 500 else content

        # Generate HTML preview
        preview.preview_html = await self._generate_html_preview(content, metadata)

        # Generate platform-specific previews
        for platform in platforms:
            platform_preview = await self._generate_platform_preview(
                content=content,
                platform=platform,
                metadata=metadata
            )
            preview.platform_previews[platform] = platform_preview

        # Validate content
        validation_errors, validation_warnings = await self._validate_content(
            content=content,
            platforms=platforms
        )

        preview.validation_errors = validation_errors
        preview.validation_warnings = validation_warnings
        preview.is_valid = len(validation_errors) == 0

        # Set expiry
        preview.expires_at = datetime.utcnow() + timedelta(hours=24)

        return preview

    async def _generate_html_preview(
        self,
        content: str,
        metadata: Dict[str, Any]
    ) -> str:
        """Generate HTML preview"""
        title = metadata.get('title', 'Untitled')
        author = metadata.get('author', 'Unknown')

        html = f"""
<!DOCTYPE html>
<html>
<head>
    <title>{title}</title>
    <style>
        body {{ font-family: Georgia, serif; line-height: 1.6; max-width: 800px; margin: 0 auto; padding: 20px; }}
        h1 {{ color: #333; }}
        .meta {{ color: #666; font-style: italic; }}
        .content {{ margin-top: 30px; }}
    </style>
</head>
<body>
    <h1>{title}</h1>
    <div class="meta">By {author}</div>
    <div class="content">
        {content.replace(chr(10), '<p>')}
    </div>
</body>
</html>
        """.strip()

        return html

    async def _generate_platform_preview(
        self,
        content: str,
        platform: str,
        metadata: Dict[str, Any]
    ) -> str:
        """Generate platform-specific preview"""
        # In production, would apply platform-specific formatting
        return f"Preview for {platform}: {content[:100]}..."

    async def _validate_content(
        self,
        content: str,
        platforms: List[str]
    ) -> Tuple[List[str], List[str]]:
        """Validate content for publication"""
        errors = []
        warnings = []

        # Check content length
        if len(content) < 100:
            errors.append("Content too short for publication (minimum 100 characters)")

        if len(content) > 1000000:
            warnings.append("Content very long, may affect load times")

        # Check for required elements
        if not re.search(r'[.!?]', content):
            errors.append("Content lacks proper sentence structure")

        # Check platform-specific requirements
        for platform in platforms:
            if platform == "ebook_store":
                if len(content.split()) < 10000:
                    warnings.append(f"Content may be too short for {platform}")

        return errors, warnings


class ScheduleManager:
    """
    Manage scheduled publications

    Features:
    - Scheduling
    - Timezone support
    - Notification management
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def schedule_publication(
        self,
        content_id: str,
        scheduled_at: datetime,
        platforms: List[str],
        timezone: str = "UTC",
        notify_author: bool = True,
        notify_followers: bool = False,
        author_id: int = 0
    ) -> PublicationSchedule:
        """Schedule publication for future"""
        schedule = PublicationSchedule(
            schedule_id=f"sched_{random.randint(1000, 9999)}",
            content_id=content_id,
            scheduled_at=scheduled_at,
            platforms=platforms,
            timezone=timezone,
            notify_author=notify_author,
            notify_followers=notify_followers,
            created_by=author_id
        )

        return schedule

    async def cancel_schedule(
        self,
        schedule: PublicationSchedule
    ) -> None:
        """Cancel scheduled publication"""
        schedule.is_active = False

    async def update_schedule(
        self,
        schedule: PublicationSchedule,
        new_scheduled_at: datetime
    ) -> None:
        """Update scheduled time"""
        schedule.scheduled_at = new_scheduled_at

    async def get_due_publications(
        self,
        schedules: List[PublicationSchedule]
    ) -> List[PublicationSchedule]:
        """Get publications due for publishing"""
        now = datetime.utcnow()
        due = []

        for schedule in schedules:
            if schedule.is_active and not schedule.is_completed:
                if schedule.scheduled_at <= now:
                    due.append(schedule)

        return due


class PublicationManager:
    """
    Main publication management system

    Features:
    - Publishing
    - Version management
    - Preview generation
    - Scheduling
    """

    def __init__(self, db: AsyncSession):
        self.db = db
        self.publisher = PublicationPublisher(db)
        self.version_manager = VersionManager(db)
        self.preview_generator = PreviewGenerator(db)
        self.schedule_manager = ScheduleManager(db)

    async def publish_content(
        self,
        content_id: str,
        version: int,
        platforms: List[str],
        content: str,
        metadata: Dict[str, Any],
        author_id: int = 0
    ) -> PublicationRecord:
        """Publish content to platforms"""
        return await self.publisher.publish_content(
            content_id=content_id,
            version=version,
            platforms=platforms,
            content=content,
            metadata=metadata,
            author_id=author_id
        )

    async def unpublish_content(
        self,
        content_id: str,
        platforms: List[str],
        reason: str = "",
        author_id: int = 0
    ) -> PublicationRecord:
        """Unpublish content"""
        return await self.publisher.unpublish_content(
            content_id=content_id,
            platforms=platforms,
            reason=reason,
            author_id=author_id
        )

    async def update_published_content(
        self,
        content_id: str,
        version: int,
        platforms: List[str],
        content: str,
        changes: str,
        author_id: int = 0
    ) -> PublicationRecord:
        """Update published content"""
        return await self.publisher.update_content(
            content_id=content_id,
            version=version,
            platforms=platforms,
            content=content,
            changes=changes,
            author_id=author_id
        )

    async def create_version(
        self,
        content_id: str,
        content: str,
        change_description: str,
        changed_chapters: List[int],
        author_id: int
    ) -> VersionHistory:
        """Create new version"""
        return await self.version_manager.create_version(
            content_id=content_id,
            content=content,
            change_description=change_description,
            changed_chapters=changed_chapters,
            author_id=author_id
        )

    async def rollback_to_version(
        self,
        content_id: str,
        target_version: int,
        author_id: int
    ) -> PublicationRecord:
        """Rollback to previous version"""
        return await self.version_manager.rollback_version(
            content_id=content_id,
            target_version=target_version,
            author_id=author_id
        )

    async def get_version_history(
        self,
        content_id: str,
        limit: int = 10
    ) -> List[VersionHistory]:
        """Get version history"""
        return await self.version_manager.get_version_history(
            content_id=content_id,
            limit=limit
        )

    async def generate_preview(
        self,
        content_id: str,
        version: int,
        content: str,
        platforms: List[str],
        metadata: Dict[str, Any]
    ) -> PublicationPreview:
        """Generate publication preview"""
        return await self.preview_generator.generate_preview(
            content_id=content_id,
            version=version,
            content=content,
            platforms=platforms,
            metadata=metadata
        )

    async def schedule_publication(
        self,
        content_id: str,
        scheduled_at: datetime,
        platforms: List[str],
        timezone: str = "UTC",
        notify_author: bool = True,
        notify_followers: bool = False,
        author_id: int = 0
    ) -> PublicationSchedule:
        """Schedule publication"""
        return await self.schedule_manager.schedule_publication(
            content_id=content_id,
            scheduled_at=scheduled_at,
            platforms=platforms,
            timezone=timezone,
            notify_author=notify_author,
            notify_followers=notify_followers,
            author_id=author_id
        )

    async def cancel_scheduled_publication(
        self,
        schedule: PublicationSchedule
    ) -> None:
        """Cancel scheduled publication"""
        await self.schedule_manager.cancel_schedule(schedule)

    async def update_scheduled_publication(
        self,
        schedule: PublicationSchedule,
        new_scheduled_at: datetime
    ) -> None:
        """Update scheduled time"""
        await self.schedule_manager.update_schedule(schedule, new_scheduled_at)

    async def get_due_publications(
        self,
        schedules: List[PublicationSchedule]
    ) -> List[PublicationSchedule]:
        """Get publications due for publishing"""
        return await self.schedule_manager.get_due_publications(schedules)
