"""
Reader Interaction System for AI Novel Platform

This module provides comprehensive reader engagement features including
comments, likes, bookmarks, reading lists, and reading progress tracking.

Key features:
- Comment system with replies and moderation
- Like/unlike novels and chapters
- Bookmark specific passages
- Create and manage reading lists
- Track reading progress
- Reader analytics and insights
- Content reporting and moderation

Round 184: 读者互动系统
"""

from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import logging
import re
import uuid

logger = logging.getLogger(__name__)


class InteractionType(str, Enum):
    """Types of reader interactions"""
    COMMENT = "comment"
    LIKE = "like"
    BOOKMARK = "bookmark"
    READING_LIST = "reading_list"
    READING_PROGRESS = "reading_progress"
    REPORT = "report"
    SHARE = "share"


class CommentStatus(str, Enum):
    """Comment moderation status"""
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    FLAGGED = "flagged"


class ReportReason(str, Enum):
    """Reasons for reporting content"""
    INAPPROPRIATE = "inappropriate"
    SPAM = "spam"
    PLAGIARISM = "plagiarism"
    OFFENSIVE = "offensive"
    MISLEADING = "misleading"
    OTHER = "other"


class BookmarkType(str, Enum):
    """Types of bookmarks"""
    PASSAGE = "passage"  # Bookmark specific text
    CHAPTER = "chapter"  # Bookmark entire chapter
    NOTE = "note"  # Bookmark with personal note


@dataclass
class Comment:
    """User comment on novel/chapter"""
    comment_id: str
    user_id: int
    novel_id: int
    content: str
    chapter_number: Optional[int] = None  # None for novel-level comments
    parent_id: Optional[str] = None  # If reply to another comment
    status: CommentStatus = CommentStatus.PENDING
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: Optional[datetime] = None
    likes_count: int = 0
    flagged_by: Optional[int] = None  # User ID who flagged
    moderation_note: Optional[str] = None


@dataclass
class Like:
    """Like on novel or chapter"""
    like_id: str
    user_id: int
    novel_id: int
    chapter_number: Optional[int] = None  # None for novel-level like

    # Metadata
    created_at: datetime = field(default_factory=datetime.now)


@dataclass
class Bookmark:
    """User bookmark"""
    bookmark_id: str
    user_id: int
    novel_id: int
    chapter_number: int

    # Content
    bookmark_type: BookmarkType
    passage_text: Optional[str] = None  # For passage bookmarks
    passage_start: Optional[int] = None  # Character position
    passage_end: Optional[int] = None
    personal_note: Optional[str] = None

    # Metadata
    created_at: datetime = field(default_factory=datetime.now)


@dataclass
class ReadingList:
    """User's reading list"""
    list_id: str
    user_id: int
    name: str
    description: Optional[str] = None

    # Settings
    is_public: bool = False
    allow_collaborators: bool = False

    # Metadata
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    novel_count: int = 0


@dataclass
class ReadingProgress:
    """User's reading progress for a novel"""
    progress_id: str
    user_id: int
    novel_id: int

    # Progress
    current_chapter: int
    chapters_completed: List[int] = field(default_factory=list)
    total_words_read: int = 0
    last_read_at: Optional[datetime] = None

    # Metadata
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)


@dataclass
class ContentReport:
    """Report submitted for content moderation"""
    report_id: str
    reporter_id: int
    novel_id: int
    reason: ReportReason
    description: str
    chapter_number: Optional[int] = None
    comment_id: Optional[str] = None
    status: str = "pending"  # pending, reviewing, resolved, dismissed
    reviewed_by: Optional[int] = None
    resolution_note: Optional[str] = None
    created_at: datetime = field(default_factory=datetime.now)
    resolved_at: Optional[datetime] = None


@dataclass
class ReaderStats:
    """Reader statistics"""
    user_id: int

    # Engagement metrics
    total_comments: int = 0
    total_likes_given: int = 0
    total_bookmarks: int = 0
    total_reading_lists: int = 0

    # Reading activity
    novels_started: int = 0
    novels_completed: int = 0
    total_words_read: int = 0
    total_reading_time_minutes: int = 0

    # Recent activity
    last_active_at: Optional[datetime] = None


