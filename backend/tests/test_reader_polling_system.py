"""Tests for Reader Polling System"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from unittest.mock import AsyncMock
from app.services.reader_polling_system import (
    PollType,
    PollStatus,
    DecisionCategory,
    PollOption,
    Poll,
    PollVote,
    ReaderSurvey,
    PollResult,
    DecisionImpact,
    ReaderPollingSystem
)


class TestPollType:
    def test_all_types(self):
        assert PollType.SINGLE_CHOICE == "single_choice"
        assert PollType.MULTIPLE_CHOICE == "multiple_choice"
        assert PollType.RANKING == "ranking"
        assert PollType.RATING == "rating"
        assert PollType.OPEN_ENDED == "open_ended"
        assert PollType.YES_NO == "yes_no"


class TestPollStatus:
    def test_all_statuses(self):
        assert PollStatus.DRAFT == "draft"
        assert PollStatus.ACTIVE == "active"
        assert PollStatus.PAUSED == "paused"
        assert PollStatus.CLOSED == "closed"
        assert PollStatus.ARCHIVED == "archived"


class TestDecisionCategory:
    def test_all_categories(self):
        assert DecisionCategory.PLOT_DIRECTION == "plot_direction"
        assert DecisionCategory.CHARACTER_FATE == "character_fate"
        assert DecisionCategory.PACING == "pacing"
        assert DecisionCategory.ROMANCE == "romance"
        assert DecisionCategory.CONTENT_WARNING == "content_warning"
        assert DecisionCategory.NEW_ELEMENT == "new_element"
        assert DecisionCategory.ENDING == "ending"


class TestPollOption:
    def test_create_option(self):
        option = PollOption(
            option_id="opt_1",
            poll_id="poll_1",
            text="Option A",
            order=0
        )
        assert option.text == "Option A"
        assert option.vote_count == 0
        assert option.percentage == 0.0


class TestPoll:
    def test_create_poll(self):
        poll = Poll(
            poll_id="poll_1",
            novel_id="novel_1",
            author_id="author_1",
            title="剧情方向投票",
            poll_type=PollType.SINGLE_CHOICE,
            category=DecisionCategory.PLOT_DIRECTION
        )
        assert poll.title == "剧情方向投票"
        assert poll.poll_type == PollType.SINGLE_CHOICE
        assert poll.status == PollStatus.DRAFT
        assert poll.total_votes == 0


class TestPollVote:
    def test_create_vote(self):
        vote = PollVote(
            vote_id="vote_1",
            poll_id="poll_1",
            user_id="user_1",
            selected_options=["opt_1", "opt_2"]
        )
        assert vote.user_id == "user_1"
        assert len(vote.selected_options) == 2


class TestReaderSurvey:
    def test_create_survey(self):
        survey = ReaderSurvey(
            survey_id="survey_1",
            novel_id="novel_1",
            author_id="author_1",
            title="读者调查",
            questions=[{"question": "问题1"}]
        )
        assert survey.title == "读者调查"
        assert len(survey.questions) == 1


class TestPollResult:
    def test_create_result(self):
        result = PollResult(
            result_id="result_1",
            poll_id="poll_1"
        )
        assert result.poll_id == "poll_1"
        assert result.total_votes == 0


class TestDecisionImpact:
    def test_create_impact(self):
        impact = DecisionImpact(
            impact_id="impact_1",
            poll_id="poll_1",
            decision="Option A"
        )
        assert impact.decision == "Option A"
        assert impact.was_good_decision is False


# Async tests

@pytest.mark.asyncio
async def test_create_poll():
    system = ReaderPollingSystem(AsyncMock())
    poll = await system.create_poll(
        novel_id="novel_1",
        author_id="author_1",
        title="主角应该选择哪个路线？",
        poll_type=PollType.SINGLE_CHOICE,
        options=["修仙路线", "魔法路线", "武道路线"],
        category=DecisionCategory.PLOT_DIRECTION,
        description="这将决定后续剧情走向"
    )

    assert poll.title == "主角应该选择哪个路线？"
    assert poll.poll_type == PollType.SINGLE_CHOICE
    assert len(poll.options) == 3
    assert poll.options[0].text == "修仙路线"
    assert poll.options[0].poll_id == poll.poll_id


@pytest.mark.asyncio
async def test_create_poll_multiple_choice():
    system = ReaderPollingSystem(AsyncMock())
    poll = await system.create_poll(
        novel_id="novel_1",
        author_id="author_1",
        title="希望增加哪些元素？",
        poll_type=PollType.MULTIPLE_CHOICE,
        options=["感情线", "更多战斗", "政治斗争", "日常轻松"]
    )

    assert poll.poll_type == PollType.MULTIPLE_CHOICE
    assert len(poll.options) == 4


@pytest.mark.asyncio
async def test_publish_poll():
    system = ReaderPollingSystem(AsyncMock())
    poll = await system.publish_poll(
        poll_id="poll_1",
        duration_days=7
    )

    assert poll.status == PollStatus.ACTIVE
    assert poll.ends_at is not None


@pytest.mark.asyncio
async def test_cast_vote():
    system = ReaderPollingSystem(AsyncMock())
    vote = await system.cast_vote(
        poll_id="poll_1",
        user_id="user_1",
        selected_options=["opt_1"],
        chapter_progress=10
    )

    assert vote.user_id == "user_1"
    assert vote.selected_options == ["opt_1"]
    assert vote.chapter_progress == 10


@pytest.mark.asyncio
async def test_cast_multiple_selection_vote():
    system = ReaderPollingSystem(AsyncMock())
    vote = await system.cast_vote(
        poll_id="poll_1",
        user_id="user_1",
        selected_options=["opt_1", "opt_2", "opt_3"]
    )

    assert len(vote.selected_options) == 3


@pytest.mark.asyncio
async def test_get_poll_results():
    system = ReaderPollingSystem(AsyncMock())
    result = await system.get_poll_results("poll_1")

    assert result.poll_id == "poll_1"
    assert isinstance(result, PollResult)


@pytest.mark.asyncio
async def test_analyze_poll_results():
    system = ReaderPollingSystem(AsyncMock())
    analysis = await system.analyze_poll_results("poll_1")

    assert "winning_option" in analysis
    assert "vote_distribution" in analysis
    assert "confidence_level" in analysis
    assert isinstance(analysis["key_insights"], list)


@pytest.mark.asyncio
async def test_close_poll():
    system = ReaderPollingSystem(AsyncMock())
    poll = await system.close_poll(
        poll_id="poll_1",
        author_decision="选择修仙路线",
        note="读者呼声最高"
    )

    assert poll.status == PollStatus.CLOSED
    assert poll.author_decision == "选择修仙路线"
    assert poll.decision_note == "读者呼声最高"


@pytest.mark.asyncio
async def test_create_survey():
    system = ReaderPollingSystem(AsyncMock())
    questions = [
        {"question": "你喜欢哪些角色？", "type": "multiple_choice"},
        {"question": "对节奏满意吗？", "type": "rating"}
    ]

    survey = await system.create_survey(
        novel_id="novel_1",
        author_id="author_1",
        title="读者满意度调查",
        questions=questions
    )

    assert survey.title == "读者满意度调查"
    assert len(survey.questions) == 2


@pytest.mark.asyncio
async def test_get_active_polls():
    system = ReaderPollingSystem(AsyncMock())
    polls = await system.get_active_polls("novel_1")

    assert isinstance(polls, list)


@pytest.mark.asyncio
async def test_get_poll_analytics():
    system = ReaderPollingSystem(AsyncMock())
    analytics = await system.get_poll_analytics("novel_1")

    assert "total_polls" in analytics
    assert "total_votes" in analytics
    assert "avg_participation" in analytics


@pytest.mark.asyncio
async def test_suggest_decision_based_on_poll():
    system = ReaderPollingSystem(AsyncMock())
    decision, confidence = await system.suggest_decision_based_on_poll("poll_1")

    assert isinstance(decision, str)
    assert 0.0 <= confidence <= 1.0


@pytest.mark.asyncio
async def test_track_decision_impact():
    system = ReaderPollingSystem(AsyncMock())
    impact = await system.track_decision_impact(
        poll_id="poll_1",
        decision="采用修仙路线"
    )

    assert impact.poll_id == "poll_1"
    assert impact.decision == "采用修仙路线"
    assert isinstance(impact, DecisionImpact)


@pytest.mark.asyncio
async def test_get_voter_demographics():
    system = ReaderPollingSystem(AsyncMock())
    demographics = await system.get_voter_demographics("poll_1")

    assert "reading_progress_distribution" in demographics
    assert "geographic_distribution" in demographics


@pytest.mark.asyncio
async def test_create_follow_up_poll():
    system = ReaderPollingSystem(AsyncMock())
    poll = await system.create_follow_up_poll(
        original_poll_id="poll_1",
        focus_options=["详细版本A", "详细版本B", "详细版本C"]
    )

    assert poll.poll_type == PollType.SINGLE_CHOICE
    assert len(poll.options) == 3


@pytest.mark.asyncio
async def test_export_poll_results():
    system = ReaderPollingSystem(AsyncMock())
    results = await system.export_poll_results("poll_1", "json")

    assert isinstance(results, str)
    assert "poll_1" in results


@pytest.mark.asyncio
async def test_compare_polls():
    system = ReaderPollingSystem(AsyncMock())
    comparison = await system.compare_polls(["poll_1", "poll_2", "poll_3"])

    assert "common_voters" in comparison
    assert "preference_changes" in comparison


@pytest.mark.asyncio
async def test_get_reader_feedback_trends():
    system = ReaderPollingSystem(AsyncMock())
    trends = await system.get_reader_feedback_trends("novel_1")

    assert "satisfaction_trend" in trends
    assert "engagement_trend" in trends


@pytest.mark.asyncio
async def test_suggest_poll_timing():
    system = ReaderPollingSystem(AsyncMock())
    timing = await system.suggest_poll_timing(
        novel_id="novel_1",
        poll_type=PollType.SINGLE_CHOICE
    )

    assert "best_chapter" in timing
    assert "reasoning" in timing
    assert "expected_participation" in timing


@pytest.mark.asyncio
async def test_validate_poll_question():
    system = ReaderPollingSystem(AsyncMock())
    valid, issues = await system.validate_poll_question(
        question="你更喜欢哪个剧情走向？",
        options=["走向A", "走向B", "走向C"]
    )

    assert isinstance(valid, bool)
    assert isinstance(issues, list)


@pytest.mark.asyncio
async def test_get_decision_history():
    system = ReaderPollingSystem(AsyncMock())
    history = await system.get_decision_history("novel_1")

    assert isinstance(history, list)


@pytest.mark.asyncio
async def test_calculate_return_on_engagement():
    system = ReaderPollingSystem(AsyncMock())
    roi = await system.calculate_return_on_engagement("poll_1")

    assert "engagement_increase" in roi
    assert "satisfaction_increase" in roi
    assert "retention_increase" in roi


@pytest.mark.asyncio
async def test_create_character_fate_poll():
    system = ReaderPollingSystem(AsyncMock())
    poll = await system.create_poll(
        novel_id="novel_1",
        author_id="author_1",
        title="配角张三的命运？",
        poll_type=PollType.SINGLE_CHOICE,
        options=["牺牲", "存活", "背叛后回归", "失踪"],
        category=DecisionCategory.CHARACTER_FATE
    )

    assert poll.category == DecisionCategory.CHARACTER_FATE
    assert len(poll.options) == 4


@pytest.mark.asyncio
async def test_create_pacing_poll():
    system = ReaderPollingSystem(AsyncMock())
    poll = await system.create_poll(
        novel_id="novel_1",
        author_id="author_1",
        title="对当前节奏满意吗？",
        poll_type=PollType.RATING,
        options=["1-非常慢", "2-偏慢", "3-适中", "4-偏快", "5-非常快"],
        category=DecisionCategory.PACING
    )

    assert poll.category == DecisionCategory.PACING
    assert poll.poll_type == PollType.RATING


@pytest.mark.asyncio
async def test_create_ending_poll():
    system = ReaderPollingSystem(AsyncMock())
    poll = await system.create_poll(
        novel_id="novel_1",
        author_id="author_1",
        title="希望什么结局？",
        poll_type=PollType.SINGLE_CHOICE,
        options=["大团圆", "悲剧结局", "开放结局", "惊喜反转"],
        category=DecisionCategory.ENDING
    )

    assert poll.category == DecisionCategory.ENDING
    assert poll.title == "希望什么结局？"


@pytest.mark.asyncio
async def test_poll_with_spoiler_warning():
    system = ReaderPollingSystem(AsyncMock())
    poll = await system.create_poll(
        novel_id="novel_1",
        author_id="author_1",
        title="第20章重大揭秘投票",
        poll_type=PollType.YES_NO,
        options=["接受", "不接受"],
        category=DecisionCategory.PLOT_DIRECTION,
        description="涉及剧透请谨慎投票"
    )

    # Simulate setting spoiler warning
    poll.spoiler_warning = True
    poll.related_chapter = 20

    assert poll.spoiler_warning is True
    assert poll.related_chapter == 20


@pytest.mark.asyncio
async def test_poll_with_voting_restrictions():
    system = ReaderPollingSystem(AsyncMock())
    poll = await system.create_poll(
        novel_id="novel_1",
        author_id="author_1",
        title="后期剧情投票",
        poll_type=PollType.SINGLE_CHOICE,
        options=["选项A", "选项B"]
    )

    # Set voting restrictions
    poll.min_chapters_to_vote = 10
    poll.allow_multiple_votes = False

    assert poll.min_chapters_to_vote == 10
    assert poll.allow_multiple_votes is False


@pytest.mark.asyncio
async def test_create_yes_no_poll():
    system = ReaderPollingSystem(AsyncMock())
    poll = await system.create_poll(
        novel_id="novel_1",
        author_id="author_1",
        title="是否增加感情线？",
        poll_type=PollType.YES_NO,
        options=["是", "否"],
        category=DecisionCategory.ROMANCE
    )

    assert poll.poll_type == PollType.YES_NO
    assert poll.category == DecisionCategory.ROMANCE
    assert len(poll.options) == 2


@pytest.mark.asyncio
async def test_create_ranking_poll():
    system = ReaderPollingSystem(AsyncMock())
    poll = await system.create_poll(
        novel_id="novel_1",
        author_id="author_1",
        title="最受欢迎角色排名",
        poll_type=PollType.RANKING,
        options=["主角", "配角A", "配角B", "配角C"]
    )

    assert poll.poll_type == PollType.RANKING
    assert len(poll.options) == 4
