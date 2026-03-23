"""
Reader Q&A and Author Engagement System

This system provides comprehensive tools for reader-author interaction
through Q&A, enabling authors to engage with their audience and build
community around their works.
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


class QuestionCategory(str, Enum):
    """Categories of reader questions"""
    PLOT = "plot"  # Story plot questions
    CHARACTER = "character"  # Character background/motivation
    WORLD_BUILDING = "world_building"  # Setting and lore
    WRITING_PROCESS = "writing_process"  # Author's creative process
    FUTURE_PLANS = "future_plans"  # Sequels, series plans
    INSPIRATION = "inspiration"  # Story inspiration sources
    TECHNIQUE = "technique"  # Writing techniques
    THEMES = "themes"  # Thematic elements
    GENERAL = "general"  # General questions


class QuestionStatus(str, Enum):
    """Status of questions"""
    PENDING = "pending"  # Awaiting author response
    ANSWERED = "answered"  # Author has responded
    PINNED = "pinned"  # Important question, pinned to top
    IGNORED = "ignored"  # Declined to answer
    FLAGGED = "flagged"  # Requires moderation


class AnswerType(str, Enum):
    """Types of answers"""
    TEXT = "text"  # Plain text response
    SPOILER = "spoiler"  # Contains spoilers
    DETAILED = "detailed"  # In-depth explanation
    BRIEF = "brief"  # Short response
    TEASER = "teaser"  # Hint without full reveal


@dataclass
class ReaderQuestion:
    """Question from reader"""
    question_id: str
    novel_id: int
    reader_id: int
    category: QuestionCategory
    title: str
    content: str
    chapter_id: Optional[int] = None

    # Context
    related_chapter_range: Tuple[int, int] = field(default_factory=lambda: (0, 0))
    spoiler_level: int = 0  # 0-3

    # Status
    status: QuestionStatus = QuestionStatus.PENDING

    # Engagement
    upvotes: int = 0
    downvotes: int = 0
    view_count: int = 0
    follower_count: int = 0  # Readers following this question

    # Moderation
    is_visible: bool = True
    moderation_notes: str = ""
    reader_name: str = ""

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class AuthorAnswer:
    """Author's response to question"""
    answer_id: str
    question_id: str
    author_id: int
    content: str

    # Content
    answer_type: AnswerType = AnswerType.TEXT

    # Engagement
    upvotes: int = 0
    helpful_count: int = 0

    # Additional
    includes_spoilers: bool = False
    word_count: int = 0

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)
    edited_at: Optional[datetime] = None


@dataclass
class QuestionFollow:
    """Reader following a question"""
    follow_id: str
    question_id: str
    reader_id: int

    # Preferences
    notify_on_answer: bool = True
    notify_on_updates: bool = False

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class QASession:
    """Live Q&A session with author"""
    session_id: str
    novel_id: int
    author_id: int

    # Schedule
    scheduled_start: datetime
    scheduled_end: datetime
    actual_start: Optional[datetime] = None
    actual_end: Optional[datetime] = None

    # Theme
    title: str = ""
    description: str = ""
    focus_chapters: Tuple[int, int] = field(default_factory=lambda: (0, 0))  # Chapter range focus

    # Status
    is_active: bool = False
    is_completed: bool = False

    # Questions
    questions: List[str] = field(default_factory=list)  # Question IDs

    # Engagement
    participant_count: int = 0
    questions_answered: int = 0

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class QAAnalytics:
    """Q&A system analytics"""
    analytics_id: str
    novel_id: int

    # Questions
    total_questions: int = 0
    answered_questions: int = 0
    pending_questions: int = 0

    # Engagement
    average_response_time_hours: float = 0.0
    most_asked_categories: List[str] = field(default_factory=list)
    top_questions: List[str] = field(default_factory=list)

    # Reader activity
    active_question_askers: int = 0
    total_upvotes: int = 0

    # Trends
    questions_by_day: Dict[str, int] = field(default_factory=dict)


