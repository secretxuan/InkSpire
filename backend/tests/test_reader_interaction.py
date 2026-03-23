"""
Tests for Reader Interaction System

Round 184: 读者互动系统
"""

import pytest
from datetime import datetime
from app.services.reader_interaction import (
    ReaderInteractionManager,
    InteractionType,
    CommentStatus,
    ReportReason,
    BookmarkType,
    Comment,
    Like,
    Bookmark,
    ReadingList,
    ReadingProgress,
    ContentReport,
    ReaderStats
)


class TestEnums:
    """Test enums"""

    def test_interaction_type(self):
        """Test InteractionType enum"""
        assert InteractionType.COMMENT == "comment"
        assert InteractionType.LIKE == "like"
        assert InteractionType.BOOKMARK == "bookmark"
        assert InteractionType.READING_LIST == "reading_list"

    def test_comment_status(self):
        """Test CommentStatus enum"""
        assert CommentStatus.PENDING == "pending"
        assert CommentStatus.APPROVED == "approved"
        assert CommentStatus.REJECTED == "rejected"
        assert CommentStatus.FLAGGED == "flagged"

    def test_report_reason(self):
        """Test ReportReason enum"""
        assert ReportReason.INAPPROPRIATE == "inappropriate"
        assert ReportReason.SPAM == "spam"
        assert ReportReason.PLAGIARISM == "plagiarism"

    def test_bookmark_type(self):
        """Test BookmarkType enum"""
        assert BookmarkType.PASSAGE == "passage"
        assert BookmarkType.CHAPTER == "chapter"
        assert BookmarkType.NOTE == "note"


class TestDataclasses:
    """Test dataclasses"""

    def test_comment(self):
        """Test Comment dataclass"""
        comment = Comment(
            comment_id="test_comment",
            user_id=1,
            novel_id=5,
            content="Test comment"
        )

        assert comment.comment_id == "test_comment"
        assert comment.user_id == 1
        assert comment.status == CommentStatus.PENDING

    def test_like(self):
        """Test Like dataclass"""
        like = Like(
            like_id="test_like",
            user_id=1,
            novel_id=5
        )

        assert like.like_id == "test_like"
        assert like.chapter_number is None

    def test_bookmark(self):
        """Test Bookmark dataclass"""
        bookmark = Bookmark(
            bookmark_id="test_bookmark",
            user_id=1,
            novel_id=5,
            chapter_number=3,
            bookmark_type=BookmarkType.PASSAGE
        )

        assert bookmark.bookmark_id == "test_bookmark"
        assert bookmark.bookmark_type == BookmarkType.PASSAGE

    def test_reading_list(self):
        """Test ReadingList dataclass"""
        reading_list = ReadingList(
            list_id="test_list",
            user_id=1,
            name="My Reading List"
        )

        assert reading_list.list_id == "test_list"
        assert reading_list.is_public is False

    def test_reading_progress(self):
        """Test ReadingProgress dataclass"""
        progress = ReadingProgress(
            progress_id="test_progress",
            user_id=1,
            novel_id=5,
            current_chapter=3
        )

        assert progress.progress_id == "test_progress"
        assert progress.current_chapter == 3
        assert len(progress.chapters_completed) == 0

    def test_content_report(self):
        """Test ContentReport dataclass"""
        report = ContentReport(
            report_id="test_report",
            reporter_id=1,
            novel_id=5,
            reason=ReportReason.SPAM,
            description="Spam content"
        )

        assert report.report_id == "test_report"
        assert report.status == "pending"

    def test_reader_stats(self):
        """Test ReaderStats dataclass"""
        stats = ReaderStats(user_id=1)

        assert stats.user_id == 1
        assert stats.total_comments == 0


