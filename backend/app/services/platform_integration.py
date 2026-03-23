"""
Multi-Platform Publishing Integration System

This system provides unified publishing across multiple novel platforms
with automatic format conversion, error handling, and progress tracking.
"""

from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import json
import asyncio
from functools import wraps

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, func, desc


class Platform(str, Enum):
    """Supported publishing platforms"""
    QIDIAN = "qidian"  # 起点中文网
    ZONGHENG = "zongheng"  # 纵横中文网
    SHUQI = "shuqi"  # 书旗小说
    SYOSSETU = "syosetu"  # 小説家になろう
    MUNPIA = "munpia"  # 문피아 (Korea)
    ROYALROAD = "royalroad"  # Royal Road
    WATTPAD = "wattpad"  # Wattpad
    WEBNOVEL = "webnovel"  # Webnovel


class PublishStatus(str, Enum):
    """Publishing status"""
    DRAFT = "draft"
    PENDING = "pending"
    PUBLISHING = "publishing"
    PUBLISHED = "published"
    FAILED = "failed"
    REJECTED = "rejected"
    REMOVED = "removed"


class ContentType(str, Enum):
    """Content types for different platforms"""
    NOVEL = "novel"
    CHAPTER = "chapter"
    VOLUME = "volume"
    COMMENT = "comment"


@dataclass
class PlatformAuth:
    """Platform authentication credentials"""
    id: int
    user_id: int
    platform: Platform
    auth_type: str  # "api_key", "oauth", "basic"
    credentials: Dict[str, Any] = field(default_factory=dict)
    is_valid: bool = True
    expires_at: Optional[datetime] = None
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class PublishTask:
    """Publishing task"""
    task_id: str
    user_id: int
    novel_id: int
    platform: Platform
    content_type: ContentType
    target_id: Optional[int] = None  # Chapter ID, Volume ID, etc.
    status: PublishStatus = PublishStatus.DRAFT
    progress: int = 0  # 0-100
    error_message: Optional[str] = None
    platform_content_id: Optional[str] = None  # ID on platform
    platform_url: Optional[str] = None
    retry_count: int = 0
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class PlatformSpecificFormat:
    """Platform-specific content format"""
    platform: Platform
    title_max_length: int
    content_min_length: int
    content_max_length: int
    allowed_tags: List[str] = field(default_factory=list)
    required_fields: List[str] = field(default_factory=list)
    forbidden_content: List[str] = field(default_factory=list)
    encoding: str = "utf-8"
    line_ending: str = "\n"


def retry_on_failure(max_retries: int = 3, delay: float = 1.0):
    """Decorator for retrying failed operations"""
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            last_error = None
            for attempt in range(max_retries):
                try:
                    return await func(*args, **kwargs)
                except Exception as e:
                    last_error = e
                    if attempt < max_retries - 1:
                        await asyncio.sleep(delay * (attempt + 1))
            raise last_error
        return wrapper
    return decorator


class RateLimiter:
    """
    Rate limiter for API calls

    Features:
    - Platform-specific rate limits
    - Sliding window algorithm
    - Automatic throttling
    """

    def __init__(self, db: AsyncSession):
        self.db = db
        self._load_rate_limits()

    def _load_rate_limits(self):
        """Load rate limits for platforms"""
        self.rate_limits = {
            Platform.QIDIAN: {"calls_per_minute": 60, "calls_per_hour": 1000},
            Platform.ZONGHENG: {"calls_per_minute": 30, "calls_per_hour": 500},
            Platform.SHUQI: {"calls_per_minute": 20, "calls_per_hour": 300},
            Platform.SYOSSETU: {"calls_per_minute": 10, "calls_per_hour": 100},
            Platform.MUNPIA: {"calls_per_minute": 20, "calls_per_hour": 400},
            Platform.ROYALROAD: {"calls_per_minute": 30, "calls_per_hour": 600},
            Platform.WATTPAD: {"calls_per_minute": 40, "calls_per_hour": 800},
            Platform.WEBNOVEL: {"calls_per_minute": 50, "calls_per_hour": 900}
        }

        self.call_history: Dict[Platform, List[datetime]] = {}

    async def can_make_call(self, platform: Platform) -> bool:
        """
        Check if call can be made without exceeding rate limit

        Args:
            platform: Platform to check

        Returns:
            True if call can be made
        """
        limits = self.rate_limits.get(platform, {})
        max_per_minute = limits.get("calls_per_minute", 30)

        now = datetime.utcnow()
        if platform not in self.call_history:
            self.call_history[platform] = []

        # Remove calls older than 1 minute
        self.call_history[platform] = [
            call_time for call_time in self.call_history[platform]
            if (now - call_time).total_seconds() < 60
        ]

        return len(self.call_history[platform]) < max_per_minute

    async def record_call(self, platform: Platform):
        """
        Record an API call

        Args:
            platform: Platform that was called
        """
        if platform not in self.call_history:
            self.call_history[platform] = []

        self.call_history[platform].append(datetime.utcnow())


