"""Reader Social Interaction and Community System"""

from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import random
from sqlalchemy.ext.asyncio import AsyncSession


class InteractionType(str, Enum):
    LIKE = "like"
    COMMENT = "comment"
    SHARE = "share"
    BOOKMARK = "bookmark"
    FOLLOW = "follow"
    REVIEW = "review"
    QUOTE = "quote"  # Quote a passage
    HIGHLIGHT = "highlight"  # Highlight text
    RECOMMEND = "recommend"


class CommunityEventType(str, Enum):
    READING_CHALLENGE = "reading_challenge"
    WRITING_PROMPT = "writing_prompt"
    DISCUSSION = "discussion"
    BOOK_CLUB = "book_club"
    COMMUNITY_EVENT = "community_event"
    AUTHOR_QA = "author_qa"


@dataclass
class Comment:
    """A comment on a novel or chapter"""
    comment_id: str
    novel_id: str
    user_id: str
    chapter_number: Optional[int] = None

    # Content
    content: str = ""
    parent_comment_id: Optional[str] = None  # For replies
    
    # Engagement
    likes: int = 0
    replies: int = 0
    
    # Quality
    quality_score: float = 0.0  # AI-assessed quality
    spoiler: bool = False
    
    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: Optional[datetime] = None
    edited: bool = False


@dataclass
class SocialInteraction:
    """A social interaction (like, bookmark, etc.)"""
    interaction_id: str
    user_id: str
    target_type: str  # "novel", "chapter", "comment", "user"
    target_id: str
    interaction_type: InteractionType
    
    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)
    notes: str = ""  # For bookmarks, includes user notes


@dataclass
class UserFollow:
    """User following another user (author)"""
    follow_id: str
    follower_id: str
    following_id: str  # Usually an author
    
    # Notification
    notify_new_chapters: bool = True
    notify_new_novels: bool = True
    
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class CommunityEvent:
    """A community event"""
    event_id: str
    event_type: CommunityEventType
    title: str
    description: str = ""
    
    # Timing
    start_date: datetime = None
    end_date: datetime = None
    
    # Participants
    participants: List[str] = field(default_factory=list)
    max_participants: int = 0
    
    # Status
    status: str = "upcoming"  # "upcoming", "ongoing", "completed", "cancelled"
    
    # Results
    outcomes: List[str] = field(default_factory=list)
    
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class ReadingChallenge:
    """A reading challenge for the community"""
    challenge_id: str
    title: str
    description: str = ""
    
    # Challenge details
    target_novels: List[str] = field(default_factory=list)
    target_word_count: int = 0
    target_duration_days: int = 0
    
    # Participants
    participants: List[str] = field(default_factory=list)
    completions: List[str] = field(default_factory=list)
    
    # Timeline
    start_date: datetime = None
    end_date: datetime = None
    
    # Rewards
    rewards: List[str] = field(default_factory=list)
    
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class DiscussionThread:
    """A discussion thread"""
    thread_id: str
    novel_id: str
    title: str = ""
    description: str = ""
    
    # Content
    initial_post: str = ""
    category: str = ""  # "plot", "characters", "theories", etc.
    
    # Participants
    participants: List[str] = field(default_factory=list)
    
    # Engagement
    views: int = 0
    active: bool = True
    
    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)
    last_activity: datetime = field(default_factory=datetime.utcnow)


@dataclass
class SocialStats:
    """Social statistics for a user or novel"""
    stats_id: str
    entity_type: str  # "user" or "novel"
    entity_id: str = ""
    
    # Counts
    followers: int = 0
    following: int = 0
    total_likes: int = 0
    total_comments: int = 0
    total_shares: int = 0
    total_bookmarks: int = 0
    
    # Engagement rate
    avg_likes_per_post: float = 0.0
    comment_ratio: float = 0.0
    
    # Influence
    influence_score: float = 0.0  # 0-1
    
    updated_at: datetime = field(default_factory=datetime.utcnow)