class TestReaderInteractionManager:
    """Test ReaderInteractionManager"""

    @pytest.fixture
    def manager(self):
        return ReaderInteractionManager()

    def test_init(self, manager):
        """Test initialization"""
        assert manager.comments is not None
        assert manager.likes is not None
        assert manager.bookmarks is not None
        assert manager.reading_lists is not None

    # Comment tests

    def test_create_comment(self, manager):
        """Test creating a comment"""
        comment = manager.create_comment(
            user_id=1,
            novel_id=5,
            content="This is a great novel!"
        )

        assert comment is not None
        assert comment.user_id == 1
        assert comment.novel_id == 5
        assert comment.content == "This is a great novel!"
        assert comment.status == CommentStatus.PENDING

    def test_create_comment_empty_content(self, manager):
        """Test creating comment with empty content"""
        comment = manager.create_comment(
            user_id=1,
            novel_id=5,
            content=""
        )

        assert comment is None

    def test_create_comment_too_long(self, manager):
        """Test creating comment that's too long"""
        long_content = "a" * 5001

        comment = manager.create_comment(
            user_id=1,
            novel_id=5,
            content=long_content
        )

        assert comment is None

    def test_create_comment_with_spam(self, manager):
        """Test creating comment with spam"""
        spam_content = "Check out this link http://example.com"

        comment = manager.create_comment(
            user_id=1,
            novel_id=5,
            content=spam_content
        )

        assert comment is None

    def test_create_comment_with_chapter(self, manager):
        """Test creating comment on specific chapter"""
        comment = manager.create_comment(
            user_id=1,
            novel_id=5,
            content="Great chapter!",
            chapter_number=3
        )

        assert comment is not None
        assert comment.chapter_number == 3

    def test_create_reply_comment(self, manager):
        """Test creating reply to comment"""
        parent = manager.create_comment(
            user_id=1,
            novel_id=5,
            content="Original comment"
        )

        reply = manager.create_comment(
            user_id=2,
            novel_id=5,
            content="Reply to comment",
            parent_id=parent.comment_id
        )

        assert reply is not None
        assert reply.parent_id == parent.comment_id

    def test_get_comments(self, manager):
        """Test getting comments"""
        manager.create_comment(1, 5, "Comment 1")
        manager.create_comment(2, 5, "Comment 2")
        manager.create_comment(1, 6, "Comment for different novel")

        # Query with PENDING status (default for new comments)
        comments = manager.get_comments(novel_id=5, status=CommentStatus.PENDING)

        assert len(comments) == 2
        assert all(c.novel_id == 5 for c in comments)

    def test_get_comments_by_chapter(self, manager):
        """Test getting comments for specific chapter"""
        manager.create_comment(1, 5, "Chapter 1 comment", chapter_number=1)
        manager.create_comment(1, 5, "Chapter 2 comment", chapter_number=2)
        manager.create_comment(1, 5, "Novel comment", chapter_number=None)

        chapter1_comments = manager.get_comments(novel_id=5, chapter_number=1, status=CommentStatus.PENDING)

        assert len(chapter1_comments) == 1
        assert chapter1_comments[0].chapter_number == 1

    # Like tests

    def test_like_novel(self, manager):
        """Test liking a novel"""
        like = manager.like_novel_or_chapter(
            user_id=1,
            novel_id=5
        )

        assert like is not None
        assert like.user_id == 1
        assert like.novel_id == 5
        assert like.chapter_number is None

    def test_like_chapter(self, manager):
        """Test liking a chapter"""
        like = manager.like_novel_or_chapter(
            user_id=1,
            novel_id=5,
            chapter_number=3
        )

        assert like is not None
        assert like.chapter_number == 3

    def test_like_already_liked(self, manager):
        """Test liking already liked novel"""
        manager.like_novel_or_chapter(user_id=1, novel_id=5)

        # Try to like again
        like = manager.like_novel_or_chapter(user_id=1, novel_id=5)

        assert like is None

    def test_unlike_novel(self, manager):
        """Test unliking a novel"""
        manager.like_novel_or_chapter(user_id=1, novel_id=5)

        success = manager.unlike_novel_or_chapter(user_id=1, novel_id=5)

        assert success is True

    def test_unlike_not_liked(self, manager):
        """Test unliking novel that wasn't liked"""
        success = manager.unlike_novel_or_chapter(user_id=1, novel_id=5)

        assert success is False

    def test_get_like_count(self, manager):
        """Test getting like count"""
        manager.like_novel_or_chapter(user_id=1, novel_id=5)
        manager.like_novel_or_chapter(user_id=2, novel_id=5)
        manager.like_novel_or_chapter(user_id=3, novel_id=5)

        count = manager.get_like_count(novel_id=5)

        assert count == 3

    def test_get_like_count_by_chapter(self, manager):
        """Test getting like count for chapter"""
        manager.like_novel_or_chapter(user_id=1, novel_id=5, chapter_number=1)
        manager.like_novel_or_chapter(user_id=2, novel_id=5, chapter_number=1)
        manager.like_novel_or_chapter(user_id=3, novel_id=5, chapter_number=2)

        count_ch1 = manager.get_like_count(novel_id=5, chapter_number=1)
        count_ch2 = manager.get_like_count(novel_id=5, chapter_number=2)

        assert count_ch1 == 2
        assert count_ch2 == 1

    # Bookmark tests

    def test_create_bookmark_passage(self, manager):
        """Test creating passage bookmark"""
        bookmark = manager.create_bookmark(
            user_id=1,
            novel_id=5,
            chapter_number=3,
            bookmark_type=BookmarkType.PASSAGE,
            passage_text="Great passage here",
            passage_start=100,
            passage_end=120
        )

        assert bookmark is not None
        assert bookmark.bookmark_type == BookmarkType.PASSAGE
        assert bookmark.passage_text == "Great passage here"

    def test_create_bookmark_chapter(self, manager):
        """Test creating chapter bookmark"""
        bookmark = manager.create_bookmark(
            user_id=1,
            novel_id=5,
            chapter_number=3,
            bookmark_type=BookmarkType.CHAPTER
        )

        assert bookmark is not None
        assert bookmark.bookmark_type == BookmarkType.CHAPTER

    def test_create_bookmark_with_note(self, manager):
        """Test creating bookmark with personal note"""
        bookmark = manager.create_bookmark(
            user_id=1,
            novel_id=5,
            chapter_number=3,
            bookmark_type=BookmarkType.NOTE,
            personal_note="I really like this part"
        )

        assert bookmark is not None
        assert bookmark.personal_note == "I really like this part"

    def test_get_user_bookmarks(self, manager):
        """Test getting user bookmarks"""
        manager.create_bookmark(user_id=1, novel_id=5, chapter_number=3, bookmark_type=BookmarkType.PASSAGE)
        manager.create_bookmark(user_id=1, novel_id=5, chapter_number=4, bookmark_type=BookmarkType.CHAPTER)
        manager.create_bookmark(user_id=2, novel_id=5, chapter_number=3, bookmark_type=BookmarkType.PASSAGE)

        bookmarks = manager.get_user_bookmarks(user_id=1)

        assert len(bookmarks) == 2
        assert all(b.user_id == 1 for b in bookmarks)

    def test_get_user_bookmarks_by_novel(self, manager):
        """Test getting user bookmarks for specific novel"""
        manager.create_bookmark(user_id=1, novel_id=5, chapter_number=3, bookmark_type=BookmarkType.PASSAGE)
        manager.create_bookmark(user_id=1, novel_id=6, chapter_number=3, bookmark_type=BookmarkType.PASSAGE)

        bookmarks = manager.get_user_bookmarks(user_id=1, novel_id=5)

        assert len(bookmarks) == 1
        assert bookmarks[0].novel_id == 5

    # Reading list tests

    def test_create_reading_list(self, manager):
        """Test creating reading list"""
        reading_list = manager.create_reading_list(
            user_id=1,
            name="My Favorites",
            description="My favorite novels"
        )

        assert reading_list is not None
        assert reading_list.user_id == 1
        assert reading_list.name == "My Favorites"
        assert reading_list.is_public is False

    def test_create_public_reading_list(self, manager):
        """Test creating public reading list"""
        reading_list = manager.create_reading_list(
            user_id=1,
            name="Public List",
            is_public=True
        )

        assert reading_list.is_public is True

    def test_get_user_reading_lists(self, manager):
        """Test getting user reading lists"""
        manager.create_reading_list(1, "List 1")
        manager.create_reading_list(1, "List 2")
        manager.create_reading_list(2, "List 3")

        lists = manager.get_user_reading_lists(user_id=1)

        assert len(lists) == 2
        assert all(l.user_id == 1 for l in lists)

    # Reading progress tests

    def test_update_reading_progress_new(self, manager):
        """Test updating reading progress for first time"""
        progress = manager.update_reading_progress(
            user_id=1,
            novel_id=5,
            current_chapter=3,
            words_read=1000
        )

        assert progress is not None
        assert progress.current_chapter == 3
        assert progress.total_words_read == 1000
        assert 3 in progress.chapters_completed

    def test_update_reading_progress_existing(self, manager):
        """Test updating existing reading progress"""
        # First update
        manager.update_reading_progress(1, 5, 3, 1000)

        # Second update (more chapters)
        progress = manager.update_reading_progress(1, 5, 5, 1500)

        assert progress.current_chapter == 5
        assert progress.total_words_read == 2500
        assert 3 in progress.chapters_completed
        assert 5 in progress.chapters_completed

    def test_get_reading_progress(self, manager):
        """Test getting reading progress"""
        manager.update_reading_progress(1, 5, 3, 1000)

        progress = manager.get_reading_progress(user_id=1, novel_id=5)

        assert progress is not None
        assert progress.current_chapter == 3

    def test_get_reading_progress_not_found(self, manager):
        """Test getting reading progress that doesn't exist"""
        progress = manager.get_reading_progress(user_id=1, novel_id=999)

        assert progress is None

    # Content report tests

    def test_report_content(self, manager):
        """Test reporting content"""
        report = manager.report_content(
            reporter_id=1,
            novel_id=5,
            reason=ReportReason.SPAM,
            description="This looks like spam"
        )

        assert report is not None
        assert report.reporter_id == 1
        assert report.reason == ReportReason.SPAM
        assert report.status == "pending"

    def test_report_chapter(self, manager):
        """Test reporting specific chapter"""
        report = manager.report_content(
            reporter_id=1,
            novel_id=5,
            chapter_number=3,
            reason=ReportReason.INAPPROPRIATE,
            description="Inappropriate content"
        )

        assert report is not None
        assert report.chapter_number == 3

    def test_report_comment(self, manager):
        """Test reporting a comment"""
        comment = manager.create_comment(1, 5, "Bad comment")

        report = manager.report_content(
            reporter_id=2,
            novel_id=5,
            comment_id=comment.comment_id,
            reason=ReportReason.OFFENSIVE,
            description="Offensive comment"
        )

        assert report is not None
        assert report.comment_id == comment.comment_id

    # Reader stats tests

    def test_get_reader_stats_empty(self, manager):
        """Test getting reader stats with no activity"""
        stats = manager.get_reader_stats(user_id=1)

        assert stats.user_id == 1
        assert stats.total_comments == 0
        assert stats.total_likes_given == 0

    def test_get_reader_stats_with_activity(self, manager):
        """Test getting reader stats with activity"""
        user_id = 1

        # Create various interactions
        manager.create_comment(user_id, 5, "Comment")
        manager.create_comment(user_id, 5, "Another comment")

        manager.like_novel_or_chapter(user_id, 5)
        manager.like_novel_or_chapter(user_id, 6)

        manager.create_bookmark(user_id, 5, 3, BookmarkType.PASSAGE)

        manager.create_reading_list(user_id, "My List")

        manager.update_reading_progress(user_id, 5, 3, 1000)

        stats = manager.get_reader_stats(user_id)

        assert stats.total_comments == 2
        assert stats.total_likes_given == 2
        assert stats.total_bookmarks == 1
        assert stats.total_reading_lists == 1
        assert stats.novels_started == 1
        assert stats.total_words_read == 1000


