"""
Intelligent Social Reading and Book Club System

This system enables social reading features including book clubs,
reading groups, buddy reading, and shared discussions.
"""

from typing import Dict, List, Optional, Any, Tuple, Set
from dataclasses import dataclass, field
from datetime import datetime, date, timedelta
from enum import Enum
import json
import random

from sqlalchemy.ext.asyncio import AsyncSession


class ClubType(str, Enum):
    """Types of book clubs"""
    PUBLIC = "public"  # Anyone can join
    PRIVATE = "private"  # Invite only
    RESTRICTED = "restricted"  # Application required
    AUTHOR_LED = "author_led"  # Led by author
    GENRE_BASED = "genre_based"  # Focused on genre
    CHALLENGE = "challenge"  # Reading challenge group


class MemberRole(str, Enum):
    """Roles within book clubs"""
    OWNER = "owner"  # Club creator
    MODERATOR = "moderator"  # Can manage discussions
    MEMBER = "member"  # Regular member
    GUEST = "guest"  # Read-only access


class JoinStatus(str, Enum):
    """Status of join requests"""
    PENDING = "pending"  # Awaiting approval
    APPROVED = "approved"  # Accepted
    REJECTED = "rejected"  # Declined
    BANNED = "banned"  # Banned from club


@dataclass
class BookClub:
    """A book club"""
    club_id: str
    name: str
    description: str

    # Creator
    creator_id: str
    creator_name: str = ""

    # Type
    club_type: ClubType = ClubType.PUBLIC
    genre_focus: Optional[str] = None

    # Settings
    max_members: int = 100
    auto_approve: bool = True
    allow_invites: bool = True

    # Current novel
    current_novel_id: Optional[str] = None
    current_novel_title: str = ""

    # Reading schedule
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    reading_pace: str = "medium"  # slow, medium, fast

    # Stats
    member_count: int = 0
    active_members: int = 0
    discussion_count: int = 0

    # Status
    active: bool = True

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class ClubMembership:
    """Membership in a book club"""
    membership_id: str
    club_id: str
    user_id: str
    user_name: str = ""

    # Role
    role: MemberRole = MemberRole.MEMBER

    # Status
    status: JoinStatus = JoinStatus.APPROVED

    # Reading progress
    current_chapter: int = 0
    last_read_at: Optional[datetime] = None

    # Engagement
    messages_posted: int = 0
    discussions_started: int = 0

    # Timestamps
    joined_at: datetime = field(default_factory=datetime.utcnow)
    last_active: datetime = field(default_factory=datetime.utcnow)


@dataclass
class ReadingSession:
    """A group reading session"""
    session_id: str
    club_id: str
    novel_id: str
    novel_title: str = ""

    # Schedule
    start_chapter: int = 1
    end_chapter: int = 10
    start_date: datetime = field(default_factory=datetime.utcnow)
    end_date: Optional[datetime] = None

    # Progress tracking
    total_chapters: int = 10
    average_chapter: float = 0.0

    # Discussion
    discussion_open: bool = True
    discussion_prompt: str = ""

    # Stats
    participants: int = 0
    completions: int = 0

    # Status
    active: bool = True

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class Discussion:
    """A club discussion"""
    discussion_id: str
    club_id: str
    session_id: Optional[str] = None

    # Topic
    title: str = ""
    content: str = ""

    # Author
    author_id: str = ""
    author_name: str = ""

    # Chapter reference
    chapter_number: Optional[int] = None
    passage_text: str = ""
    passage_start: int = 0
    passage_end: int = 0

    # Engagement
    replies: int = 0
    likes: int = 0
    views: int = 0

    # Status
    pinned: bool = False
    locked: bool = False

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class DiscussionReply:
    """Reply to a discussion"""
    reply_id: str
    discussion_id: str

    # Author
    author_id: str = ""
    author_name: str = ""

    # Content
    content: str = ""

    # Engagement
    likes: int = 0

    # Parent
    parent_reply_id: Optional[str] = None

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: Optional[datetime] = None


