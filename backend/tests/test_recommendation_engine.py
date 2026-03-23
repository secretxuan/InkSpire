"""
Tests for Intelligent Recommendation Engine

This test suite validates the recommendation system that provides
personalized novel recommendations using multiple algorithms.
"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, date, timedelta
from decimal import Decimal
from unittest.mock import Mock, AsyncMock, patch
from typing import List, Dict, Any

from app.services.recommendation_engine import (
    RecommendationMethod,
    RecommendationReason,
    NovelFeatures,
    UserPreference,
    Recommendation,
    RecommendationList,
    TrendingMetrics,
    SimilarityScore,
    ContentBasedFilter,
    CollaborativeFilter,
    TrendingDetector,
    HybridRecommender,
    ColdStartHandler,
    RecommendationEngine
)


class TestRecommendationMethod:
    """Test RecommendationMethod enumeration"""

    def test_all_methods_defined(self):
        """Test all methods are defined"""
        methods = [
            RecommendationMethod.CONTENT_BASED,
            RecommendationMethod.COLLABORATIVE,
            RecommendationMethod.HYBRID,
            RecommendationMethod.TRENDING,
            RecommendationMethod.POPULAR,
            RecommendationMethod.SIMILAR_USERS,
            RecommendationMethod.COLD_START
        ]

        assert len(methods) == 7


class TestRecommendationReason:
    """Test RecommendationReason enumeration"""

    def test_all_reasons_defined(self):
        """Test all reasons are defined"""
        reasons = [
            RecommendationReason.SIMILAR_TO_READ,
            RecommendationReason.SIMILAR_TO_LIKED,
            RecommendationReason.POPULAR_IN_GENRE,
            RecommendationReason.TRENDING_NOW,
            RecommendationReason.USERS_ALSO_LIKED,
            RecommendationReason.NEW_RELEASE,
            RecommendationReason.HIGH_RATED,
            RecommendationReason.AUTHOR_FOLLOW,
            RecommendationReason.SAME_SERIES,
            RecommendationReason.DISCOVERY
        ]

        assert len(reasons) == 10


class TestNovelFeatures:
    """Test novel features model"""

    def test_create_features(self):
        """Test creating novel features"""
        features = NovelFeatures(
            novel_id=1,
            title="Test Novel",
            genre="fantasy",
            tags=["magic", "adventure"],
            author_id=1,
            themes=["good_vs_evil"],
            word_count=100000,
            rating=Decimal("4.5")
        )

        assert features.novel_id == 1
        assert features.genre == "fantasy"
        assert len(features.tags) == 2
        assert features.rating == Decimal("4.5")


class TestUserPreference:
    """Test user preference model"""

    def test_create_preference(self):
        """Test creating user preference"""
        pref = UserPreference(
            user_id=1,
            genre_scores={"fantasy": 0.9, "scifi": 0.7},
            tag_scores={"magic": 0.8},
            read_novels=[1, 2, 3],
            liked_novels=[1, 2]
        )

        assert pref.user_id == 1
        assert pref.genre_scores["fantasy"] == 0.9
        assert len(pref.read_novels) == 3


class TestRecommendation:
    """Test recommendation model"""

    def test_create_recommendation(self):
        """Test creating recommendation"""
        rec = Recommendation(
            novel_id=1,
            score=0.95,
            method=RecommendationMethod.CONTENT_BASED,
            reason=RecommendationReason.SIMILAR_TO_READ,
            explanation="Similar to novels you've read"
        )

        assert rec.novel_id == 1
        assert rec.score == 0.95
        assert rec.method == RecommendationMethod.CONTENT_BASED


class TestRecommendationList:
    """Test recommendation list model"""

    def test_create_list(self):
        """Test creating recommendation list"""
        recs = [
            Recommendation(
                novel_id=1,
                score=0.9,
                method=RecommendationMethod.HYBRID,
                reason=RecommendationReason.DISCOVERY
            )
        ]

        rec_list = RecommendationList(
            user_id=1,
            recommendations=recs,
            diversity_score=0.7,
            novelty_score=0.8
        )

        assert rec_list.user_id == 1
        assert len(rec_list.recommendations) == 1
        assert rec_list.diversity_score == 0.7


class TestTrendingMetrics:
    """Test trending metrics model"""

    def test_create_metrics(self):
        """Test creating trending metrics"""
        metrics = TrendingMetrics(
            novel_id=1,
            trending_score=0.85,
            velocity=0.5,
            momentum=0.7,
            spike_score=0.3
        )

        assert metrics.novel_id == 1
        assert metrics.trending_score == 0.85
        assert metrics.velocity == 0.5


class TestSimilarityScore:
    """Test similarity score model"""

    def test_create_similarity(self):
        """Test creating similarity score"""
        similarity = SimilarityScore(
            novel_a_id=1,
            novel_b_id=2,
            similarity=0.85,
            common_tags=["magic", "adventure"],
            common_themes=["good_vs_evil"],
            genre_match=True
        )

        assert similarity.novel_a_id == 1
        assert similarity.similarity == 0.85
        assert len(similarity.common_tags) == 2
        assert similarity.genre_match is True


class TestContentBasedFilter:
    """Test content-based filtering"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def filter_engine(self, mock_db_session):
        return ContentBasedFilter(mock_db_session)

    @pytest.mark.asyncio
    async def test_calculate_similarity_identical(self, filter_engine):
        """Test calculating similarity for identical novels"""
        novel_a = NovelFeatures(
            novel_id=1,
            title="Novel A",
            genre="fantasy",
            tags=["magic", "adventure"],
            author_id=1,
            themes=["good_vs_evil"]
        )

        novel_b = NovelFeatures(
            novel_id=2,
            title="Novel B",
            genre="fantasy",
            tags=["magic", "adventure"],
            author_id=2,
            themes=["good_vs_evil"]
        )

        similarity = await filter_engine.calculate_similarity(novel_a, novel_b)

        assert similarity.similarity > 0.8  # Should be very similar
        assert similarity.genre_match is True

    @pytest.mark.asyncio
    async def test_calculate_similarity_different_genre(self, filter_engine):
        """Test calculating similarity for different genres"""
        novel_a = NovelFeatures(
            novel_id=1,
            title="Fantasy Novel",
            genre="fantasy",
            tags=["magic"]
        )

        novel_b = NovelFeatures(
            novel_id=2,
            title="Sci-Fi Novel",
            genre="scifi",
            tags=["technology"]
        )

        similarity = await filter_engine.calculate_similarity(novel_a, novel_b)

        assert similarity.similarity < 0.5  # Should not be similar
        assert similarity.genre_match is False

    @pytest.mark.asyncio
    async def test_calculate_similarity_same_author(self, filter_engine):
        """Test calculating similarity for same author"""
        novel_a = NovelFeatures(
            novel_id=1,
            title="Novel A",
            genre="fantasy",
            author_id=1,
            tags=["magic"]
        )

        novel_b = NovelFeatures(
            novel_id=2,
            title="Novel B",
            genre="fantasy",
            author_id=1,  # Same author
            tags=["adventure"]
        )

        similarity = await filter_engine.calculate_similarity(novel_a, novel_b)

        assert similarity.similarity > 0.3  # Should have some similarity

    @pytest.mark.asyncio
    async def test_get_similar_novels(self, filter_engine):
        """Test getting similar novels"""
        similar = await filter_engine.get_similar_novels(novel_id=1, limit=10)

        assert isinstance(similar, list)

    @pytest.mark.asyncio
    async def test_recommend_for_user(self, filter_engine):
        """Test recommending for user"""
        user_pref = UserPreference(
            user_id=1,
            genre_scores={"fantasy": 0.9}
        )

        recommendations = await filter_engine.recommend_for_user(user_pref, limit=10)

        assert isinstance(recommendations, list)


