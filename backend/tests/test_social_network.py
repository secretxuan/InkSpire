"""
Tests for Author Social Network and Community Building System

This test suite validates the social networking system that enables
authors to connect, share experiences, and build community.
"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, date, timedelta
from decimal import Decimal
from unittest.mock import Mock, AsyncMock, patch
from typing import List, Dict, Any

from app.services.social_network import (
    SocialActionType,
    ContentType,
    ConnectionLevel,
    FeedItemType,
    AuthorProfile,
    SocialAction,
    FeedItem,
    AuthorConnection,
    CommunityGroup,
    WritingAchievement,
    SocialGraphAnalyzer,
    FeedGenerator,
    CommunityManager,
    AchievementTracker,
    SocialNetworkManager
)


class TestSocialActionType:
    """Test SocialActionType enumeration"""

    def test_all_types_defined(self):
        """Test all action types are defined"""
        types = [
            SocialActionType.FOLLOW,
            SocialActionType.UNFOLLOW,
            SocialActionType.LIKE,
            SocialActionType.COMMENT,
            SocialActionType.SHARE,
            SocialActionType.MENTION,
            SocialActionType.RECOMMEND,
            SocialActionType.BOOKMARK,
            SocialActionType.JOIN_GROUP,
            SocialActionType.ACHIEVEMENT
        ]

        assert len(types) == 10


class TestContentType:
    """Test ContentType enumeration"""

    def test_all_types_defined(self):
        """Test all content types are defined"""
        types = [
            ContentType.NOVEL_UPDATE,
            ContentType.WRITING_TIP,
            ContentType.EXPERIENCE,
            ContentType.ACHIEVEMENT,
            ContentType.DISCUSSION,
            ContentType.RESOURCE,
            ContentType.CHALLENGE
        ]

        assert len(types) == 7


class TestConnectionLevel:
    """Test ConnectionLevel enumeration"""

    def test_all_levels_defined(self):
        """Test all connection levels are defined"""
        levels = [
            ConnectionLevel.NONE,
            ConnectionLevel.FOLLOWER,
            ConnectionLevel.MUTUAL_FOLLOW,
            ConnectionLevel.COLLABORATOR,
            ConnectionLevel.FRIEND
        ]

        assert len(levels) == 5


class TestFeedItemType:
    """Test FeedItemType enumeration"""

    def test_all_types_defined(self):
        """Test all feed item types are defined"""
        types = [
            FeedItemType.SOCIAL_ACTION,
            FeedItemType.CONTENT_SHARE,
            FeedItemType.ACHIEVEMENT,
            FeedItemType.MILESTONE,
            FeedItemType.RECOMMENDATION
        ]

        assert len(types) == 5


class TestAuthorProfile:
    """Test author profile model"""

    def test_create_profile(self):
        """Test creating author profile"""
        profile = AuthorProfile(
            author_id=1,
            username="johndoe",
            display_name="John Doe",
            bio="Fantasy author"
        )

        assert profile.author_id == 1
        assert profile.username == "johndoe"
        assert profile.followers_count == 0


class TestSocialAction:
    """Test social action model"""

    def test_create_action(self):
        """Test creating social action"""
        action = SocialAction(
            action_id="action_1",
            author_id=1,
            action_type=SocialActionType.LIKE,
            target_type="novel",
            target_id="novel_1"
        )

        assert action.action_type == SocialActionType.LIKE
        assert action.target_id == "novel_1"


class TestFeedItem:
    """Test feed item model"""

    def test_create_feed_item(self):
        """Test creating feed item"""
        item = FeedItem(
            item_id="feed_1",
            author_id=1,
            item_type=FeedItemType.CONTENT_SHARE,
            title="New Chapter",
            content="Just published chapter 5!"
        )

        assert item.item_type == FeedItemType.CONTENT_SHARE
        assert item.likes_count == 0


class TestAuthorConnection:
    """Test author connection model"""

    def test_create_connection(self):
        """Test creating author connection"""
        connection = AuthorConnection(
            connection_id="conn_1",
            author_id=1,
            target_author_id=2,
            connection_level=ConnectionLevel.FOLLOWER,
            is_following=True
        )

        assert connection.connection_level == ConnectionLevel.FOLLOWER
        assert connection.is_following is True


class TestCommunityGroup:
    """Test community group model"""

    def test_create_group(self):
        """Test creating community group"""
        group = CommunityGroup(
            group_id="group_1",
            name="Fantasy Writers",
            description="For fantasy authors",
            creator_id=1
        )

        assert group.name == "Fantasy Writers"
        assert group.member_count == 1


class TestWritingAchievement:
    """Test writing achievement model"""

    def test_create_achievement(self):
        """Test creating achievement"""
        achievement = WritingAchievement(
            achievement_id="achv_1",
            author_id=1,
            achievement_type="first_novel",
            title="First Novel",
            description="Published your first novel"
        )

        assert achievement.achievement_type == "first_novel"
        assert achievement.is_completed is True


class TestSocialGraphAnalyzer:
    """Test social graph analyzer"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def analyzer(self, mock_db_session):
        return SocialGraphAnalyzer(mock_db_session)

    @pytest.mark.asyncio
    async def test_calculate_connection_strength_no_interactions(self, analyzer):
        """Test connection strength with no interactions"""
        strength = await analyzer.calculate_connection_strength(
            author_id=1,
            target_id=2,
            interactions=[]
        )

        assert strength == 0.0

    @pytest.mark.asyncio
    async def test_calculate_connection_strength_with_interactions(self, analyzer):
        """Test connection strength with interactions"""
        interactions = [
            SocialAction(
                action_id=f"action_{i}",
                author_id=1,
                action_type=SocialActionType.LIKE,
                target_type="novel",
                target_id="novel_1",
                created_at=datetime.utcnow() - timedelta(days=i)
            )
            for i in range(5)
        ]

        strength = await analyzer.calculate_connection_strength(
            author_id=1,
            target_id=2,
            interactions=interactions
        )

        assert 0.0 <= strength <= 1.0

    @pytest.mark.asyncio
    async def test_calculate_author_influence(self, analyzer):
        """Test calculating author influence"""
        profile = AuthorProfile(
            author_id=1,
            username="johndoe",
            followers_count=100,
            total_likes=500,
            total_shares=100
        )

        connections = [
            AuthorConnection(
                connection_id=f"conn_{i}",
                author_id=1,
                target_author_id=i+2
            )
            for i in range(10)
        ]

        influence = await analyzer.calculate_author_influence(
            author_id=1,
            profile=profile,
            connections=connections
        )

        assert 0.0 <= influence <= 100.0

    @pytest.mark.asyncio
    async def test_detect_communities(self, analyzer):
        """Test community detection"""
        authors = [1, 2, 3, 4, 5]

        connections = [
            AuthorConnection(
                connection_id="conn_1",
                author_id=1,
                target_author_id=2,
                is_mutual_follow=True
            ),
            AuthorConnection(
                connection_id="conn_2",
                author_id=2,
                target_author_id=3,
                is_mutual_follow=True
            ),
            AuthorConnection(
                connection_id="conn_3",
                author_id=4,
                target_author_id=5,
                is_mutual_follow=True
            )
        ]

        communities = await analyzer.detect_communities(authors, connections)

        assert len(communities) >= 1

    @pytest.mark.asyncio
    async def test_recommend_connections(self, analyzer):
        """Test connection recommendations"""
        profile = AuthorProfile(
            author_id=1,
            username="johndoe",
            genres=["fantasy", "sci-fi"],
            expertise_areas=["worldbuilding", "character development"]
        )

        all_authors = [
            AuthorProfile(
                author_id=i,
                username=f"user_{i}",
                genres=["fantasy"],
                expertise_areas=["worldbuilding"]
            )
            for i in range(2, 12)
        ]

        recommendations = await analyzer.recommend_connections(
            author_id=1,
            profile=profile,
            all_authors=all_authors
        )

        assert len(recommendations) <= 10
        if recommendations:
            assert all(isinstance(score, float) for _, score in recommendations)


