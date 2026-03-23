"""Tests for Social Community System"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from unittest.mock import AsyncMock
from app.services.social_community_system import (
    InteractionType,
    Comment,
    SocialInteraction,
    UserFollow,
    CommunityEvent,
    CommunityEventType,
    ReadingChallenge,
    DiscussionThread,
    SocialStats,
    SocialCommunitySystem
)


class TestInteractionType:
    def test_all_interaction_types(self):
        assert InteractionType.LIKE == "like"
        assert InteractionType.COMMENT == "comment"
        assert InteractionType.SHARE == "share"
        assert InteractionType.BOOKMARK == "bookmark"
        assert InteractionType.FOLLOW == "follow"
        assert InteractionType.REVIEW == "review"
        assert InteractionType.QUOTE == "quote"
        assert InteractionType.HIGHLIGHT == "highlight"
        assert InteractionType.RECOMMEND == "recommend"


class TestCommunityEventType:
    def test_all_event_types(self):
        assert CommunityEventType.READING_CHALLENGE == "reading_challenge"
        assert CommunityEventType.WRITING_PROMPT == "writing_prompt"
        assert CommunityEventType.DISCUSSION == "discussion"
        assert CommunityEventType.BOOK_CLUB == "book_club"
        assert CommunityEventType.COMMUNITY_EVENT == "community_event"
        assert CommunityEventType.AUTHOR_QA == "author_qa"


class TestComment:
    def test_create_comment(self):
        comment = Comment(
            comment_id="comment_1",
            novel_id="novel_1",
            chapter_number=1,
            user_id="user_1",
            content="Great chapter!"
        )
        assert comment.novel_id == "novel_1"
        assert comment.chapter_number == 1
        assert comment.content == "Great chapter!"
        assert comment.likes == 0
        assert comment.spoiler is False

    def test_create_comment_with_threading(self):
        comment = Comment(
            comment_id="comment_1",
            novel_id="novel_1",
            user_id="user_1",
            content="Main comment",
            parent_comment_id=None
        )
        assert comment.parent_comment_id is None
        assert comment.replies == 0


class TestSocialInteraction:
    def test_create_interaction(self):
        interaction = SocialInteraction(
            interaction_id="inter_1",
            user_id="user_1",
            target_type="novel",
            target_id="novel_1",
            interaction_type=InteractionType.LIKE
        )
        assert interaction.interaction_type == InteractionType.LIKE
        assert interaction.target_type == "novel"


class TestUserFollow:
    def test_create_follow(self):
        follow = UserFollow(
            follow_id="follow_1",
            follower_id="user_1",
            following_id="user_2"
        )
        assert follow.follower_id == "user_1"
        assert follow.following_id == "user_2"


class TestCommunityEvent:
    def test_create_event(self):
        event = CommunityEvent(
            event_id="event_1",
            event_type=CommunityEventType.BOOK_CLUB,
            title="Fantasy Book Club",
            description="Monthly discussion",
            start_date=None
        )
        assert event.event_type == CommunityEventType.BOOK_CLUB
        assert event.max_participants == 0
        assert len(event.participants) == 0


class TestReadingChallenge:
    def test_create_challenge(self):
        challenge = ReadingChallenge(
            challenge_id="challenge_1",
            title="Read 10 Books",
            description="Read 10 fantasy novels this month",
            target_novels=["novel_1", "novel_2"],
            target_duration_days=30
        )
        assert challenge.target_duration_days == 30
        assert challenge.participants == []


class TestDiscussionThread:
    def test_create_thread(self):
        thread = DiscussionThread(
            thread_id="thread_1",
            novel_id="novel_1",
            title="Chapter 5 Discussion",
            initial_post="What did you think about the twist?"
        )
        assert thread.novel_id == "novel_1"
        assert thread.category == ""
        assert thread.active is True


class TestSocialStats:
    def test_create_stats(self):
        stats = SocialStats(
            stats_id="stats_1",
            entity_type="user",
            entity_id="user_1"
        )
        assert stats.total_comments == 0
        assert stats.total_likes == 0
        assert stats.followers == 0
        assert stats.influence_score == 0.0


@pytest.mark.asyncio
async def test_post_comment():
    system = SocialCommunitySystem(AsyncMock())
    comment = await system.post_comment("user_1", "novel_1", "Amazing!", 1)
    assert comment.novel_id == "novel_1"
    assert comment.chapter_number == 1
    assert comment.content == "Amazing!"


@pytest.mark.asyncio
async def test_reply_to_comment():
    system = SocialCommunitySystem(AsyncMock())
    reply = await system.reply_to_comment("comment_1", "user_2", "I agree!")
    assert reply.parent_comment_id == "comment_1"
    assert reply.user_id == "user_2"


@pytest.mark.asyncio
async def test_record_interaction():
    system = SocialCommunitySystem(AsyncMock())
    interaction = await system.record_interaction(
        "user_1",
        "novel",
        "novel_1",
        InteractionType.LIKE
    )
    assert interaction.interaction_type == InteractionType.LIKE


@pytest.mark.asyncio
async def test_follow_user():
    system = SocialCommunitySystem(AsyncMock())
    follow = await system.follow_user("user_1", "user_2")
    assert follow.follower_id == "user_1"
    assert follow.following_id == "user_2"


@pytest.mark.asyncio
async def test_unfollow_user():
    system = SocialCommunitySystem(AsyncMock())
    result = await system.unfollow_user("user_1", "user_2")
    assert result is True


@pytest.mark.asyncio
async def test_create_community_event():
    system = SocialCommunitySystem(AsyncMock())
    event = await system.create_community_event(
        CommunityEventType.BOOK_CLUB,
        "Fantasy Book Club",
        "Monthly discussion",
        "2025-04-01T19:00:00",
        20
    )
    assert event.event_type == CommunityEventType.BOOK_CLUB
    assert event.max_participants == 20


@pytest.mark.asyncio
async def test_join_event():
    system = SocialCommunitySystem(AsyncMock())
    result = await system.join_event("event_1", "user_1")
    assert result is True


@pytest.mark.asyncio
async def test_create_reading_challenge():
    system = SocialCommunitySystem(AsyncMock())
    challenge = await system.create_reading_challenge(
        "Read 10 Books",
        "Read 10 fantasy novels",
        ["novel_1"],
        30
    )
    assert challenge.target_duration_days == 30


@pytest.mark.asyncio
async def test_join_challenge():
    system = SocialCommunitySystem(AsyncMock())
    result = await system.join_challenge("challenge_1", "user_1")
    assert result is True


@pytest.mark.asyncio
async def test_create_discussion_thread():
    system = SocialCommunitySystem(AsyncMock())
    thread = await system.create_discussion_thread(
        "novel_1",
        "Chapter 5 Discussion",
        "What did you think?",
        "chapter_discussion"
    )
    assert thread.novel_id == "novel_1"
    assert thread.category == "chapter_discussion"


@pytest.mark.asyncio
async def test_post_to_discussion():
    system = SocialCommunitySystem(AsyncMock())
    result = await system.post_to_discussion("thread_1", "user_1", "Great point!")
    assert result is True


@pytest.mark.asyncio
async def test_get_social_stats():
    system = SocialCommunitySystem(AsyncMock())
    stats = await system.get_social_stats("user", "user_1")
    assert stats.entity_type == "user"
    assert stats.entity_id == "user_1"


@pytest.mark.asyncio
async def test_get_trending_discussions():
    system = SocialCommunitySystem(AsyncMock())
    discussions = await system.get_trending_discussions("novel_1")
    assert isinstance(discussions, list)


@pytest.mark.asyncio
async def test_suggest_connections():
    system = SocialCommunitySystem(AsyncMock())
    suggestions = await system.suggest_connections("user_1")
    assert isinstance(suggestions, list)


@pytest.mark.asyncio
async def test_moderate_content():
    system = SocialCommunitySystem(AsyncMock())
    result, issues = await system.moderate_content("comment", "comment_1")
    assert result is True
    assert isinstance(issues, list)


@pytest.mark.asyncio
async def test_get_user_feed():
    system = SocialCommunitySystem(AsyncMock())
    feed = await system.get_user_feed("user_1")
    assert isinstance(feed, list)


@pytest.mark.asyncio
async def test_generate_community_report():
    system = SocialCommunitySystem(AsyncMock())
    report = await system.generate_community_report("novel_1")
    assert isinstance(report, dict)


@pytest.mark.asyncio
async def test_create_book_club():
    system = SocialCommunitySystem(AsyncMock())
    club = await system.create_book_club(
        "novel_1",
        "Monthly Fantasy Club",
        "We read fantasy novels"
    )
    assert club.title == "Monthly Fantasy Club"


@pytest.mark.asyncio
async def test_get_community_health():
    system = SocialCommunitySystem(AsyncMock())
    health = await system.get_community_health("novel_1")
    assert isinstance(health, dict)
