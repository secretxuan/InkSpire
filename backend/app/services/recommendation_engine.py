"""
Intelligent Recommendation Engine

This system provides personalized novel recommendations using
content-based filtering, collaborative filtering, and hybrid approaches.
"""

from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from datetime import datetime, date, timedelta
from enum import Enum
import json
from decimal import Decimal
from collections import defaultdict, Counter

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, func, desc, or_


class RecommendationMethod(str, Enum):
    """Recommendation methods"""
    CONTENT_BASED = "content_based"
    COLLABORATIVE = "collaborative"
    HYBRID = "hybrid"
    TRENDING = "trending"
    POPULAR = "popular"
    SIMILAR_USERS = "similar_users"
    COLD_START = "cold_start"


class RecommendationReason(str, Enum):
    """Reasons for recommendation"""
    SIMILAR_TO_READ = "similar_to_read"
    SIMILAR_TO_LIKED = "similar_to_liked"
    POPULAR_IN_GENRE = "popular_in_genre"
    TRENDING_NOW = "trending_now"
    USERS_ALSO_LIKED = "users_also_liked"
    NEW_RELEASE = "new_release"
    HIGH_RATED = "high_rated"
    AUTHOR_FOLLOW = "author_follow"
    SAME_SERIES = "same_series"
    DISCOVERY = "discovery"


@dataclass
class NovelFeatures:
    """Novel features for recommendation"""
    novel_id: int
    title: str
    genre: str
    tags: List[str] = field(default_factory=list)
    author_id: int = 0

    # Content features
    summary_embedding: Optional[List[float]] = None
    themes: List[str] = field(default_factory=list)
    writing_style: str = ""

    # Metadata
    word_count: int = 0
    chapter_count: int = 0
    language: str = "zh"

    # Engagement metrics
    views: int = 0
    likes: int = 0
    comments: int = 0
    bookmarks: int = 0
    rating: Decimal = Decimal("0.0")

    # Publication info
    published_at: Optional[datetime] = None
    last_updated: Optional[datetime] = None


@dataclass
class UserPreference:
    """User reading preferences"""
    user_id: int

    # Genre preferences
    genre_scores: Dict[str, float] = field(default_factory=dict)

    # Tag preferences
    tag_scores: Dict[str, float] = field(default_factory=dict)

    # Author preferences
    followed_authors: List[int] = field(default_factory=dict)

    # Reading history
    read_novels: List[int] = field(default_factory=list)
    liked_novels: List[int] = field(default_factory=list)
    bookmarked_novels: List[int] = field(default_factory=list)

    # Activity patterns
    avg_reading_time: int = 0  # minutes per session
    preferred_length: str = "medium"  # short, medium, long
    preferred_update_frequency: str = "weekly"

    updated_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class Recommendation:
    """Single recommendation"""
    novel_id: int
    score: float
    method: RecommendationMethod
    reason: RecommendationReason
    explanation: str = ""
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class RecommendationList:
    """List of recommendations"""
    user_id: int
    recommendations: List[Recommendation]
    generated_at: datetime = field(default_factory=datetime.utcnow)
    algorithm_version: str = "1.0"
    diversity_score: float = 0.0
    novelty_score: float = 0.0


@dataclass
class TrendingMetrics:
    """Trending metrics for novels"""
    novel_id: int
    trending_score: float
    velocity: float  # Rate of change
    momentum: float  # Sustained growth
    spike_score: float  # Sudden popularity
    period_start: datetime = field(default_factory=datetime.utcnow)
    period_end: datetime = field(default_factory=datetime.utcnow)


@dataclass
class SimilarityScore:
    """Similarity between two novels"""
    novel_a_id: int
    novel_b_id: int
    similarity: float  # 0-1
    common_tags: List[str] = field(default_factory=list)
    common_themes: List[str] = field(default_factory=list)
    genre_match: bool = False


