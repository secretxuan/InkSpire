"""
Intelligent Content Discovery and Recommendation Engine

This system provides personalized novel recommendations, trending discovery,
and similar novel suggestions using multiple algorithms.
"""

from typing import Dict, List, Optional, Any, Tuple, Set
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
import json
import random
from collections import defaultdict, Counter

from sqlalchemy.ext.asyncio import AsyncSession


class RecommendationAlgorithm(str, Enum):
    """Recommendation algorithms"""
    COLLABORATIVE_FILTERING = "collaborative_filtering"  # Users like you liked this
    CONTENT_BASED = "content_based"  # Similar to what you liked
    HYBRID = "hybrid"  # Combination of both
    POPULARITY_BASED = "popularity_based"  # Most popular
    TRENDING = "trending"  # Rising in popularity
    NOVELTY_BASED = "novelty_based"  # Discover new/unpopular
    DIVERSITY_BASED = "diversity_based"  # Diverse recommendations


class DiscoverySource(str, Enum):
    """Sources for discovery signals"""
    READING_HISTORY = "reading_history"  # What user read
    FAVORITES = "favorites"  # User's favorites
    BOOKMARKS = "bookmarks"  # User's bookmarks
    RATINGS = "ratings"  # User's ratings
    SIMILAR_USERS = "similar_users"  # Similar users' preferences
    GLOBAL_POPULARITY = "global_popularity"  # Overall popularity
    GENRE_PREFERENCES = "genre_preferences"  # User's genre preferences


@dataclass
class NovelScore:
    """Score for a novel"""
    novel_id: str
    score: float = 0.0  # 0-1
    algorithm: RecommendationAlgorithm = RecommendationAlgorithm.HYBRID

    # Score breakdown
    relevance_score: float = 0.0
    popularity_score: float = 0.0
    diversity_score: float = 0.0
    novelty_score: float = 0.0

    # Metadata
    calculated_at: datetime = field(default_factory=datetime.utcnow)
    reasons: List[str] = field(default_factory=list)


@dataclass
class UserPreference:
    """User's reading preferences"""
    preference_id: str
    user_id: str

    # Genre preferences
    genre_scores: Dict[str, float] = field(default_factory=dict)  # genre -> score (0-1)

    # Tag preferences
    tag_scores: Dict[str, float] = field(default_factory=dict)

    # Length preferences
    preferred_length_min: int = 50000
    preferred_length_max: int = 150000

    # Reading habits
    preferred_genres: List[str] = field(default_factory=list)
    avoided_genres: List[str] = field(default_factory=list)
    preferred_tags: List[str] = field(default_factory=list)
    avoided_tags: List[str] = field(default_factory=list)

    # Discovery settings
    discovery_mode: str = "balanced"  # explore, balanced, exploit
    diversity_weight: float = 0.3  # How much to prioritize diversity

    # Metadata
    updated_at: datetime = field(default_factory=datetime.utcnow)
    last_calculated: datetime = field(default_factory=datetime.utcnow)


@dataclass
class ReadingHistory:
    """User's reading history"""
    history_id: str
    user_id: str
    novel_id: str

    # Engagement
    completed: bool = False
    completion_percentage: float = 0.0
    time_spent_minutes: int = 0

    # Rating
    rating: int = 0  # 0-5 or 0-10

    # Actions
    favorited: bool = False
    bookmarked: bool = False
    shared: bool = False

    # Timestamps
    started_at: datetime = field(default_factory=datetime.utcnow)
    last_read_at: datetime = field(default_factory=datetime.utcnow)
    completed_at: Optional[datetime] = None


@dataclass
class RecommendationResult:
    """A recommendation result"""
    novel_id: str
    user_id: str

    # Score
    score: NovelScore

    # Novel info
    title: str = ""
    author: str = ""
    genre: str = ""
    tags: List[str] = field(default_factory=list)
    description: str = ""

    # Reasons
    reason: str = ""
    similar_to: List[str] = field(default_factory=list)  # Similar novel IDs
    also_liked_by: List[str] = field(default_factory=list)  # User IDs who liked both

    # Metadata
    generated_at: datetime = field(default_factory=datetime.utcnow)
    algorithm: RecommendationAlgorithm = RecommendationAlgorithm.HYBRID


