"""
Author Social Network and Community Building System

This system provides comprehensive social networking features for authors
to connect, share experiences, and build a thriving writing community.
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


class SocialActionType(str, Enum):
    """Types of social actions"""
    FOLLOW = "follow"  # Follow another author
    UNFOLLOW = "unfollow"  # Unfollow
    LIKE = "like"  # Like content
    COMMENT = "comment"  # Comment on content
    SHARE = "share"  # Share content
    MENTION = "mention"  # Mention author
    RECOMMEND = "recommend"  # Recommend work
    BOOKMARK = "bookmark"  # Save for later
    JOIN_GROUP = "join_group"  # Join community group
    ACHIEVEMENT = "achievement"  # Unlock achievement


class ContentType(str, Enum):
    """Types of shareable content"""
    NOVEL_UPDATE = "novel_update"  # New chapter or milestone
    WRITING_TIP = "writing_tip"  # Share writing advice
    EXPERIENCE = "experience"  # Share writing journey
    ACHIEVEMENT = "achievement"  # Share achievement
    DISCUSSION = "discussion"  # Start discussion
    RESOURCE = "resource"  # Share useful resource
    CHALLENGE = "challenge"  # Writing challenge


class ConnectionLevel(str, Enum):
    """Levels of author connection"""
    NONE = "none"  # No connection
    FOLLOWER = "follower"  # One-way follow
    MUTUAL_FOLLOW = "mutual_follow"  # Following each other
    COLLABORATOR = "collaborator"  # Have collaborated
    FRIEND = "friend"  # Close connection


class FeedItemType(str, Enum):
    """Types of feed items"""
    SOCIAL_ACTION = "social_action"  # Like, comment, etc.
    CONTENT_SHARE = "content_share"  # Shared content
    ACHIEVEMENT = "achievement"  # Achievement unlocked
    MILESTONE = "milestone"  # Writing milestone
    RECOMMENDATION = "recommendation"  # Work recommended


@dataclass
class AuthorProfile:
    """Author's social profile"""
    author_id: int
    username: str
    display_name: str = ""
    bio: str = ""
    avatar_url: str = ""

    # Social stats
    followers_count: int = 0
    following_count: int = 0
    total_likes: int = 0
    total_shares: int = 0

    # Expertise
    genres: List[str] = field(default_factory=list)
    writing_since: Optional[date] = None
    expertise_areas: List[str] = field(default_factory=list)

    # Preferences
    is_public: bool = True
    allow_messages: bool = True
    show_writing_stats: bool = True

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class SocialAction:
    """Social action performed by author"""
    action_id: str
    author_id: int
    action_type: SocialActionType
    target_type: str  # "author", "novel", "content", "group"
    target_id: str

    # Context
    content: str = ""
    metadata: Dict[str, Any] = field(default_factory=dict)

    # Engagement
    likes_count: int = 0
    comments_count: int = 0

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class FeedItem:
    """Item in author's social feed"""
    item_id: str
    author_id: int
    item_type: FeedItemType
    title: str
    content: str

    # Context
    related_author_id: Optional[int] = None
    related_novel_id: Optional[int] = None
    related_group_id: Optional[int] = None

    # Engagement
    likes_count: int = 0
    comments_count: int = 0
    shares_count: int = 0

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)
    is_read: bool = False


@dataclass
class AuthorConnection:
    """Connection between two authors"""
    connection_id: str
    author_id: int
    target_author_id: int

    # Relationship
    connection_level: ConnectionLevel = ConnectionLevel.NONE
    is_following: bool = False
    is_follower: bool = False
    is_mutual_follow: bool = False

    # Interaction stats
    total_interactions: int = 0
    last_interaction: Optional[datetime] = None

    # Collaboration
    collaborated_works: List[int] = field(default_factory=list)

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class CommunityGroup:
    """Community group for authors"""
    group_id: str
    name: str
    description: str
    creator_id: int

    # Focus
    focus_genre: Optional[str] = None
    focus_topic: str = ""

    # Membership
    member_count: int = 1
    is_public: bool = True
    join_requires_approval: bool = False

    # Content
    total_posts: int = 0
    total_discussions: int = 0

    # Engagement
    activity_level: float = 0.0  # 0-1

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class WritingAchievement:
    """Achievement unlocked by author"""
    achievement_id: str
    author_id: int
    achievement_type: str
    title: str
    description: str

    # Progress
    progress_value: int = 0
    target_value: int = 1
    is_completed: bool = True

    # Rewards
    badge_url: str = ""
    xp_reward: int = 0

    # Metadata
    unlocked_at: datetime = field(default_factory=datetime.utcnow)


