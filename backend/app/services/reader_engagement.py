"""
Reader Engagement and Analytics System

This system provides comprehensive reader engagement tracking and
analytics to help authors understand their audience.
"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from collections import Counter
import re

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, func, desc
from sqlalchemy.orm import selectinload


@dataclass
class ReaderComment:
    """Reader comment on novel/chapter"""
    id: int
    novel_id: int
    chapter_id: int
    reader_id: int
    content: str
    parent_comment_id: Optional[int] = None
    created_at: datetime = field(default_factory=datetime.utcnow)
    likes: int = 0
    edited: bool = False

    def is_reply(self) -> bool:
        """Check if this is a reply to another comment"""
        return self.parent_comment_id is not None


@dataclass
class ReaderRating:
    """Reader rating for novel/chapter"""
    id: int
    novel_id: int
    chapter_id: Optional[int]
    reader_id: int
    rating: float  # 1-5 scale
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: Optional[datetime] = None

    def is_valid(self) -> bool:
        """Check if rating is in valid range"""
        return 1.0 <= self.rating <= 5.0


@dataclass
class ReaderBookmark:
    """Reader bookmark for later reading"""
    id: int
    novel_id: int
    chapter_id: int
    reader_id: int
    position: int
    note: Optional[str] = None
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class ReaderProfile:
    """Reader profile and preferences"""
    reader_id: int
    favorite_genres: List[str]
    preferred_length: str  # short, medium, long, any
    reading_frequency: str  # daily, weekly, monthly
    reading_history: List[Dict[str, Any]] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: Optional[datetime] = None

    def add_to_history(self, novel_id: int, rating: float):
        """Add novel to reading history"""
        self.reading_history.append({
            "novel_id": novel_id,
            "rating": rating,
            "read_at": datetime.utcnow().isoformat()
        })
        self.updated_at = datetime.utcnow()


@dataclass
class ChapterAnalytics:
    """Analytics for a specific chapter"""
    chapter_id: int
    total_views: int
    unique_readers: int
    completion_rate: float  # 0-1
    avg_rating: float
    avg_time_spent: float  # seconds
    comments_count: int
    bookmarks_count: int
    created_at: datetime = field(default_factory=datetime.utcnow)


class ChapterAnalytics:
    """
    Track chapter-level analytics

    Features:
    - View tracking
    - Read completion tracking
    - Engagement metrics
    - Heatmap generation
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def track_view(
        self,
        novel_id: int,
        chapter_id: int,
        reader_id: int
    ) -> bool:
        """
        Track a chapter view

        Args:
            novel_id: Novel ID
            chapter_id: Chapter ID
            reader_id: Reader ID

        Returns:
            True if tracked
        """
        # In real system, save to database
        return True

    async def track_completion(
        self,
        novel_id: int,
        chapter_id: int,
        reader_id: int,
        completion_percentage: float
    ) -> bool:
        """
        Track read completion

        Args:
            novel_id: Novel ID
            chapter_id: Chapter ID
            reader_id: Reader ID
            completion_percentage: Completion percentage (0-100)

        Returns:
            True if tracked
        """
        # In real system, save to database
        return True

    async def get_chapter_stats(
        self,
        novel_id: int,
        chapter_id: int
    ) -> Dict[str, Any]:
        """
        Get chapter statistics

        Args:
            novel_id: Novel ID
            chapter_id: Chapter ID

        Returns:
            Chapter statistics
        """
        # In real system, query database
        return {
            "total_views": 1000,
            "unique_readers": 800,
            "completion_rate": 0.85,
            "avg_rating": 4.5,
            "avg_time_spent": 300
        }

    async def get_reading_heatmap(
        self,
        novel_id: int,
        chapter_id: int
    ) -> Dict[str, Any]:
        """
        Get reading heatmap (most/least read sections)

        Args:
            novel_id: Novel ID
            chapter_id: Chapter ID

        Returns:
            Heatmap data
        """
        # In real system, analyze reading patterns
        return {
            "hot_sections": [0, 1, 2],  # Section indices
            "cold_sections": [10, 11, 12],
            "drop_off_points": [5, 8]
        }


