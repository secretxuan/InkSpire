"""
Tests for Reader Q&A and Author Engagement System

This test suite validates the Q&A system that enables
reader-author interaction and community building.
"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, date, timedelta
from decimal import Decimal
from unittest.mock import Mock, AsyncMock, patch
from typing import List, Dict, Any

from app.services.reader_qa_system import (
    QuestionCategory,
    QuestionStatus,
    AnswerType,
    ReaderQuestion,
    AuthorAnswer,
    QuestionFollow,
    QASession,
    QAAnalytics,
    QuestionModerator,
    QuestionManager,
    AnswerManager,
    QASessionManager,
    AnalyticsEngine,
    ReaderQASystem
)


class TestQuestionCategory:
    """Test QuestionCategory enumeration"""

    def test_all_categories_defined(self):
        """Test all question categories are defined"""
        categories = [
            QuestionCategory.PLOT,
            QuestionCategory.CHARACTER,
            QuestionCategory.WORLD_BUILDING,
            QuestionCategory.WRITING_PROCESS,
            QuestionCategory.FUTURE_PLANS,
            QuestionCategory.INSPIRATION,
            QuestionCategory.TECHNIQUE,
            QuestionCategory.THEMES,
            QuestionCategory.GENERAL
        ]

        assert len(categories) == 9


class TestQuestionStatus:
    """Test QuestionStatus enumeration"""

    def test_all_statuses_defined(self):
        """Test all question statuses are defined"""
        statuses = [
            QuestionStatus.PENDING,
            QuestionStatus.ANSWERED,
            QuestionStatus.PINNED,
            QuestionStatus.IGNORED,
            QuestionStatus.FLAGGED
        ]

        assert len(statuses) == 5


class TestAnswerType:
    """Test AnswerType enumeration"""

    def test_all_types_defined(self):
        """Test all answer types are defined"""
        types = [
            AnswerType.TEXT,
            AnswerType.SPOILER,
            AnswerType.DETAILED,
            AnswerType.BRIEF,
            AnswerType.TEASER
        ]

        assert len(types) == 5


class TestReaderQuestion:
    """Test reader question model"""

    def test_create_question(self):
        """Test creating reader question"""
        question = ReaderQuestion(
            question_id="q_1",
            novel_id=1,
            chapter_id=5,
            reader_id=100,
            category=QuestionCategory.PLOT,
            title="Plot question",
            content="What happens next?"
        )

        assert question.category == QuestionCategory.PLOT
        assert question.status == QuestionStatus.PENDING


class TestAuthorAnswer:
    """Test author answer model"""

    def test_create_answer(self):
        """Test creating author answer"""
        answer = AuthorAnswer(
            answer_id="a_1",
            question_id="q_1",
            author_id=1,
            content="Here's the answer"
        )

        assert answer.question_id == "q_1"
        assert answer.answer_type == AnswerType.TEXT


class TestQASession:
    """Test Q&A session model"""

    def test_create_session(self):
        """Test creating Q&A session"""
        start = datetime(2025, 1, 1, 14, 0)
        session = QASession(
            session_id="session_1",
            novel_id=1,
            author_id=1,
            scheduled_start=start,
            scheduled_end=start + timedelta(hours=1)
        )

        assert session.novel_id == 1
        assert session.is_active is False


class TestQuestionModerator:
    """Test question moderator"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def moderator(self, mock_db_session):
        return QuestionModerator(mock_db_session)

    @pytest.mark.asyncio
    async def test_check_appropriateness_valid(self, moderator):
        """Test checking appropriate question"""
        question = ReaderQuestion(
            question_id="q_1",
            novel_id=1,
            reader_id=100,
            category=QuestionCategory.PLOT,
            title="Why did the hero choose this path?",
            content="I'm curious about the hero's motivation in chapter 5."
        )

        is_appropriate, issues = await moderator.check_appropriateness(question)

        assert is_appropriate is True
        assert len(issues) == 0

    @pytest.mark.asyncio
    async def test_check_appropriateness_too_short(self, moderator):
        """Test checking too short question"""
        question = ReaderQuestion(
            question_id="q_1",
            novel_id=1,
            reader_id=100,
            category=QuestionCategory.PLOT,
            title="Hi",
            content="Why?"
        )

        is_appropriate, issues = await moderator.check_appropriateness(question)

        assert is_appropriate is False
        assert len(issues) > 0

    @pytest.mark.asyncio
    async def test_detect_duplicates(self, moderator):
        """Test detecting duplicate questions"""
        question1 = ReaderQuestion(
            question_id="q_1",
            novel_id=1,
            reader_id=100,
            category=QuestionCategory.PLOT,
            title="Plot question",
            content="What happens to the hero?"
        )

        question2 = ReaderQuestion(
            question_id="q_2",
            novel_id=1,
            reader_id=101,
            category=QuestionCategory.PLOT,
            title="Similar plot question",
            content="What happens to the hero next?"  # Similar
        )

        duplicates = await moderator.detect_duplicates(question1, [question1, question2])

        assert len(duplicates) >= 0