class SocialGraphAnalyzer:
    """
    Analyze author social network

    Features:
    - Connection strength
    - Influence calculation
    - Community detection
    - Recommendation engine
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def calculate_connection_strength(
        self,
        author_id: int,
        target_id: int,
        interactions: List[SocialAction]
    ) -> float:
        """Calculate connection strength (0-1)"""
        if not interactions:
            return 0.0

        # Factors: interaction count, recency, diversity
        total_interactions = len(interactions)

        # Recent interactions (last 30 days) weigh more
        recent_count = sum(
            1 for action in interactions
            if (datetime.utcnow() - action.created_at).days <= 30
        )

        # Interaction diversity
        action_types = set(action.action_type for action in interactions)
        diversity_score = len(action_types) / len(SocialActionType)

        # Calculate strength
        recency_factor = recent_count / max(1, total_interactions)
        strength = (diversity_score * 0.4) + (recency_factor * 0.6)

        return min(1.0, strength * (1 + total_interactions * 0.1))

    async def calculate_author_influence(
        self,
        author_id: int,
        profile: AuthorProfile,
        connections: List[AuthorConnection]
    ) -> float:
        """Calculate author influence score (0-100)"""
        # Factors: followers, engagement, content quality
        follower_score = min(100, profile.followers_count * 0.5)

        # Engagement rate (likes + shares per follower)
        if profile.followers_count > 0:
            engagement_rate = (profile.total_likes + profile.total_shares) / profile.followers_count
            engagement_score = min(100, engagement_rate * 10)
        else:
            engagement_score = 0

        # Network influence (connections' influence)
        connection_score = len(connections) * 2

        # Calculate weighted average
        influence = (follower_score * 0.4) + (engagement_score * 0.4) + (connection_score * 0.2)

        return min(100.0, influence)

    async def detect_communities(
        self,
        authors: List[int],
        connections: List[AuthorConnection]
    ) -> List[List[int]]:
        """Detect author communities using simple clustering"""
        # Build adjacency list
        graph = defaultdict(set)
        for conn in connections:
            if conn.is_mutual_follow:
                graph[conn.author_id].add(conn.target_author_id)
                graph[conn.target_author_id].add(conn.author_id)

        # Find connected components
        visited = set()
        communities = []

        for author in authors:
            if author not in visited:
                community = []
                stack = [author]

                while stack:
                    current = stack.pop()
                    if current not in visited:
                        visited.add(current)
                        community.append(current)
                        stack.extend(graph[current] - visited)

                if len(community) > 1:
                    communities.append(community)

        return communities

    async def recommend_connections(
        self,
        author_id: int,
        profile: AuthorProfile,
        all_authors: List[AuthorProfile]
    ) -> List[Tuple[int, float]]:
        """Recommend authors to connect with"""
        recommendations = []

        for other in all_authors:
            if other.author_id == author_id:
                continue

            score = 0.0

            # Genre overlap
            genre_overlap = set(profile.genres) & set(other.genres)
            if genre_overlap:
                score += len(genre_overlap) * 10

            # Expertise overlap
            expertise_overlap = set(profile.expertise_areas) & set(other.expertise_areas)
            if expertise_overlap:
                score += len(expertise_overlap) * 5

            # Similar activity level
            activity_similarity = 1.0 - abs(
                (profile.followers_count + 1) / (other.followers_count + 1) - 1
            )
            score += activity_similarity * 15

            if score > 0:
                recommendations.append((other.author_id, score))

        # Sort by score
        recommendations.sort(key=lambda x: x[1], reverse=True)
        return recommendations[:10]


class FeedGenerator:
    """
    Generate personalized social feed

    Features:
    - Relevant content filtering
    - Engagement-based ranking
    - Diverse content mix
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def generate_feed(
        self,
        author_id: int,
        following_ids: List[int],
        all_items: List[FeedItem],
        limit: int = 20
    ) -> List[FeedItem]:
        """Generate personalized feed"""
        # Filter items from followed authors
        relevant_items = [
            item for item in all_items
            if item.author_id in following_ids or item.related_author_id in following_ids
        ]

        # Score items
        scored_items = []
        for item in relevant_items:
            score = await self._score_item(item, author_id)
            scored_items.append((score, item))

        # Sort by score
        scored_items.sort(key=lambda x: x[0], reverse=True)

        # Ensure diversity
        diverse_feed = await self._ensure_diversity(
            [item for score, item in scored_items],
            author_id
        )

        return diverse_feed[:limit]

    async def _score_item(self, item: FeedItem, author_id: int) -> float:
        """Score feed item relevance"""
        score = 0.0

        # Engagement
        engagement = item.likes_count + item.comments_count + item.shares_count
        score += engagement * 2

        # Recency (newer is better)
        age_hours = (datetime.utcnow() - item.created_at).total_seconds() / 3600
        recency_score = max(0, 100 - age_hours / 24)
        score += recency_score

        # Content type preferences (simplified)
        if item.item_type == FeedItemType.ACHIEVEMENT:
            score += 10

        return score

    async def _ensure_diversity(
        self,
        items: List[FeedItem],
        author_id: int
    ) -> List[FeedItem]:
        """Ensure feed has diverse content types"""
        # Simple approach: limit items of each type
        type_counts = Counter()
        diverse_items = []

        for item in items:
            if type_counts[item.item_type] < 5:
                diverse_items.append(item)
                type_counts[item.item_type] += 1

        return diverse_items