class EngagementMetrics:
    """
    Calculate engagement metrics

    Features:
    - Engagement score calculation
    - Retention rate calculation
    - Viral content detection
    """

    def __init__(self):
        pass  # Initialize

    def calculate_engagement_score(self, data: Dict[str, int]) -> float:
        """
        Calculate overall engagement score (0-100)

        Args:
            data: Engagement data

        Returns:
            Engagement score
        """
        weights = {
            "views": 0.3,
            "unique_readers": 0.3,
            "comments": 0.2,
            "ratings": 0.1,
            "bookmarks": 0.05,
            "shares": 0.05
        }

        # Normalize values (assuming baselines)
        score = 0

        if data.get("views", 0) > 0:
            score += min(data["views"] / 100, 1) * weights["views"] * 100

        if data.get("unique_readers", 0) > 0:
            score += min(data["unique_readers"] / 100, 1) * weights["unique_readers"] * 100

        if data.get("comments", 0) > 0:
            score += min(data["comments"] / 50, 1) * weights["comments"] * 100

        if data.get("ratings", 0) > 0:
            score += min(data["ratings"] / 20, 1) * weights["ratings"] * 100

        if data.get("bookmarks", 0) > 0:
            score += min(data["bookmarks"] / 20, 1) * weights["bookmarks"] * 100

        if data.get("shares", 0) > 0:
            score += min(data["shares"] / 10, 1) * weights["shares"] * 100

        return min(score, 100)

    def calculate_retention(self, data: Dict[str, int]) -> float:
        """
        Calculate reader retention rate

        Args:
            data: View data by chapter

        Returns:
            Retention rate (0-1)
        """
        views = [v for k, v in data.items() if "chapter" in k and "views" in k]

        if not views or len(views) < 2:
            return 1.0

        # Retention = (last chapter views) / (first chapter views)
        first_views = views[0]
        last_views = views[-1]

        if first_views == 0:
            return 0.0

        return last_views / first_views

    def is_viral(self, data: Dict[str, Any]) -> bool:
        """
        Check if content is viral

        Args:
            data: Engagement data

        Returns:
            True if viral
        """
        # Viral criteria: significantly above average
        views = data.get("views", 0)
        shares = data.get("shares", 0)
        comments = data.get("comments", 0)
        avg_views = data.get("avg_views", 0)

        # Viral if: 3x average views AND high engagement
        if avg_views > 0 and views >= avg_views * 3:
            # High engagement (shares + comments)
            engagement_ratio = (shares + comments) / views if views > 0 else 0
            return engagement_ratio > 0.1

        return False


class SentimentAnalyzer:
    """
    Analyze sentiment in comments and reviews

    Features:
    - Positive/negative/neutral classification
    - Sentiment score (0-1)
    - Emotion detection
    - Batch analysis
    """

    def __init__(self):
        # Positive and negative word lists
        self.positive_words = [
            "love", "amazing", "great", "beautiful", "excellent",
            "awesome", "fantastic", "wonderful", "brilliant", "perfect",
            "favorite", "best", "incredible", "outstanding"
        ]

        self.negative_words = [
            "disappointed", "boring", "slow", "bad", "worst",
            "hate", "terrible", "awful", "poor", "weak", "forced",
            "dislike", "annoying", "frustrating", "confusing"
        ]

    def analyze(self, text: str) -> Dict[str, Any]:
        """
        Analyze sentiment of text

        Args:
            text: Text to analyze

        Returns:
            Sentiment analysis result
        """
        text_lower = text.lower()

        # Count positive and negative words
        positive_count = sum(1 for word in self.positive_words if word in text_lower)
        negative_count = sum(1 for word in self.negative_words if word in text_lower)

        # Calculate score (-1 to 1)
        total_words = positive_count + negative_count
        if total_words == 0:
            score = 0.0
        else:
            score = (positive_count - negative_count) / total_words

        # Determine sentiment
        if score > 0.3:
            sentiment = "positive"
        elif score < -0.3:
            sentiment = "negative"
        else:
            sentiment = "neutral"

        # Normalize to 0-1 scale
        normalized_score = (score + 1) / 2

        return {
            "sentiment": sentiment,
            "score": normalized_score,
            "positive_words": positive_count,
            "negative_words": negative_count
        }

    def batch_analyze(self, texts: List[str]) -> List[Dict[str, Any]]:
        """
        Analyze multiple texts

        Args:
            texts: List of texts

        Returns:
            List of analysis results
        """
        return [self.analyze(text) for text in texts]