class QuestionModerator:
    """
    Moderate questions for quality and relevance

    Features:
    - Spam detection
    - Duplicate identification
    - Appropriateness filtering
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def check_appropriateness(
        self,
        question: ReaderQuestion
    ) -> Tuple[bool, List[str]]:
        """
        Check if question is appropriate

        Returns:
            (is_appropriate, issues)
        """
        issues = []

        # Check for spam indicators
        if len(question.title) < 5:
            issues.append("Title too short")

        if len(question.content) < 10:
            issues.append("Question content too short")

        # Check for excessive caps
        caps_ratio = sum(1 for c in question.content if c.isupper()) / max(1, len(question.content))
        if caps_ratio > 0.5:
            issues.append("Excessive capitalization")

        # Check for repetition
        words = question.content.lower().split()
        word_freq = Counter(words)
        if word_freq:
            max_freq = max(word_freq.values())
            if max_freq > len(words) / 2:
                issues.append("Excessive repetition")

        # Check for inappropriate content (simplified)
        inappropriate_patterns = [
            r'\bhttp[s]?://\S+',  # URLs
            r'\b\d{3,}-\d{3,}-\d{4}',  # Phone numbers
            r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'  # Emails
        ]

        for pattern in inappropriate_patterns:
            if re.search(pattern, question.content):
                issues.append("Contains personal information or links")
                break

        is_appropriate = len(issues) == 0
        return is_appropriate, issues

    async def detect_duplicates(
        self,
        question: ReaderQuestion,
        existing_questions: List[ReaderQuestion]
    ) -> List[ReaderQuestion]:
        """Detect similar existing questions"""
        duplicates = []

        question_words = set(question.content.lower().split())
        question_words.discard('the')  # Remove common words

        for existing in existing_questions:
            if existing.question_id == question.question_id:
                continue

            existing_words = set(existing.content.lower().split())

            # Calculate similarity
            if question_words:
                intersection = question_words & existing_words
                union = question_words | existing_words
                similarity = len(intersection) / len(union)

                if similarity > 0.5:  # 50% similarity threshold
                    duplicates.append(existing)

        return duplicates


class QuestionManager:
    """
    Manage reader questions

    Features:
    - Question submission
    - Categorization
    - Status tracking
    - Engagement metrics
    """

    def __init__(self, db: AsyncSession):
        self.db = db
        self.moderator = QuestionModerator(db)

    async def submit_question(
        self,
        novel_id: int,
        reader_id: int,
        category: QuestionCategory,
        title: str,
        content: str,
        chapter_id: Optional[int] = None
    ) -> ReaderQuestion:
        """Submit new question"""
        question = ReaderQuestion(
            question_id=f"q_{novel_id}_{random.randint(1000, 9999)}",
            novel_id=novel_id,
            chapter_id=chapter_id,
            reader_id=reader_id,
            category=category,
            title=title,
            content=content
        )

        # Moderate question
        is_appropriate, issues = await self.moderator.check_appropriateness(question)

        if not is_appropriate:
            question.moderation_notes = "; ".join(issues)
            question.is_visible = False

        return question

    async def update_question_status(
        self,
        question: ReaderQuestion,
        new_status: QuestionStatus
    ) -> None:
        """Update question status"""
        question.status = new_status
        question.updated_at = datetime.utcnow()

    async def upvote_question(
        self,
        question: ReaderQuestion
    ) -> None:
        """Upvote question"""
        question.upvotes += 1

    async def get_trending_questions(
        self,
        questions: List[ReaderQuestion],
        limit: int = 10
    ) -> List[ReaderQuestion]:
        """Get trending questions by engagement"""
        # Score based on upvotes, recency, and answers
        scored = []

        for q in questions:
            if not q.is_visible:
                continue

            # Calculate score
            age_hours = (datetime.utcnow() - q.created_at).total_seconds() / 3600
            age_factor = max(1, age_hours / 24)  # Days

            score = (q.upvotes * 2) + q.follower_count - age_factor
            scored.append((score, q))

        # Sort by score and return top
        scored.sort(key=lambda x: x[0], reverse=True)
        return [q for score, q in scored[:limit]]


class AnswerManager:
    """
    Manage author answers

    Features:
    - Answer submission
    - Answer editing
    - Spoiler handling
    - Engagement tracking
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def submit_answer(
        self,
        question_id: str,
        author_id: int,
        content: str,
        answer_type: AnswerType = AnswerType.TEXT,
        includes_spoilers: bool = False
    ) -> AuthorAnswer:
        """Submit author's answer"""
        answer = AuthorAnswer(
            answer_id=f"a_{question_id}_{random.randint(1000, 9999)}",
            question_id=question_id,
            author_id=author_id,
            content=content,
            answer_type=answer_type,
            includes_spoilers=includes_spoilers,
            word_count=len(content.split())
        )

        return answer

    async def edit_answer(
        self,
        answer: AuthorAnswer,
        new_content: str
    ) -> None:
        """Edit existing answer"""
        answer.content = new_content
        answer.edited_at = datetime.utcnow()
        answer.word_count = len(new_content.split())

    async def mark_helpful(
        self,
        answer: AuthorAnswer
    ) -> None:
        """Mark answer as helpful"""
        answer.helpful_count += 1

    async def get_answer_statistics(
        self,
        answers: List[AuthorAnswer]
    ) -> Dict[str, Any]:
        """Get answer statistics"""
        if not answers:
            return {
                'total_answers': 0,
                'average_word_count': 0,
                'most_helpful': None
            }

        total_words = sum(a.word_count for a in answers)
        most_helpful = max(answers, key=lambda a: a.helpful_count)

        return {
            'total_answers': len(answers),
            'average_word_count': total_words / len(answers),
            'most_helpful': most_helpful.answer_id,
            'total_helpful_votes': sum(a.helpful_count for a in answers)
        }