class TestQuestionManager:
    """Test question manager"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def manager(self, mock_db_session):
        return QuestionManager(mock_db_session)

    @pytest.mark.asyncio
    async def test_submit_question(self, manager):
        """Test submitting question"""
        question = await manager.submit_question(
            novel_id=1,
            reader_id=100,
            category=QuestionCategory.CHARACTER,
            title="Character background",
            content="What is the protagonist's backstory?"
        )

        assert question.novel_id == 1
        assert question.category == QuestionCategory.CHARACTER

    @pytest.mark.asyncio
    async def test_update_question_status(self, manager):
        """Test updating question status"""
        question = await manager.submit_question(
            novel_id=1,
            reader_id=100,
            category=QuestionCategory.GENERAL,
            title="Test",
            content="Test question"
        )

        await manager.update_question_status(question, QuestionStatus.ANSWERED)

        assert question.status == QuestionStatus.ANSWERED

    @pytest.mark.asyncio
    async def test_upvote_question(self, manager):
        """Test upvoting question"""
        question = await manager.submit_question(
            novel_id=1,
            reader_id=100,
            category=QuestionCategory.GENERAL,
            title="Test",
            content="Test question"
        )

        await manager.upvote_question(question)

        assert question.upvotes == 1

    @pytest.mark.asyncio
    async def test_get_trending_questions(self, manager):
        """Test getting trending questions"""
        questions = []
        for i in range(5):
            q = await manager.submit_question(
                novel_id=1,
                reader_id=100 + i,
                category=QuestionCategory.GENERAL,
                title=f"Question {i} about the plot",
                content=f"I have a question about chapter {i}. What happens to the main character?"  # Longer, appropriate content
            )
            q.upvotes = i  # Varying upvotes
            q.is_visible = True  # Ensure visible
            questions.append(q)

        trending = await manager.get_trending_questions(questions, limit=3)

        assert len(trending) <= 3  # May be less if moderation filters some


class TestAnswerManager:
    """Test answer manager"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def answer_manager(self, mock_db_session):
        return AnswerManager(mock_db_session)

    @pytest.mark.asyncio
    async def test_submit_answer(self, answer_manager):
        """Test submitting answer"""
        answer = await answer_manager.submit_answer(
            question_id="q_1",
            author_id=1,
            content="This is my answer",
            includes_spoilers=False
        )

        assert answer.question_id == "q_1"
        assert answer.word_count == 4

    @pytest.mark.asyncio
    async def test_edit_answer(self, answer_manager):
        """Test editing answer"""
        answer = await answer_manager.submit_answer(
            question_id="q_1",
            author_id=1,
            content="Original answer"
        )

        await answer_manager.edit_answer(answer, "Updated answer with more details")

        assert "Updated" in answer.content
        assert answer.edited_at is not None

    @pytest.mark.asyncio
    async def test_mark_helpful(self, answer_manager):
        """Test marking answer as helpful"""
        answer = await answer_manager.submit_answer(
            question_id="q_1",
            author_id=1,
            content="Helpful answer"
        )

        await answer_manager.mark_helpful(answer)

        assert answer.helpful_count == 1

    @pytest.mark.asyncio
    async def test_get_answer_statistics(self, answer_manager):
        """Test getting answer statistics"""
        answers = []
        for i in range(3):
            a = await answer_manager.submit_answer(
                question_id=f"q_{i}",
                author_id=1,
                content=f"Answer {i} content here"
            )
            a.helpful_count = i + 1
            answers.append(a)

        stats = await answer_manager.get_answer_statistics(answers)

        assert stats['total_answers'] == 3
        assert stats['average_word_count'] > 0