class TestIntegration:
    """Integration tests for reader interaction"""

    def test_complete_reader_journey(self):
        """Test complete reader journey"""
        manager = ReaderInteractionManager()

        user_id = 1
        novel_id = 5

        # 1. User starts reading
        progress = manager.update_reading_progress(user_id, novel_id, 1, 500)
        assert progress.current_chapter == 1

        # 2. User likes the novel
        like = manager.like_novel_or_chapter(user_id, novel_id)
        assert like is not None

        # 3. User bookmarks a passage
        bookmark = manager.create_bookmark(
            user_id,
            novel_id,
            1,
            BookmarkType.PASSAGE,
            passage_text="Great opening",
            personal_note="Love this start"
        )
        assert bookmark is not None

        # 4. User creates reading list
        reading_list = manager.create_reading_list(
            user_id,
            "Currently Reading",
            description="Novels I'm reading now"
        )
        assert reading_list is not None

        # 5. User leaves comment
        comment = manager.create_comment(
            user_id,
            novel_id,
            "Great start! Looking forward to more."
        )
        assert comment is not None

        # 6. Check stats
        stats = manager.get_reader_stats(user_id)
        assert stats.total_comments == 1
        assert stats.total_likes_given == 1
        assert stats.total_bookmarks == 1
        assert stats.novels_started == 1

    def test_multi_user_interaction(self):
        """Test multiple users interacting with same novel"""
        manager = ReaderInteractionManager()

        novel_id = 5

        # User 1 interactions
        manager.like_novel_or_chapter(1, novel_id)
        manager.create_comment(1, novel_id, "Great novel!")

        # User 2 interactions
        manager.like_novel_or_chapter(2, novel_id)
        manager.create_comment(2, novel_id, "I agree!")

        # User 3 interactions
        manager.like_novel_or_chapter(3, novel_id)
        manager.create_bookmark(user_id=3, novel_id=novel_id, chapter_number=1, bookmark_type=BookmarkType.CHAPTER)

        # Check novel engagement
        like_count = manager.get_like_count(novel_id)
        comments = manager.get_comments(novel_id, status=CommentStatus.PENDING)

        assert like_count == 3
        assert len(comments) == 2

    def test_reading_progress_across_chapters(self):
        """Test reading progress across multiple chapters"""
        manager = ReaderInteractionManager()

        user_id = 1
        novel_id = 5

        # Read through chapters
        for chapter in range(1, 6):
            manager.update_reading_progress(user_id, novel_id, chapter, 1000)

        progress = manager.get_reading_progress(user_id, novel_id)

        assert progress.current_chapter == 5
        assert len(progress.chapters_completed) == 5
        assert progress.total_words_read == 5000

    def test_bookmark_organization(self):
        """Test organizing bookmarks"""
        manager = ReaderInteractionManager()

        user_id = 1
        novel_id = 5

        # Create different types of bookmarks
        manager.create_bookmark(
            user_id=user_id,
            novel_id=novel_id,
            chapter_number=1,
            bookmark_type=BookmarkType.PASSAGE,
            passage_text="Important quote"
        )

        manager.create_bookmark(
            user_id=user_id,
            novel_id=novel_id,
            chapter_number=5,
            bookmark_type=BookmarkType.CHAPTER
        )

        manager.create_bookmark(
            user_id=user_id,
            novel_id=novel_id,
            chapter_number=10,
            bookmark_type=BookmarkType.NOTE,
            personal_note="Plot twist here!"
        )

        bookmarks = manager.get_user_bookmarks(user_id, novel_id)

        assert len(bookmarks) == 3
        assert any(b.bookmark_type == BookmarkType.PASSAGE for b in bookmarks)
        assert any(b.bookmark_type == BookmarkType.CHAPTER for b in bookmarks)
        assert any(b.bookmark_type == BookmarkType.NOTE for b in bookmarks)

    def test_moderation_workflow(self):
        """Test content moderation workflow"""
        manager = ReaderInteractionManager()

        # User creates comment
        comment = manager.create_comment(1, 5, "Test comment")

        # Another user reports it
        report = manager.report_content(
            reporter_id=2,
            novel_id=5,
            comment_id=comment.comment_id,
            reason=ReportReason.SPAM,
            description="Looks like spam"
        )

        assert report is not None
        assert report.comment_id == comment.comment_id
        assert report.status == "pending"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