class ContentBasedFilter:
    """
    Content-based recommendation using novel features

    Features:
    - Tag similarity
    - Genre matching
    - Theme analysis
    - Writing style comparison
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def calculate_similarity(
        self,
        novel_a: NovelFeatures,
        novel_b: NovelFeatures
    ) -> SimilarityScore:
        """
        Calculate similarity between two novels

        Args:
            novel_a: First novel
            novel_b: Second novel

        Returns:
            Similarity score
        """
        # Genre match (high weight)
        genre_score = 1.0 if novel_a.genre == novel_b.genre else 0.0

        # Tag overlap (medium weight)
        tags_a = set(novel_a.tags)
        tags_b = set(novel_b.tags)
        common_tags = list(tags_a & tags_b)
        tag_score = len(common_tags) / max(len(tags_a | tags_b), 1)

        # Theme overlap (medium weight)
        themes_a = set(novel_a.themes)
        themes_b = set(novel_b.themes)
        common_themes = list(themes_a & themes_b)
        theme_score = len(common_themes) / max(len(themes_a | themes_b), 1)

        # Author match (low weight - for series)
        author_score = 1.0 if novel_a.author_id == novel_b.author_id else 0.0

        # Weighted combination
        similarity = (
            genre_score * 0.4 +
            tag_score * 0.3 +
            theme_score * 0.2 +
            author_score * 0.1
        )

        return SimilarityScore(
            novel_a_id=novel_a.novel_id,
            novel_b_id=novel_b.novel_id,
            similarity=similarity,
            common_tags=common_tags,
            common_themes=common_themes,
            genre_match=genre_score > 0
        )

    async def get_similar_novels(
        self,
        novel_id: int,
        limit: int = 10
    ) -> List[Tuple[int, float]]:
        """
        Get similar novels

        Args:
            novel_id: Novel ID
            limit: Max results

        Returns:
            List of (novel_id, similarity_score)
        """
        # In production, query database and calculate
        return []

    async def recommend_for_user(
        self,
        user_pref: UserPreference,
        limit: int = 10
    ) -> List[Recommendation]:
        """
        Recommend based on user preferences

        Args:
            user_pref: User preferences
            limit: Max results

        Returns:
            List of recommendations
        """
        recommendations = []

        # Score based on genre preferences
        for genre, score in user_pref.genre_scores.items():
            # In production, find novels in this genre
            pass

        # Score based on tag preferences
        for tag, score in user_pref.tag_scores.items():
            # In production, find novels with this tag
            pass

        return recommendations[:limit]


class CollaborativeFilter:
    """
    Collaborative filtering using user behavior

    Features:
    - User-based collaborative filtering
    - Item-based collaborative filtering
    - Matrix factorization
    - Neighborhood methods
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def find_similar_users(
        self,
        user_id: int,
        limit: int = 20
    ) -> List[Tuple[int, float]]:
        """
        Find users with similar taste

        Args:
            user_id: User ID
            limit: Max results

        Returns:
            List of (user_id, similarity_score)
        """
        # In production, calculate using reading history
        return []

    async def get_users_also_liked(
        self,
        novel_id: int,
        limit: int = 10
    ) -> List[Tuple[int, float]]:
        """
        Get novels liked by users who liked this novel

        Args:
            novel_id: Novel ID
            limit: Max results

        Returns:
            List of (novel_id, score)
        """
        # In production, query and calculate
        return []

    async def recommend_for_user(
        self,
        user_id: int,
        limit: int = 10
    ) -> List[Recommendation]:
        """
        Recommend using collaborative filtering

        Args:
            user_id: User ID
            limit: Max results

        Returns:
            List of recommendations
        """
        # Find similar users
        similar_users = await self.find_similar_users(user_id)

        # Get novels liked by similar users
        recommendations = []

        for similar_user_id, similarity in similar_users[:10]:
            # Get their liked novels
            # Score by user similarity
            pass

        return recommendations[:limit]


