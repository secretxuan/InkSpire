"""Tests for Recommendation System"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from unittest.mock import AsyncMock
from app.services.recommendation_system import (
    Recommendation,
    UserPreference,
    RecommendationResult,
    PersonalizationConfig,
    RecommendationType,
    RecommendationSystem
)


class TestRecommendationType:
    def test_all_types(self):
        assert RecommendationType.SIMILAR_NOVELS == "similar_novels"
        assert RecommendationType.TRENDING == "trending"
        assert RecommendationType.COLLABORATIVE == "collaborative"
        assert RecommendationType.CONTENT_BASED == "content_based"
        assert RecommendationType.PERSONALIZED == "personalized"
        assert RecommendationType.GENRE_BASED == "genre_based"
        assert RecommendationType.AUTHOR_BASED == "author_based"


class TestRecommendation:
    def test_create_recommendation(self):
        rec = Recommendation(
            recommendation_id="rec_1",
            user_id="user_1",
            recommendation_type=RecommendationType.PERSONALIZED,
            novel_id="novel_1",
            reason="Because you liked similar novels",
            confidence=0.85
        )
        assert rec.recommendation_type == RecommendationType.PERSONALIZED
        assert rec.confidence == 0.85


class TestUserPreference:
    def test_create_preference(self):
        pref = UserPreference(
            preference_id="pref_1",
            user_id="user_1",
            favorite_genres=["fantasy", "sci-fi"],
            reading_speed="fast"
        )
        assert "fantasy" in pref.favorite_genres
        assert pref.reading_speed == "fast"


class TestRecommendationResult:
    def test_create_result(self):
        result = RecommendationResult(
            result_id="result_1",
            user_id="user_1",
            algorithm_used="collaborative_filtering",
            confidence_score=0.8
        )
        assert result.algorithm_used == "collaborative_filtering"
        assert result.confidence_score == 0.8


class TestPersonalizationConfig:
    def test_create_config(self):
        config = PersonalizationConfig(
            config_id="config_1",
            user_id="user_1",
            theme="dark",
            font_size=16,
            content_density="spacious"
        )
        assert config.theme == "dark"
        assert config.content_density == "spacious"


@pytest.mark.asyncio
async def test_get_personalized_recommendations():
    system = RecommendationSystem(AsyncMock())
    result = await system.get_personalized_recommendations("user_1", 10)
    assert result.user_id == "user_1"
    assert result.algorithm_used == "collaborative_filtering"


@pytest.mark.asyncio
async def test_get_similar_novels():
    system = RecommendationSystem(AsyncMock())
    similar = await system.get_similar_novels("novel_1", 5)
    assert isinstance(similar, list)


@pytest.mark.asyncio
async def test_get_trending_novels():
    system = RecommendationSystem(AsyncMock())
    trending = await system.get_trending_novels(None, "week", 10)
    assert isinstance(trending, list)


@pytest.mark.asyncio
async def test_collaborative_filtering():
    system = RecommendationSystem(AsyncMock())
    recommendations = await system.collaborative_filtering("user_1", 10)
    assert isinstance(recommendations, list)


@pytest.mark.asyncio
async def test_content_based_filtering():
    system = RecommendationSystem(AsyncMock())
    recommendations = await system.content_based_filtering("user_1", 10)
    assert isinstance(recommendations, list)


@pytest.mark.asyncio
async def test_update_user_preferences():
    system = RecommendationSystem(AsyncMock())
    pref = await system.update_user_preferences("user_1", {"favorite_genres": ["fantasy"]})
    assert pref.user_id == "user_1"


@pytest.mark.asyncio
async def test_track_recommendation_feedback():
    system = RecommendationSystem(AsyncMock())
    result = await system.track_recommendation_feedback("rec_1", "clicked")
    assert result is True


@pytest.mark.asyncio
async def test_get_personalization_config():
    system = RecommendationSystem(AsyncMock())
    config = await system.get_personalization_config("user_1")
    assert config.user_id == "user_1"


@pytest.mark.asyncio
async def test_update_personalization_config():
    system = RecommendationSystem(AsyncMock())
    config = await system.update_personalization_config("user_1", {"theme": "dark"})
    assert config.user_id == "user_1"


@pytest.mark.asyncio
async def test_recommend_writing_tools():
    system = RecommendationSystem(AsyncMock())
    tools = await system.recommend_writing_tools("user_1", "descriptive")
    assert isinstance(tools, list)


@pytest.mark.asyncio
async def test_recommend_resources():
    system = RecommendationSystem(AsyncMock())
    resources = await system.recommend_resources("user_1", "beginner")
    assert isinstance(resources, list)


@pytest.mark.asyncio
async def test_analyze_reading_patterns():
    system = RecommendationSystem(AsyncMock())
    patterns = await system.analyze_reading_patterns("user_1")
    assert "favorite_genres" in patterns
    assert "completion_rate" in patterns


@pytest.mark.asyncio
async def test_create_discovery_queue():
    system = RecommendationSystem(AsyncMock())
    queue = await system.create_discovery_queue("user_1")
    assert isinstance(queue, list)


@pytest.mark.asyncio
async def test_explain_recommendation():
    system = RecommendationSystem(AsyncMock())
    explanation = await system.explain_recommendation("novel_1", "user_1")
    assert isinstance(explanation, str)


@pytest.mark.asyncio
async def test_get_recommendation_diversity():
    system = RecommendationSystem(AsyncMock())
    diversity = await system.get_recommendation_diversity(["novel_1", "novel_2"])
    assert "genre_diversity" in diversity
    assert "author_diversity" in diversity


@pytest.mark.asyncio
async def test_a_b_test_recommendations():
    system = RecommendationSystem(AsyncMock())
    results = await system.a_b_test_recommendations("user_1", "algo_a", "algo_b")
    assert "algorithm_a_ctr" in results
    assert "algorithm_b_ctr" in results


@pytest.mark.asyncio
async def test_cold_start_recommendations():
    system = RecommendationSystem(AsyncMock())
    recommendations = await system.cold_start_recommendations("new_user_1")
    assert isinstance(recommendations, list)


@pytest.mark.asyncio
async def test_update_recommendation_model():
    system = RecommendationSystem(AsyncMock())
    result = await system.update_recommendation_model([])
    assert result is True


@pytest.mark.asyncio
async def test_get_popular_in_category():
    system = RecommendationSystem(AsyncMock())
    popular = await system.get_popular_in_category("fantasy", 10)
    assert isinstance(popular, list)


@pytest.mark.asyncio
async def test_personalize_homepage():
    system = RecommendationSystem(AsyncMock())
    homepage = await system.personalize_homepage("user_1")
    assert "hero_section" in homepage
    assert "recommended_sections" in homepage


@pytest.mark.asyncio
async def test_suggest_genres_to_explore():
    system = RecommendationSystem(AsyncMock())
    genres = await system.suggest_genres_to_explore("user_1")
    assert isinstance(genres, list)


@pytest.mark.asyncio
async def test_optimize_recommendation_strategy():
    system = RecommendationSystem(AsyncMock())
    optimization = await system.optimize_recommendation_strategy("user_1")
    assert "best_algorithm" in optimization
    assert "expected_improvement" in optimization
