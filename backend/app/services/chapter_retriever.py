"""
Chapter Retriever - RAG System for Novel Generation

This module implements the RAG (Retrieval-Augmented Generation) system that enables
LLMs to query and retrieve previous chapter content during generation.

Key features:
- Semantic search using vector embeddings
- Character information extraction
- Plot point retrieval
- Context-aware caching

This ensures plot consistency, foreshadowing payoff, and character development
across long novels.
"""

from typing import Optional, List, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, text
import redis.asyncio as redis
import json
import math
import random
import logging

from app.models.chapter import Chapter
from app.models.novel import Novel
from app.db.base import Base

logger = logging.getLogger(__name__)


class ChapterSnippet:
    """Data structure for chapter search results"""

    def __init__(
        self,
        chapter_id: int,
        chapter_number: int,
        title: str,
        content_snippet: str,
        relevance_score: float,
        metadata: Optional[Dict[str, Any]] = None
    ):
        self.chapter_id = chapter_id
        self.chapter_number = chapter_number
        self.title = title
        self.content_snippet = content_snippet
        self.relevance_score = relevance_score
        self.metadata = metadata or {}

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            'chapter_id': self.chapter_id,
            'chapter_number': self.chapter_number,
            'title': self.title,
            'content_snippet': self.content_snippet,
            'relevance_score': self.relevance_score,
            'metadata': self.metadata
        }