@dataclass
class BookChallenge:
    """A reading challenge"""
    challenge_id: str
    name: str
    description: str

    # Creator
    creator_id: str = ""

    # Type
    challenge_type: str = ""  # books_count, words_count, genre_specific, time_based
    target_value: int = 0
    current_value: int = 0

    # Period
    start_date: datetime = field(default_factory=datetime.utcnow)
    end_date: Optional[datetime] = None

    # Genre restriction (optional)
    genre_restriction: Optional[str] = None

    # Participants
    participant_count: int = 0
    completions: int = 0

    # Status
    active: bool = True

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class ChallengeProgress:
    """Progress in a challenge"""
    progress_id: str
    challenge_id: str
    user_id: str

    # Progress
    target_value: int = 0
    current_value: int = 0
    completion_percentage: float = 0.0

    # Novels read
    novels_completed: List[str] = field(default_factory=list)

    # Status
    completed: bool = False
    completed_at: Optional[datetime] = None

    # Metadata
    joined_at: datetime = field(default_factory=datetime.utcnow)
    last_updated: datetime = field(default_factory=datetime.utcnow)


@dataclass
class BuddyReading:
    """Buddy reading - read with a friend"""
    buddy_id: str
    user1_id: str
    user1_name: str = ""
    user2_id: str = ""
    user2_name: str = ""

    # Novel
    novel_id: str = ""
    novel_title: str = ""

    # Progress
    user1_chapter: int = 0
    user2_chapter: int = 0

    # Schedule
    start_date: datetime = field(default_factory=datetime.utcnow)
    target_end_date: Optional[datetime] = None

    # Checkpoints
    next_checkpoint: int = 5  # Chapter number for next check-in

    # Status
    active: bool = True

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class SharedPassage:
    """A passage shared with the community"""
    passage_id: str
    novel_id: str
    chapter_number: int

    # Passage
    start_position: int = 0
    end_position: int = 0
    text: str = ""

    # Sharer
    shared_by: str = ""
    shared_by_name: str = ""

    # Annotation
    note: str = ""
    tags: List[str] = field(default_factory=list)

    # Engagement
    likes: int = 0
    shares: int = 0
    saves: int = 0

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class BookRecommendation:
    """Recommendation within club"""
    recommendation_id: str
    club_id: str
    novel_id: str

    # Recommender
    recommended_by: str = ""
    recommended_by_name: str = ""

    # Details
    reason: str = ""
    votes: int = 0

    # Status
    status: str = "pending"  # pending, reading, completed

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)


class BookClubManager:
    """Manage book clubs"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_club(
        self,
        name: str,
        description: str,
        creator_id: str,
        creator_name: str,
        club_type: ClubType = ClubType.PUBLIC
    ) -> BookClub:
        """Create a new book club"""

        club = BookClub(
            club_id=f"club_{random.randint(1000, 9999)}",
            name=name,
            description=description,
            creator_id=creator_id,
            creator_name=creator_name,
            club_type=club_type,
            member_count=1
        )

        return club

    async def join_club(
        self,
        club_id: str,
        user_id: str,
        user_name: str
    ) -> ClubMembership:
        """User joins a club"""

        membership = ClubMembership(
            membership_id=f"membership_{random.randint(1000, 9999)}",
            club_id=club_id,
            user_id=user_id,
            user_name=user_name,
            role=MemberRole.MEMBER,
            status=JoinStatus.APPROVED
        )

        return membership

    async def get_club_members(
        self,
        club_id: str
    ) -> List[ClubMembership]:
        """Get all members of a club"""

        # In production, would query database
        return []

    async def update_member_role(
        self,
        membership_id: str,
        new_role: MemberRole
    ) -> ClubMembership:
        """Update member role"""

        membership = ClubMembership(
            membership_id=membership_id,
            club_id="",
            user_id="",
            role=new_role
        )

        return membership


class ReadingSessionManager:
    """Manage reading sessions"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_session(
        self,
        club_id: str,
        novel_id: str,
        novel_title: str,
        start_chapter: int,
        end_chapter: int,
        start_date: datetime
    ) -> ReadingSession:
        """Create a reading session"""

        session = ReadingSession(
            session_id=f"session_{random.randint(1000, 9999)}",
            club_id=club_id,
            novel_id=novel_id,
            novel_title=novel_title,
            start_chapter=start_chapter,
            end_chapter=end_chapter,
            start_date=start_date,
            total_chapters=end_chapter - start_chapter + 1
        )

        return session

    async def update_progress(
        self,
        session_id: str,
        user_id: str,
        chapter_number: int
    ) -> None:
        """Update user's progress in session"""

        # In production, would update database
        pass

    async def get_session_progress(
        self,
        session_id: str
    ) -> Dict[str, Any]:
        """Get overall session progress"""

        return {
            "average_chapter": 5.0,
            "participants": 10,
            "completions": 2
        }