class TrendingDetector:
    """
    Detect trending novels

    Features:
    - Velocity calculation
    - Momentum tracking
    - Spike detection
    - Time-decay scoring
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def calculate_trending_score(
        self,
        novel_id: int,
        period_hours: int = 24
    ) -> TrendingMetrics:
        """
        Calculate trending score

        Args:
            novel_id: Novel ID
            period_hours: Analysis period

        Returns:
            Trending metrics
        """
        end_time = datetime.utcnow()
        start_time = end_time - timedelta(hours=period_hours)

        # Get engagement data
        # In production, query database

        return TrendingMetrics(
            novel_id=novel_id,
            trending_score=0.0,
            velocity=0.0,
            momentum=0.0,
            spike_score=0.0,
            period_start=start_time,
            period_end=end_time
        )

    async def get_trending_novels(
        self,
        limit: int = 20,
        category: Optional[str] = None
    ) -> List[Tuple[int, float]]:
        """
        Get trending novels

        Args:
            limit: Max results
            category: Filter by category

        Returns:
            List of (novel_id, trending_score)
        """
        # In production, query and calculate
        return []


class HybridRecommender:
    """
    Hybrid recommendation system

    Features:
    - Combine multiple methods
    - Weighted scoring
    - Diversity optimization
    - Novelty injection
    """

    def __init__(self, db: AsyncSession):
        self.db = db
        self.content_based = ContentBasedFilter(db)
        self.collaborative = CollaborativeFilter(db)
        self.trending = TrendingDetector(db)

    async def recommend(
        self,
        user_id: int,
        user_pref: UserPreference,
        limit: int = 20
    ) -> RecommendationList:
        """
        Generate hybrid recommendations

        Args:
            user_id: User ID
            user_pref: User preferences
            limit: Max results

        Returns:
            Recommendation list
        """
        all_recommendations = []

        # Content-based (40% weight)
        content_recs = await self.content_based.recommend_for_user(user_pref, limit=limit)
        for rec in content_recs:
            rec.score *= 0.4
        all_recommendations.extend(content_recs)

        # Collaborative filtering (40% weight)
        collab_recs = await self.collaborative.recommend_for_user(user_id, limit=limit)
        for rec in collab_recs:
            rec.score *= 0.4
        all_recommendations.extend(collab_recs)

        # Trending (10% weight)
        trending = await self.trending.get_trending_novels(limit=limit)
        for novel_id, score in trending:
            rec = Recommendation(
                novel_id=novel_id,
                score=score * 0.1,
                method=RecommendationMethod.TRENDING,
                reason=RecommendationReason.TRENDING_NOW,
                explanation="Currently trending"
            )
            all_recommendations.append(rec)

        # Discovery/random (10% weight)
        # In production, add random discoveries

        # Sort by score
        all_recommendations.sort(key=lambda x: x.score, reverse=True)

        # Remove duplicates
        seen = set()
        unique_recs = []
        for rec in all_recommendations:
            if rec.novel_id not in seen:
                seen.add(rec.novel_id)
                unique_recs.append(rec)

        # Apply diversity
        diverse_recs = await self.apply_diversity(unique_recs[:limit])

        # Calculate metrics
        diversity_score = await self.calculate_diversity_score(diverse_recs)
        novelty_score = await self.calculate_novelty_score(diverse_recs, user_pref)

        return RecommendationList(
            user_id=user_id,
            recommendations=diverse_recs,
            diversity_score=diversity_score,
            novelty_score=novelty_score
        )

    async def apply_diversity(
        self,
        recommendations: List[Recommendation]
    ) -> List[Recommendation]:
        """
        Apply diversity to recommendations

        Args:
            recommendations: Input recommendations

        Returns:
            Diversified recommendations
        """
        # Ensure genre diversity
        # Ensure author diversity
        # Ensure tag diversity
        return recommendations

    async def calculate_diversity_score(
        self,
        recommendations: List[Recommendation]
    ) -> float:
        """
        Calculate diversity score

        Args:
            recommendations: Recommendations

        Returns:
            Diversity score (0-1)
        """
        # Calculate genre distribution
        # Calculate author distribution
        # Calculate tag distribution
        return 0.5

    async def calculate_novelty_score(
        self,
        recommendations: List[Recommendation],
        user_pref: UserPreference
    ) -> float:
        """
        Calculate novelty score

        Args:
            recommendations: Recommendations
            user_pref: User preferences

        Returns:
            Novelty score (0-1)
        """
        # Compare with read novels
        # Calculate how novel these recommendations are
        return 0.5


class ColdStartHandler:
    """
    Handle cold start problem for new novels/users

    Features:
    - Metadata-based recommendations
    - Popular in category
    - New releases
    - Editor's picks
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def recommend_for_new_novel(
        self,
        novel_id: int,
        features: NovelFeatures
    ) -> List[int]:
        """
        Recommend novels similar to new novel

        Args:
            novel_id: New novel ID
            features: Novel features

        Returns:
            List of similar novel IDs
        """
        # Use metadata (genre, tags) to find similar
        return []

    async def recommend_for_new_user(
        self,
        limit: int = 20
    ) -> List[Recommendation]:
        """
        Recommend for new user without history

        Args:
            limit: Max results

        Returns:
            List of recommendations
        """
        recommendations = []

        # Add popular novels
        # Add trending novels
        # Add new releases
        # Add editor's picks

        return recommendations[:limit]