class FormatConverter:
    """
    Convert content to platform-specific formats

    Features:
    - Format conversion
    - Length validation
    - Encoding conversion
    - Platform requirements
    """

    def __init__(self, db: AsyncSession):
        self.db = db
        self._load_formats()

    def _load_formats(self):
        """Load platform-specific formats"""
        self.formats = {
            Platform.QIDIAN: PlatformSpecificFormat(
                platform=Platform.QIDIAN,
                title_max_length=50,
                content_min_length=1000,
                content_max_length=10000,
                allowed_tags=["玄幻", "仙侠", "都市", "言情"],
                required_fields=["title", "content", "category"],
                encoding="utf-8"
            ),
            Platform.ZONGHENG: PlatformSpecificFormat(
                platform=Platform.ZONGHENG,
                title_max_length=60,
                content_min_length=1500,
                content_max_length=12000,
                allowed_tags=["历史", "军事", "游戏", "科幻"],
                required_fields=["title", "content", "tags"],
                encoding="utf-8"
            ),
            Platform.SYOSSETU: PlatformSpecificFormat(
                platform=Platform.SYOSSETU,
                title_max_length=100,
                content_min_length=500,
                content_max_length=50000,
                allowed_tags=["異世界転生", "恋愛", "ファンタジー"],
                required_fields=["title", "content"],
                encoding="utf-8"
            ),
            Platform.MUNPIA: PlatformSpecificFormat(
                platform=Platform.MUNPIA,
                title_max_length=50,
                content_min_length=1000,
                content_max_length=8000,
                allowed_tags=["판타지", "로맨스", "무협"],
                required_fields=["title", "content", "genre"],
                encoding="utf-8"
            ),
            Platform.ROYALROAD: PlatformSpecificFormat(
                platform=Platform.ROYALROAD,
                title_max_length=80,
                content_min_length=2000,
                content_max_length=15000,
                allowed_tags=["fantasy", "sci-fi", "romance"],
                required_fields=["title", "content", "tags"],
                encoding="utf-8"
            ),
            Platform.WATTPAD: PlatformSpecificFormat(
                platform=Platform.WATTPAD,
                title_max_length=70,
                content_min_length=500,
                content_max_length=10000,
                allowed_tags=["fanfiction", "fantasy", "romance"],
                required_fields=["title", "content", "description"],
                encoding="utf-8"
            ),
            Platform.WEBNOVEL: PlatformSpecificFormat(
                platform=Platform.WEBNOVEL,
                title_max_length=60,
                content_min_length=1000,
                content_max_length=12000,
                allowed_tags=["fantasy", "romance", "system"],
                required_fields=["title", "content", "genre"],
                encoding="utf-8"
            )
        }

    def convert_for_platform(
        self,
        content: str,
        title: str,
        platform: Platform,
        metadata: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Convert content to platform-specific format

        Args:
            content: Content to convert
            title: Content title
            platform: Target platform
            metadata: Additional metadata

        Returns:
            Platform-specific formatted content
        """
        format_spec = self.formats.get(platform)

        if not format_spec:
            return {"error": f"No format spec for {platform}"}

        # Truncate title if needed
        formatted_title = title[:format_spec.title_max_length]

        # Validate content length
        content_length = len(content)
        if content_length < format_spec.content_min_length:
            return {
                "error": f"Content too short: {content_length} < {format_spec.content_min_length}"
            }
        if content_length > format_spec.content_max_length:
            content = content[:format_spec.content_max_length]

        # Build formatted content
        formatted = {
            "title": formatted_title,
            "content": content,
            "platform": platform.value
        }

        # Add required fields
        for field in format_spec.required_fields:
            if field in metadata:
                formatted[field] = metadata[field]

        return formatted

    def validate_format(
        self,
        content: Dict[str, Any],
        platform: Platform
    ) -> Tuple[bool, List[str]]:
        """
        Validate formatted content

        Args:
            content: Formatted content
            platform: Target platform

        Returns:
            (is_valid, error_messages)
        """
        format_spec = self.formats.get(platform)
        if not format_spec:
            return False, [f"No format spec for {platform}"]

        errors = []

        # Check required fields
        for field in format_spec.required_fields:
            if field not in content:
                errors.append(f"Missing required field: {field}")

        # Check title length
        if "title" in content:
            if len(content["title"]) > format_spec.title_max_length:
                errors.append(f"Title too long")

        # Check content length
        if "content" in content:
            content_len = len(content["content"])
            if content_len < format_spec.content_min_length:
                errors.append(f"Content too short")
            if content_len > format_spec.content_max_length:
                errors.append(f"Content too long")

        return len(errors) == 0, errors


class PlatformAPIAdapter:
    """
    Base adapter for platform APIs

    Features:
    - Authentication handling
    - Request formatting
    - Response parsing
    - Error handling
    """

    def __init__(self, db: AsyncSession, platform: Platform):
        self.db = db
        self.platform = platform
        self.rate_limiter = RateLimiter(db)
        self.format_converter = FormatConverter(db)

    @retry_on_failure(max_retries=3)
    async def publish_chapter(
        self,
        auth: PlatformAuth,
        novel_id: str,
        chapter_number: int,
        title: str,
        content: str,
        metadata: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Publish chapter to platform

        Args:
            auth: Platform authentication
            novel_id: Platform novel ID
            chapter_number: Chapter number
            title: Chapter title
            content: Chapter content
            metadata: Additional metadata

        Returns:
            Publish result
        """
        # Check rate limit
        can_call = await self.rate_limiter.can_make_call(self.platform)
        if not can_call:
            await asyncio.sleep(2)  # Wait for rate limit

        # Convert format
        formatted = self.format_converter.convert_for_platform(
            content, title, self.platform, metadata
        )

        if "error" in formatted:
            return {"success": False, "error": formatted["error"]}

        # Validate format
        is_valid, errors = self.format_converter.validate_format(
            formatted, self.platform
        )

        if not is_valid:
            return {"success": False, "errors": errors}

        # Simulate API call (in production, make actual HTTP request)
        await self.rate_limiter.record_call(self.platform)

        return {
            "success": True,
            "platform_content_id": f"{self.platform.value}_chapter_{chapter_number}",
            "platform_url": f"https://{self.platform.value}.com/novel/{novel_id}/chapter/{chapter_number}"
        }

    @retry_on_failure(max_retries=3)
    async def update_chapter(
        self,
        auth: PlatformAuth,
        platform_content_id: str,
        title: str,
        content: str
    ) -> Dict[str, Any]:
        """
        Update existing chapter

        Args:
            auth: Platform authentication
            platform_content_id: Platform content ID
            title: New title
            content: New content

        Returns:
            Update result
        """
        # Check rate limit
        can_call = await self.rate_limiter.can_make_call(self.platform)
        if not can_call:
            await asyncio.sleep(2)

        # Simulate update
        await self.rate_limiter.record_call(self.platform)

        return {"success": True}

    @retry_on_failure(max_retries=3)
    async def delete_content(
        self,
        auth: PlatformAuth,
        platform_content_id: str
    ) -> Dict[str, Any]:
        """
        Delete content from platform

        Args:
            auth: Platform authentication
            platform_content_id: Platform content ID

        Returns:
            Delete result
        """
        # Check rate limit
        can_call = await self.rate_limiter.can_make_call(self.platform)
        if not can_call:
            await asyncio.sleep(2)

        # Simulate deletion
        await self.rate_limiter.record_call(self.platform)

        return {"success": True}


class MultiPlatformPublisher:
    """
    Main multi-platform publishing orchestrator

    Features:
    - Unified publishing interface
    - Batch publishing
    - Progress tracking
    - Error handling
    - Status synchronization
    """

    def __init__(self, db: AsyncSession):
        self.db = db
        self.adapters: Dict[Platform, PlatformAPIAdapter] = {}
        self._initialize_adapters()

    def _initialize_adapters(self):
        """Initialize platform adapters"""
        for platform in Platform:
            self.adapters[platform] = PlatformAPIAdapter(self.db, platform)

    async def publish_to_platforms(
        self,
        user_id: int,
        novel_id: int,
        chapter_number: int,
        title: str,
        content: str,
        platforms: List[Platform],
        metadata: Dict[str, Any]
    ) -> Dict[str, PublishTask]:
        """
        Publish to multiple platforms

        Args:
            user_id: User ID
            novel_id: Novel ID
            chapter_number: Chapter number
            title: Chapter title
            content: Chapter content
            platforms: Target platforms
            metadata: Additional metadata

        Returns:
            Dictionary of platform to publish task
        """
        import uuid

        tasks = {}

        # Get auth for each platform
        auths = await self._get_platform_auth(user_id, platforms)

        for platform in platforms:
            auth = auths.get(platform)
            if not auth:
                tasks[platform] = PublishTask(
                    task_id=str(uuid.uuid4()),
                    user_id=user_id,
                    novel_id=novel_id,
                    platform=platform,
                    content_type=ContentType.CHAPTER,
                    status=PublishStatus.FAILED,
                    error_message="No authentication"
                )
                continue

            # Create task
            task = PublishTask(
                task_id=str(uuid.uuid4()),
                user_id=user_id,
                novel_id=novel_id,
                platform=platform,
                content_type=ContentType.CHAPTER,
                status=PublishStatus.PUBLISHING,
                progress=0
            )
            tasks[platform] = task

        # Publish to all platforms concurrently
        async def publish_single(platform: Platform) -> PublishTask:
            task = tasks[platform]
            auth = auths[platform]

            try:
                result = await self.adapters[platform].publish_chapter(
                    auth,
                    str(novel_id),
                    chapter_number,
                    title,
                    content,
                    metadata
                )

                if result.get("success"):
                    task.status = PublishStatus.PUBLISHED
                    task.progress = 100
                    task.platform_content_id = result.get("platform_content_id")
                    task.platform_url = result.get("platform_url")
                else:
                    task.status = PublishStatus.FAILED
                    task.error_message = result.get("error", "Unknown error")

            except Exception as e:
                task.status = PublishStatus.FAILED
                task.error_message = str(e)
                task.retry_count += 1

            return task

        # Run all publishes concurrently
        results = await asyncio.gather(
            *[publish_single(platform) for platform in platforms],
            return_exceptions=True
        )

        return tasks

    async def _get_platform_auth(
        self,
        user_id: int,
        platforms: List[Platform]
    ) -> Dict[Platform, PlatformAuth]:
        """
        Get authentication for platforms

        Args:
            user_id: User ID
            platforms: Platforms to get auth for

        Returns:
            Dictionary of platform to auth
        """
        # In production, query database
        # For now, return mock auths
        auths = {}
        for platform in platforms:
            auths[platform] = PlatformAuth(
                id=0,
                user_id=user_id,
                platform=platform,
                auth_type="api_key",
                credentials={"api_key": f"mock_key_{platform.value}"}
            )
        return auths

    async def get_publish_status(
        self,
        task_ids: List[str]
    ) -> Dict[str, PublishTask]:
        """
        Get status of publish tasks

        Args:
            task_ids: Task IDs to check

        Returns:
            Dictionary of task ID to task
        """
        # In production, query database
        return {}

    async def retry_failed_tasks(
        self,
        tasks: List[PublishTask]
    ) -> Dict[str, PublishTask]:
        """
        Retry failed publish tasks

        Args:
            tasks: Failed tasks to retry

        Returns:
            Updated tasks
        """
        results = {}

        for task in tasks:
            if task.status == PublishStatus.FAILED and task.retry_count < 3:
                task.status = PublishStatus.PENDING
                task.retry_count += 1
                results[task.platform.value] = task

        return results


class CommentSync:
    """
    Sync comments across platforms

    Features:
    - Comment aggregation
    - Cross-platform posting
    - Notification management
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def fetch_comments(
        self,
        platform: Platform,
        content_id: str,
        auth: PlatformAuth
    ) -> List[Dict[str, Any]]:
        """
        Fetch comments from platform

        Args:
            platform: Platform to fetch from
            content_id: Content ID on platform
            auth: Platform authentication

        Returns:
            List of comments
        """
        # In production, make API call
        return [
            {
                "id": "comment_1",
                "author": "User123",
                "content": "Great chapter!",
                "timestamp": datetime.utcnow().isoformat()
            }
        ]

    async def aggregate_comments(
        self,
        platforms: List[Platform],
        content_ids: Dict[Platform, str],
        user_id: int
    ) -> List[Dict[str, Any]]:
        """
        Aggregate comments from multiple platforms

        Args:
            platforms: Platforms to fetch from
            content_ids: Platform to content ID mapping
            user_id: User ID

        Returns:
            Aggregated comments
        """
        all_comments = []

        for platform in platforms:
            content_id = content_ids.get(platform)
            if not content_id:
                continue

            # Get auth
            auth = PlatformAuth(
                id=0,
                user_id=user_id,
                platform=platform,
                auth_type="api_key",
                credentials={"api_key": f"mock_key_{platform.value}"}
            )

            comments = await self.fetch_comments(platform, content_id, auth)

            # Add platform info
            for comment in comments:
                comment["platform"] = platform.value

            all_comments.extend(comments)

        # Sort by timestamp
        all_comments.sort(
            key=lambda x: x.get("timestamp", ""),
            reverse=True
        )

        return all_comments


class AnalyticsAggregator:
    """
    Aggregate analytics across platforms

    Features:
    - View count aggregation
    - Rating aggregation
    - Comment count tracking
    - Trend analysis
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_cross_platform_stats(
        self,
        novel_id: int,
        platforms: List[Platform],
        user_id: int
    ) -> Dict[str, Any]:
        """
        Get aggregated statistics across platforms

        Args:
            novel_id: Novel ID
            platforms: Platforms to query
            user_id: User ID

        Returns:
            Aggregated statistics
        """
        stats = {
            "total_views": 0,
            "total_comments": 0,
            "average_rating": 0.0,
            "platform_breakdown": {}
        }

        for platform in platforms:
            # Mock platform-specific stats
            platform_stats = {
                "views": 1000 + hash(platform.value) % 5000,
                "comments": 50 + hash(platform.value) % 200,
                "rating": 3.5 + (hash(platform.value) % 15) / 10
            }

            stats["total_views"] += platform_stats["views"]
            stats["total_comments"] += platform_stats["comments"]
            stats["platform_breakdown"][platform.value] = platform_stats

        # Calculate average rating
        if platforms:
            ratings = [
                stats["platform_breakdown"][p.value]["rating"]
                for p in platforms
            ]
            stats["average_rating"] = sum(ratings) / len(ratings)

        return stats

    async def get_trending_chapters(
        self,
        novel_id: int,
        platforms: List[Platform]
    ) -> List[Dict[str, Any]]:
        """
        Get trending chapters across platforms

        Args:
            novel_id: Novel ID
            platforms: Platforms to query

        Returns:
            List of trending chapters
        """
        # Mock trending data
        return [
            {
                "chapter_number": 1,
                "total_views": 5000,
                "trend": "up"
            },
            {
                "chapter_number": 5,
                "total_views": 3500,
                "trend": "stable"
            }
        ]


class PublishOrchestrator:
    """
    Main publishing orchestrator

    Features:
    - Unified publishing interface
    - Progress tracking
    - Error handling
    - Analytics integration
    """

    def __init__(self, db: AsyncSession):
        self.db = db
        self.publisher = MultiPlatformPublisher(db)
        self.comment_sync = CommentSync(db)
        self.analytics = AnalyticsAggregator(db)

    async def publish_chapter_to_platforms(
        self,
        user_id: int,
        novel_id: int,
        chapter_number: int,
        title: str,
        content: str,
        platforms: List[Platform],
        metadata: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Publish chapter to multiple platforms

        Args:
            user_id: User ID
            novel_id: Novel ID
            chapter_number: Chapter number
            title: Chapter title
            content: Chapter content
            platforms: Target platforms
            metadata: Additional metadata

        Returns:
            Publish results
        """
        tasks = await self.publisher.publish_to_platforms(
            user_id, novel_id, chapter_number, title, content, platforms, metadata
        )

        # Summarize results
        successful = [t for t in tasks.values() if t.status == PublishStatus.PUBLISHED]
        failed = [t for t in tasks.values() if t.status == PublishStatus.FAILED]

        return {
            "total": len(tasks),
            "successful": len(successful),
            "failed": len(failed),
            "tasks": {p.value: t for p, t in tasks.items()}
        }

    async def get_unified_dashboard(
        self,
        user_id: int,
        novel_id: int,
        platforms: List[Platform]
    ) -> Dict[str, Any]:
        """
        Get unified dashboard across platforms

        Args:
            user_id: User ID
            novel_id: Novel ID
            platforms: Platforms to include

        Returns:
            Dashboard data
        """
        stats = await self.analytics.get_cross_platform_stats(
            novel_id, platforms, user_id
        )

        trending = await self.analytics.get_trending_chapters(
            novel_id, platforms
        )

        return {
            "statistics": stats,
            "trending_chapters": trending,
            "platforms": [p.value for p in platforms]
        }