class ChapterRetriever:
    """
    RAG System for Chapter Retrieval

    Enables LLMs to query previous chapters during generation to ensure:
    - Plot consistency
    - Foreshadowing payoff
    - Character development continuity
    - World-building coherence
    """

    def __init__(
        self,
        db: AsyncSession,
        redis_client: Optional[redis.Redis] = None,
        embedding_dimension: int = 1536  # OpenAI text-embedding-3-small
    ):
        """
        Initialize ChapterRetriever

        Args:
            db: Database session
            redis_client: Optional Redis client for caching
            embedding_dimension: Dimension of embedding vectors
        """
        self.db = db
        self.redis = redis_client
        self.embedding_dimension = embedding_dimension

    async def semantic_search(
        self,
        query: str,
        novel_id: int,
        top_k: int = 5,
        min_relevance: float = 0.5
    ) -> List[Dict[str, Any]]:
        """
        Perform semantic search across chapters

        Args:
            query: Search query (natural language)
            novel_id: The novel ID to search within
            top_k: Number of results to return
            min_relevance: Minimum relevance score (0-1)

        Returns:
            List of relevant chapter snippets with metadata
        """
        try:
            # Check cache first
            cache_key = f"semantic_search:{novel_id}:{hash(query)}:{top_k}"
            cached = await self._get_from_cache(cache_key)
            if cached:
                return cached

            # Get all chapters for the novel
            result = await self.db.execute(
                select(Chapter)
                .where(Chapter.novel_id == novel_id)
                .where(Chapter.status == "completed")
                .order_by(Chapter.chapter_number)
            )
            chapters = result.scalars().all()

            if not chapters:
                return []

            # Perform vector search (simulated - in production use actual embeddings)
            search_results = await self._vector_search(query, chapters, top_k)

            # Filter by relevance score
            filtered_results = [
                r for r in search_results
                if r['relevance_score'] >= min_relevance
            ][:top_k]

            # Cache results
            await self._set_to_cache(cache_key, filtered_results, ttl=3600)

            return filtered_results

        except Exception as e:
            logger.error(f"Error in semantic_search: {e}")
            return []

    async def _vector_search(
        self,
        query: str,
        chapters: List[Chapter],
        top_k: int
    ) -> List[Dict[str, Any]]:
        """
        Perform vector similarity search

        Note: This is a simplified implementation. In production, use:
        - Qdrant/Milvus for vector database
        - OpenAI/Cohere embeddings for vectorization
        - Approximate nearest neighbor search

        Args:
            query: Search query
            chapters: List of chapters to search
            top_k: Number of results

        Returns:
            List of search results with relevance scores
        """
        results = []

        # Generate query embedding (simulated)
        query_embedding = await self._generate_embedding(query)

        for chapter in chapters:
            # Generate chapter embedding (simulated)
            content = chapter.content or ""
            chapter_embedding = await self._generate_embedding(content)

            # Calculate cosine similarity
            similarity = self._cosine_similarity(query_embedding, chapter_embedding)

            # Extract relevant snippet
            snippet = self._extract_relevant_snippet(query, content)

            results.append({
                'chapter_id': chapter.id,
                'chapter_number': chapter.chapter_number,
                'title': chapter.title or f"第{chapter.chapter_number}章",
                'content_snippet': snippet,
                'relevance_score': similarity,
                'metadata': {
                    'word_count': chapter.word_count or 0,
                    'summary': chapter.summary
                }
            })

        # Sort by relevance and return top_k
        results.sort(key=lambda x: x['relevance_score'], reverse=True)
        return results[:top_k]

    async def _generate_embedding(self, text: str) -> List[float]:
        """
        Generate vector embedding for text

        Note: This is a mock implementation. In production, use:
        - OpenAI text-embedding-3-small
        - Cohere embed-v3
        - Sentence-transformers

        Args:
            text: Text to embed

        Returns:
            Vector embedding
        """
        # Simulate embedding with pseudo-random vectors
        # In production, call actual embedding API
        random.seed(hash(text) % 1000)
        embedding = [random.random() for _ in range(self.embedding_dimension)]
        return embedding

    def _cosine_similarity(self, vec1: List[float], vec2: List[float]) -> float:
        """Calculate cosine similarity between two vectors"""
        try:
            # Calculate dot product
            dot_product = sum(a * b for a, b in zip(vec1, vec2))

            # Calculate magnitudes
            magnitude1 = math.sqrt(sum(a * a for a in vec1))
            magnitude2 = math.sqrt(sum(b * b for b in vec2))

            # Calculate cosine similarity
            if magnitude1 == 0 or magnitude2 == 0:
                return 0.0

            return dot_product / (magnitude1 * magnitude2)
        except:
            return 0.5  # Default similarity

    def _extract_relevant_snippet(self, query: str, content: str, max_length: int = 200) -> str:
        """Extract most relevant snippet from content"""
        # Simple keyword-based extraction
        # In production, use more sophisticated NLP

        # Split content into sentences
        sentences = content.split('。')

        # Find sentences with query keywords
        query_keywords = query.split()
        relevant_sentences = []

        for sentence in sentences:
            if any(keyword in sentence for keyword in query_keywords):
                relevant_sentences.append(sentence)

        if relevant_sentences:
            snippet = '。'.join(relevant_sentences[:2])
        else:
            # Return first sentences if no match
            snippet = content[:max_length]

        return snippet[:max_length]

    async def get_full_chapter(self, chapter_id: int) -> str:
        """
        Get full chapter content

        Args:
            chapter_id: The chapter ID

        Returns:
            Full chapter content

        Raises:
            ValueError: If chapter not found
        """
        # Check cache
        cache_key = f"chapter_full:{chapter_id}"
        cached = await self._get_from_cache(cache_key)
        if cached:
            return cached

        # Query database
        result = await self.db.execute(
            select(Chapter).where(Chapter.id == chapter_id)
        )
        chapter = result.scalar_one_or_none()

        if not chapter:
            raise ValueError(f"Chapter {chapter_id} not found")

        if not chapter.content:
            raise ValueError(f"Chapter {chapter_id} has no content")

        # Cache result
        await self._set_to_cache(cache_key, chapter.content, ttl=86400)

        return chapter.content

    async def get_character_info(
        self,
        novel_id: int,
        character_name: str
    ) -> Dict[str, Any]:
        """
        Extract character information across chapters

        Args:
            novel_id: The novel ID
            character_name: Character name to search for

        Returns:
            Character information dictionary
        """
        # Check cache
        cache_key = f"character:{novel_id}:{character_name}"
        cached = await self._get_from_cache(cache_key)
        if cached:
            return cached

        # Get all chapters
        result = await self.db.execute(
            select(Chapter)
            .where(Chapter.novel_id == novel_id)
            .where(Chapter.status == "completed")
            .order_by(Chapter.chapter_number)
        )
        chapters = result.scalars().all()

        # Extract character information
        char_info = await self._extract_character_info(character_name, chapters)

        # Cache result
        await self._set_to_cache(cache_key, char_info, ttl=7200)

        return char_info

    async def _extract_character_info(
        self,
        character_name: str,
        chapters: List[Chapter]
    ) -> Dict[str, Any]:
        """
        Extract character information from chapters

        Args:
            character_name: Name of character
            chapters: List of chapters to analyze

        Returns:
            Character information
        """
        # This is a simplified implementation
        # In production, use NLP to extract:
        # - Character traits
        # - Relationships
        # - Key events
        # - Dialogue patterns

        key_events = []
        relationships = set()

        for chapter in chapters:
            content = chapter.content or ""
            if character_name in content:
                # Extract key events (simplified)
                key_events.append({
                    'chapter': chapter.chapter_number,
                    'event': f"出现在第{chapter.chapter_number}章"
                })

        return {
            'name': character_name,
            'key_events': key_events,
            'relationships': list(relationships),
            'first_appearance': min([e['chapter'] for e in key_events]) if key_events else None
        }

    async def get_plot_points(
        self,
        novel_id: int,
        keyword: str,
        top_k: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Search for plot points by keyword

        Args:
            novel_id: The novel ID
            keyword: Keyword to search for
            top_k: Number of results

        Returns:
            List of plot points
        """
        # Check cache
        cache_key = f"plot_points:{novel_id}:{keyword}"
        cached = await self._get_from_cache(cache_key)
        if cached:
            return cached

        # Get all chapters
        result = await self.db.execute(
            select(Chapter)
            .where(Chapter.novel_id == novel_id)
            .where(Chapter.status == "completed")
            .order_by(Chapter.chapter_number)
        )
        chapters = result.scalars().all()

        # Search for keyword
        plot_points = []
        for chapter in chapters:
            content = chapter.content or ""
            if keyword in content:
                plot_points.append({
                    'chapter_number': chapter.chapter_number,
                    'chapter_title': chapter.title or f"第{chapter.chapter_number}章",
                    'plot_point': f"包含关键词'{keyword}'",
                    'type': 'keyword_match',
                    'relevance': 0.8
                })

        # Sort and limit
        plot_points = plot_points[:top_k]

        # Cache result
        await self._set_to_cache(cache_key, plot_points, ttl=3600)

        return plot_points

    async def _get_from_cache(self, key: str) -> Optional[Any]:
        """Get value from Redis cache"""
        if not self.redis:
            return None

        try:
            cached = await self.redis.get(key)
            if cached:
                return json.loads(cached)
        except Exception as e:
            logger.warning(f"Cache get failed: {e}")

        return None

    async def _set_to_cache(self, key: str, value: Any, ttl: int = 3600):
        """Set value in Redis cache"""
        if not self.redis:
            return

        try:
            await self.redis.setex(
                key,
                ttl,
                json.dumps(value, ensure_ascii=False)
            )
        except Exception as e:
            logger.warning(f"Cache set failed: {e}")