class TestCollaborativeFilter:
    """Test collaborative filtering"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def collab_filter(self, mock_db_session):
        return CollaborativeFilter(mock_db_session)

    @pytest.mark.asyncio
    async def test_find_similar_users(self, collab_filter):
        """Test finding similar users"""
        similar_users = await collab_filter.find_similar_users(user_id=1, limit=20)

        assert isinstance(similar_users, list)

    @pytest.mark.asyncio
    async def test_get_users_also_liked(self, collab_filter):
        """Test getting users also liked novels"""
        also_liked = await collab_filter.get_users_also_liked(novel_id=1, limit=10)

        assert isinstance(also_liked, list)

    @pytest.mark.asyncio
    async def test_recommend_for_user(self, collab_filter):
        """Test recommending for user"""
        recommendations = await collab_filter.recommend_for_user(user_id=1, limit=10)

        assert isinstance(recommendations, list)


class TestTrendingDetector:
    """Test trending detection"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def detector(self, mock_db_session):
        return TrendingDetector(mock_db_session)

    @pytest.mark.asyncio
    async def test_calculate_trending_score(self, detector):
        """Test calculating trending score"""
        metrics = await detector.calculate_trending_score(novel_id=1, period_hours=24)

        assert metrics.novel_id == 1
        assert isinstance(metrics.trending_score, float)

    @pytest.mark.asyncio
    async def test_get_trending_novels(self, detector):
        """Test getting trending novels"""
        trending = await detector.get_trending_novels(limit=20)

        assert isinstance(trending, list)

    @pytest.mark.asyncio
    async def test_get_trending_novels_by_category(self, detector):
        """Test getting trending novels by category"""
        trending = await detector.get_trending_novels(limit=20, category="fantasy")

        assert isinstance(trending, list)


