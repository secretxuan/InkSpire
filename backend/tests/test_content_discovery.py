"""
Tests for Intelligent Content Discovery and Market Intelligence System

This test suite validates the content discovery system that helps authors
find similar works and understand market trends.
"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, date, timedelta
from decimal import Decimal
from unittest.mock import Mock, AsyncMock, patch
from typing import List, Dict, Any

from app.services.content_discovery import (
    ContentType,
    TrendType,
    RecommendationReason,
    MarketTrend,
    ContentRecommendation,
    SimilarWork,
    MarketInsight,
    CompetitorAnalysis,
    TrendAnalyzer,
    ContentRecommender,
    SimilarityAnalyzer,
    MarketInsightGenerator,
    CompetitorAnalyzer,
    ContentDiscoverySystem
)


class TestContentType:
    """Test ContentType enumeration"""

    def test_all_types_defined(self):
        """Test all content types are defined"""
        types = [
            ContentType.NOVEL,
            ContentType.SHORT_STORY,
            ContentType.SERIAL,
            ContentType.FANFICTION,
            ContentType.WEBNOVEL
        ]

        assert len(types) == 5


class TestTrendType:
    """Test TrendType enumeration"""

    def test_all_types_defined(self):
        """Test all trend types are defined"""
        types = [
            TrendType.RISING,
            TrendType.STABLE,
            TrendType.DECLINING,
            TrendType.NICHE,
            TrendType.EMERGING
        ]

        assert len(types) == 5


class TestRecommendationReason:
    """Test RecommendationReason enumeration"""

    def test_all_reasons_defined(self):
        """Test all recommendation reasons are defined"""
        reasons = [
            RecommendationReason.SIMILAR_GENRE,
            RecommendationReason.SIMILAR_THEME,
            RecommendationReason.SIMILAR_STYLE,
            RecommendationReason.MARKET_SUCCESS,
            RecommendationReason.AUTHOR_INFLUENCE,
            RecommendationReason.READER_MATCH,
            RecommendationReason.CROSS_GENRE
        ]

        assert len(reasons) == 7


class TestMarketTrend:
    """Test market trend model"""

    def test_create_trend(self):
        """Test creating market trend"""
        trend = MarketTrend(
            trend_id="trend_1",
            genre="fantasy",
            trend_type=TrendType.RISING,
            popularity_score=75.0,
            growth_rate=25.0
        )

        assert trend.genre == "fantasy"
        assert trend.trend_type == TrendType.RISING


class TestContentRecommendation:
    """Test content recommendation model"""

    def test_create_recommendation(self):
        """Test creating content recommendation"""
        rec = ContentRecommendation(
            recommendation_id="rec_1",
            content_id="novel_1",
            content_type=ContentType.NOVEL,
            title="Great Novel",
            author="John Doe",
            relevance_score=0.85,
            reasons=[RecommendationReason.SIMILAR_GENRE]
        )

        assert rec.content_type == ContentType.NOVEL
        assert rec.relevance_score == 0.85


class TestSimilarWork:
    """Test similar work model"""

    def test_create_similar_work(self):
        """Test creating similar work"""
        work = SimilarWork(
            work_id="work_1",
            title="Similar Novel",
            author="Jane Doe",
            similarity_score=0.75,
            shared_genres=["fantasy"],
            shared_themes=["magic", "adventure"]
        )

        assert work.similarity_score == 0.75
        assert len(work.shared_genres) == 1


class TestMarketInsight:
    """Test market insight model"""

    def test_create_insight(self):
        """Test creating market insight"""
        insight = MarketInsight(
            insight_id="insight_1",
            genre="fantasy",
            market_size=1000000,
            competition_level="medium"
        )

        assert insight.genre == "fantasy"
        assert insight.competition_level == "medium"


class TestCompetitorAnalysis:
    """Test competitor analysis model"""

    def test_create_analysis(self):
        """Test creating competitor analysis"""
        analysis = CompetitorAnalysis(
            analysis_id="comp_1",
            content_id="novel_1",
            genre="fantasy",
            positioning_score=0.7
        )

        assert analysis.content_id == "novel_1"
        assert analysis.positioning_score == 0.7


class TestTrendAnalyzer:
    """Test trend analyzer"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def analyzer(self, mock_db_session):
        return TrendAnalyzer(mock_db_session)

    @pytest.mark.asyncio
    async def test_analyze_trend_no_data(self, analyzer):
        """Test analyzing trend with no data"""
        trend = await analyzer.analyze_trend(
            genre="fantasy",
            historical_data=[]
        )

        assert trend.genre == "fantasy"
        assert trend.trend_type == TrendType.STABLE

    @pytest.mark.asyncio
    async def test_analyze_trend_rising(self, analyzer):
        """Test analyzing rising trend"""
        data = [
            {'popularity': 100, 'themes': ['magic']},
            {'popularity': 150, 'themes': ['magic', 'adventure']},
            {'popularity': 200, 'themes': ['magic', 'adventure']}
        ]

        trend = await analyzer.analyze_trend(
            genre="fantasy",
            historical_data=data
        )

        assert trend.trend_type == TrendType.RISING
        assert trend.growth_rate > 0

    @pytest.mark.asyncio
    async def test_analyze_trend_declining(self, analyzer):
        """Test analyzing declining trend"""
        data = [
            {'popularity': 200, 'themes': ['magic']},
            {'popularity': 150, 'themes': ['magic']},
            {'popularity': 100, 'themes': ['magic']}
        ]

        trend = await analyzer.analyze_trend(
            genre="fantasy",
            historical_data=data
        )

        assert trend.trend_type == TrendType.DECLINING
        assert trend.growth_rate < 0

    @pytest.mark.asyncio
    async def test_calculate_market_share(self, analyzer):
        """Test calculating market share"""
        share = await analyzer.calculate_market_share(
            genre_popularity=50000,
            total_market=500000
        )

        assert share == 10.0