@dataclass
class TrendingMetrics:
    """Trending metrics for a novel"""
    novel_id: str

    # Current metrics
    daily_views: int = 0
    daily_reads: int = 0
    daily_favorites: int = 0
    daily_completions: int = 0

    # Velocity
    view_velocity: float = 0.0  # Rate of change
    read_velocity: float = 0.0
    favorite_velocity: float = 0.0

    # Trends
    trend_score: float = 0.0  # Overall trend score
    trend_direction: str = "stable"  # rising, stable, falling

    # Period
    period_start: datetime = field(default_factory=datetime.utcnow)
    period_end: datetime = field(default_factory=datetime.utcnow)


class SimilarityMatcher:
    """Match similar novels"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def calculate_similarity(
        self,
        novel1_id: str,
        novel1_genres: List[str],
        novel1_tags: List[str],
        novel2_id: str,
        novel2_genres: List[str],
        novel2_tags: List[str]
    ) -> float:
        """Calculate similarity between two novels (0-1)"""

        score = 0.0

        # Genre overlap (40% weight)
        genre_overlap = len(set(novel1_genres) & set(novel2_genres))
        genre_similarity = genre_overlap / max(len(novel1_genres), len(novel2_genres), 1)
        score += genre_similarity * 0.4

        # Tag overlap (40% weight)
        tag_overlap = len(set(novel1_tags) & set(novel2_tags))
        tag_similarity = tag_overlap / max(len(novel1_tags), len(novel2_tags), 1)
        score += tag_similarity * 0.4

        # Base similarity (20% weight)
        score += 0.2

        return min(score, 1.0)

    async def find_similar_novels(
        self,
        novel_id: str,
        genres: List[str],
        tags: List[str],
        limit: int = 10
    ) -> List[Tuple[str, float]]:
        """Find similar novels"""

        # In production, would query database
        # For now, return mock results
        similar_novels = [
            (f"novel_{i}", random.uniform(0.5, 0.9))
            for i in range(limit)
        ]

        return similar_novels


class CollaborativeFilteringEngine:
    """Collaborative filtering recommendations"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def find_similar_users(
        self,
        user_id: str,
        user_history: List[ReadingHistory]
    ) -> List[Tuple[str, float]]:
        """Find users with similar tastes"""

        # In production, would use user-item matrix and similarity algorithms
        # For now, return mock results
        similar_users = [
            (f"user_{i}", random.uniform(0.5, 0.9))
            for i in range(5)
        ]

        return similar_users

    async def recommend_from_similar_users(
        self,
        similar_users: List[Tuple[str, float]],
        exclude_novels: Set[str],
        limit: int = 10
    ) -> List[Tuple[str, float]]:
        """Recommend novels liked by similar users"""

        # In production, would query novels liked by similar users
        # For now, return mock results
        recommendations = [
            (f"novel_{i}", random.uniform(0.6, 0.95))
            for i in range(limit)
        ]

        # Filter out excluded novels
        recommendations = [
            (novel_id, score)
            for novel_id, score in recommendations
            if novel_id not in exclude_novels
        ]

        return recommendations[:limit]


class ContentBasedEngine:
    """Content-based recommendations"""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.similarity_matcher = SimilarityMatcher(db)

    async def recommend_based_on_history(
        self,
        user_history: List[ReadingHistory],
        exclude_novels: Set[str],
        limit: int = 10
    ) -> List[Tuple[str, float]]:
        """Recommend based on user's reading history"""

        # In production, would find similar novels to user's favorites
        # For now, return mock results
        recommendations = [
            (f"novel_{i}", random.uniform(0.6, 0.9))
            for i in range(limit)
        ]

        return [
            (novel_id, score)
            for novel_id, score in recommendations
            if novel_id not in exclude_novels
        ][:limit]