class TestHybridRecommender:
    """Test hybrid recommendation system"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def hybrid(self, mock_db_session):
        return HybridRecommender(mock_db_session)

    @pytest.mark.asyncio
    async def test_recommend(self, hybrid):
        """Test hybrid recommendation"""
        user_pref = UserPreference(
            user_id=1,
            read_novels=[1, 2, 3]
        )

        rec_list = await hybrid.recommend(user_id=1, user_pref=user_pref, limit=20)

        assert rec_list.user_id == 1
        assert isinstance(rec_list.recommendations, list)
        assert isinstance(rec_list.diversity_score, float)
        assert isinstance(rec_list.novelty_score, float)

    @pytest.mark.asyncio
    async def test_apply_diversity(self, hybrid):
        """Test applying diversity"""
        recommendations = [
            Recommendation(
                novel_id=i,
                score=0.9,
                method=RecommendationMethod.HYBRID,
                reason=RecommendationReason.DISCOVERY
            )
            for i in range(10)
        ]

        diverse = await hybrid.apply_diversity(recommendations)

        assert isinstance(diverse, list)

    @pytest.mark.asyncio
    async def test_calculate_diversity_score(self, hybrid):
        """Test calculating diversity score"""
        recommendations = [
            Recommendation(
                novel_id=1,
                score=0.9,
                method=RecommendationMethod.HYBRID,
                reason=RecommendationReason.DISCOVERY
            )
        ]

        score = await hybrid.calculate_diversity_score(recommendations)

        assert isinstance(score, float)
        assert 0 <= score <= 1

    @pytest.mark.asyncio
    async def test_calculate_novelty_score(self, hybrid):
        """Test calculating novelty score"""
        recommendations = [
            Recommendation(
                novel_id=1,
                score=0.9,
                method=RecommendationMethod.HYBRID,
                reason=RecommendationReason.DISCOVERY
            )
        ]

        user_pref = UserPreference(user_id=1)

        score = await hybrid.calculate_novelty_score(recommendations, user_pref)

        assert isinstance(score, float)
        assert 0 <= score <= 1


class TestColdStartHandler:
    """Test cold start handling"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def cold_start(self, mock_db_session):
        return ColdStartHandler(mock_db_session)

    @pytest.mark.asyncio
    async def test_recommend_for_new_novel(self, cold_start):
        """Test recommending for new novel"""
        features = NovelFeatures(
            novel_id=1,
            title="New Novel",
            genre="fantasy",
            tags=["magic"]
        )

        similar = await cold_start.recommend_for_new_novel(novel_id=1, features=features)

        assert isinstance(similar, list)

    @pytest.mark.asyncio
    async def test_recommend_for_new_user(self, cold_start):
        """Test recommending for new user"""
        recommendations = await cold_start.recommend_for_new_user(limit=20)

        assert isinstance(recommendations, list)