class SocialCommunitySystem:
    """Reader social interaction and community system"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def post_comment(
        self,
        user_id: str,
        novel_id: str,
        content: str,
        chapter_number: Optional[int] = None
    ) -> Comment:
        """Post a comment on a novel or chapter"""
        return Comment(
            comment_id=f"comment_{random.randint(1000, 9999)}",
            novel_id=novel_id,
            chapter_number=chapter_number,
            user_id=user_id,
            content=content
        )

    async def reply_to_comment(
        self,
        comment_id: str,
        user_id: str,
        reply_content: str
    ) -> Comment:
        """Reply to a comment"""
        return Comment(
            comment_id=f"comment_{random.randint(1000, 9999)}",
            novel_id="",
            user_id=user_id,
            content=reply_content,
            parent_comment_id=comment_id
        )

    async def record_interaction(
        self,
        user_id: str,
        target_type: str,
        target_id: str,
        interaction_type: InteractionType
    ) -> SocialInteraction:
        """Record a social interaction"""
        return SocialInteraction(
            interaction_id=f"interact_{random.randint(1000, 9999)}",
            user_id=user_id,
            target_type=target_type,
            target_id=target_id,
            interaction_type=interaction_type
        )

    async def follow_user(
        self,
        follower_id: str,
        following_id: str
    ) -> UserFollow:
        """Follow a user (usually an author)"""
        return UserFollow(
            follow_id=f"follow_{random.randint(1000, 9999)}",
            follower_id=follower_id,
            following_id=following_id
        )

    async def unfollow_user(
        self,
        follower_id: str,
        following_id: str
    ) -> bool:
        """Unfollow a user"""
        return True

    async def create_community_event(
        self,
        event_type: CommunityEventType,
        title: str,
        description: str,
        start_date: datetime,
        max_participants: int = 0
    ) -> CommunityEvent:
        """Create a community event"""
        return CommunityEvent(
            event_id=f"event_{random.randint(1000, 9999)}",
            event_type=event_type,
            title=title,
            description=description,
            start_date=start_date,
            max_participants=max_participants
        )

    async def join_event(
        self,
        event_id: str,
        user_id: str
    ) -> bool:
        """Join a community event"""
        return True

    async def create_reading_challenge(
        self,
        title: str,
        description: str,
        target_novels: List[str],
        duration_days: int
    ) -> ReadingChallenge:
        """Create a reading challenge"""
        return ReadingChallenge(
            challenge_id=f"challenge_{random.randint(1000, 9999)}",
            title=title,
            description=description,
            target_novels=target_novels,
            target_duration_days=duration_days
        )

    async def join_challenge(
        self,
        challenge_id: str,
        user_id: str
    ) -> bool:
        """Join a reading challenge"""
        return True

    async def update_challenge_progress(
        self,
        challenge_id: str,
        user_id: str,
        progress: float
    ) -> bool:
        """Update user's progress in a challenge"""
        return True

    async def create_discussion_thread(
        self,
        novel_id: str,
        title: str,
        initial_post: str,
        category: str
    ) -> DiscussionThread:
        """Create a discussion thread"""
        return DiscussionThread(
            thread_id=f"thread_{random.randint(1000, 9999)}",
            novel_id=novel_id,
            title=title,
            initial_post=initial_post,
            category=category
        )

    async def post_to_discussion(
        self,
        thread_id: str,
        user_id: str,
        content: str
    ) -> bool:
        """Post to a discussion thread"""
        return True

    async def get_social_stats(
        self,
        entity_type: str,
        entity_id: str
    ) -> SocialStats:
        """Get social statistics for a user or novel"""
        return SocialStats(
            stats_id=f"stats_{random.randint(1000, 9999)}",
            entity_type=entity_type,
            entity_id=entity_id
        )

    async def get_trending_discussions(
        self,
        novel_id: str,
        limit: int = 10
    ) -> List[DiscussionThread]:
        """Get trending discussion threads"""
        return []

    async def suggest_connections(
        self,
        user_id: str
    ) -> List[str]:
        """Suggest users with similar interests"""
        return []

    async def notify_interaction(
        self,
        interaction_id: str,
        notified_user_id: str
    ) -> bool:
        """Notify user about interaction"""
        return True

    async def moderate_content(
        self,
        content_type: str,
        content_id: str
    ) -> Tuple[bool, List[str]]:
        """Moderate user content for quality and appropriateness"""
        return True, []

    async def get_user_feed(
        self,
        user_id: str,
        limit: int = 20
    ) -> List[Dict]:
        """Get personalized social feed for user"""
        return []

    async def generate_community_report(
        self,
        novel_id: str
    ) -> Dict:
        """Generate community engagement report for a novel"""
        return {
            "total_comments": 0,
            "total_likes": 0,
            "active_discussions": 0,
            "top_contributors": [],
            "engagement_rate": 0.0
        }

    async def recommend_social_actions(
        self,
        user_id: str
    ) -> List[str]:
        """Suggest social actions to increase engagement"""
        return []

    async def get_follower_network(
        self,
        user_id: str,
        depth: int = 2
    ) -> Dict:
        """Get follower network visualization data"""
        return {
            "nodes": [],
            "edges": [],
            "communities": []
        }

    async def create_book_club(
        self,
        novel_id: str,
        name: str,
        description: str = ""
    ) -> CommunityEvent:
        """Create a book club for a novel"""
        return CommunityEvent(
            event_id=f"club_{random.randint(1000, 9999)}",
            event_type=CommunityEventType.BOOK_CLUB,
            title=name,
            description=description
        )

    async def get_community_health(
        self,
        novel_id: str
    ) -> Dict:
        """Analyze community health and engagement"""
        return {
            "active_members": 0,
            "engagement_score": 0.0,
            "growth_rate": 0.0,
            "health_status": "healthy"
        }

    async def send_community_notification(
        self,
        community_type: str,
        target_users: List[str],
        message: str
    ) -> int:
        """Send notification to community members"""
        return 0

    async def get_user_social_profile(
        self,
        user_id: str
    ) -> Dict:
        """Get user's social profile and activity"""
        return {
            "username": "",
            "bio": "",
            "followers": 0,
            "following": 0,
            "total_contributions": 0,
            "badges": []
        }