class DiscussionManager:
    """Manage discussions"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_discussion(
        self,
        club_id: str,
        title: str,
        content: str,
        author_id: str,
        author_name: str,
        chapter_number: Optional[int] = None
    ) -> Discussion:
        """Create a new discussion"""

        discussion = Discussion(
            discussion_id=f"discussion_{random.randint(1000, 9999)}",
            club_id=club_id,
            title=title,
            content=content,
            author_id=author_id,
            author_name=author_name,
            chapter_number=chapter_number
        )

        return discussion

    async def add_reply(
        self,
        discussion_id: str,
        content: str,
        author_id: str,
        author_name: str,
        parent_reply_id: Optional[str] = None
    ) -> DiscussionReply:
        """Add reply to discussion"""

        reply = DiscussionReply(
            reply_id=f"reply_{random.randint(1000, 9999)}",
            discussion_id=discussion_id,
            content=content,
            author_id=author_id,
            author_name=author_name,
            parent_reply_id=parent_reply_id
        )

        return reply

    async def get_discussion_replies(
        self,
        discussion_id: str
    ) -> List[DiscussionReply]:
        """Get all replies for a discussion"""

        return []


class ChallengeManager:
    """Manage reading challenges"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_challenge(
        self,
        name: str,
        description: str,
        creator_id: str,
        challenge_type: str,
        target_value: int,
        start_date: datetime,
        end_date: Optional[datetime] = None
    ) -> BookChallenge:
        """Create a reading challenge"""

        challenge = BookChallenge(
            challenge_id=f"challenge_{random.randint(1000, 9999)}",
            name=name,
            description=description,
            creator_id=creator_id,
            challenge_type=challenge_type,
            target_value=target_value,
            start_date=start_date,
            end_date=end_date
        )

        return challenge

    async def join_challenge(
        self,
        challenge_id: str,
        user_id: str
    ) -> ChallengeProgress:
        """Join a challenge"""

        progress = ChallengeProgress(
            progress_id=f"progress_{random.randint(1000, 9999)}",
            challenge_id=challenge_id,
            user_id=user_id
        )

        return progress

    async def update_progress(
        self,
        progress_id: str,
        novel_id: str,
        increment: int = 1
    ) -> ChallengeProgress:
        """Update challenge progress"""

        progress = ChallengeProgress(
            progress_id=progress_id,
            challenge_id="",
            user_id="",
            current_value=increment
        )

        return progress


class BuddyReadingManager:
    """Manage buddy reading"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def start_buddy_reading(
        self,
        user1_id: str,
        user1_name: str,
        user2_id: str,
        user2_name: str,
        novel_id: str,
        novel_title: str
    ) -> BuddyReading:
        """Start buddy reading"""

        buddy = BuddyReading(
            buddy_id=f"buddy_{random.randint(1000, 9999)}",
            user1_id=user1_id,
            user1_name=user1_name,
            user2_id=user2_id,
            user2_name=user2_name,
            novel_id=novel_id,
            novel_title=novel_title
        )

        return buddy

    async def update_progress(
        self,
        buddy_id: str,
        user_id: str,
        chapter_number: int
    ) -> BuddyReading:
        """Update buddy's progress"""

        buddy = BuddyReading(
            buddy_id=buddy_id,
            user1_id="",
            user2_id=""
        )

        return buddy

    async def get_sync_status(
        self,
        buddy_id: str
    ) -> Dict[str, Any]:
        """Get sync status between buddies"""

        return {
            "user1_chapter": 5,
            "user2_chapter": 3,
            "chapter_difference": 2,
            "next_checkpoint": 5
        }


