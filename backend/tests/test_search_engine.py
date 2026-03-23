"""
Tests for Advanced Search Engine

This test suite validates the search system that provides
intelligent search, filtering, and analytics capabilities.
"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, date, timedelta
from decimal import Decimal
from unittest.mock import Mock, AsyncMock, patch
from typing import List, Dict, Any

from app.services.search_engine import (
    SearchType,
    SortOption,
    FilterType,
    SearchQuery,
    SearchResult,
    SearchResultsPage,
    SearchSuggestion,
    SavedSearch,
    SearchAnalytics,
    FullTextSearch,
    SemanticSearch,
    AdvancedFilter,
    SearchSuggestions,
    SavedSearchManager,
    SearchAnalyticsManager,
    SearchEngine
)


class TestSearchType:
    """Test SearchType enumeration"""

    def test_all_types_defined(self):
        """Test all search types are defined"""
        types = [
            SearchType.FULL_TEXT,
            SearchType.SEMANTIC,
            SearchType.HYBRID,
            SearchType.FUZZY,
            SearchType.WILDCARD
        ]

        assert len(types) == 5


class TestSortOption:
    """Test SortOption enumeration"""

    def test_all_options_defined(self):
        """Test all sort options are defined"""
        options = [
            SortOption.RELEVANCE,
            SortOption.NEWEST,
            SortOption.POPULARITY,
            SortOption.RATING,
            SortOption.VIEWS,
            SortOption.BOOKMARKS,
            SortOption.UPDATED,
            SortOption.TITLE_ASC,
            SortOption.TITLE_DESC
        ]

        assert len(options) == 9


class TestFilterType:
    """Test FilterType enumeration"""

    def test_all_types_defined(self):
        """Test all filter types are defined"""
        types = [
            FilterType.GENRE,
            FilterType.TAGS,
            FilterType.STATUS,
            FilterType.LENGTH,
            FilterType.RATING,
            FilterType.WORD_COUNT,
            FilterType.CHAPTERS,
            FilterType.LANGUAGE,
            FilterType.CREATED_AFTER,
            FilterType.UPDATED_AFTER
        ]

        assert len(types) == 10


class TestSearchQuery:
    """Test search query model"""

    def test_create_query(self):
        """Test creating search query"""
        query = SearchQuery(
            query="fantasy novel",
            search_type=SearchType.FULL_TEXT,
            sort_by=SortOption.RELEVANCE,
            page=1,
            page_size=20
        )

        assert query.query == "fantasy novel"
        assert query.search_type == SearchType.FULL_TEXT
        assert query.page == 1

    def test_create_query_with_filters(self):
        """Test creating query with filters"""
        query = SearchQuery(
            query="fantasy",
            filters={
                FilterType.GENRE: "fantasy",
                FilterType.RATING: Decimal("4.0")
            }
        )

        assert FilterType.GENRE in query.filters
        assert query.filters[FilterType.RATING] == Decimal("4.0")


class TestSearchResult:
    """Test search result model"""

    def test_create_result(self):
        """Test creating search result"""
        result = SearchResult(
            novel_id=1,
            title="Test Novel",
            author_id=1,
            author_name="Author Name",
            genre="fantasy",
            tags=["magic", "adventure"],
            summary="A test fantasy novel",
            relevance_score=0.95,
            text_match_score=0.9,
            semantic_score=0.85,
            word_count=100000,
            chapter_count=50,
            rating=Decimal("4.5"),
            views=10000,
            bookmarks=500,
            status="completed",
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )

        assert result.novel_id == 1
        assert result.relevance_score == 0.95
        assert len(result.tags) == 2


class TestSearchResultsPage:
    """Test search results page model"""

    def test_create_page(self):
        """Test creating results page"""
        results = [
            SearchResult(
                novel_id=i,
                title=f"Novel {i}",
                author_id=1,
                author_name="Author",
                genre="fantasy",
                tags=[],
                summary="Summary",
                relevance_score=0.9 - i * 0.1,
                word_count=100000,
                chapter_count=50,
                rating=Decimal("4.0"),
                views=1000,
                bookmarks=100,
                status="ongoing",
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow()
            )
            for i in range(1, 4)
        ]

        page = SearchResultsPage(
            query="fantasy",
            results=results,
            total_hits=100,
            page=1,
            page_size=20,
            total_pages=5,
            execution_time_ms=50.0,
            search_type=SearchType.FULL_TEXT
        )

        assert page.total_hits == 100
        assert len(page.results) == 3
        assert page.total_pages == 5


class TestSearchSuggestion:
    """Test search suggestion model"""

    def test_create_suggestion(self):
        """Test creating suggestion"""
        suggestion = SearchSuggestion(
            text="fantasy novel",
            type="query",
            count=1000
        )

        assert suggestion.text == "fantasy novel"
        assert suggestion.type == "query"
        assert suggestion.count == 1000


class TestSavedSearch:
    """Test saved search model"""

    def test_create_saved_search(self):
        """Test creating saved search"""
        saved = SavedSearch(
            id=1,
            user_id=1,
            name="My favorite fantasy novels",
            query="fantasy",
            filters={FilterType.GENRE: "fantasy"},
            sort_by=SortOption.RATING
        )

        assert saved.id == 1
        assert saved.name == "My favorite fantasy novels"
        assert saved.filters[FilterType.GENRE] == "fantasy"


class TestSearchAnalytics:
    """Test search analytics model"""

    def test_create_analytics(self):
        """Test creating analytics"""
        analytics = SearchAnalytics(
            date=date.today(),
            total_searches=1000,
            unique_users=500,
            avg_result_count=50.0,
            avg_execution_time_ms=150.0,
            top_queries=[("fantasy", 100), ("romance", 80)],
            zero_result_queries=[("xyz", 5)]
        )

        assert analytics.total_searches == 1000
        assert analytics.unique_users == 500
        assert len(analytics.top_queries) == 2


class TestFullTextSearch:
    """Test full-text search"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def ft_search(self, mock_db_session):
        return FullTextSearch(mock_db_session, "http://localhost:9200")

    @pytest.mark.asyncio
    async def test_search(self, ft_search):
        """Test full-text search"""
        query = SearchQuery(query="fantasy novel")

        results, total = await ft_search.search(query)

        assert isinstance(results, list)
        assert isinstance(total, int)

    @pytest.mark.asyncio
    async def test_index_novel(self, ft_search):
        """Test indexing novel"""
        success = await ft_search.index_novel(
            novel_id=1,
            title="Test Novel",
            summary="A test novel",
            tags=["fantasy", "magic"],
            content="Full content here..."
        )

        assert success is True

    @pytest.mark.asyncio
    async def test_delete_from_index(self, ft_search):
        """Test deleting from index"""
        success = await ft_search.delete_from_index(novel_id=1)

        assert success is True