class RecommendationEngine:
    """
    Personalized recommendation engine

    Features:
    - Recommend novels based on preferences
    - Recommend similar authors
    - Collaborative filtering
    - Content-based filtering
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def recommend_novels(
        self,
        reader_profile: ReaderProfile,
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Recommend novels to reader

        Args:
            reader_profile: Reader profile
            limit: Max recommendations

        Returns:
            List of recommended novels
        """
        # In real system, query database and apply algorithms
        # For now, return mock recommendations
        return []

    async def recommend_similar_authors(
        self,
        author_id: int,
        reader_id: int,
        limit: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Recommend similar authors

        Args:
            author_id: Author ID
            reader_id: Reader ID
            limit: Max recommendations

        Returns:
            List of recommended authors
        """
        # In real system, query database
        return []


class AuthorDashboard:
    """
    Author analytics dashboard

    Features:
    - Overview statistics
    - Chapter performance
    - Reader demographics
    - Engagement trends
    - Revenue tracking
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_overview(self, author_id: int) -> Dict[str, Any]:
        """
        Get author overview statistics

        Args:
            author_id: Author ID

        Returns:
            Overview statistics
        """
        # In real system, query database
        return {
            "total_views": 50000,
            "total_readers": 3500,
            "total_rating": 4.5,
            "total_novels": 3,
            "trend": "increasing"
        }

    async def get_chapter_performance(
        self,
        novel_id: int
    ) -> List[Dict[str, Any]]:
        """
        Get chapter-by-chapter performance

        Args:
            novel_id: Novel ID

        Returns:
            List of chapter performance data
        """
        # In real system, query database
        return []

    async def get_reader_demographics(
        self,
        novel_id: int
    ) -> Dict[str, Any]:
        """
        Get reader demographics

        Args:
            novel_id: Novel ID

        Returns:
            Demographic data
        """
        # In real system, query database
        return {
            "age_distribution": {
                "18-24": 0.3,
                "25-34": 0.4,
                "35-44": 0.2,
                "45+": 0.1
            },
            "gender_distribution": {
                "male": 0.45,
                "female": 0.5,
                "other": 0.05
            },
            "geographic_distribution": {
                "US": 0.4,
                "CN": 0.3,
                "EU": 0.3
            }
        }

    async def get_engagement_trends(
        self,
        novel_id: int,
        days: int = 30
    ) -> Dict[str, Any]:
        """
        Get engagement trends over time

        Args:
            novel_id: Novel ID
            days: Number of days

        Returns:
            Trend data
        """
        # In real system, query database
        return {
            "dates": [],
            "views": [],
            "comments": []
        }


class MonetizationTracker:
    """
    Track monetization and earnings

    Features:
    - Donation tracking
    - Subscription tracking
    - Ad revenue tracking
    - Revenue summaries
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def record_donation(
        self,
        novel_id: int,
        reader_id: int,
        amount: float,
        currency: str = "USD"
    ) -> Dict[str, Any]:
        """
        Record a donation

        Args:
            novel_id: Novel ID
            reader_id: Reader ID
            amount: Donation amount
            currency: Currency code

        Returns:
            Donation record
        """
        donation = {
            "novel_id": novel_id,
            "reader_id": reader_id,
            "amount": amount,
            "currency": currency,
            "timestamp": datetime.utcnow().isoformat()
        }

        # In real system, save to database
        return donation

    async def record_subscription(
        self,
        novel_id: int,
        reader_id: int,
        plan: str,
        amount: float
    ) -> Dict[str, Any]:
        """
        Record a subscription

        Args:
            novel_id: Novel ID
            reader_id: Reader ID
            plan: Plan type
            amount: Amount

        Returns:
            Subscription record
        """
        subscription = {
            "novel_id": novel_id,
            "reader_id": reader_id,
            "plan": plan,
            "amount": amount,
            "timestamp": datetime.utcnow().isoformat()
        }

        # In real system, save to database
        return subscription

    async def get_revenue_summary(
        self,
        author_id: int,
        period: str = "month"
    ) -> Dict[str, Any]:
        """
        Get revenue summary

        Args:
            author_id: Author ID
            period: Period (day, week, month, year)

        Returns:
            Revenue summary
        """
        # In real system, query database
        return {
            "total_revenue": 1000.0,
            "donations": 300.0,
            "subscriptions": 500.0,
            "ads": 200.0,
            "period": period
        }