class TrendingAnalyzer:
    """Analyze trending novels"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def calculate_trending_score(
        self,
        novel_id: str
    ) -> TrendingMetrics:
        """Calculate trending metrics for a novel"""

        metrics = TrendingMetrics(novel_id=novel_id)

        # In production, would calculate from actual data
        metrics.daily_views = random.randint(100, 10000)
        metrics.daily_reads = random.randint(50, 5000)
        metrics.daily_favorites = random.randint(10, 500)
        metrics.daily_completions = random.randint(5, 100)

        # Calculate velocities
        metrics.view_velocity = random.uniform(-50, 100)
        metrics.read_velocity = random.uniform(-25, 50)
        metrics.favorite_velocity = random.uniform(-10, 20)

        # Calculate trend score
        metrics.trend_score = (
            metrics.view_velocity * 0.3 +
            metrics.read_velocity * 0.4 +
            metrics.favorite_velocity * 0.3
        )

        # Determine direction
        if metrics.trend_score > 20:
            metrics.trend_direction = "rising"
        elif metrics.trend_score < -10:
            metrics.trend_direction = "falling"
        else:
            metrics.trend_direction = "stable"

        return metrics

    async def get_trending_novels(
        self,
        limit: int = 10
    ) -> List[Tuple[str, float]]:
        """Get currently trending novels"""

        # In production, would query database
        trending = [
            (f"novel_{i}", random.uniform(0.6, 0.95))
            for i in range(limit)
        ]

        return sorted(trending, key=lambda x: x[1], reverse=True)[:limit]


class PreferenceLearner:
    """Learn user preferences from behavior"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def learn_preferences(
        self,
        user_id: str,
        reading_history: List[ReadingHistory]
    ) -> UserPreference:
        """Learn preferences from reading history"""

        preference = UserPreference(
            preference_id=f"pref_{random.randint(1000, 9999)}",
            user_id=user_id
        )

        # In production, would analyze reading history
        # For now, set some default preferences
        preference.genre_scores = {
            "fantasy": 0.8,
            "science_fiction": 0.7,
            "romance": 0.5
        }
        preference.preferred_genres = ["fantasy", "science_fiction"]
        preference.preferred_length_min = 50000
        preference.preferred_length_max = 150000

        return preference

    async def update_preferences(
        self,
        user_id: str,
        action: str,  # read, favorite, rate, etc.
        novel_id: str,
        novel_genres: List[str],
        novel_tags: List[str]
    ) -> UserPreference:
        """Update preferences based on user action"""

        preference = await self.learn_preferences(user_id, [])

        # Update genre scores based on action
        weight = 0.0
        if action == "favorite":
            weight = 0.2
        elif action == "complete":
            weight = 0.1
        elif action == "rate_high":
            weight = 0.15

        for genre in novel_genres:
            if genre not in preference.genre_scores:
                preference.genre_scores[genre] = 0.5
            preference.genre_scores[genre] = min(1.0, preference.genre_scores[genre] + weight)

        preference.updated_at = datetime.utcnow()
        preference.last_calculated = datetime.utcnow()

        return preference