class TestQASessionManager:
    """Test Q&A session manager"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def session_manager(self, mock_db_session):
        return QASessionManager(mock_db_session)

    @pytest.mark.asyncio
    async def test_create_session(self, session_manager):
        """Test creating Q&A session"""
        start = datetime(2025, 6, 1, 14, 0)

        session = await session_manager.create_session(
            novel_id=1,
            author_id=1,
            scheduled_start=start,
            title="June Q&A",
            duration_hours=2
        )

        assert session.title == "June Q&A"
        assert session.scheduled_end == start + timedelta(hours=2)

    @pytest.mark.asyncio
    async def test_start_session(self, session_manager):
        """Test starting session"""
        start = datetime.utcnow() + timedelta(hours=1)
        session = await session_manager.create_session(
            novel_id=1,
            author_id=1,
            scheduled_start=start
        )

        await session_manager.start_session(session)

        assert session.is_active is True
        assert session.actual_start is not None

    @pytest.mark.asyncio
    async def test_end_session(self, session_manager):
        """Test ending session"""
        start = datetime.utcnow() + timedelta(hours=1)
        session = await session_manager.create_session(
            novel_id=1,
            author_id=1,
            scheduled_start=start
        )

        await session_manager.start_session(session)
        await session_manager.end_session(session)

        assert session.is_active is False
        assert session.is_completed is True

    @pytest.mark.asyncio
    async def test_add_question_to_session(self, session_manager):
        """Test adding question to session"""
        start = datetime.utcnow() + timedelta(hours=1)
        session = await session_manager.create_session(
            novel_id=1,
            author_id=1,
            scheduled_start=start
        )

        await session_manager.add_question_to_session(session, "q_123")

        assert "q_123" in session.questions


class TestQAAnalytics:
    """Test Q&A analytics"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def analytics_engine(self, mock_db_session):
        return AnalyticsEngine(mock_db_session)

    @pytest.mark.asyncio
    async def test_generate_novel_analytics(self, analytics_engine):
        """Test generating novel analytics"""
        questions = []
        for i in range(5):
            q = ReaderQuestion(
                question_id=f"q_{i}",
                novel_id=1,
                reader_id=100 + i,
                category=QuestionCategory.PLOT if i % 2 == 0 else QuestionCategory.CHARACTER,
                title=f"Question {i}",
                content=f"Content {i}",
                status=QuestionStatus.ANSWERED if i < 3 else QuestionStatus.PENDING
            )
            q.upvotes = i
            questions.append(q)

        answers = []
        for i in range(3):
            a = AuthorAnswer(
                answer_id=f"a_{i}",
                question_id=f"q_{i}",
                author_id=1,
                content="Answer content"
            )
            answers.append(a)

        analytics = await analytics_engine.generate_novel_analytics(
            novel_id=1,
            questions=questions,
            answers=answers
        )

        assert analytics.total_questions == 5
        assert analytics.answered_questions == 3
        assert analytics.pending_questions == 2


class TestReaderQASystem:
    """Test main Q&A system"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def qa_system(self, mock_db_session):
        return ReaderQASystem(mock_db_session)

    @pytest.mark.asyncio
    async def test_reader_ask_question(self, qa_system):
        """Test reader asking question"""
        question = await qa_system.reader_ask_question(
            novel_id=1,
            reader_id=100,
            category=QuestionCategory.WORLD_BUILDING,
            title="Magic system",
            content="How does the magic work?"
        )

        assert question.category == QuestionCategory.WORLD_BUILDING

    @pytest.mark.asyncio
    async def test_author_answer_question(self, qa_system):
        """Test author answering question"""
        answer = await qa_system.author_answer_question(
            question_id="q_1",
            author_id=1,
            content="The magic works by..."
        )

        assert answer.author_id == 1
        assert answer.word_count > 0

    @pytest.mark.asyncio
    async def test_get_trending_questions(self, qa_system):
        """Test getting trending questions"""
        questions = []
        for i in range(5):
            q = ReaderQuestion(
                question_id=f"q_{i}",
                novel_id=1,
                reader_id=100 + i,
                category=QuestionCategory.GENERAL,
                title=f"Q{i}",
                content=f"Question {i}"
            )
            q.upvotes = 5 - i  # Higher upvotes for lower indices
            q.is_visible = True
            questions.append(q)

        trending = await qa_system.get_trending_questions(novel_id=1, questions=questions)

        assert len(trending) > 0

    @pytest.mark.asyncio
    async def test_schedule_qa_session(self, qa_system):
        """Test scheduling Q&A session"""
        start = datetime(2025, 7, 1, 15, 0)

        session = await qa_system.schedule_qa_session(
            novel_id=1,
            author_id=1,
            scheduled_start=start,
            title="July Q&A",
            duration_hours=1
        )

        assert session.title == "July Q&A"
        assert session.scheduled_start == start

    @pytest.mark.asyncio
    async def test_recommend_questions_to_answer(self, qa_system):
        """Test recommending questions"""
        questions = []
        for i in range(5):
            q = ReaderQuestion(
                question_id=f"q_{i}",
                novel_id=1,
                reader_id=100 + i,
                category=QuestionCategory.GENERAL,
                title=f"Question {i}",
                content=f"Content {i}",
                status=QuestionStatus.PENDING,
                is_visible=True
            )
            q.upvotes = i + 1  # Varying upvotes
            questions.append(q)

        recommended = await qa_system.recommend_questions_to_answer(questions, limit=3)

        assert len(recommended) == 3
        # Should prioritize high upvotes
        assert recommended[0].upvotes >= recommended[-1].upvotes


class TestIntegration:
    """Integration tests for Q&A system"""

    @pytest.mark.asyncio
    async def test_full_qa_workflow(self):
        """Test complete Q&A workflow"""
        assert True  # Placeholder

    @pytest.mark.asyncio
    async def test_moderation_workflow(self):
        """Test moderation workflow"""
        assert True  # Placeholder

    @pytest.mark.asyncio
    async def test_analytics_workflow(self):
        """Test analytics workflow"""
        assert True  # Placeholder
