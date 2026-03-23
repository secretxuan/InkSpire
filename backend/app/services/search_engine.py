"""
Advanced Search and Discovery Engine

This system provides intelligent search capabilities including
full-text search, semantic search, advanced filtering, and search analytics.
"""

from typing import Dict, List, Optional, Any, Tuple, Union
from dataclasses import dataclass, field
from datetime import datetime, date, timedelta
from enum import Enum
import json
from collections import Counter
from decimal import Decimal

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_, func, desc


class SearchType(str, Enum):
    """Search types"""
    FULL_TEXT = "full_text"  # Traditional full-text search
    SEMANTIC = "semantic"    # Vector similarity search
    HYBRID = "hybrid"        # Combined full-text + semantic
    FUZZY = "fuzzy"          # Fuzzy matching with typos
    WILDCARD = "wildcard"    # Wildcard pattern matching


class SortOption(str, Enum):
    """Search result sorting options"""
    RELEVANCE = "relevance"
    NEWEST = "newest"
    POPULARITY = "popularity"
    RATING = "rating"
    VIEWS = "views"
    BOOKMARKS = "bookmarks"
    UPDATED = "updated"
    TITLE_ASC = "title_asc"
    TITLE_DESC = "title_desc"


class FilterType(str, Enum):
    """Filter types"""
    GENRE = "genre"
    TAGS = "tags"
    STATUS = "status"  # ongoing, completed, hiatus
    LENGTH = "length"  # short, medium, long, epic
    RATING = "rating"  # min rating
    WORD_COUNT = "word_count"  # min/max words
    CHAPTERS = "chapters"  # min/max chapters
    LANGUAGE = "language"
    CREATED_AFTER = "created_after"
    UPDATED_AFTER = "updated_after"


@dataclass
class SearchQuery:
    """Search query"""
    query: str
    search_type: SearchType = SearchType.FULL_TEXT
    filters: Dict[FilterType, Any] = field(default_factory=dict)
    sort_by: SortOption = SortOption.RELEVANCE
    page: int = 1
    page_size: int = 20
    user_id: Optional[int] = None

    # Advanced options
    fuzzy_threshold: float = 0.7
    semantic_threshold: float = 0.75
    boost_recent: bool = False
    boost_popular: bool = False


@dataclass
class SearchResult:
    """Single search result"""
    novel_id: int
    title: str
    author_id: int
    author_name: str
    genre: str
    summary: str
    word_count: int
    chapter_count: int
    rating: Decimal
    views: int
    bookmarks: int
    status: str
    created_at: datetime
    updated_at: datetime
    tags: List[str] = field(default_factory=list)

    # Relevance scores
    relevance_score: float = 0.0
    text_match_score: float = 0.0
    semantic_score: float = 0.0

    # Highlights
    highlighted_title: str = ""
    highlighted_summary: str = ""

    # Match info
    matched_fields: List[str] = field(default_factory=list)
    match_explanation: str = ""


@dataclass
class SearchResultsPage:
    """Search results page"""
    query: str
    results: List[SearchResult]
    total_hits: int
    page: int
    page_size: int
    total_pages: int
    execution_time_ms: float
    search_type: SearchType
    applied_filters: Dict[FilterType, Any] = field(default_factory=dict)
    suggestions: List[str] = field(default_factory=list)


@dataclass
class SearchSuggestion:
    """Search suggestion"""
    text: str
    type: str  # "query", "novel", "author", "tag"
    count: int = 0
    novel_id: Optional[int] = None
    author_id: Optional[int] = None


@dataclass
class SavedSearch:
    """Saved search query"""
    id: int
    user_id: int
    name: str
    query: str
    filters: Dict[FilterType, Any]
    sort_by: SortOption
    created_at: datetime = field(default_factory=datetime.utcnow)
    last_used: Optional[datetime] = None
    use_count: int = 0


@dataclass
class SearchAnalytics:
    """Search analytics"""
    date: date
    total_searches: int
    unique_users: int
    avg_result_count: float
    avg_execution_time_ms: float
    top_queries: List[Tuple[str, int]] = field(default_factory=list)
    zero_result_queries: List[Tuple[str, int]] = field(default_factory=list)