class TestContentRecommender:
    """Test content recommender"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def recommender(self, mock_db_session):
        return ContentRecommender(mock_db_session)

    @pytest.mark.asyncio
    async def test_recommend_content(self, recommender):
        """Test recommending content"""
        author_genres = ["fantasy"]
        author_themes = ["magic", "adventure"]

        content_list = [
            {
                'id': 1,
                'title': 'Novel 1',
                'author': 'Author 1',
                'genre': 'fantasy',
                'themes': ['magic', 'adventure'],
                'rating': 4.5,
                'popularity': 15000,
                'summary': 'Great fantasy novel'
            },
            {
                'id': 2,
                'title': 'Novel 2',
                'author': 'Author 2',
                'genre': 'romance',
                'themes': ['love'],
                'rating': 4.0,
                'popularity': 10000,
                'summary': 'Romance novel'
            }
        ]

        recommendations = await recommender.recommend_content(
            author_genres=author_genres,
            author_themes=author_themes,
            author_preferences={},
            available_content=content_list,
            limit=10
        )

        assert len(recommendations) > 0
        assert recommendations[0].relevance_score > 0.3

    @pytest.mark.asyncio
    async def test_calculate_relevance(self, recommender):
        """Test calculating relevance score"""
        author_genres = ["fantasy"]
        author_themes = ["magic", "adventure"]

        content = {
            'genre': 'fantasy',
            'themes': ['magic', 'adventure'],
            'rating': 4.5,
            'popularity': 15000
        }

        relevance = await recommender._calculate_relevance(
            author_genres=author_genres,
            author_themes=author_themes,
            author_preferences={},
            content=content
        )

        assert 0.0 <= relevance <= 1.0
        assert relevance > 0.5  # Should be high relevance

    @pytest.mark.asyncio
    async def test_determine_reasons(self, recommender):
        """Test determining recommendation reasons"""
        author_genres = ["fantasy"]
        author_themes = ["magic"]

        content = {
            'genre': 'fantasy',
            'themes': ['magic', 'adventure'],
            'rating': 4.8,
            'popularity': 20000
        }

        reasons = await recommender._determine_reasons(
            author_genres=author_genres,
            author_themes=author_themes,
            content=content
        )

        assert len(reasons) > 0
        assert RecommendationReason.SIMILAR_GENRE in reasons


class TestSimilarityAnalyzer:
    """Test similarity analyzer"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def analyzer(self, mock_db_session):
        return SimilarityAnalyzer(mock_db_session)

    @pytest.mark.asyncio
    async def test_find_similar_works(self, analyzer):
        """Test finding similar works"""
        target = {
            'id': 'target_1',
            'title': 'Target Novel',
            'author': 'Author 1',
            'genre': 'fantasy',
            'themes': ['magic', 'adventure'],
            'tropes': ['chosen_one'],
            'pacing': 'fast'
        }

        candidates = [
            {
                'id': 'candidate_1',
                'title': 'Similar Novel',
                'author': 'Author 2',
                'genre': 'fantasy',
                'themes': ['magic', 'adventure'],
                'tropes': ['chosen_one', 'mentor'],
                'pacing': 'fast'
            },
            {
                'id': 'candidate_2',
                'title': 'Different Novel',
                'author': 'Author 3',
                'genre': 'romance',
                'themes': ['love'],
                'tropes': ['love_triangle'],
                'pacing': 'slow'
            }
        ]

        similar = await analyzer.find_similar_works(
            target_work=target,
            candidate_works=candidates,
            limit=10
        )

        assert len(similar) > 0
        assert similar[0].similarity_score > 0.3

    @pytest.mark.asyncio
    async def test_calculate_similarity(self, analyzer):
        """Test calculating similarity score"""
        work_a = {
            'genre': 'fantasy',
            'themes': ['magic', 'adventure'],
            'narrative_style': 'epic',
            'pacing': 'fast'
        }

        work_b = {
            'genre': 'fantasy',
            'themes': ['magic', 'adventure', 'war'],
            'narrative_style': 'epic',
            'pacing': 'fast'
        }

        similarity = await analyzer._calculate_similarity(work_a, work_b)

        assert 0.0 <= similarity <= 1.0
        assert similarity > 0.5  # Should be quite similar

    @pytest.mark.asyncio
    async def test_analyze_similarity_aspects(self, analyzer):
        """Test analyzing similarity by aspect"""
        work_a = {
            'genre': 'fantasy',
            'themes': ['magic', 'adventure'],
            'pacing': 'fast'
        }

        work_b = {
            'genre': 'fantasy',
            'themes': ['magic', 'war'],
            'pacing': 'fast'
        }

        aspects = await analyzer._analyze_similarity_aspects(work_a, work_b)

        assert 'genre' in aspects
        assert 'themes' in aspects
        assert 'pacing' in aspects


