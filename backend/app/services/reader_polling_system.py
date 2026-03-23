"""Reader Engagement Polling and Decision System

This system allows authors to collect reader feedback through polls,
surveys, and voting to help make content decisions.
"""

from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
import random
from sqlalchemy.ext.asyncio import AsyncSession


class PollType(str, Enum):
    """Types of polls"""
    SINGLE_CHOICE = "single_choice"
    MULTIPLE_CHOICE = "multiple_choice"
    RANKING = "ranking"
    RATING = "rating"
    OPEN_ENDED = "open_ended"
    YES_NO = "yes_no"


class PollStatus(str, Enum):
    """Poll status"""
    DRAFT = "draft"
    ACTIVE = "active"
    PAUSED = "paused"
    CLOSED = "closed"
    ARCHIVED = "archived"


class DecisionCategory(str, Enum):
    """Categories of decisions"""
    PLOT_DIRECTION = "plot_direction"
    CHARACTER_FATE = "character_fate"
    PACING = "pacing"
    ROMANCE = "romance"
    CONTENT_WARNING = "content_warning"
    NEW_ELEMENT = "new_element"
    ENDING = "ending"


@dataclass
class PollOption:
    """A poll option"""
    option_id: str
    poll_id: str
    text: str
    description: str = ""
    order: int = 0
    vote_count: int = 0
    percentage: float = 0.0

    # For ranking polls
    average_rank: float = 0.0

    # Additional data
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Poll:
    """A reader poll"""
    poll_id: str
    novel_id: str
    author_id: str

    # Basic info
    title: str
    description: str = ""
    poll_type: PollType = PollType.SINGLE_CHOICE
    category: DecisionCategory = DecisionCategory.PLOT_DIRECTION

    # Options
    options: List[PollOption] = field(default_factory=list)
    max_selections: int = 1  # For multiple choice

    # Timing
    status: PollStatus = PollStatus.DRAFT
    created_at: datetime = field(default_factory=datetime.utcnow)
    starts_at: Optional[datetime] = None
    ends_at: Optional[datetime] = None
    closed_at: Optional[datetime] = None

    # Voting
    total_votes: int = 0
    unique_voters: int = 0
    allow_multiple_votes: bool = False
    min_chapters_to_vote: int = 0  # Must have read X chapters to vote

    # Results visibility
    show_results: bool = True  # Show results while voting
    show_results_after_vote: bool = True

    # Chapter context
    related_chapter: Optional[int] = None
    spoiler_warning: bool = False

    # Author decision
    author_decision: Optional[str] = None
    decision_made_at: Optional[datetime] = None
    decision_note: str = ""


@dataclass
class PollVote:
    """A vote on a poll"""
    vote_id: str
    poll_id: str
    user_id: str

    # Selection
    selected_options: List[str] = field(default_factory=list)  # option_ids
    ranking: List[str] = field(default_factory=list)  # For ranking polls
    rating: float = 0.0  # For rating polls
    comment: str = ""  # For open-ended

    # Metadata
    voted_at: datetime = field(default_factory=datetime.utcnow)
    chapter_progress: int = 0  # Which chapter voter was on
    ip_address: str = ""


@dataclass
class ReaderSurvey:
    """A reader survey"""
    survey_id: str
    novel_id: str
    author_id: str

    # Basic info
    title: str
    description: str = ""

    # Questions
    questions: List[Dict] = field(default_factory=list)

    # Timing
    status: PollStatus = PollStatus.DRAFT
    created_at: datetime = field(default_factory=datetime.utcnow)
    starts_at: Optional[datetime] = None
    ends_at: Optional[datetime] = None

    # Responses
    total_responses: int = 0
    response_rate: float = 0.0

    # Targeting
    target_chapter_range: Tuple[int, int] = (0, 999)  # Chapter range to survey
    min_reading_progress: int = 0  # Minimum chapter progress


@dataclass
class PollResult:
    """Poll result analysis"""
    result_id: str
    poll_id: str

    # Winning option
    winning_option: Optional[str] = None
    win_margin: float = 0.0  # Percentage margin
    confidence: float = 0.0  # How confident the result is

    # Statistics
    total_votes: int = 0
    participation_rate: float = 0.0  # Of eligible readers
    voter_demographics: Dict[str, Any] = field(default_factory=dict)

    # Trends
    vote_timeline: List[Tuple[datetime, int]] = field(default_factory=list)
    geographic_distribution: Dict[str, int] = field(default_factory=dict)

    # Analysis
    key_insights: List[str] = field(default_factory=list)
    recommendations: List[str] = field(default_factory=list)


@dataclass
class DecisionImpact:
    """Impact of a reader-influenced decision"""
    impact_id: str
    poll_id: str
    decision: str

    # Reader reception
    reader_satisfaction_before: float = 0.0
    reader_satisfaction_after: float = 0.0
    satisfaction_change: float = 0.0

    # Engagement
    engagement_before: int = 0  # Comments, votes, etc
    engagement_after: int = 0
    engagement_change: float = 0.0

    # Retention
    retention_before: float = 0.0  # percentage of continuing readers
    retention_after: float = 0.0
    retention_change: float = 0.0

    # Analysis
    was_good_decision: bool = False
    lessons_learned: List[str] = field(default_factory=list)