class FullTextSearch:
    """
    Full-text search engine

    Features:
    - Elasticsearch integration
    - BM25 scoring
    - Phrase matching
    - Boolean operators
    - Field boosting
    """

    def __init__(self, db: AsyncSession, elasticsearch_url: str):
        self.db = db
        self.elasticsearch_url = elasticsearch_url
        # In production, initialize Elasticsearch client

    async def search(
        self,
        query: SearchQuery
    ) -> Tuple[List[SearchResult], int]:
        """
        Perform full-text search

        Args:
            query: Search query

        Returns:
            (Results, total_hits)
        """
        # In production, query Elasticsearch
        # For now, return empty results
        return [], 0

    async def index_novel(
        self,
        novel_id: int,
        title: str,
        summary: str,
        tags: List[str],
        content: str
    ) -> bool:
        """
        Index novel for search

        Args:
            novel_id: Novel ID
            title: Novel title
            summary: Novel summary
            tags: Novel tags
            content: Novel content

        Returns:
            True if indexed
        """
        # In production, index in Elasticsearch
        return True

    async def delete_from_index(self, novel_id: int) -> bool:
        """
        Delete novel from index

        Args:
            novel_id: Novel ID

        Returns:
            True if deleted
        """
        # In production, delete from Elasticsearch
        return True


class SemanticSearch:
    """
    Semantic search using vector embeddings

    Features:
    - Vector similarity search
    - Embedding generation
    - Multi-lingual support
    - Hybrid scoring
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def generate_embedding(
        self,
        text: str,
        model: str = "text-embedding-ada-002"
    ) -> List[float]:
        """
        Generate text embedding

        Args:
            text: Text to embed
            model: Embedding model

        Returns:
            Embedding vector
        """
        # In production, call embedding API
        return []

    async def search_similar(
        self,
        query_embedding: List[float],
        limit: int = 20,
        threshold: float = 0.75
    ) -> List[Tuple[int, float]]:
        """
        Search similar novels by embedding

        Args:
            query_embedding: Query embedding vector
            limit: Max results
            threshold: Similarity threshold

        Returns:
            List of (novel_id, similarity_score)
        """
        # In production, query vector database
        return []

    async def calculate_similarity(
        self,
        embedding_a: List[float],
        embedding_b: List[float]
    ) -> float:
        """
        Calculate cosine similarity

        Args:
            embedding_a: First embedding
            embedding_b: Second embedding

        Returns:
            Similarity score (0-1)
        """
        # In production, calculate cosine similarity
        return 0.0


class AdvancedFilter:
    """
    Advanced filtering system

    Features:
    - Multi-dimensional filters
    - Range queries
    - Enum filtering
    - Date filtering
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def apply_filters(
        self,
        novel_ids: List[int],
        filters: Dict[FilterType, Any]
    ) -> List[int]:
        """
        Apply filters to novel IDs

        Args:
            novel_ids: Candidate novel IDs
            filters: Filters to apply

        Returns:
            Filtered novel IDs
        """
        # In production, build and execute filter query
        return novel_ids

    async def get_filter_values(
        self,
        filter_type: FilterType
    ) -> List[Any]:
        """
        Get available values for filter

        Args:
            filter_type: Filter type

        Returns:
            Available values
        """
        # In production, query distinct values
        return []

    async def get_filter_stats(
        self,
        filters: Dict[FilterType, Any]
    ) -> Dict[str, int]:
        """
        Get count for each filter value

        Args:
            filters: Current filters

        Returns:
            Filter value counts
        """
        # In production, calculate counts
        return {}