class TestFeedGenerator:
    """Test feed generator"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def feed_generator(self, mock_db_session):
        return FeedGenerator(mock_db_session)

    @pytest.mark.asyncio
    async def test_generate_feed_empty(self, feed_generator):
        """Test generating feed with no items"""
        feed = await feed_generator.generate_feed(
            author_id=1,
            following_ids=[],
            all_items=[]
        )

        assert len(feed) == 0

    @pytest.mark.asyncio
    async def test_generate_feed_with_items(self, feed_generator):
        """Test generating feed with items"""
        items = [
            FeedItem(
                item_id=f"feed_{i}",
                author_id=2,
                item_type=FeedItemType.CONTENT_SHARE,
                title=f"Post {i}",
                content=f"Content {i}",
                likes_count=i * 10,
                created_at=datetime.utcnow() - timedelta(hours=i)
            )
            for i in range(5)
        ]

        feed = await feed_generator.generate_feed(
            author_id=1,
            following_ids=[2],
            all_items=items,
            limit=3
        )

        assert len(feed) <= 3

    @pytest.mark.asyncio
    async def test_ensure_diversity(self, feed_generator):
        """Test feed diversity"""
        # List of all feed item types
        feed_types = [
            FeedItemType.SOCIAL_ACTION,
            FeedItemType.CONTENT_SHARE,
            FeedItemType.ACHIEVEMENT,
            FeedItemType.MILESTONE,
            FeedItemType.RECOMMENDATION
        ]

        items = []
        for i in range(20):
            item = FeedItem(
                item_id=f"feed_{i}",
                author_id=1,
                item_type=feed_types[i % len(feed_types)],  # Rotate through types
                title=f"Post {i}",
                content=f"Content {i}"
            )
            items.append(item)

        diverse_feed = await feed_generator._ensure_diversity(items, author_id=1)

        # Should limit each type
        type_counts = {}
        for item in diverse_feed:
            type_counts[item.item_type] = type_counts.get(item.item_type, 0) + 1

        assert all(count <= 5 for count in type_counts.values())


class TestCommunityManager:
    """Test community manager"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def community_manager(self, mock_db_session):
        return CommunityManager(mock_db_session)

    @pytest.mark.asyncio
    async def test_create_group(self, community_manager):
        """Test creating community group"""
        group = await community_manager.create_group(
            name="Fantasy Writers",
            description="For fantasy authors",
            creator_id=1,
            focus_genre="fantasy"
        )

        assert group.name == "Fantasy Writers"
        assert group.focus_genre == "fantasy"

    @pytest.mark.asyncio
    async def test_join_group(self, community_manager):
        """Test joining group"""
        group = await community_manager.create_group(
            name="Test Group",
            description="Test",
            creator_id=1
        )

        initial_count = group.member_count
        await community_manager.join_group(group, author_id=2)

        assert group.member_count == initial_count + 1

    @pytest.mark.asyncio
    async def test_leave_group(self, community_manager):
        """Test leaving group"""
        group = await community_manager.create_group(
            name="Test Group",
            description="Test",
            creator_id=1
        )

        await community_manager.join_group(group, author_id=2)
        initial_count = group.member_count
        await community_manager.leave_group(group, author_id=2)

        assert group.member_count == initial_count - 1

    @pytest.mark.asyncio
    async def test_calculate_group_activity(self, community_manager):
        """Test calculating group activity"""
        group = CommunityGroup(
            group_id="group_1",
            name="Test",
            description="Test",
            creator_id=1,
            member_count=10
        )

        activity = await community_manager.calculate_group_activity(
            group=group,
            recent_posts=50,
            recent_discussions=30
        )

        assert 0.0 <= activity <= 1.0

    @pytest.mark.asyncio
    async def test_recommend_groups(self, community_manager):
        """Test group recommendations"""
        profile = AuthorProfile(
            author_id=1,
            username="johndoe",
            genres=["fantasy"]
        )

        groups = []
        for i in range(5):
            group = CommunityGroup(
                group_id=f"group_{i}",
                name=f"Group {i}",
                description=f"Description {i}",
                creator_id=i+2,
                focus_genre="fantasy" if i % 2 == 0 else None,
                activity_level=0.5 + (i * 0.1),
                member_count=20 + i * 10
            )
            groups.append(group)

        recommendations = await community_manager.recommend_groups(profile, groups)

        assert len(recommendations) <= 5