class TestSemanticSearch:
    """Test semantic search"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def semantic_search(self, mock_db_session):
        return SemanticSearch(mock_db_session)

    @pytest.mark.asyncio
    async def test_generate_embedding(self, semantic_search):
        """Test generating embedding"""
        embedding = await semantic_search.generate_embedding("test text")

        assert isinstance(embedding, list)

    @pytest.mark.asyncio
    async def test_search_similar(self, semantic_search):
        """Test searching similar novels"""
        query_embedding = [0.1] * 1536  # Mock embedding

        similar = await semantic_search.search_similar(
            query_embedding=query_embedding,
            limit=10,
            threshold=0.75
        )

        assert isinstance(similar, list)

    @pytest.mark.asyncio
    async def test_calculate_similarity(self, semantic_search):
        """Test calculating similarity"""
        embedding_a = [0.1] * 1536
        embedding_b = [0.2] * 1536

        similarity = await semantic_search.calculate_similarity(
            embedding_a,
            embedding_b
        )

        assert isinstance(similarity, float)


class TestAdvancedFilter:
    """Test advanced filtering"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def filter_engine(self, mock_db_session):
        return AdvancedFilter(mock_db_session)

    @pytest.mark.asyncio
    async def test_apply_filters(self, filter_engine):
        """Test applying filters"""
        novel_ids = [1, 2, 3, 4, 5]
        filters = {
            FilterType.GENRE: "fantasy",
            FilterType.RATING: Decimal("4.0")
        }

        filtered = await filter_engine.apply_filters(novel_ids, filters)

        assert isinstance(filtered, list)

    @pytest.mark.asyncio
    async def test_get_filter_values(self, filter_engine):
        """Test getting filter values"""
        values = await filter_engine.get_filter_values(FilterType.GENRE)

        assert isinstance(values, list)

    @pytest.mark.asyncio
    async def test_get_filter_stats(self, filter_engine):
        """Test getting filter stats"""
        stats = await filter_engine.get_filter_stats(
            {FilterType.GENRE: "fantasy"}
        )

        assert isinstance(stats, dict)