class SearchSuggestions:
    """
    Search suggestions and autocomplete

    Features:
    - Query completion
    - Spelling correction
    - Popular queries
    - Recent searches
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_suggestions(
        self,
        partial_query: str,
        user_id: Optional[int] = None,
        limit: int = 10
    ) -> List[SearchSuggestion]:
        """
        Get search suggestions

        Args:
            partial_query: Partial query text
            user_id: User ID for personalization
            limit: Max results

        Returns:
            List of suggestions
        """
        suggestions = []

        # Query completions
        # Popular novels
        # Popular authors
        # Popular tags

        return suggestions[:limit]

    async def correct_spelling(
        self,
        query: str
    ) -> str:
        """
        Correct spelling in query

        Args:
            query: Original query

        Returns:
            Corrected query
        """
        # In production, apply spell correction
        return query

    async def get_recent_searches(
        self,
        user_id: int,
        limit: int = 10
    ) -> List[str]:
        """
        Get user's recent searches

        Args:
            user_id: User ID
            limit: Max results

        Returns:
            Recent search queries
        """
        # In production, query user's search history
        return []


class SavedSearchManager:
    """
    Manage saved searches

    Features:
    - Save search queries
    - Named searches
    - Usage tracking
    - Auto-refresh
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def save_search(
        self,
        user_id: int,
        name: str,
        query: SearchQuery
    ) -> SavedSearch:
        """
        Save search query

        Args:
            user_id: User ID
            name: Search name
            query: Search query

        Returns:
            Saved search
        """
        saved = SavedSearch(
            id=0,
            user_id=user_id,
            name=name,
            query=query.query,
            filters=query.filters,
            sort_by=query.sort_by
        )

        # In production, save to database
        return saved

    async def get_saved_searches(
        self,
        user_id: int
    ) -> List[SavedSearch]:
        """
        Get user's saved searches

        Args:
            user_id: User ID

        Returns:
            List of saved searches
        """
        # In production, query database
        return []

    async def delete_saved_search(
        self,
        saved_search_id: int,
        user_id: int
    ) -> bool:
        """
        Delete saved search

        Args:
            saved_search_id: Saved search ID
            user_id: User ID

        Returns:
            True if deleted
        """
        # In production, delete from database
        return True

    async def execute_saved_search(
        self,
        saved_search_id: int,
        user_id: int
    ) -> SearchResultsPage:
        """
        Execute saved search

        Args:
            saved_search_id: Saved search ID
            user_id: User ID

        Returns:
            Search results
        """
        # In production, load and execute search
        return SearchResultsPage(
            query="",
            results=[],
            total_hits=0,
            page=1,
            page_size=20,
            total_pages=0,
            execution_time_ms=0.0,
            search_type=SearchType.FULL_TEXT
        )