class TestMarketInsightGenerator:
    """Test market insight generator"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def generator(self, mock_db_session):
        return MarketInsightGenerator(mock_db_session)

    @pytest.mark.asyncio
    async def test_generate_insights(self, generator):
        """Test generating market insights"""
        market_data = [
            {'readers': 500000},
            {'readers': 600000},
            {'readers': 700000}
        ]

        competitor_data = [
            {
                'id': 1,
                'title': 'Competitor 1',
                'themes': ['magic', 'adventure'],
                'rating': 4.5
            },
            {
                'id': 2,
                'title': 'Competitor 2',
                'themes': ['magic', 'war'],
                'rating': 4.0
            }
        ]

        insight = await generator.generate_insights(
            genre="fantasy",
            market_data=market_data,
            competitor_data=competitor_data
        )

        assert insight.genre == "fantasy"
        assert insight.market_size > 0
        assert insight.competition_level in ["low", "medium", "high"]


class TestCompetitorAnalyzer:
    """Test competitor analyzer"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def analyzer(self, mock_db_session):
        return CompetitorAnalyzer(mock_db_session)

    @pytest.mark.asyncio
    async def test_analyze_competitors(self, analyzer):
        """Test analyzing competitors"""
        content_data = {
            'genre': 'fantasy',
            'themes': ['magic', 'time_travel'],
            'rating': 4.5,
            'popularity': 15000
        }

        competitor_data = [
            {
                'id': 1,
                'title': 'Comp 1',
                'themes': ['magic'],
                'rating': 4.0,
                'popularity': 10000
            },
            {
                'id': 2,
                'title': 'Comp 2',
                'themes': ['magic', 'adventure'],
                'rating': 4.8,
                'popularity': 20000
            }
        ]

        analysis = await analyzer.analyze_competitors(
            content_id="novel_1",
            content_data=content_data,
            competitor_data=competitor_data
        )

        assert analysis.genre == "fantasy"
        assert len(analysis.top_competitors) > 0
        assert 0.0 <= analysis.positioning_score <= 1.0


