"""
Tests for Social Reading and Book Club System

Test suite for social reading features and book clubs.
"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, date
from unittest.mock import AsyncMock

from app.services.social_reading_system import (
    ClubType,
    MemberRole,
    JoinStatus,
    BookClub,
    ClubMembership,
    ReadingSession,
    Discussion,
    DiscussionReply,
    BookChallenge,
    ChallengeProgress,
    BuddyReading,
    SharedPassage,
    BookRecommendation,
    BookClubManager,
    ReadingSessionManager,
    DiscussionManager,
    ChallengeManager,
    BuddyReadingManager,
    SocialReadingSystem
)


class TestClubType:
    def test_all_types(self):
        types = [
            ClubType.PUBLIC,
            ClubType.PRIVATE,
            ClubType.RESTRICTED,
            ClubType.AUTHOR_LED,
            ClubType.GENRE_BASED,
            ClubType.CHALLENGE
        ]
        assert len(types) >= 6


class TestMemberRole:
    def test_all_roles(self):
        roles = [
            MemberRole.OWNER,
            MemberRole.MODERATOR,
            MemberRole.MEMBER,
            MemberRole.GUEST
        ]
        assert len(roles) >= 4


class TestBookClub:
    def test_create_club(self):
        club = BookClub(
            club_id="club_1",
            name="Fantasy Readers",
            description="Club for fantasy novel lovers",
            creator_id="user_1"
        )
        assert club.name == "Fantasy Readers"
        assert club.club_type == ClubType.PUBLIC
        assert club.member_count == 0

    def test_private_club(self):
        club = BookClub(
            club_id="club_2",
            name="Private Club",
            description="Invite only",
            creator_id="user_1",
            club_type=ClubType.PRIVATE,
            auto_approve=False
        )
        assert club.club_type == ClubType.PRIVATE
        assert club.auto_approve is False


class TestClubMembership:
    def test_create_membership(self):
        membership = ClubMembership(
            membership_id="membership_1",
            club_id="club_1",
            user_id="user_1",
            user_name="John"
        )
        assert membership.role == MemberRole.MEMBER
        assert membership.status == JoinStatus.APPROVED

    def test_moderator_role(self):
        membership = ClubMembership(
            membership_id="membership_2",
            club_id="club_1",
            user_id="user_1",
            user_name="Jane",
            role=MemberRole.MODERATOR
        )
        assert membership.role == MemberRole.MODERATOR


class TestReadingSession:
    def test_create_session(self):
        session = ReadingSession(
            session_id="session_1",
            club_id="club_1",
            novel_id="novel_1",
            novel_title="Epic Novel",
            start_chapter=1,
            end_chapter=10
        )
        assert session.total_chapters == 10
        assert session.active is True

    def test_session_with_discussion(self):
        session = ReadingSession(
            session_id="session_2",
            club_id="club_1",
            novel_id="novel_1",
            discussion_open=True,
            discussion_prompt="What did you think of the opening?"
        )
        assert session.discussion_open is True


class TestDiscussion:
    def test_create_discussion(self):
        discussion = Discussion(
            discussion_id="discussion_1",
            club_id="club_1",
            title="Chapter 1 Discussion",
            content="Great opening chapter!",
            author_id="user_1",
            author_name="John"
        )
        assert discussion.title == "Chapter 1 Discussion"
        assert discussion.replies == 0

    def test_pinned_discussion(self):
        discussion = Discussion(
            discussion_id="discussion_2",
            club_id="club_1",
            title="Important Announcement",
            content="Club rules",
            author_id="user_1",
            author_name="Admin",
            pinned=True
        )
        assert discussion.pinned is True


class TestBookChallenge:
    def test_create_challenge(self):
        challenge = BookChallenge(
            challenge_id="challenge_1",
            name="Read 10 Books",
            description="Read 10 books this month",
            creator_id="user_1",
            challenge_type="books_count",
            target_value=10
        )
        assert challenge.challenge_type == "books_count"
        assert challenge.target_value == 10
        assert challenge.current_value == 0


class TestChallengeProgress:
    def test_create_progress(self):
        progress = ChallengeProgress(
            progress_id="progress_1",
            challenge_id="challenge_1",
            user_id="user_1",
            target_value=10,
            current_value=3
        )
        assert progress.current_value == 3
        assert progress.completed is False


class TestBuddyReading:
    def test_create_buddy_reading(self):
        buddy = BuddyReading(
            buddy_id="buddy_1",
            user1_id="user_1",
            user1_name="Alice",
            user2_id="user_2",
            user2_name="Bob",
            novel_id="novel_1",
            novel_title="Epic Novel"
        )
        assert buddy.user1_chapter == 0
        assert buddy.user2_chapter == 0
        assert buddy.active is True


class TestSharedPassage:
    def test_create_shared_passage(self):
        passage = SharedPassage(
            passage_id="passage_1",
            novel_id="novel_1",
            chapter_number=5,
            start_position=100,
            end_position=200,
            text="Amazing passage here",
            shared_by="user_1",
            shared_by_name="John"
        )
        assert passage.chapter_number == 5
        assert passage.likes == 0


class TestBookRecommendation:
    def test_create_recommendation(self):
        rec = BookRecommendation(
            recommendation_id="rec_1",
            club_id="club_1",
            novel_id="novel_1",
            recommended_by="user_1",
            recommended_by_name="John",
            reason="Great fantasy novel"
        )
        assert rec.reason == "Great fantasy novel"
        assert rec.status == "pending"


class TestBookClubManager:
    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def manager(self, mock_db_session):
        return BookClubManager(mock_db_session)

    @pytest.mark.asyncio
    async def test_create_club(self, manager):
        club = await manager.create_club(
            name="Fantasy Readers",
            description="Love fantasy",
            creator_id="user_1",
            creator_name="John",
            club_type=ClubType.PUBLIC
        )
        assert club.name == "Fantasy Readers"
        assert club.creator_id == "user_1"

    @pytest.mark.asyncio
    async def test_join_club(self, manager):
        membership = await manager.join_club(
            club_id="club_1",
            user_id="user_1",
            user_name="John"
        )
        assert membership.user_id == "user_1"
        assert membership.status == JoinStatus.APPROVED


class TestDiscussionManager:
    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def manager(self, mock_db_session):
        return DiscussionManager(mock_db_session)

    @pytest.mark.asyncio
    async def test_create_discussion(self, manager):
        discussion = await manager.create_discussion(
            club_id="club_1",
            title="Great chapter!",
            content="I loved the ending",
            author_id="user_1",
            author_name="John"
        )
        assert discussion.title == "Great chapter!"
        assert discussion.author_id == "user_1"

    @pytest.mark.asyncio
    async def test_add_reply(self, manager):
        reply = await manager.add_reply(
            discussion_id="discussion_1",
            content="I agree!",
            author_id="user_2",
            author_name="Jane"
        )
        assert reply.content == "I agree!"
        assert reply.author_name == "Jane"


class TestChallengeManager:
    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def manager(self, mock_db_session):
        return ChallengeManager(mock_db_session)

    @pytest.mark.asyncio
    async def test_create_challenge(self, manager):
        challenge = await manager.create_challenge(
            name="Read 10 Books",
            description="Monthly challenge",
            creator_id="user_1",
            challenge_type="books_count",
            target_value=10,
            start_date=datetime.utcnow()
        )
        assert challenge.name == "Read 10 Books"
        assert challenge.target_value == 10

    @pytest.mark.asyncio
    async def test_join_challenge(self, manager):
        progress = await manager.join_challenge(
            challenge_id="challenge_1",
            user_id="user_1"
        )
        assert progress.user_id == "user_1"
        assert progress.current_value == 0


class TestBuddyReadingManager:
    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def manager(self, mock_db_session):
        return BuddyReadingManager(mock_db_session)

    @pytest.mark.asyncio
    async def test_start_buddy_reading(self, manager):
        buddy = await manager.start_buddy_reading(
            user1_id="user_1",
            user1_name="Alice",
            user2_id="user_2",
            user2_name="Bob",
            novel_id="novel_1",
            novel_title="Epic Novel"
        )
        assert buddy.user1_name == "Alice"
        assert buddy.user2_name == "Bob"

    @pytest.mark.asyncio
    async def test_get_sync_status(self, manager):
        status = await manager.get_sync_status(buddy_id="buddy_1")
        assert "chapter_difference" in status
        assert "next_checkpoint" in status


class TestSocialReadingSystem:
    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def system(self, mock_db_session):
        return SocialReadingSystem(mock_db_session)

    @pytest.mark.asyncio
    async def test_create_book_club(self, system):
        club = await system.create_book_club(
            name="Sci-Fi Fans",
            description="Science fiction club",
            creator_id="user_1",
            creator_name="John"
        )
        assert club.name == "Sci-Fi Fans"
        assert club.creator_id == "user_1"

    @pytest.mark.asyncio
    async def test_join_book_club(self, system):
        membership = await system.join_book_club(
            club_id="club_1",
            user_id="user_1",
            user_name="John"
        )
        assert membership.user_id == "user_1"

    @pytest.mark.asyncio
    async def test_start_reading_session(self, system):
        session = await system.start_reading_session(
            club_id="club_1",
            novel_id="novel_1",
            novel_title="Epic Novel",
            start_chapter=1,
            end_chapter=10
        )
        assert session.novel_id == "novel_1"
        assert session.total_chapters == 10

    @pytest.mark.asyncio
    async def test_create_discussion(self, system):
        discussion = await system.create_discussion(
            club_id="club_1",
            title="Chapter 1 Thoughts",
            content="Amazing opening!",
            author_id="user_1",
            author_name="John"
        )
        assert discussion.title == "Chapter 1 Thoughts"

    @pytest.mark.asyncio
    async def test_reply_to_discussion(self, system):
        reply = await system.reply_to_discussion(
            discussion_id="discussion_1",
            content="I totally agree!",
            author_id="user_2",
            author_name="Jane"
        )
        assert reply.content == "I totally agree!"

    @pytest.mark.asyncio
    async def test_create_challenge(self, system):
        challenge = await system.create_challenge(
            name="2024 Reading Challenge",
            description="Read 50 books in 2024",
            creator_id="user_1",
            challenge_type="books_count",
            target_value=50
        )
        assert challenge.name == "2024 Reading Challenge"
        assert challenge.target_value == 50

    @pytest.mark.asyncio
    async def test_join_challenge(self, system):
        progress = await system.join_challenge(
            challenge_id="challenge_1",
            user_id="user_1"
        )
        assert progress.user_id == "user_1"

    @pytest.mark.asyncio
    async def test_start_buddy_reading(self, system):
        buddy = await system.start_buddy_reading(
            user1_id="user_1",
            user1_name="Alice",
            user2_id="user_2",
            user2_name="Bob",
            novel_id="novel_1",
            novel_title="Adventure Novel"
        )
        assert buddy.user1_name == "Alice"
        assert buddy.user2_name == "Bob"

    @pytest.mark.asyncio
    async def test_update_buddy_progress(self, system):
        buddy = await system.update_buddy_progress(
            buddy_id="buddy_1",
            user_id="user_1",
            chapter_number=5
        )
        assert buddy.buddy_id == "buddy_1"

    @pytest.mark.asyncio
    async def test_share_passage(self, system):
        passage = await system.share_passage(
            novel_id="novel_1",
            chapter_number=3,
            start_position=100,
            end_position=200,
            text="Beautiful passage",
            shared_by="user_1",
            shared_by_name="John",
            note="This part is amazing"
        )
        assert passage.text == "Beautiful passage"
        assert passage.note == "This part is amazing"

    @pytest.mark.asyncio
    async def test_recommend_book(self, system):
        rec = await system.recommend_book(
            club_id="club_1",
            novel_id="novel_1",
            recommended_by="user_1",
            recommended_by_name="John",
            reason="Best fantasy novel I've read"
        )
        assert rec.reason == "Best fantasy novel I've read"


class TestSocialReadingIntegration:
    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def system(self, mock_db_session):
        return SocialReadingSystem(mock_db_session)

    @pytest.mark.asyncio
    async def test_full_book_club_flow(self, system):
        # Create club
        club = await system.create_book_club(
            name="Fantasy Lovers",
            description="We love fantasy",
            creator_id="user_1",
            creator_name="Alice"
        )

        # User joins club
        membership = await system.join_book_club(
            club_id=club.club_id,
            user_id="user_2",
            user_name="Bob"
        )
        assert membership.status == JoinStatus.APPROVED

        # Start reading session
        session = await system.start_reading_session(
            club_id=club.club_id,
            novel_id="novel_1",
            novel_title="Epic Fantasy",
            start_chapter=1,
            end_chapter=10
        )
        assert session.active is True

        # Create discussion
        discussion = await system.create_discussion(
            club_id=club.club_id,
            title="First Impressions",
            content="What do you think?",
            author_id="user_1",
            author_name="Alice",
            chapter_number=1
        )
        assert discussion.title == "First Impressions"

        # Reply to discussion
        reply = await system.reply_to_discussion(
            discussion_id=discussion.discussion_id,
            content="Love it so far!",
            author_id="user_2",
            author_name="Bob"
        )
        assert reply.author_name == "Bob"

    @pytest.mark.asyncio
    async def test_full_challenge_flow(self, system):
        # Create challenge
        challenge = await system.create_challenge(
            name="Read 12 Books in 2024",
            description="Monthly reading challenge",
            creator_id="user_1",
            challenge_type="books_count",
            target_value=12
        )

        # User joins challenge
        progress = await system.join_challenge(
            challenge_id=challenge.challenge_id,
            user_id="user_1"
        )
        assert progress.target_value == 0  # Will be set when joining

    @pytest.mark.asyncio
    async def test_full_buddy_reading_flow(self, system):
        # Start buddy reading
        buddy = await system.start_buddy_reading(
            user1_id="user_1",
            user1_name="Alice",
            user2_id="user_2",
            user2_name="Bob",
            novel_id="novel_1",
            novel_title="Mystery Novel"
        )
        assert buddy.active is True

        # Both users update progress
        await system.update_buddy_progress(
            buddy_id=buddy.buddy_id,
            user_id="user_1",
            chapter_number=5
        )
        await system.update_buddy_progress(
            buddy_id=buddy.buddy_id,
            user_id="user_2",
            chapter_number=3
        )

        # Get sync status
        status = await system.buddy_manager.get_sync_status(buddy.buddy_id)
        assert status["chapter_difference"] == 2