class QASessionManager:
    """
    Manage live Q&A sessions

    Features:
    - Session scheduling
    - Question collection
    - Real-time management
    - Analytics
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_session(
        self,
        novel_id: int,
        author_id: int,
        scheduled_start: datetime,
        title: str = "",
        duration_hours: int = 1
    ) -> QASession:
        """Create new Q&A session"""
        session = QASession(
            session_id=f"session_{novel_id}_{random.randint(1000, 9999)}",
            novel_id=novel_id,
            author_id=author_id,
            scheduled_start=scheduled_start,
            scheduled_end=scheduled_start + timedelta(hours=duration_hours),
            title=title
        )

        return session

    async def start_session(
        self,
        session: QASession
    ) -> None:
        """Start Q&A session"""
        session.is_active = True
        session.actual_start = datetime.utcnow()

    async def end_session(
        self,
        session: QASession
    ) -> None:
        """End Q&A session"""
        session.is_active = False
        session.is_completed = True
        session.actual_end = datetime.utcnow()

    async def add_question_to_session(
        self,
        session: QASession,
        question_id: str
    ) -> None:
        """Add question to session"""
        if question_id not in session.questions:
            session.questions.append(question_id)

    async def get_session_questions(
        self,
        session: QASession,
        all_questions: Dict[str, ReaderQuestion]
    ) -> List[ReaderQuestion]:
        """Get all questions in session"""
        return [all_questions[qid] for qid in session.questions if qid in all_questions]


class AnalyticsEngine:
    """
    Analyze Q&A system performance

    Features:
    - Engagement metrics
    - Trending topics
    - Response time analysis
    - Reader participation
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def generate_novel_analytics(
        self,
        novel_id: int,
        questions: List[ReaderQuestion],
        answers: List[AuthorAnswer]
    ) -> QAAnalytics:
        """Generate analytics for novel"""
        analytics = QAAnalytics(
            analytics_id=f"analytics_{novel_id}",
            novel_id=novel_id
        )

        # Count questions by status
        analytics.total_questions = len(questions)
        analytics.answered_questions = sum(1 for q in questions if q.status == QuestionStatus.ANSWERED)
        analytics.pending_questions = sum(1 for q in questions if q.status == QuestionStatus.PENDING)

        # Calculate average response time
        response_times = []
        for answer in answers:
            question = next((q for q in questions if q.question_id == answer.question_id), None)
            if question:
                response_time = (answer.created_at - question.created_at).total_seconds() / 3600
                response_times.append(response_time)

        if response_times:
            analytics.average_response_time_hours = sum(response_times) / len(response_times)

        # Most asked categories
        category_counts = Counter(q.category for q in questions)
        analytics.most_asked_categories = [
            cat.value for cat, _ in category_counts.most_common(5)
        ]

        # Top questions by engagement
        sorted_questions = sorted(questions, key=lambda q: q.upvotes + q.follower_count, reverse=True)
        analytics.top_questions = [q.question_id for q in sorted_questions[:5]]

        # Reader activity
        analytics.active_question_askers = len(set(q.reader_id for q in questions))
        analytics.total_upvotes = sum(q.upvotes for q in questions)

        return analytics