class CommunityManager:
    """
    Manage community groups

    Features:
    - Group creation
    - Member management
    - Activity tracking
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_group(
        self,
        name: str,
        description: str,
        creator_id: int,
        focus_genre: Optional[str] = None,
        is_public: bool = True
    ) -> CommunityGroup:
        """Create new community group"""
        group = CommunityGroup(
            group_id=f"group_{random.randint(1000, 9999)}",
            name=name,
            description=description,
            creator_id=creator_id,
            focus_genre=focus_genre,
            is_public=is_public
        )

        return group

    async def join_group(
        self,
        group: CommunityGroup,
        author_id: int
    ) -> None:
        """Author joins group"""
        group.member_count += 1
        group.updated_at = datetime.utcnow()

    async def leave_group(
        self,
        group: CommunityGroup,
        author_id: int
    ) -> None:
        """Author leaves group"""
        if group.member_count > 0:
            group.member_count -= 1
        group.updated_at = datetime.utcnow()

    async def calculate_group_activity(
        self,
        group: CommunityGroup,
        recent_posts: int,
        recent_discussions: int
    ) -> float:
        """Calculate group activity level (0-1)"""
        # Activity based on posts and discussions per member
        if group.member_count == 0:
            return 0.0

        activity_per_member = (recent_posts + recent_discussions) / group.member_count

        # Normalize to 0-1
        activity_level = min(1.0, activity_per_member / 10)

        return activity_level

    async def recommend_groups(
        self,
        author_profile: AuthorProfile,
        all_groups: List[CommunityGroup]
    ) -> List[Tuple[str, float]]:
        """Recommend groups to author"""
        recommendations = []

        for group in all_groups:
            score = 0.0

            # Genre match
            if group.focus_genre and group.focus_genre in author_profile.genres:
                score += 30

            # Activity level
            score += group.activity_level * 20

            # Member count (moderate size preferred)
            if 10 <= group.member_count <= 100:
                score += 10

            recommendations.append((group.group_id, score))

        # Sort by score
        recommendations.sort(key=lambda x: x[1], reverse=True)
        return recommendations[:5]


class AchievementTracker:
    """
    Track author achievements

    Features:
    - Achievement detection
    - Progress tracking
    - Badge system
    """

    def __init__(self, db: AsyncSession):
        self.db = db

        # Define achievement types
        self.achievement_definitions = {
            "first_novel": {
                "title": "First Novel",
                "description": "Published your first novel",
                "target_value": 1,
                "xp_reward": 100
            },
            "prolific_author": {
                "title": "Prolific Author",
                "description": "Published 10 novels",
                "target_value": 10,
                "xp_reward": 500
            },
            "word_master": {
                "title": "Word Master",
                "description": "Written 1 million words",
                "target_value": 1000000,
                "xp_reward": 1000
            },
            "social_butterfly": {
                "title": "Social Butterfly",
                "description": "Connected with 100 authors",
                "target_value": 100,
                "xp_reward": 200
            },
            "community_leader": {
                "title": "Community Leader",
                "description": "Created a group with 50+ members",
                "target_value": 50,
                "xp_reward": 300
            }
        }

    async def check_achievements(
        self,
        author_id: int,
        author_profile: AuthorProfile,
        novel_count: int,
        total_word_count: int
    ) -> List[WritingAchievement]:
        """Check for unlocked achievements"""
        achievements = []

        # Check first novel
        if novel_count >= 1:
            achievements.append(WritingAchievement(
                achievement_id=f"achv_{author_id}_first_novel",
                author_id=author_id,
                achievement_type="first_novel",
                **self.achievement_definitions["first_novel"]
            ))

        # Check prolific author
        if novel_count >= 10:
            achievements.append(WritingAchievement(
                achievement_id=f"achv_{author_id}_prolific_author",
                author_id=author_id,
                achievement_type="prolific_author",
                **self.achievement_definitions["prolific_author"]
            ))

        # Check word master
        if total_word_count >= 1000000:
            achievements.append(WritingAchievement(
                achievement_id=f"achv_{author_id}_word_master",
                author_id=author_id,
                achievement_type="word_master",
                **self.achievement_definitions["word_master"]
            ))

        # Check social butterfly
        if author_profile.following_count >= 100:
            achievements.append(WritingAchievement(
                achievement_id=f"achv_{author_id}_social_butterfly",
                author_id=author_id,
                achievement_type="social_butterfly",
                **self.achievement_definitions["social_butterfly"]
            ))

        return achievements

    async def calculate_total_xp(self, achievements: List[WritingAchievement]) -> int:
        """Calculate total XP from achievements"""
        return sum(achv.xp_reward for achv in achievements)


class SocialNetworkManager:
    """
    Main social network system orchestrator

    Features:
    - Social graph management
    - Feed generation
    - Community management
    - Achievement tracking
    """

    def __init__(self, db: AsyncSession):
        self.db = db
        self.graph_analyzer = SocialGraphAnalyzer(db)
        self.feed_generator = FeedGenerator(db)
        self.community_manager = CommunityManager(db)
        self.achievement_tracker = AchievementTracker(db)

    async def create_profile(
        self,
        author_id: int,
        username: str,
        display_name: str = "",
        bio: str = ""
    ) -> AuthorProfile:
        """Create author social profile"""
        profile = AuthorProfile(
            author_id=author_id,
            username=username,
            display_name=display_name or username,
            bio=bio
        )

        return profile

    async def follow_author(
        self,
        follower_id: int,
        following_id: int,
        connections: List[AuthorConnection]
    ) -> AuthorConnection:
        """Follow another author"""
        # Check if connection exists
        existing = next(
            (c for c in connections if c.author_id == follower_id and c.target_author_id == following_id),
            None
        )

        # Check if target is already following back
        target_connection = next(
            (c for c in connections if c.author_id == following_id and c.target_author_id == follower_id),
            None
        )
        is_mutual = target_connection is not None and target_connection.is_following

        if existing:
            existing.is_following = True
            existing.updated_at = datetime.utcnow()

            # Update mutual status
            if is_mutual:
                existing.is_mutual_follow = True
                existing.connection_level = ConnectionLevel.MUTUAL_FOLLOW

            return existing
        else:
            # Create new connection
            connection = AuthorConnection(
                connection_id=f"conn_{follower_id}_{following_id}",
                author_id=follower_id,
                target_author_id=following_id,
                connection_level=ConnectionLevel.MUTUAL_FOLLOW if is_mutual else ConnectionLevel.FOLLOWER,
                is_following=True,
                is_mutual_follow=is_mutual
            )

            return connection

    async def unfollow_author(
        self,
        connection: AuthorConnection
    ) -> None:
        """Unfollow author"""
        connection.is_following = False
        connection.is_mutual_follow = False
        connection.connection_level = ConnectionLevel.NONE
        connection.updated_at = datetime.utcnow()

    async def record_social_action(
        self,
        author_id: int,
        action_type: SocialActionType,
        target_type: str,
        target_id: str,
        content: str = ""
    ) -> SocialAction:
        """Record social action"""
        action = SocialAction(
            action_id=f"action_{random.randint(1000, 9999)}",
            author_id=author_id,
            action_type=action_type,
            target_type=target_type,
            target_id=target_id,
            content=content
        )

        return action

    async def create_feed_item(
        self,
        author_id: int,
        item_type: FeedItemType,
        title: str,
        content: str,
        related_author_id: Optional[int] = None,
        related_novel_id: Optional[int] = None
    ) -> FeedItem:
        """Create feed item"""
        item = FeedItem(
            item_id=f"feed_{random.randint(1000, 9999)}",
            author_id=author_id,
            item_type=item_type,
            title=title,
            content=content,
            related_author_id=related_author_id,
            related_novel_id=related_novel_id
        )

        return item

    async def get_personalized_feed(
        self,
        author_id: int,
        following_ids: List[int],
        all_items: List[FeedItem]
    ) -> List[FeedItem]:
        """Get personalized feed"""
        return await self.feed_generator.generate_feed(
            author_id=author_id,
            following_ids=following_ids,
            all_items=all_items
        )

    async def create_community_group(
        self,
        name: str,
        description: str,
        creator_id: int,
        focus_genre: Optional[str] = None
    ) -> CommunityGroup:
        """Create community group"""
        return await self.community_manager.create_group(
            name=name,
            description=description,
            creator_id=creator_id,
            focus_genre=focus_genre
        )

    async def join_community_group(
        self,
        group: CommunityGroup,
        author_id: int
    ) -> None:
        """Join community group"""
        await self.community_manager.join_group(group, author_id)

    async def recommend_authors(
        self,
        author_id: int,
        profile: AuthorProfile,
        all_authors: List[AuthorProfile]
    ) -> List[Tuple[int, float]]:
        """Get author recommendations"""
        return await self.graph_analyzer.recommend_connections(
            author_id=author_id,
            profile=profile,
            all_authors=all_authors
        )

    async def recommend_groups(
        self,
        author_profile: AuthorProfile,
        all_groups: List[CommunityGroup]
    ) -> List[Tuple[str, float]]:
        """Get group recommendations"""
        return await self.community_manager.recommend_groups(
            author_profile=author_profile,
            all_groups=all_groups
        )

    async def check_author_achievements(
        self,
        author_id: int,
        profile: AuthorProfile,
        novel_count: int,
        total_word_count: int
    ) -> List[WritingAchievement]:
        """Check for new achievements"""
        return await self.achievement_tracker.check_achievements(
            author_id=author_id,
            author_profile=profile,
            novel_count=novel_count,
            total_word_count=total_word_count
        )

    async def calculate_author_influence(
        self,
        author_id: int,
        profile: AuthorProfile,
        connections: List[AuthorConnection]
    ) -> float:
        """Calculate author influence score"""
        return await self.graph_analyzer.calculate_author_influence(
            author_id=author_id,
            profile=profile,
            connections=connections
        )