class TestRecommendationEngine:
    """Test main recommendation engine"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def engine(self, mock_db_session):
        return RecommendationEngine(mock_db_session)

    @pytest.mark.asyncio
    async def test_get_recommendations_hybrid(self, engine):
        """Test getting hybrid recommendations"""
        with patch.object(engine, 'get_user_preferences', return_value=UserPreference(
            user_id=1,
            read_novels=[1, 2]
        )):
            rec_list = await engine.get_recommendations(
                user_id=1,
                method=RecommendationMethod.HYBRID,
                limit=20
            )

            assert rec_list.user_id == 1
            assert isinstance(rec_list.recommendations, list)

    @pytest.mark.asyncio
    async def test_get_recommendations_content_based(self, engine):
        """Test getting content-based recommendations"""
        with patch.object(engine, 'get_user_preferences', return_value=UserPreference(
            user_id=1,
            read_novels=[1, 2]
        )):
            rec_list = await engine.get_recommendations(
                user_id=1,
                method=RecommendationMethod.CONTENT_BASED,
                limit=10
            )

            assert isinstance(rec_list.recommendations, list)

    @pytest.mark.asyncio
    async def test_get_recommendations_cold_start(self, engine):
        """Test getting recommendations for new user"""
        with patch.object(engine, 'get_user_preferences', return_value=UserPreference(
            user_id=1,
            read_novels=[]  # No reading history
        )):
            rec_list = await engine.get_recommendations(
                user_id=1,
                method=RecommendationMethod.HYBRID,
                limit=20
            )

            assert rec_list.user_id == 1

    @pytest.mark.asyncio
    async def test_get_similar_novels(self, engine):
        """Test getting similar novels"""
        similar = await engine.get_similar_novels(novel_id=1, limit=10)

        assert isinstance(similar, list)

    @pytest.mark.asyncio
    async def test_get_trending_novels(self, engine):
        """Test getting trending novels"""
        trending = await engine.get_trending_novels(limit=20)

        assert isinstance(trending, list)

    @pytest.mark.asyncio
    async def test_get_trending_novels_by_category(self, engine):
        """Test getting trending novels by category"""
        trending = await engine.get_trending_novels(limit=20, category="fantasy")

        assert isinstance(trending, list)

    @pytest.mark.asyncio
    async def test_get_user_preferences(self, engine):
        """Test getting user preferences"""
        user_pref = await engine.get_user_preferences(user_id=1)

        assert user_pref.user_id == 1

    @pytest.mark.asyncio
    async def test_update_user_preferences(self, engine):
        """Test updating user preferences"""
        with patch.object(engine, 'get_user_preferences', return_value=UserPreference(user_id=1)):
            updated = await engine.update_user_preferences(
                user_id=1,
                novel_id=5,
                action="liked"
            )

            assert updated.user_id == 1

    @pytest.mark.asyncio
    async def test_get_discovery_feed(self, engine):
        """Test getting discovery feed"""
        feed = await engine.get_discovery_feed(user_id=1, limit=50)

        assert "trending" in feed
        assert "popular_in_genre" in feed
        assert "new_releases" in feed
        assert "recommended_for_you" in feed
        assert "because_you_read" in feed
        assert "editor_picks" in feed


class TestIntegration:
    """Integration tests for recommendation engine"""

    @pytest.mark.asyncio
    async def test_full_recommendation_workflow(self):
        """Test complete recommendation workflow"""
        assert True  # Placeholder

    @pytest.mark.asyncio
    async def test_cold_start_to_personalized_workflow(self):
        """Test workflow from cold start to personalized"""
        assert True  # Placeholder

    @pytest.mark.asyncio
    async def test_multi_method_comparison(self):
        """Test comparing multiple recommendation methods"""
        assert True  # Placeholder