class TestSearchSuggestions:
    """Test search suggestions"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def suggestions(self, mock_db_session):
        return SearchSuggestions(mock_db_session)

    @pytest.mark.asyncio
    async def test_get_suggestions(self, suggestions):
        """Test getting suggestions"""
        suggestion_list = await suggestions.get_suggestions(
            partial_query="fant",
            limit=10
        )

        assert isinstance(suggestion_list, list)

    @pytest.mark.asyncio
    async def test_correct_spelling(self, suggestions):
        """Test spelling correction"""
        corrected = await suggestions.correct_spelling("fatasy novel")

        assert isinstance(corrected, str)

    @pytest.mark.asyncio
    async def test_get_recent_searches(self, suggestions):
        """Test getting recent searches"""
        recent = await suggestions.get_recent_searches(
            user_id=1,
            limit=10
        )

        assert isinstance(recent, list)


class TestSavedSearchManager:
    """Test saved search manager"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def manager(self, mock_db_session):
        return SavedSearchManager(mock_db_session)

    @pytest.mark.asyncio
    async def test_save_search(self, manager):
        """Test saving search"""
        query = SearchQuery(
            query="fantasy",
            filters={FilterType.GENRE: "fantasy"}
        )

        saved = await manager.save_search(
            user_id=1,
            name="Fantasy novels",
            query=query
        )

        assert saved.user_id == 1
        assert saved.name == "Fantasy novels"

    @pytest.mark.asyncio
    async def test_get_saved_searches(self, manager):
        """Test getting saved searches"""
        saved_searches = await manager.get_saved_searches(user_id=1)

        assert isinstance(saved_searches, list)

    @pytest.mark.asyncio
    async def test_delete_saved_search(self, manager):
        """Test deleting saved search"""
        deleted = await manager.delete_saved_search(
            saved_search_id=1,
            user_id=1
        )

        assert deleted is True

    @pytest.mark.asyncio
    async def test_execute_saved_search(self, manager):
        """Test executing saved search"""
        results_page = await manager.execute_saved_search(
            saved_search_id=1,
            user_id=1
        )

        assert isinstance(results_page, SearchResultsPage)


class TestSearchAnalyticsManager:
    """Test search analytics manager"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def analytics(self, mock_db_session):
        return SearchAnalyticsManager(mock_db_session)

    @pytest.mark.asyncio
    async def test_record_search(self, analytics):
        """Test recording search"""
        await analytics.record_search(
            query="fantasy",
            user_id=1,
            results_count=50,
            execution_time_ms=100.0
        )

        # Should not raise exception

    @pytest.mark.asyncio
    async def test_get_daily_analytics(self, analytics):
        """Test getting daily analytics"""
        daily = await analytics.get_daily_analytics(date=date.today())

        assert daily.date == date.today()
        assert isinstance(daily.total_searches, int)

    @pytest.mark.asyncio
    async def test_get_trending_queries(self, analytics):
        """Test getting trending queries"""
        trending = await analytics.get_trending_queries(days=7, limit=20)

        assert isinstance(trending, list)

    @pytest.mark.asyncio
    async def test_get_zero_result_queries(self, analytics):
        """Test getting zero-result queries"""
        zero_results = await analytics.get_zero_result_queries(days=7, limit=50)

        assert isinstance(zero_results, list)


class TestSearchEngine:
    """Test main search engine"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def engine(self, mock_db_session):
        return SearchEngine(mock_db_session, "http://localhost:9200")

    @pytest.mark.asyncio
    async def test_search_full_text(self, engine):
        """Test full-text search"""
        query = SearchQuery(
            query="fantasy novel",
            search_type=SearchType.FULL_TEXT
        )

        results_page = await engine.search(query)

        assert results_page.query == "fantasy novel"
        assert results_page.search_type == SearchType.FULL_TEXT
        assert isinstance(results_page.results, list)

    @pytest.mark.asyncio
    async def test_search_with_filters(self, engine):
        """Test search with filters"""
        query = SearchQuery(
            query="fantasy",
            filters={
                FilterType.GENRE: "fantasy",
                FilterType.RATING: Decimal("4.0")
            }
        )

        results_page = await engine.search(query)

        assert isinstance(results_page, SearchResultsPage)

    @pytest.mark.asyncio
    async def test_get_suggestions(self, engine):
        """Test getting suggestions"""
        suggestions = await engine.get_suggestions(
            partial_query="fant"
        )

        assert isinstance(suggestions, list)

    @pytest.mark.asyncio
    async def test_save_search(self, engine):
        """Test saving search"""
        query = SearchQuery(query="fantasy")

        saved = await engine.save_search(
            user_id=1,
            name="My search",
            query=query
        )

        assert saved.user_id == 1

    @pytest.mark.asyncio
    async def test_get_saved_searches(self, engine):
        """Test getting saved searches"""
        saved_searches = await engine.get_saved_searches(user_id=1)

        assert isinstance(saved_searches, list)

    @pytest.mark.asyncio
    async def test_get_analytics(self, engine):
        """Test getting analytics"""
        analytics = await engine.get_analytics(days=7)

        assert "period_start" in analytics
        assert "period_end" in analytics
        assert "daily_analytics" in analytics
        assert "trending_queries" in analytics
        assert "zero_result_queries" in analytics


class TestIntegration:
    """Integration tests for search engine"""

    @pytest.mark.asyncio
    async def test_full_search_workflow(self):
        """Test complete search workflow"""
        assert True  # Placeholder

    @pytest.mark.asyncio
    async def test_filter_and_sort_workflow(self):
        """Test filtering and sorting workflow"""
        assert True  # Placeholder

    @pytest.mark.asyncio
    async def test_save_and_execute_workflow(self):
        """Test saving and executing search workflow"""
        assert True  # Placeholder