class RecommendationEngine:
    """Generate recommendations"""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.collaborative_engine = CollaborativeFilteringEngine(db)
        self.content_engine = ContentBasedEngine(db)
        self.trending_analyzer = TrendingAnalyzer(db)

    async def generate_recommendations(
        self,
        user_id: str,
        user_preferences: UserPreference,
        reading_history: List[ReadingHistory],
        algorithm: RecommendationAlgorithm = RecommendationAlgorithm.HYBRID,
        limit: int = 10
    ) -> List[RecommendationResult]:
        """Generate personalized recommendations"""

        results = []

        # Get novels user has already read
        exclude_novels = {h.novel_id for h in reading_history}

        if algorithm in [RecommendationAlgorithm.COLLABORATIVE_FILTERING, RecommendationAlgorithm.HYBRID]:
            # Collaborative filtering
            similar_users = await self.collaborative_engine.find_similar_users(
                user_id,
                reading_history
            )
            cf_recommendations = await self.collaborative_engine.recommend_from_similar_users(
                similar_users,
                exclude_novels,
                limit
            )

            for novel_id, score in cf_recommendations:
                result = RecommendationResult(
                    novel_id=novel_id,
                    user_id=user_id,
                    score=NovelScore(
                        novel_id=novel_id,
                        score=score,
                        algorithm=RecommendationAlgorithm.COLLABORATIVE_FILTERING,
                        relevance_score=score
                    ),
                    reason="Readers like you enjoyed this"
                )
                results.append(result)

        if algorithm in [RecommendationAlgorithm.CONTENT_BASED, RecommendationAlgorithm.HYBRID]:
            # Content-based
            cb_recommendations = await self.content_engine.recommend_based_on_history(
                reading_history,
                exclude_novels,
                limit
            )

            for novel_id, score in cb_recommendations:
                result = RecommendationResult(
                    novel_id=novel_id,
                    user_id=user_id,
                    score=NovelScore(
                        novel_id=novel_id,
                        score=score,
                        algorithm=RecommendationAlgorithm.CONTENT_BASED,
                        relevance_score=score
                    ),
                    reason="Similar to novels you've enjoyed"
                )
                results.append(result)

        if algorithm == RecommendationAlgorithm.TRENDING:
            # Trending
            trending = await self.trending_analyzer.get_trending_novels(limit)

            for novel_id, score in trending:
                result = RecommendationResult(
                    novel_id=novel_id,
                    user_id=user_id,
                    score=NovelScore(
                        novel_id=novel_id,
                        score=score,
                        algorithm=RecommendationAlgorithm.TRENDING,
                        popularity_score=score
                    ),
                    reason="Popular right now"
                )
                results.append(result)

        # Sort by score and limit
        results.sort(key=lambda r: r.score.score, reverse=True)

        return results[:limit]

    async def get_similar_novels(
        self,
        novel_id: str,
        genres: List[str],
        tags: List[str],
        limit: int = 10
    ) -> List[Tuple[str, float]]:
        """Get similar novels"""

        matcher = SimilarityMatcher(self.db)
        return await matcher.find_similar_novels(novel_id, genres, tags, limit)


class DiscoverySystem:
    """Main discovery and recommendation system"""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.recommendation_engine = RecommendationEngine(db)
        self.preference_learner = PreferenceLearner(db)
        self.trending_analyzer = TrendingAnalyzer(db)

    async def get_personalized_recommendations(
        self,
        user_id: str,
        limit: int = 10
    ) -> List[RecommendationResult]:
        """Get personalized recommendations for user"""

        # Learn preferences
        preferences = await self.preference_learner.learn_preferences(
            user_id,
            []
        )

        # Generate recommendations
        recommendations = await self.recommendation_engine.generate_recommendations(
            user_id=user_id,
            user_preferences=preferences,
            reading_history=[],
            algorithm=RecommendationAlgorithm.HYBRID,
            limit=limit
        )

        return recommendations

    async def get_trending_novels(
        self,
        limit: int = 10
    ) -> List[Tuple[str, float, TrendingMetrics]]:
        """Get trending novels"""

        trending = await self.trending_analyzer.get_trending_novels(limit)

        results = []
        for novel_id, score in trending:
            metrics = await self.trending_analyzer.calculate_trending_score(novel_id)
            results.append((novel_id, score, metrics))

        return results

    async def get_similar_novels(
        self,
        novel_id: str,
        genres: List[str],
        tags: List[str],
        limit: int = 10
    ) -> List[Tuple[str, float]]:
        """Get novels similar to given novel"""

        return await self.recommendation_engine.get_similar_novels(
            novel_id=novel_id,
            genres=genres,
            tags=tags,
            limit=limit
        )

    async def record_reading_action(
        self,
        user_id: str,
        novel_id: str,
        action: str,
        novel_genres: List[str],
        novel_tags: List[str]
    ) -> UserPreference:
        """Record user action and update preferences"""

        return await self.preference_learner.update_preferences(
            user_id=user_id,
            action=action,
            novel_id=novel_id,
            novel_genres=novel_genres,
            novel_tags=novel_tags
        )

    async def explore_by_genre(
        self,
        genre: str,
        limit: int = 10
    ) -> List[str]:
        """Explore novels in a genre"""

        # In production, would query database
        return [f"novel_{i}" for i in range(limit)]

    async def search_novels(
        self,
        query: str,
        genres: Optional[List[str]] = None,
        tags: Optional[List[str]] = None,
        min_rating: Optional[float] = None,
        limit: int = 10
    ) -> List[str]:
        """Search novels with filters"""

        # In production, would implement full-text search
        return [f"novel_{i}" for i in range(limit)]