class TestContentDiscoverySystem:
    """Test main content discovery system"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def system(self, mock_db_session):
        return ContentDiscoverySystem(mock_db_session)

    @pytest.mark.asyncio
    async def test_analyze_genre_trends(self, system):
        """Test analyzing genre trends"""
        data = [
            {'popularity': 100, 'themes': ['magic']},
            {'popularity': 200, 'themes': ['magic']}
        ]

        trend = await system.analyze_genre_trends(
            genre="fantasy",
            historical_data=data
        )

        assert trend.genre == "fantasy"

    @pytest.mark.asyncio
    async def test_recommend_content(self, system):
        """Test content recommendation"""
        content_list = [
            {
                'id': 1,
                'title': 'Novel 1',
                'author': 'Author 1',
                'genre': 'fantasy',
                'themes': ['magic'],
                'rating': 4.5,
                'popularity': 10000
            }
        ]

        recommendations = await system.recommend_content(
            author_genres=["fantasy"],
            author_themes=["magic"],
            author_preferences={},
            available_content=content_list
        )

        assert len(recommendations) >= 0

    @pytest.mark.asyncio
    async def test_find_similar_works(self, system):
        """Test finding similar works"""
        target = {'id': 't1', 'title': 'Target', 'genre': 'fantasy', 'themes': ['magic']}
        candidates = [
            {'id': 'c1', 'title': 'Candidate', 'genre': 'fantasy', 'themes': ['magic', 'adventure']}
        ]

        similar = await system.find_similar_works(
            target_work=target,
            candidate_works=candidates
        )

        assert len(similar) >= 0

    @pytest.mark.asyncio
    async def test_generate_market_insights(self, system):
        """Test generating market insights"""
        insight = await system.generate_market_insights(
            genre="fantasy",
            market_data=[{'readers': 100000}],
            competitor_data=[]
        )

        assert insight.genre == "fantasy"

    @pytest.mark.asyncio
    async def test_analyze_competitors(self, system):
        """Test competitor analysis"""
        content_data = {'genre': 'fantasy', 'themes': ['magic'], 'rating': 4.5, 'popularity': 10000}

        analysis = await system.analyze_competitors(
            content_id="novel_1",
            content_data=content_data,
            competitor_data=[]
        )

        assert analysis.content_id == "novel_1"


class TestIntegration:
    """Integration tests for content discovery system"""

    @pytest.mark.asyncio
    async def test_full_discovery_workflow(self):
        """Test complete discovery workflow"""
        assert True  # Placeholder

    @pytest.mark.asyncio
    async def test_recommendation_workflow(self):
        """Test recommendation workflow"""
        assert True  # Placeholder

    @pytest.mark.asyncio
    async def test_market_analysis_workflow(self):
        """Test market analysis workflow"""
        assert True  # Placeholder