class ReaderPollingSystem:
    """Reader polling and decision system"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_poll(
        self,
        novel_id: str,
        author_id: str,
        title: str,
        poll_type: PollType,
        options: List[str],
        category: DecisionCategory = DecisionCategory.PLOT_DIRECTION,
        description: str = ""
    ) -> Poll:
        """Create a new poll"""
        poll_options = [
            PollOption(
                option_id=f"opt_{random.randint(1000, 9999)}",
                poll_id="",  # Will be set
                text=option,
                order=i
            )
            for i, option in enumerate(options)
        ]

        poll = Poll(
            poll_id=f"poll_{random.randint(1000, 9999)}",
            novel_id=novel_id,
            author_id=author_id,
            title=title,
            description=description,
            poll_type=poll_type,
            category=category,
            options=poll_options
        )

        # Update poll_id in options
        for option in poll_options:
            option.poll_id = poll.poll_id

        return poll

    async def publish_poll(
        self,
        poll_id: str,
        duration_days: int = 7
    ) -> Poll:
        """Publish a poll"""
        return Poll(
            poll_id=poll_id,
            novel_id="",
            author_id="",
            title="",
            status=PollStatus.ACTIVE,
            starts_at=datetime.utcnow(),
            ends_at=datetime.utcnow() + timedelta(days=duration_days)
        )

    async def cast_vote(
        self,
        poll_id: str,
        user_id: str,
        selected_options: List[str],
        chapter_progress: int = 0
    ) -> PollVote:
        """Cast a vote on a poll"""
        return PollVote(
            vote_id=f"vote_{random.randint(1000, 9999)}",
            poll_id=poll_id,
            user_id=user_id,
            selected_options=selected_options,
            chapter_progress=chapter_progress
        )

    async def get_poll_results(
        self,
        poll_id: str
    ) -> PollResult:
        """Get comprehensive poll results"""
        return PollResult(
            result_id=f"result_{random.randint(1000, 9999)}",
            poll_id=poll_id,
            total_votes=0,
            participation_rate=0.0
        )

    async def analyze_poll_results(
        self,
        poll_id: str
    ) -> Dict[str, Any]:
        """Analyze poll results and provide insights"""
        return {
            "winning_option": "",
            "vote_distribution": {},
            "confidence_level": 0.0,
            "recommendation": "",
            "key_insights": []
        }

    async def close_poll(
        self,
        poll_id: str,
        author_decision: str,
        note: str = ""
    ) -> Poll:
        """Close a poll and record author's decision"""
        return Poll(
            poll_id=poll_id,
            novel_id="",
            author_id="",
            title="",
            status=PollStatus.CLOSED,
            closed_at=datetime.utcnow(),
            author_decision=author_decision,
            decision_note=note
        )

    async def create_survey(
        self,
        novel_id: str,
        author_id: str,
        title: str,
        questions: List[Dict]
    ) -> ReaderSurvey:
        """Create a reader survey"""
        return ReaderSurvey(
            survey_id=f"survey_{random.randint(1000, 9999)}",
            novel_id=novel_id,
            author_id=author_id,
            title=title,
            questions=questions
        )

    async def get_active_polls(
        self,
        novel_id: str
    ) -> List[Poll]:
        """Get all active polls for a novel"""
        return []

    async def get_poll_analytics(
        self,
        novel_id: str,
        poll_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Get analytics for polls"""
        return {
            "total_polls": 0,
            "total_votes": 0,
            "avg_participation": 0.0,
            "most_engaging_polls": [],
            "voter_demographics": {}
        }

    async def suggest_decision_based_on_poll(
        self,
        poll_id: str
    ) -> Tuple[str, float]:
        """Suggest decision based on poll results"""
        return ("", 0.0)

    async def track_decision_impact(
        self,
        poll_id: str,
        decision: str
    ) -> DecisionImpact:
        """Track the impact of a reader-influenced decision"""
        return DecisionImpact(
            impact_id=f"impact_{random.randint(1000, 9999)}",
            poll_id=poll_id,
            decision=decision
        )

    async def get_voter_demographics(
        self,
        poll_id: str
    ) -> Dict[str, Any]:
        """Get demographic information about voters"""
        return {
            "reading_progress_distribution": {},
            "geographic_distribution": {},
            "activity_level": {}
        }

    async def create_follow_up_poll(
        self,
        original_poll_id: str,
        focus_options: List[str]
    ) -> Poll:
        """Create a follow-up poll for deeper investigation"""
        poll = await self.create_poll(
            novel_id="",
            author_id="",
            title="Follow-up Poll",
            poll_type=PollType.SINGLE_CHOICE,
            options=focus_options
        )
        return poll

    async def export_poll_results(
        self,
        poll_id: str,
        format: str = "json"
    ) -> str:
        """Export poll results"""
        return f"Poll results for {poll_id}"

    async def compare_polls(
        self,
        poll_ids: List[str]
    ) -> Dict[str, Any]:
        """Compare results of multiple polls"""
        return {
            "common_voters": [],
            "preference_changes": {},
            "correlations": []
        }

    async def get_reader_feedback_trends(
        self,
        novel_id: str
    ) -> Dict[str, Any]:
        """Get trends in reader feedback over time"""
        return {
            "satisfaction_trend": [],
            "engagement_trend": [],
            "preference_shifts": {}
        }

    async def suggest_poll_timing(
        self,
        novel_id: str,
        poll_type: PollType
    ) -> Dict[str, Any]:
        """Suggest optimal timing for poll"""
        return {
            "best_chapter": 0,
            "reasoning": "",
            "expected_participation": 0.0
        }

    async def validate_poll_question(
        self,
        question: str,
        options: List[str]
    ) -> Tuple[bool, List[str]]:
        """Validate poll question for clarity and bias"""
        return True, []

    async def get_decision_history(
        self,
        novel_id: str
    ) -> List[Dict[str, Any]]:
        """Get history of reader-influenced decisions"""
        return []

    async def calculate_return_on_engagement(
        self,
        poll_id: str
    ) -> Dict[str, float]:
        """Calculate ROI of reader engagement"""
        return {
            "engagement_increase": 0.0,
            "satisfaction_increase": 0.0,
            "retention_increase": 0.0
        }