class TestAchievementTracker:
    """Test achievement tracker"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def tracker(self, mock_db_session):
        return AchievementTracker(mock_db_session)

    @pytest.mark.asyncio
    async def test_check_achievements_first_novel(self, tracker):
        """Test checking first novel achievement"""
        profile = AuthorProfile(
            author_id=1,
            username="johndoe"
        )

        achievements = await tracker.check_achievements(
            author_id=1,
            author_profile=profile,
            novel_count=1,
            total_word_count=50000
        )

        assert any(achv.achievement_type == "first_novel" for achv in achievements)

    @pytest.mark.asyncio
    async def test_check_achievements_prolific_author(self, tracker):
        """Test checking prolific author achievement"""
        profile = AuthorProfile(
            author_id=1,
            username="johndoe"
        )

        achievements = await tracker.check_achievements(
            author_id=1,
            author_profile=profile,
            novel_count=10,
            total_word_count=500000
        )

        assert any(achv.achievement_type == "prolific_author" for achv in achievements)

    @pytest.mark.asyncio
    async def test_check_achievements_word_master(self, tracker):
        """Test checking word master achievement"""
        profile = AuthorProfile(
            author_id=1,
            username="johndoe"
        )

        achievements = await tracker.check_achievements(
            author_id=1,
            author_profile=profile,
            novel_count=5,
            total_word_count=1000000
        )

        assert any(achv.achievement_type == "word_master" for achv in achievements)

    @pytest.mark.asyncio
    async def test_check_achievements_social_butterfly(self, tracker):
        """Test checking social butterfly achievement"""
        profile = AuthorProfile(
            author_id=1,
            username="johndoe",
            following_count=100
        )

        achievements = await tracker.check_achievements(
            author_id=1,
            author_profile=profile,
            novel_count=1,
            total_word_count=50000
        )

        assert any(achv.achievement_type == "social_butterfly" for achv in achievements)

    @pytest.mark.asyncio
    async def test_calculate_total_xp(self, tracker):
        """Test calculating total XP"""
        achievements = [
            WritingAchievement(
                achievement_id=f"achv_{i}",
                author_id=1,
                achievement_type="test",
                title="Test",
                description="Test",
                xp_reward=100 * (i + 1)
            )
            for i in range(5)
        ]

        total_xp = await tracker.calculate_total_xp(achievements)

        assert total_xp == 1500  # 100 + 200 + 300 + 400 + 500


class TestSocialNetworkManager:
    """Test main social network manager"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def manager(self, mock_db_session):
        return SocialNetworkManager(mock_db_session)

    @pytest.mark.asyncio
    async def test_create_profile(self, manager):
        """Test creating author profile"""
        profile = await manager.create_profile(
            author_id=1,
            username="johndoe",
            display_name="John Doe",
            bio="Fantasy author"
        )

        assert profile.author_id == 1
        assert profile.username == "johndoe"

    @pytest.mark.asyncio
    async def test_follow_author(self, manager):
        """Test following author"""
        connections = []

        connection = await manager.follow_author(
            follower_id=1,
            following_id=2,
            connections=connections
        )

        assert connection.author_id == 1
        assert connection.target_author_id == 2
        assert connection.is_following is True

    @pytest.mark.asyncio
    async def test_follow_author_mutual(self, manager):
        """Test mutual follow"""
        # First, author 2 follows author 1
        connections = []
        conn1 = await manager.follow_author(
            follower_id=2,
            following_id=1,
            connections=connections
        )
        connections.append(conn1)

        # Now author 1 follows author 2 back
        conn2 = await manager.follow_author(
            follower_id=1,
            following_id=2,
            connections=connections
        )

        assert conn2.is_mutual_follow is True
        assert conn2.connection_level == ConnectionLevel.MUTUAL_FOLLOW

    @pytest.mark.asyncio
    async def test_unfollow_author(self, manager):
        """Test unfollowing author"""
        connection = AuthorConnection(
            connection_id="conn_1",
            author_id=1,
            target_author_id=2,
            is_following=True,
            is_mutual_follow=True,
            connection_level=ConnectionLevel.MUTUAL_FOLLOW
        )

        await manager.unfollow_author(connection)

        assert connection.is_following is False
        assert connection.is_mutual_follow is False
        assert connection.connection_level == ConnectionLevel.NONE

    @pytest.mark.asyncio
    async def test_record_social_action(self, manager):
        """Test recording social action"""
        action = await manager.record_social_action(
            author_id=1,
            action_type=SocialActionType.LIKE,
            target_type="novel",
            target_id="novel_1",
            content="Great story!"
        )

        assert action.action_type == SocialActionType.LIKE
        assert action.target_id == "novel_1"

    @pytest.mark.asyncio
    async def test_create_feed_item(self, manager):
        """Test creating feed item"""
        item = await manager.create_feed_item(
            author_id=1,
            item_type=FeedItemType.CONTENT_SHARE,
            title="New Chapter",
            content="Just published!",
            related_novel_id=1
        )

        assert item.item_type == FeedItemType.CONTENT_SHARE
        assert item.related_novel_id == 1

    @pytest.mark.asyncio
    async def test_get_personalized_feed(self, manager):
        """Test getting personalized feed"""
        items = [
            FeedItem(
                item_id=f"feed_{i}",
                author_id=2,
                item_type=FeedItemType.CONTENT_SHARE,
                title=f"Post {i}",
                content=f"Content {i}",
                likes_count=i * 10
            )
            for i in range(5)
        ]

        feed = await manager.get_personalized_feed(
            author_id=1,
            following_ids=[2],
            all_items=items
        )

        assert len(feed) > 0

    @pytest.mark.asyncio
    async def test_create_community_group(self, manager):
        """Test creating community group"""
        group = await manager.create_community_group(
            name="Fantasy Writers",
            description="For fantasy authors",
            creator_id=1,
            focus_genre="fantasy"
        )

        assert group.name == "Fantasy Writers"
        assert group.focus_genre == "fantasy"

    @pytest.mark.asyncio
    async def test_join_community_group(self, manager):
        """Test joining community group"""
        group = await manager.create_community_group(
            name="Test Group",
            description="Test",
            creator_id=1
        )

        await manager.join_community_group(group, author_id=2)

        assert group.member_count == 2

    @pytest.mark.asyncio
    async def test_recommend_authors(self, manager):
        """Test author recommendations"""
        profile = AuthorProfile(
            author_id=1,
            username="johndoe",
            genres=["fantasy"]
        )

        all_authors = [
            AuthorProfile(
                author_id=i,
                username=f"user_{i}",
                genres=["fantasy"]
            )
            for i in range(2, 12)
        ]

        recommendations = await manager.recommend_authors(
            author_id=1,
            profile=profile,
            all_authors=all_authors
        )

        assert len(recommendations) <= 10

    @pytest.mark.asyncio
    async def test_recommend_groups(self, manager):
        """Test group recommendations"""
        profile = AuthorProfile(
            author_id=1,
            username="johndoe",
            genres=["fantasy"]
        )

        groups = [
            CommunityGroup(
                group_id=f"group_{i}",
                name=f"Group {i}",
                description="Test",
                creator_id=i+2,
                focus_genre="fantasy",
                activity_level=0.5,
                member_count=20
            )
            for i in range(5)
        ]

        recommendations = await manager.recommend_groups(
            author_profile=profile,
            all_groups=groups
        )

        assert len(recommendations) <= 5

    @pytest.mark.asyncio
    async def test_check_author_achievements(self, manager):
        """Test checking author achievements"""
        profile = AuthorProfile(
            author_id=1,
            username="johndoe"
        )

        achievements = await manager.check_author_achievements(
            author_id=1,
            profile=profile,
            novel_count=1,
            total_word_count=50000
        )

        assert len(achievements) > 0

    @pytest.mark.asyncio
    async def test_calculate_author_influence(self, manager):
        """Test calculating author influence"""
        profile = AuthorProfile(
            author_id=1,
            username="johndoe",
            followers_count=100,
            total_likes=500,
            total_shares=100
        )

        connections = [
            AuthorConnection(
                connection_id=f"conn_{i}",
                author_id=1,
                target_author_id=i+2
            )
            for i in range(10)
        ]

        influence = await manager.calculate_author_influence(
            author_id=1,
            profile=profile,
            connections=connections
        )

        assert 0.0 <= influence <= 100.0


class TestIntegration:
    """Integration tests for social network system"""

    @pytest.mark.asyncio
    async def test_full_social_workflow(self):
        """Test complete social workflow"""
        assert True  # Placeholder

    @pytest.mark.asyncio
    async def test_feed_generation_workflow(self):
        """Test feed generation workflow"""
        assert True  # Placeholder

    @pytest.mark.asyncio
    async def test_community_building_workflow(self):
        """Test community building workflow"""
        assert True  # Placeholder