class SocialReadingSystem:
    """Main social reading system"""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.club_manager = BookClubManager(db)
        self.session_manager = ReadingSessionManager(db)
        self.discussion_manager = DiscussionManager(db)
        self.challenge_manager = ChallengeManager(db)
        self.buddy_manager = BuddyReadingManager(db)

    async def create_book_club(
        self,
        name: str,
        description: str,
        creator_id: str,
        creator_name: str,
        club_type: ClubType = ClubType.PUBLIC
    ) -> BookClub:
        """Create a new book club"""

        return await self.club_manager.create_club(
            name=name,
            description=description,
            creator_id=creator_id,
            creator_name=creator_name,
            club_type=club_type
        )

    async def join_book_club(
        self,
        club_id: str,
        user_id: str,
        user_name: str
    ) -> ClubMembership:
        """Join a book club"""

        return await self.club_manager.join_club(
            club_id=club_id,
            user_id=user_id,
            user_name=user_name
        )

    async def start_reading_session(
        self,
        club_id: str,
        novel_id: str,
        novel_title: str,
        start_chapter: int,
        end_chapter: int
    ) -> ReadingSession:
        """Start a group reading session"""

        return await self.session_manager.create_session(
            club_id=club_id,
            novel_id=novel_id,
            novel_title=novel_title,
            start_chapter=start_chapter,
            end_chapter=end_chapter,
            start_date=datetime.utcnow()
        )

    async def create_discussion(
        self,
        club_id: str,
        title: str,
        content: str,
        author_id: str,
        author_name: str,
        chapter_number: Optional[int] = None
    ) -> Discussion:
        """Create a club discussion"""

        return await self.discussion_manager.create_discussion(
            club_id=club_id,
            title=title,
            content=content,
            author_id=author_id,
            author_name=author_name,
            chapter_number=chapter_number
        )

    async def reply_to_discussion(
        self,
        discussion_id: str,
        content: str,
        author_id: str,
        author_name: str
    ) -> DiscussionReply:
        """Reply to a discussion"""

        return await self.discussion_manager.add_reply(
            discussion_id=discussion_id,
            content=content,
            author_id=author_id,
            author_name=author_name
        )

    async def create_challenge(
        self,
        name: str,
        description: str,
        creator_id: str,
        challenge_type: str,
        target_value: int,
        end_date: Optional[datetime] = None
    ) -> BookChallenge:
        """Create a reading challenge"""

        return await self.challenge_manager.create_challenge(
            name=name,
            description=description,
            creator_id=creator_id,
            challenge_type=challenge_type,
            target_value=target_value,
            start_date=datetime.utcnow(),
            end_date=end_date
        )

    async def join_challenge(
        self,
        challenge_id: str,
        user_id: str
    ) -> ChallengeProgress:
        """Join a reading challenge"""

        return await self.challenge_manager.join_challenge(
            challenge_id=challenge_id,
            user_id=user_id
        )

    async def start_buddy_reading(
        self,
        user1_id: str,
        user1_name: str,
        user2_id: str,
        user2_name: str,
        novel_id: str,
        novel_title: str
    ) -> BuddyReading:
        """Start buddy reading with a friend"""

        return await self.buddy_manager.start_buddy_reading(
            user1_id=user1_id,
            user1_name=user1_name,
            user2_id=user2_id,
            user2_name=user2_name,
            novel_id=novel_id,
            novel_title=novel_title
        )

    async def update_buddy_progress(
        self,
        buddy_id: str,
        user_id: str,
        chapter_number: int
    ) -> BuddyReading:
        """Update progress in buddy reading"""

        return await self.buddy_manager.update_progress(
            buddy_id=buddy_id,
            user_id=user_id,
            chapter_number=chapter_number
        )

    async def share_passage(
        self,
        novel_id: str,
        chapter_number: int,
        start_position: int,
        end_position: int,
        text: str,
        shared_by: str,
        shared_by_name: str,
        note: str = ""
    ) -> SharedPassage:
        """Share a passage with the community"""

        passage = SharedPassage(
            passage_id=f"passage_{random.randint(1000, 9999)}",
            novel_id=novel_id,
            chapter_number=chapter_number,
            start_position=start_position,
            end_position=end_position,
            text=text,
            shared_by=shared_by,
            shared_by_name=shared_by_name,
            note=note
        )

        return passage

    async def recommend_book(
        self,
        club_id: str,
        novel_id: str,
        recommended_by: str,
        recommended_by_name: str,
        reason: str
    ) -> BookRecommendation:
        """Recommend a book to club"""

        recommendation = BookRecommendation(
            recommendation_id=f"rec_{random.randint(1000, 9999)}",
            club_id=club_id,
            novel_id=novel_id,
            recommended_by=recommended_by,
            recommended_by_name=recommended_by_name,
            reason=reason
        )

        return recommendation