class SearchAnalyticsManager:
    """
    Search analytics and insights

    Features:
    - Popular queries
    - Zero-result queries
    - Search conversion
    - User search patterns
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def record_search(
        self,
        query: str,
        user_id: Optional[int],
        results_count: int,
        execution_time_ms: float
    ) -> None:
        """
        Record search event

        Args:
            query: Search query
            user_id: User ID
            results_count: Number of results
            execution_time_ms: Execution time
        """
        # In production, record analytics
        pass

    async def get_daily_analytics(
        self,
        date: date
    ) -> SearchAnalytics:
        """
        Get daily search analytics

        Args:
            date: Date

        Returns:
            Analytics data
        """
        # In production, aggregate analytics
        return SearchAnalytics(
            date=date,
            total_searches=0,
            unique_users=0,
            avg_result_count=0.0,
            avg_execution_time_ms=0.0
        )

    async def get_trending_queries(
        self,
        days: int = 7,
        limit: int = 20
    ) -> List[Tuple[str, int]]:
        """
        Get trending search queries

        Args:
            days: Number of days
            limit: Max results

        Returns:
            List of (query, count)
        """
        # In production, calculate trending
        return []

    async def get_zero_result_queries(
        self,
        days: int = 7,
        limit: int = 50
    ) -> List[Tuple[str, int]]:
        """
        Get queries with zero results

        Args:
            days: Number of days
            limit: Max results

        Returns:
            List of (query, count)
        """
        # In production, find zero-result queries
        return []


class SearchEngine:
    """
    Main search engine orchestrator

    Features:
    - Unified search interface
    - Multi-method search
    - Intelligent result ranking
    - Search optimization
    """

    def __init__(self, db: AsyncSession, elasticsearch_url: str):
        self.db = db
        self.fulltext = FullTextSearch(db, elasticsearch_url)
        self.semantic = SemanticSearch(db)
        self.filter_engine = AdvancedFilter(db)
        self.suggestions = SearchSuggestions(db)
        self.saved_searches = SavedSearchManager(db)
        self.analytics = SearchAnalyticsManager(db)

    async def search(
        self,
        query: SearchQuery
    ) -> SearchResultsPage:
        """
        Execute search

        Args:
            query: Search query

        Returns:
            Search results page
        """
        start_time = datetime.utcnow()

        results = []
        total_hits = 0

        # Execute search based on type
        if query.search_type in [SearchType.FULL_TEXT, SearchType.HYBRID]:
            ft_results, ft_total = await self.fulltext.search(query)
            results.extend(ft_results)
            total_hits = max(total_hits, ft_total)

        if query.search_type in [SearchType.SEMANTIC, SearchType.HYBRID]:
            # Generate query embedding
            query_embedding = await self.semantic.generate_embedding(query.query)
            semantic_results = await self.semantic.search_similar(
                query_embedding,
                limit=query.page_size,
                threshold=query.semantic_threshold
            )

            # Merge with full-text results
            if query.search_type == SearchType.HYBRID:
                # Combine scores
                result_dict = {r.novel_id: r for r in results}
                for novel_id, semantic_score in semantic_results:
                    if novel_id in result_dict:
                        result_dict[novel_id].semantic_score = semantic_score
                        # Average the scores
                        result_dict[novel_id].relevance_score = (
                            result_dict[novel_id].text_match_score * 0.6 +
                            semantic_score * 0.4
                        )
                    else:
                        # Add new result
                        # In production, fetch novel details
                        pass

        # Apply filters
        if query.filters:
            filtered_ids = await self.filter_engine.apply_filters(
                [r.novel_id for r in results],
                query.filters
            )
            results = [r for r in results if r.novel_id in filtered_ids]
            total_hits = len(filtered_ids)

        # Sort results
        results = await self._sort_results(results, query.sort_by)

        # Apply pagination
        start_idx = (query.page - 1) * query.page_size
        end_idx = start_idx + query.page_size
        paginated_results = results[start_idx:end_idx]

        # Calculate execution time
        execution_time_ms = (
            datetime.utcnow() - start_time
        ).total_seconds() * 1000

        # Get suggestions
        suggestions = []
        if total_hits == 0:
            # Get suggestions for zero results
            suggestions = await self.suggestions.get_suggestions(query.query)

        # Record analytics
        await self.analytics.record_search(
            query=query.query,
            user_id=query.user_id,
            results_count=total_hits,
            execution_time_ms=execution_time_ms
        )

        return SearchResultsPage(
            query=query.query,
            results=paginated_results,
            total_hits=total_hits,
            page=query.page,
            page_size=query.page_size,
            total_pages=(total_hits + query.page_size - 1) // query.page_size,
            execution_time_ms=execution_time_ms,
            search_type=query.search_type,
            applied_filters=query.filters,
            suggestions=suggestions
        )

    async def _sort_results(
        self,
        results: List[SearchResult],
        sort_by: SortOption
    ) -> List[SearchResult]:
        """
        Sort search results

        Args:
            results: Results to sort
            sort_by: Sort option

        Returns:
            Sorted results
        """
        if sort_by == SortOption.RELEVANCE:
            results.sort(key=lambda x: x.relevance_score, reverse=True)
        elif sort_by == SortOption.NEWEST:
            results.sort(key=lambda x: x.created_at, reverse=True)
        elif sort_by == SortOption.POPULARITY:
            results.sort(key=lambda x: x.views, reverse=True)
        elif sort_by == SortOption.RATING:
            results.sort(key=lambda x: x.rating, reverse=True)
        elif sort_by == SortOption.BOOKMARKS:
            results.sort(key=lambda x: x.bookmarks, reverse=True)
        elif sort_by == SortOption.UPDATED:
            results.sort(key=lambda x: x.updated_at, reverse=True)
        elif sort_by == SortOption.TITLE_ASC:
            results.sort(key=lambda x: x.title.lower())
        elif sort_by == SortOption.TITLE_DESC:
            results.sort(key=lambda x: x.title.lower(), reverse=True)

        return results

    async def get_suggestions(
        self,
        partial_query: str,
        user_id: Optional[int] = None,
        limit: int = 10
    ) -> List[SearchSuggestion]:
        """
        Get search suggestions

        Args:
            partial_query: Partial query
            user_id: User ID
            limit: Max results

        Returns:
            Suggestions
        """
        return await self.suggestions.get_suggestions(
            partial_query,
            user_id,
            limit
        )

    async def save_search(
        self,
        user_id: int,
        name: str,
        query: SearchQuery
    ) -> SavedSearch:
        """
        Save search query

        Args:
            user_id: User ID
            name: Search name
            query: Search query

        Returns:
            Saved search
        """
        return await self.saved_searches.save_search(user_id, name, query)

    async def get_saved_searches(
        self,
        user_id: int
    ) -> List[SavedSearch]:
        """
        Get user's saved searches

        Args:
            user_id: User ID

        Returns:
            Saved searches
        """
        return await self.saved_searches.get_saved_searches(user_id)

    async def get_analytics(
        self,
        days: int = 7
    ) -> Dict[str, Any]:
        """
        Get search analytics

        Args:
            days: Number of days

        Returns:
            Analytics data
        """
        end_date = date.today()
        start_date = end_date - timedelta(days=days)

        analytics_list = []
        for i in range(days):
            d = start_date + timedelta(days=i)
            daily = await self.analytics.get_daily_analytics(d)
            analytics_list.append(daily)

        return {
            "period_start": start_date,
            "period_end": end_date,
            "daily_analytics": analytics_list,
            "trending_queries": await self.analytics.get_trending_queries(days),
            "zero_result_queries": await self.analytics.get_zero_result_queries(days)
        }