class ReaderQASystem:
    """
    Main Q&A system orchestrator

    Features:
    - Question management
    - Answer management
    - Session coordination
    - Analytics and insights
    """

    def __init__(self, db: AsyncSession):
        self.db = db
        self.question_manager = QuestionManager(db)
        self.answer_manager = AnswerManager(db)
        self.session_manager = QASessionManager(db)
        self.analytics = AnalyticsEngine(db)

    async def reader_ask_question(
        self,
        novel_id: int,
        reader_id: int,
        category: QuestionCategory,
        title: str,
        content: str,
        chapter_id: Optional[int] = None
    ) -> ReaderQuestion:
        """Reader submits question"""
        return await self.question_manager.submit_question(
            novel_id=novel_id,
            reader_id=reader_id,
            category=category,
            title=title,
            content=content,
            chapter_id=chapter_id
        )

    async def author_answer_question(
        self,
        question_id: str,
        author_id: int,
        content: str,
        includes_spoilers: bool = False
    ) -> AuthorAnswer:
        """Author answers question"""
        return await self.answer_manager.submit_answer(
            question_id=question_id,
            author_id=author_id,
            content=content,
            includes_spoilers=includes_spoilers
        )

    async def get_trending_questions(
        self,
        novel_id: int,
        questions: List[ReaderQuestion]
    ) -> List[ReaderQuestion]:
        """Get trending questions for novel"""
        # Filter by novel
        novel_questions = [q for q in questions if q.novel_id == novel_id and q.is_visible]
        return await self.question_manager.get_trending_questions(novel_questions)

    async def schedule_qa_session(
        self,
        novel_id: int,
        author_id: int,
        scheduled_start: datetime,
        title: str,
        duration_hours: int = 1
    ) -> QASession:
        """Schedule live Q&A session"""
        return await self.session_manager.create_session(
            novel_id=novel_id,
            author_id=author_id,
            scheduled_start=scheduled_start,
            title=title,
            duration_hours=duration_hours
        )

    async def generate_analytics_report(
        self,
        novel_id: int,
        questions: List[ReaderQuestion],
        answers: List[AuthorAnswer]
    ) -> QAAnalytics:
        """Generate comprehensive analytics report"""
        return await self.analytics.generate_novel_analytics(
            novel_id=novel_id,
            questions=questions,
            answers=answers
        )

    async def recommend_questions_to_answer(
        self,
        questions: List[ReaderQuestion],
        limit: int = 5
    ) -> List[ReaderQuestion]:
        """Recommend questions for author to answer"""
        # Prioritize: high upvotes, pending status, recent
        pending = [q for q in questions if q.status == QuestionStatus.PENDING and q.is_visible]

        # Score questions
        scored = []
        for q in pending:
            age_hours = (datetime.utcnow() - q.created_at).total_seconds() / 3600
            age_factor = max(1, age_hours / 24)

            # More upvotes = higher priority
            # More recent = slight boost
            score = (q.upvotes * 3) + q.follower_count - (age_factor * 0.5)
            scored.append((score, q))

        scored.sort(key=lambda x: x[0], reverse=True)
        return [q for score, q in scored[:limit]]
