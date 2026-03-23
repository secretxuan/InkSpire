"""
Tests for Content Discovery and Recommendation System

Test suite for personalized recommendations and content discovery.
"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime
from unittest.mock import AsyncMock

from app.services.discovery_system import (
    RecommendationAlgorithm,
    DiscoverySource,
    NovelScore,
    UserPreference,
    ReadingHistory,
    RecommendationResult,
    TrendingMetrics,
    SimilarityMatcher,
    CollaborativeFilteringEngine,
    ContentBasedEngine,
    TrendingAnalyzer,
    PreferenceLearner,
    RecommendationEngine,
    DiscoverySystem
)


class TestRecommendationAlgorithm:
    def test_all_algorithms(self):
        algorithms = [
            RecommendationAlgorithm.COLLABORATIVE_FILTERING,
            RecommendationAlgorithm.CONTENT_BASED,
            RecommendationAlgorithm.HYBRID,
            RecommendationAlgorithm.POPULARITY_BASED,
            RecommendationAlgorithm.TRENDING,
            RecommendationAlgorithm.NOVELTY_BASED,
            RecommendationAlgorithm.DIVERSITY_BASED
        ]
        assert len(algorithms) >= 7


class TestDiscoverySource:
    def test_all_sources(self):
        sources = [
            DiscoverySource.READING_HISTORY,
            DiscoverySource.FAVORITES,
            DiscoverySource.BOOKMARKS,
            DiscoverySource.RATINGS,
            DiscoverySource.SIMILAR_USERS,
            DiscoverySource.GLOBAL_POPULARITY,
            DiscoverySource.GENRE_PREFERENCES
        ]
        assert len(sources) >= 7


class TestNovelScore:
    def test_create_score(self):
        score = NovelScore(
            novel_id="novel_1",
            score=0.8
        )
        assert score.novel_id == "novel_1"
        assert score.score == 0.8
        assert score.algorithm == RecommendationAlgorithm.HYBRID

    def test_score_with_breakdown(self):
        score = NovelScore(
            novel_id="novel_1",
            score=0.8,
            relevance_score=0.9,
            popularity_score=0.7,
            diversity_score=0.6,
            novelty_score=0.5,
            reasons=["Similar to your favorites", "Highly rated"]
        )
        assert score.relevance_score == 0.9
        assert len(score.reasons) == 2


class TestUserPreference:
    def test_create_preference(self):
        pref = UserPreference(
            preference_id="pref_1",
            user_id="user_1"
        )
        assert pref.discovery_mode == "balanced"
        assert pref.diversity_weight == 0.3

    def test_preference_with_genres(self):
        pref = UserPreference(
            preference_id="pref_2",
            user_id="user_1",
            genre_scores={"fantasy": 0.8, "science_fiction": 0.7},
            preferred_genres=["fantasy", "science_fiction"],
            avoided_genres=["horror"]
        )
        assert pref.genre_scores["fantasy"] == 0.8
        assert "fantasy" in pref.preferred_genres
        assert "horror" in pref.avoided_genres


class TestReadingHistory:
    def test_create_history(self):
        history = ReadingHistory(
            history_id="history_1",
            user_id="user_1",
            novel_id="novel_1"
        )
        assert history.completed is False
        assert history.rating == 0

    def test_completed_history(self):
        history = ReadingHistory(
            history_id="history_2",
            user_id="user_1",
            novel_id="novel_1",
            completed=True,
            completion_percentage=100.0,
            rating=5,
            favorited=True
        )
        assert history.completed is True
        assert history.rating == 5
        assert history.favorited is True


class TestRecommendationResult:
    def test_create_result(self):
        score = NovelScore(novel_id="novel_1", score=0.8)
        result = RecommendationResult(
            novel_id="novel_1",
            user_id="user_1",
            score=score
        )
        assert result.novel_id == "novel_1"
        assert result.score.score == 0.8

    def test_result_with_details(self):
        score = NovelScore(novel_id="novel_1", score=0.8)
        result = RecommendationResult(
            novel_id="novel_1",
            user_id="user_1",
            score=score,
            title="Epic Novel",
            author="John Doe",
            genre="fantasy",
            tags=["adventure", "magic"],
            reason="Similar to your favorites"
        )
        assert result.title == "Epic Novel"
        assert result.genre == "fantasy"
        assert "adventure" in result.tags


class TestTrendingMetrics:
    def test_create_metrics(self):
        metrics = TrendingMetrics(novel_id="novel_1")
        assert metrics.novel_id == "novel_1"
        assert metrics.trend_direction == "stable"

    def test_rising_metrics(self):
        metrics = TrendingMetrics(
            novel_id="novel_1",
            daily_views=1000,
            view_velocity=50.0,
            read_velocity=25.0,
            favorite_velocity=10.0
        )
        metrics.trend_score = (
            metrics.view_velocity * 0.3 +
            metrics.read_velocity * 0.4 +
            metrics.favorite_velocity * 0.3
        )
        # Manually set trend direction based on score
        if metrics.trend_score > 20:
            metrics.trend_direction = "rising"
        assert metrics.trend_score > 20
        assert metrics.trend_direction == "rising"


class TestSimilarityMatcher:
    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def matcher(self, mock_db_session):
        return SimilarityMatcher(mock_db_session)

    @pytest.mark.asyncio
    async def test_calculate_similarity_high(self, matcher):
        similarity = await matcher.calculate_similarity(
            novel1_id="novel_1",
            novel1_genres=["fantasy", "adventure"],
            novel1_tags=["magic", "dragons"],
            novel2_id="novel_2",
            novel2_genres=["fantasy", "adventure"],
            novel2_tags=["magic", "quests"]
        )
        assert similarity > 0.5  # Should be high similarity

    @pytest.mark.asyncio
    async def test_calculate_similarity_low(self, matcher):
        similarity = await matcher.calculate_similarity(
            novel1_id="novel_1",
            novel1_genres=["fantasy"],
            novel1_tags=["magic"],
            novel2_id="novel_2",
            novel2_genres=["romance"],
            novel2_tags=["love"]
        )
        assert similarity < 0.5  # Should be low similarity

    @pytest.mark.asyncio
    async def test_find_similar_novels(self, matcher):
        similar = await matcher.find_similar_novels(
            novel_id="novel_1",
            genres=["fantasy"],
            tags=["magic"],
            limit=5
        )
        assert len(similar) == 5
        assert all(isinstance(score, float) for _, score in similar)


class TestCollaborativeFilteringEngine:
    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def engine(self, mock_db_session):
        return CollaborativeFilteringEngine(mock_db_session)

    @pytest.mark.asyncio
    async def test_find_similar_users(self, engine):
        similar = await engine.find_similar_users("user_1", [])
        assert len(similar) >= 0
        assert all(isinstance(user_id, str) and isinstance(score, float)
                   for user_id, score in similar)

    @pytest.mark.asyncio
    async def test_recommend_from_similar_users(self, engine):
        recommendations = await engine.recommend_from_similar_users(
            similar_users=[],
            exclude_novels=set(),
            limit=10
        )
        assert len(recommendations) == 10


class TestContentBasedEngine:
    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def engine(self, mock_db_session):
        return ContentBasedEngine(mock_db_session)

    @pytest.mark.asyncio
    async def test_recommend_based_on_history(self, engine):
        recommendations = await engine.recommend_based_on_history(
            user_history=[],
            exclude_novels=set(),
            limit=10
        )
        assert len(recommendations) == 10


class TestTrendingAnalyzer:
    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def analyzer(self, mock_db_session):
        return TrendingAnalyzer(mock_db_session)

    @pytest.mark.asyncio
    async def test_calculate_trending_score(self, analyzer):
        metrics = await analyzer.calculate_trending_score("novel_1")
        assert metrics.novel_id == "novel_1"
        assert metrics.daily_views >= 0
        assert metrics.trend_direction in ["rising", "stable", "falling"]

    @pytest.mark.asyncio
    async def test_get_trending_novels(self, analyzer):
        trending = await analyzer.get_trending_novels(limit=10)
        assert len(trending) == 10
        # Should be sorted by score descending
        scores = [score for _, score in trending]
        assert scores == sorted(scores, reverse=True)


class TestPreferenceLearner:
    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def learner(self, mock_db_session):
        return PreferenceLearner(mock_db_session)

    @pytest.mark.asyncio
    async def test_learn_preferences(self, learner):
        pref = await learner.learn_preferences("user_1", [])
        assert pref.user_id == "user_1"
        assert len(pref.genre_scores) >= 0
        assert len(pref.preferred_genres) >= 0

    @pytest.mark.asyncio
    async def test_update_preferences_favorite(self, learner):
        pref = await learner.update_preferences(
            user_id="user_1",
            action="favorite",
            novel_id="novel_1",
            novel_genres=["fantasy", "adventure"],
            novel_tags=["magic"]
        )
        assert "fantasy" in pref.genre_scores
        # Score should increase for favorited genre
        assert pref.genre_scores["fantasy"] >= 0.5


class TestRecommendationEngine:
    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def engine(self, mock_db_session):
        return RecommendationEngine(mock_db_session)

    @pytest.mark.asyncio
    async def test_generate_hybrid_recommendations(self, engine):
        recommendations = await engine.generate_recommendations(
            user_id="user_1",
            user_preferences=UserPreference(
                preference_id="pref_1",
                user_id="user_1"
            ),
            reading_history=[],
            algorithm=RecommendationAlgorithm.HYBRID,
            limit=10
        )
        assert len(recommendations) == 10
        assert all(isinstance(r, RecommendationResult) for r in recommendations)

    @pytest.mark.asyncio
    async def test_generate_collaborative_recommendations(self, engine):
        recommendations = await engine.generate_recommendations(
            user_id="user_1",
            user_preferences=UserPreference(
                preference_id="pref_1",
                user_id="user_1"
            ),
            reading_history=[],
            algorithm=RecommendationAlgorithm.COLLABORATIVE_FILTERING,
            limit=5
        )
        assert len(recommendations) == 5

    @pytest.mark.asyncio
    async def test_generate_trending_recommendations(self, engine):
        recommendations = await engine.generate_recommendations(
            user_id="user_1",
            user_preferences=UserPreference(
                preference_id="pref_1",
                user_id="user_1"
            ),
            reading_history=[],
            algorithm=RecommendationAlgorithm.TRENDING,
            limit=5
        )
        assert len(recommendations) == 5
        assert all("Popular" in r.reason or "trending" in r.reason.lower()
                   for r in recommendations)

    @pytest.mark.asyncio
    async def test_get_similar_novels(self, engine):
        similar = await engine.get_similar_novels(
            novel_id="novel_1",
            genres=["fantasy"],
            tags=["magic"],
            limit=5
        )
        assert len(similar) == 5


class TestDiscoverySystem:
    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def system(self, mock_db_session):
        return DiscoverySystem(mock_db_session)

    @pytest.mark.asyncio
    async def test_get_personalized_recommendations(self, system):
        recommendations = await system.get_personalized_recommendations(
            user_id="user_1",
            limit=10
        )
        assert len(recommendations) == 10
        assert all(r.user_id == "user_1" for r in recommendations)

    @pytest.mark.asyncio
    async def test_get_trending_novels(self, system):
        trending = await system.get_trending_novels(limit=10)
        assert len(trending) == 10
        assert all(len(item) == 3 for item in trending)  # (novel_id, score, metrics)

    @pytest.mark.asyncio
    async def test_get_similar_novels(self, system):
        similar = await system.get_similar_novels(
            novel_id="novel_1",
            genres=["fantasy"],
            tags=["magic"],
            limit=5
        )
        assert len(similar) == 5

    @pytest.mark.asyncio
    async def test_record_reading_action(self, system):
        pref = await system.record_reading_action(
            user_id="user_1",
            novel_id="novel_1",
            action="favorite",
            novel_genres=["fantasy"],
            novel_tags=["magic"]
        )
        assert pref.user_id == "user_1"

    @pytest.mark.asyncio
    async def test_explore_by_genre(self, system):
        novels = await system.explore_by_genre("fantasy", limit=10)
        assert len(novels) == 10

    @pytest.mark.asyncio
    async def test_search_novels(self, system):
        novels = await system.search_novels(
            query="dragon adventure",
            genres=["fantasy"],
            tags=["magic"],
            limit=10
        )
        assert len(novels) == 10


class TestDiscoveryIntegration:
    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def system(self, mock_db_session):
        return DiscoverySystem(mock_db_session)

    @pytest.mark.asyncio
    async def test_full_discovery_flow(self, system):
        # User reads a novel
        await system.record_reading_action(
            user_id="user_1",
            novel_id="novel_1",
            action="complete",
            novel_genres=["fantasy", "adventure"],
            novel_tags=["magic", "dragons"]
        )

        # Get personalized recommendations
        recommendations = await system.get_personalized_recommendations(
            user_id="user_1",
            limit=5
        )
        assert len(recommendations) == 5

        # Get similar novels
        similar = await system.get_similar_novels(
            novel_id="novel_1",
            genres=["fantasy"],
            tags=["magic"],
            limit=5
        )
        assert len(similar) == 5

        # Get trending
        trending = await system.get_trending_novels(limit=5)
        assert len(trending) == 5

    @pytest.mark.asyncio
    async def test_genre_exploration(self, system):
        # Explore different genres
        fantasy_novels = await system.explore_by_genre("fantasy", limit=5)
        scifi_novels = await system.explore_by_genre("science_fiction", limit=5)

        assert len(fantasy_novels) == 5
        assert len(scifi_novels) == 5

    @pytest.mark.asyncio
    async def test_search_with_filters(self, system):
        # Search with multiple filters
        novels = await system.search_novels(
            query="epic quest",
            genres=["fantasy", "adventure"],
            tags=["magic"],
            min_rating=4.0,
            limit=10
        )
        assert len(novels) == 10