class ReaderInteractionManager:
    """
    Manager for reader interactions

    Handles all reader engagement features including comments,
    likes, bookmarks, reading lists, and progress tracking.
    """

    def __init__(self):
        """Initialize ReaderInteractionManager"""
        # In-memory storage (in production, use database)
        self.comments: Dict[str, Comment] = {}
        self.likes: Dict[str, Like] = {}
        self.bookmarks: Dict[str, Bookmark] = {}
        self.reading_lists: Dict[str, ReadingList] = {}
        self.reading_progress: Dict[str, ReadingProgress] = {}
        self.reports: Dict[str, ContentReport] = {}

        # Indexes
        self.user_comments: Dict[int, List[str]] = {}  # user_id -> [comment_ids]
        self.user_likes: Dict[int, List[str]] = {}  # user_id -> [like_ids]
        self.user_bookmarks: Dict[int, List[str]] = {}  # user_id -> [bookmark_ids]
        self.user_reading_lists: Dict[int, List[str]] = {}  # user_id -> [list_ids]
        self.user_progress: Dict[int, List[str]] = {}  # user_id -> [progress_ids]

        # Novel-level indexes
        self.novel_comments: Dict[int, List[str]] = {}  # novel_id -> [comment_ids]
        self.novel_likes: Dict[int, List[str]] = {}  # novel_id -> [like_ids]

    def create_comment(
        self,
        user_id: int,
        novel_id: int,
        content: str,
        chapter_number: Optional[int] = None,
        parent_id: Optional[str] = None
    ) -> Optional[Comment]:
        """
        Create a new comment

        Args:
            user_id: User ID
            novel_id: Novel ID
            content: Comment content
            chapter_number: Optional chapter number
            parent_id: Optional parent comment ID (for replies)

        Returns:
            Comment if created, None if validation fails
        """
        # Validate content
        if not self._validate_comment_content(content):
            return None

        comment_id = f"comment_{datetime.now().strftime('%Y%m%d%H%M%S%f')}_{user_id}"

        comment = Comment(
            comment_id=comment_id,
            user_id=user_id,
            novel_id=novel_id,
            chapter_number=chapter_number,
            content=content,
            parent_id=parent_id,
            status=CommentStatus.PENDING
        )

        self.comments[comment_id] = comment
        self._add_to_index(self.user_comments, user_id, comment_id)
        self._add_to_index(self.novel_comments, novel_id, comment_id)

        logger.info(f"Created comment {comment_id} by user {user_id} on novel {novel_id}")
        return comment

    def _validate_comment_content(self, content: str) -> bool:
        """Validate comment content"""
        if not content or not content.strip():
            return False

        # Check length
        if len(content) > 5000:  # Max 5000 characters
            return False

        # Check for spam patterns
        spam_patterns = [r'http[s]?://', r'www\.', r'\.com', r'买.*?加', r'微信']
        for pattern in spam_patterns:
            if re.search(pattern, content):
                return False

        return True

    def get_comments(
        self,
        novel_id: int,
        chapter_number: Optional[int] = None,
        status: CommentStatus = CommentStatus.APPROVED,
        limit: int = 50
    ) -> List[Comment]:
        """
        Get comments for a novel/chapter

        Args:
            novel_id: Novel ID
            chapter_number: Optional chapter number
            status: Comment status filter
            limit: Maximum number of comments

        Returns:
            List of comments
        """
        comment_ids = self.novel_comments.get(novel_id, [])

        comments = []
        for cid in comment_ids:
            comment = self.comments.get(cid)
            if comment and comment.status == status:
                # Filter by chapter if specified
                if chapter_number is None or comment.chapter_number == chapter_number:
                    comments.append(comment)

        # Sort by created_at (newest first)
        comments.sort(key=lambda c: c.created_at, reverse=True)

        return comments[:limit]

    def like_novel_or_chapter(
        self,
        user_id: int,
        novel_id: int,
        chapter_number: Optional[int] = None
    ) -> Optional[Like]:
        """
        Like a novel or chapter

        Args:
            user_id: User ID
            novel_id: Novel ID
            chapter_number: Optional chapter number

        Returns:
            Like if created, None if already liked
        """
        # Check if already liked
        existing_likes = self.user_likes.get(user_id, [])
        for like_id in existing_likes:
            like = self.likes.get(like_id)
            if like and like.novel_id == novel_id and like.chapter_number == chapter_number:
                return None  # Already liked

        like_id = f"like_{datetime.now().strftime('%Y%m%d%H%M%S%f')}_{user_id}"

        like = Like(
            like_id=like_id,
            user_id=user_id,
            novel_id=novel_id,
            chapter_number=chapter_number
        )

        self.likes[like_id] = like
        self._add_to_index(self.user_likes, user_id, like_id)
        self._add_to_index(self.novel_likes, novel_id, like_id)

        logger.info(f"User {user_id} liked novel {novel_id}")
        return like

    def unlike_novel_or_chapter(
        self,
        user_id: int,
        novel_id: int,
        chapter_number: Optional[int] = None
    ) -> bool:
        """
        Unlike a novel or chapter

        Args:
            user_id: User ID
            novel_id: Novel ID
            chapter_number: Optional chapter number

        Returns:
            True if unliked, False if not found
        """
        existing_likes = self.user_likes.get(user_id, [])

        for like_id in existing_likes:
            like = self.likes.get(like_id)
            if like and like.novel_id == novel_id and like.chapter_number == chapter_number:
                # Remove like
                del self.likes[like_id]
                self.user_likes[user_id].remove(like_id)

                # Remove from novel index
                novel_likes = self.novel_likes.get(novel_id, [])
                if like_id in novel_likes:
                    novel_likes.remove(like_id)

                logger.info(f"User {user_id} unliked novel {novel_id}")
                return True

        return False

    def get_like_count(
        self,
        novel_id: int,
        chapter_number: Optional[int] = None
    ) -> int:
        """
        Get like count for novel/chapter

        Args:
            novel_id: Novel ID
            chapter_number: Optional chapter number

        Returns:
            Number of likes
        """
        like_ids = self.novel_likes.get(novel_id, [])

        count = 0
        for like_id in like_ids:
            like = self.likes.get(like_id)
            if like and like.chapter_number == chapter_number:
                count += 1

        return count

    def create_bookmark(
        self,
        user_id: int,
        novel_id: int,
        chapter_number: int,
        bookmark_type: BookmarkType,
        passage_text: Optional[str] = None,
        passage_start: Optional[int] = None,
        passage_end: Optional[int] = None,
        personal_note: Optional[str] = None
    ) -> Bookmark:
        """
        Create a bookmark

        Args:
            user_id: User ID
            novel_id: Novel ID
            chapter_number: Chapter number
            bookmark_type: Type of bookmark
            passage_text: Optional passage text
            passage_start: Optional start position
            passage_end: Optional end position
            personal_note: Optional personal note

        Returns:
            Bookmark
        """
        bookmark_id = f"bookmark_{datetime.now().strftime('%Y%m%d%H%M%S%f')}_{user_id}"

        bookmark = Bookmark(
            bookmark_id=bookmark_id,
            user_id=user_id,
            novel_id=novel_id,
            chapter_number=chapter_number,
            bookmark_type=bookmark_type,
            passage_text=passage_text,
            passage_start=passage_start,
            passage_end=passage_end,
            personal_note=personal_note
        )

        self.bookmarks[bookmark_id] = bookmark
        self._add_to_index(self.user_bookmarks, user_id, bookmark_id)

        logger.info(f"Created bookmark {bookmark_id} for user {user_id}")
        return bookmark

    def get_user_bookmarks(
        self,
        user_id: int,
        novel_id: Optional[int] = None
    ) -> List[Bookmark]:
        """
        Get user's bookmarks

        Args:
            user_id: User ID
            novel_id: Optional novel ID filter

        Returns:
            List of bookmarks
        """
        bookmark_ids = self.user_bookmarks.get(user_id, [])

        bookmarks = []
        for bid in bookmark_ids:
            bookmark = self.bookmarks.get(bid)
            if bookmark:
                if novel_id is None or bookmark.novel_id == novel_id:
                    bookmarks.append(bookmark)

        # Sort by created_at (newest first)
        bookmarks.sort(key=lambda b: b.created_at, reverse=True)

        return bookmarks

    def create_reading_list(
        self,
        user_id: int,
        name: str,
        description: Optional[str] = None,
        is_public: bool = False
    ) -> ReadingList:
        """
        Create a reading list

        Args:
            user_id: User ID
            name: List name
            description: Optional description
            is_public: Whether list is public

        Returns:
            ReadingList
        """
        list_id = f"list_{datetime.now().strftime('%Y%m%d%H%M%S%f')}_{user_id}"

        reading_list = ReadingList(
            list_id=list_id,
            user_id=user_id,
            name=name,
            description=description,
            is_public=is_public
        )

        self.reading_lists[list_id] = reading_list
        self._add_to_index(self.user_reading_lists, user_id, list_id)

        logger.info(f"Created reading list {list_id} for user {user_id}")
        return reading_list

    def get_user_reading_lists(self, user_id: int) -> List[ReadingList]:
        """
        Get user's reading lists

        Args:
            user_id: User ID

        Returns:
            List of reading lists
        """
        list_ids = self.user_reading_lists.get(user_id, [])

        lists = []
        for lid in list_ids:
            reading_list = self.reading_lists.get(lid)
            if reading_list:
                lists.append(reading_list)

        # Sort by updated_at (newest first)
        lists.sort(key=lambda l: l.updated_at, reverse=True)

        return lists

    def update_reading_progress(
        self,
        user_id: int,
        novel_id: int,
        current_chapter: int,
        words_read: int = 0
    ) -> ReadingProgress:
        """
        Update reading progress for a novel

        Args:
            user_id: User ID
            novel_id: Novel ID
            current_chapter: Current chapter number
            words_read: Words read in this session

        Returns:
            Updated ReadingProgress
        """
        # Check if progress exists
        progress_ids = self.user_progress.get(user_id, [])

        progress = None
        for pid in progress_ids:
            p = self.reading_progress.get(pid)
            if p and p.novel_id == novel_id:
                progress = p
                break

        if progress:
            # Update existing progress
            progress.current_chapter = max(progress.current_chapter, current_chapter)

            if current_chapter not in progress.chapters_completed:
                progress.chapters_completed.append(current_chapter)

            progress.total_words_read += words_read
            progress.last_read_at = datetime.now()
            progress.updated_at = datetime.now()
        else:
            # Create new progress
            progress_id = f"progress_{user_id}_{novel_id}"

            progress = ReadingProgress(
                progress_id=progress_id,
                user_id=user_id,
                novel_id=novel_id,
                current_chapter=current_chapter,
                chapters_completed=[current_chapter],
                total_words_read=words_read,
                last_read_at=datetime.now()
            )

            self.reading_progress[progress_id] = progress
            self._add_to_index(self.user_progress, user_id, progress_id)

        logger.info(f"Updated reading progress for user {user_id}, novel {novel_id}, chapter {current_chapter}")
        return progress

    def get_reading_progress(
        self,
        user_id: int,
        novel_id: int
    ) -> Optional[ReadingProgress]:
        """
        Get reading progress for a novel

        Args:
            user_id: User ID
            novel_id: Novel ID

        Returns:
            ReadingProgress or None
        """
        progress_ids = self.user_progress.get(user_id, [])

        for pid in progress_ids:
            progress = self.reading_progress.get(pid)
            if progress and progress.novel_id == novel_id:
                return progress

        return None

    def report_content(
        self,
        reporter_id: int,
        novel_id: int,
        reason: ReportReason,
        description: str,
        chapter_number: Optional[int] = None,
        comment_id: Optional[str] = None
    ) -> ContentReport:
        """
        Report content for moderation

        Args:
            reporter_id: Reporter user ID
            novel_id: Novel ID
            reason: Report reason
            description: Report description
            chapter_number: Optional chapter number
            comment_id: Optional comment ID

        Returns:
            ContentReport
        """
        report_id = f"report_{datetime.now().strftime('%Y%m%d%H%M%S%f')}_{reporter_id}"

        report = ContentReport(
            report_id=report_id,
            reporter_id=reporter_id,
            novel_id=novel_id,
            chapter_number=chapter_number,
            comment_id=comment_id,
            reason=reason,
            description=description
        )

        self.reports[report_id] = report

        logger.info(f"Created report {report_id} for novel {novel_id}")
        return report

    def get_reader_stats(self, user_id: int) -> ReaderStats:
        """
        Get reader statistics for a user

        Args:
            user_id: User ID

        Returns:
            ReaderStats
        """
        stats = ReaderStats(user_id=user_id)

        # Count comments
        stats.total_comments = len(self.user_comments.get(user_id, []))

        # Count likes
        stats.total_likes_given = len(self.user_likes.get(user_id, []))

        # Count bookmarks
        stats.total_bookmarks = len(self.user_bookmarks.get(user_id, []))

        # Count reading lists
        stats.total_reading_lists = len(self.user_reading_lists.get(user_id, []))

        # Count reading progress
        progress_ids = self.user_progress.get(user_id, [])
        stats.novels_started = len(progress_ids)

        total_words = 0
        for pid in progress_ids:
            progress = self.reading_progress.get(pid)
            if progress:
                total_words += progress.total_words_read
                if progress.last_read_at:
                    if stats.last_active_at is None or progress.last_read_at > stats.last_active_at:
                        stats.last_active_at = progress.last_read_at

        stats.total_words_read = total_words

        return stats

    def _add_to_index(self, index: Dict[int, List[str]], key: int, value: str) -> None:
        """Add value to index"""
        if key not in index:
            index[key] = []
        index[key].append(value)