class RecommendationEngine:
    """
    Main recommendation engine orchestrator

    Features:
    - Unified recommendation interface
    - Method selection
    - Performance tracking
    - A/B testing
    """

    def __init__(self, db: AsyncSession):
        self.db = db
        self.content_based = ContentBasedFilter(db)
        self.collaborative = CollaborativeFilter(db)
        self.trending = TrendingDetector(db)
        self.hybrid = HybridRecommender(db)
        self.cold_start = ColdStartHandler(db)

    async def get_recommendations(
        self,
        user_id: int,
        method: RecommendationMethod = RecommendationMethod.HYBRID,
        limit: int = 20,
        exclude_read: bool = True
    ) -> RecommendationList:
        """
        Get recommendations for user

        Args:
            user_id: User ID
            method: Recommendation method
            limit: Max results
            exclude_read: Exclude already read novels

        Returns:
            Recommendation list
        """
        # Get user preferences
        user_pref = await self.get_user_preferences(user_id)

        # Handle cold start
        if not user_pref.read_novels:
            recommendations = await self.cold_start.recommend_for_new_user(limit)
            return RecommendationList(
                user_id=user_id,
                recommendations=recommendations
            )

        # Select method
        if method == RecommendationMethod.CONTENT_BASED:
            recs = await self.content_based.recommend_for_user(user_pref, limit)
        elif method == RecommendationMethod.COLLABORATIVE:
            recs = await self.collaborative.recommend_for_user(user_id, limit)
        elif method == RecommendationMethod.HYBRID:
            return await self.hybrid.recommend(user_id, user_pref, limit)
        elif method == RecommendationMethod.TRENDING:
            trending = await self.trending.get_trending_novels(limit)
            recs = [
                Recommendation(
                    novel_id=nid,
                    score=score,
                    method=RecommendationMethod.TRENDING,
                    reason=RecommendationReason.TRENDING_NOW,
                    explanation="Trending now"
                )
                for nid, score in trending
            ]
        else:
            recs = await self.hybrid.recommend(user_id, user_pref, limit)
            recs = recs.recommendations

        # Filter read novels
        if exclude_read:
            recs = [r for r in recs if r.novel_id not in user_pref.read_novels]

        return RecommendationList(
            user_id=user_id,
            recommendations=recs[:limit]
        )

    async def get_similar_novels(
        self,
        novel_id: int,
        limit: int = 10
    ) -> List[Tuple[int, float, str]]:
        """
        Get similar novels

        Args:
            novel_id: Novel ID
            limit: Max results

        Returns:
            List of (novel_id, similarity, explanation)
        """
        similar = await self.content_based.get_similar_novels(novel_id, limit)

        results = []
        for nid, score in similar:
            explanation = "Similar content"
            results.append((nid, score, explanation))

        return results

    async def get_trending_novels(
        self,
        limit: int = 20,
        category: Optional[str] = None
    ) -> List[Tuple[int, float, str]]:
        """
        Get trending novels

        Args:
            limit: Max results
            category: Filter by category

        Returns:
            List of (novel_id, score, explanation)
        """
        trending = await self.trending.get_trending_novels(limit, category)

        results = []
        for nid, score in trending:
            explanation = "Trending now"
            results.append((nid, score, explanation))

        return results

    async def get_user_preferences(
        self,
        user_id: int
    ) -> UserPreference:
        """
        Get user preferences

        Args:
            user_id: User ID

        Returns:
            User preferences
        """
        # In production, query database
        return UserPreference(user_id=user_id)

    async def update_user_preferences(
        self,
        user_id: int,
        novel_id: int,
        action: str  # "read", "liked", "bookmarked"
    ) -> UserPreference:
        """
        Update user preferences based on action

        Args:
            user_id: User ID
            novel_id: Novel ID
            action: User action

        Returns:
            Updated preferences
        """
        # Get novel features
        # Update user preference scores
        # Save to database
        return await self.get_user_preferences(user_id)

    async def get_discovery_feed(
        self,
        user_id: int,
        limit: int = 50
    ) -> Dict[str, List[Recommendation]]:
        """
        Get discovery feed with multiple sections

        Args:
            user_id: User ID
            limit: Max per section

        Returns:
            Discovery feed with sections
        """
        return {
            "trending": [],
            "popular_in_genre": [],
            "new_releases": [],
            "recommended_for_you": [],
            "because_you_read": [],
            "editor_picks": []
        }
