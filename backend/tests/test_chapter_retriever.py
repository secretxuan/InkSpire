"""
Tests for Chapter Retriever (RAG System)

This test suite follows TDD principles:
1. Write failing tests first
2. Implement minimum code to pass tests
3. Refactor

The RAG system enables LLMs to query previous chapter content during generation,
ensuring plot consistency and foreshadowing payoff.
"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from unittest.mock import Mock, AsyncMock, patch

from app.services.chapter_retriever import ChapterRetriever, ChapterSnippet
from app.models.chapter import Chapter
from app.models.novel import Novel
from app.models.outline import Outline


@pytest.fixture
def mock_db_session():
    """Mock database session"""
    session = AsyncMock(spec=AsyncSession)
    return session


@pytest.fixture
def mock_redis_client():
    """Mock Redis client"""
    redis = AsyncMock()
    return redis


@pytest.fixture
def sample_chapters():
    """Create sample chapter data"""
    chapters = [
        Chapter(
            id=1,
            novel_id=1,
            chapter_number=1,
            title="初入仙门",
            content="少年李云在山中采药时，意外发现一枚古朴的玉佩。当他触碰玉佩时，一道金光闪过，脑海中响起了神秘的声音：'吾乃青云宗太上长老，这枚传承玉佩选择了你。'从此，李云踏上了修仙之路。",
            summary="李云意外获得传承玉佩，被青云宗太上长老选中，开始修仙之路。",
            word_count=500
        ),
        Chapter(
            id=2,
            novel_id=1,
            chapter_number=2,
            title="炼气一层",
            content="经过三个月的修炼，李云终于突破到炼气一层。宗门长老告诉他，要在一年内突破到炼气三层，否则将被逐出外门。李云暗下决心，一定要努力修炼。",
            summary="李云三个月突破炼气一层，面临一年内突破炼气三层的压力。",
            word_count=450
        ),
        Chapter(
            id=3,
            novel_id=1,
            chapter_number=3,
            title="神秘洞府",
            content="在后山采药时，李云发现了一个隐蔽的洞府。洞府内留有一部修炼功法《太上忘情诀》，这门功法修炼速度极快，但需要斩断情丝。李云犹豫了很久，最终决定修炼这门功法。",
            summary="李云发现神秘洞府，获得《太上忘情诀》，决定修炼这门需要斩断情丝的功法。",
            word_count=520
        ),
    ]
    return chapters


class TestChapterRetriever:
    """Test suite for ChapterRetriever"""

    @pytest.mark.asyncio
    async def test_initialization(self, mock_db_session, mock_redis_client):
        """Test that ChapterRetriever initializes correctly"""
        retriever = ChapterRetriever(mock_db_session, mock_redis_client)

        assert retriever.db == mock_db_session
        assert retriever.redis == mock_redis_client
        assert retriever.embedding_dimension == 1536  # OpenAI text-embedding-3-small default

    @pytest.mark.asyncio
    async def test_semantic_search_by_query(self, mock_db_session, mock_redis_client, sample_chapters):
        """Test semantic search finds relevant chapter snippets"""
        retriever = ChapterRetriever(mock_db_session, mock_redis_client)

        # Mock database query to return chapters
        mock_result = Mock()
        mock_result.scalars.return_value = Mock()
        mock_result.scalars().all.return_value = sample_chapters  # Return actual chapters
        mock_db_session.execute.return_value = mock_result

        # Mock the vector search
        with patch.object(retriever, '_vector_search') as mock_vector_search:
            mock_vector_search.return_value = [
                {
                    'chapter_id': 3,
                    'chapter_number': 3,
                    'title': '神秘洞府',
                    'content_snippet': '洞府内留有一部修炼功法《太上忘情诀》',
                    'relevance_score': 0.92,
                    'metadata': {
                        'word_count': 520,
                        'characters': ['李云'],
                        'keywords': ['洞府', '功法', '太上忘情诀']
                    }
                },
                {
                    'chapter_id': 1,
                    'chapter_number': 1,
                    'title': '初入仙门',
                    'content_snippet': '意外发现一枚古朴的玉佩',
                    'relevance_score': 0.85,
                    'metadata': {
                        'word_count': 500,
                        'characters': ['李云', '太上长老'],
                        'keywords': ['玉佩', '传承', '青云宗']
                    }
                }
            ]

            results = await retriever.semantic_search(
                query="修炼功法 太上忘情诀",
                novel_id=1,
                top_k=2
            )

            assert len(results) == 2
            assert results[0]['chapter_number'] == 3
            assert '太上忘情诀' in results[0]['content_snippet']
            assert results[0]['relevance_score'] == 0.92
            mock_vector_search.assert_called_once()

    @pytest.mark.asyncio
    async def test_get_full_chapter_content(self, mock_db_session, mock_redis_client, sample_chapters):
        """Test retrieving full chapter content"""
        retriever = ChapterRetriever(mock_db_session, mock_redis_client)

        # Mock database query
        mock_result = Mock()
        mock_result.scalar_one_or_none.return_value = sample_chapters[0]
        mock_db_session.execute.return_value = mock_result

        content = await retriever.get_full_chapter(chapter_id=1)

        assert "李云" in content
        assert "玉佩" in content
        assert "修仙之路" in content
        assert len(content) > 50  # Content is about 86 chars

    @pytest.mark.asyncio
    async def test_get_character_info(self, mock_db_session, mock_redis_client, sample_chapters):
        """Test retrieving character information"""
        retriever = ChapterRetriever(mock_db_session, mock_redis_client)

        # Mock database query to return chapters
        mock_result = Mock()
        mock_result.scalars.return_value = Mock()
        mock_result.scalars().all.return_value = sample_chapters
        mock_db_session.execute.return_value = mock_result

        # Mock character extraction from chapters
        with patch.object(retriever, '_extract_character_info') as mock_extract:
            mock_extract.return_value = {
                'name': '李云',
                'age': 16,
                'cultivation_level': '炼气一层',
                'personality': ['坚毅', '果断'],
                'background': '山中采药少年',
                'key_events': [
                    {'chapter': 1, 'event': '获得传承玉佩'},
                    {'chapter': 3, 'event': '修炼太上忘情诀'}
                ],
                'relationships': [
                    {'character': '太上长老', 'type': '师徒', 'source_chapter': 1}
                ]
            }

            char_info = await retriever.get_character_info(
                novel_id=1,
                character_name='李云'
            )

            assert char_info['name'] == '李云'
            assert char_info['cultivation_level'] == '炼气一层'
            assert len(char_info['key_events']) == 2
            assert '获得传承玉佩' in str(char_info['key_events'])

    @pytest.mark.asyncio
    async def test_get_plot_points_by_keyword(self, mock_db_session, mock_redis_client, sample_chapters):
        """Test retrieving plot points by keyword"""
        retriever = ChapterRetriever(mock_db_session, mock_redis_client)

        # Mock database query to return chapters
        mock_result = Mock()
        mock_result.scalars.return_value = Mock()
        mock_result.scalars().all.return_value = sample_chapters
        mock_db_session.execute.return_value = mock_result

        plot_points = await retriever.get_plot_points(
            novel_id=1,
            keyword='功法'
        )

        assert len(plot_points) >= 1
        assert 'chapter_number' in plot_points[0]
        assert 'plot_point' in plot_points[0]

    @pytest.mark.asyncio
    async def test_embedding_generation(self, mock_db_session, mock_redis_client):
        """Test that text embeddings are generated correctly"""
        retriever = ChapterRetriever(mock_db_session, mock_redis_client)

        # Generate embedding
        embedding = await retriever._generate_embedding("测试文本")

        assert len(embedding) == 1536
        assert all(isinstance(x, float) for x in embedding)

    @pytest.mark.asyncio
    async def test_cache_behavior(self, mock_db_session, mock_redis_client):
        """Test that caching works correctly"""
        retriever = ChapterRetriever(mock_db_session, mock_redis_client)

        # Test cache hit - return JSON string
        mock_redis_client.get.return_value = b'"cached_content"'
        cached = await retriever._get_from_cache('test_key')
        assert cached == 'cached_content'

        # Test cache miss
        mock_redis_client.get.return_value = None
        cached = await retriever._get_from_cache('test_key')
        assert cached is None

    @pytest.mark.asyncio
    async def test_relevance_score_threshold(self, mock_db_session, mock_redis_client, sample_chapters):
        """Test that low-relevance results are filtered out"""
        retriever = ChapterRetriever(mock_db_session, mock_redis_client)

        # Mock database query to return chapters
        mock_result = Mock()
        mock_result.scalars.return_value = Mock()
        mock_result.scalars().all.return_value = sample_chapters
        mock_db_session.execute.return_value = mock_result

        with patch.object(retriever, '_vector_search') as mock_search:
            # Mix of high and low relevance results
            mock_search.return_value = [
                {'relevance_score': 0.85, 'chapter_id': 1, 'chapter_number': 1, 'title': 'Ch1', 'content_snippet': '...', 'metadata': {}},
                {'relevance_score': 0.45, 'chapter_id': 2, 'chapter_number': 2, 'title': 'Ch2', 'content_snippet': '...', 'metadata': {}},  # Should be filtered
                {'relevance_score': 0.72, 'chapter_id': 3, 'chapter_number': 3, 'title': 'Ch3', 'content_snippet': '...', 'metadata': {}},
                {'relevance_score': 0.30, 'chapter_id': 4, 'chapter_number': 4, 'title': 'Ch4', 'content_snippet': '...', 'metadata': {}},  # Should be filtered
            ]

            results = await retriever.semantic_search(
                query="test query",
                novel_id=1,
                min_relevance=0.5
            )

            assert len(results) == 2
            assert all(r['relevance_score'] >= 0.5 for r in results)


class TestChapterSnippet:
    """Test ChapterSnippet data structure"""

    def test_chapter_snippet_creation(self):
        """Test creating a chapter snippet"""
        snippet = ChapterSnippet(
            chapter_id=1,
            chapter_number=1,
            title="测试章节",
            content_snippet="这是一段测试内容...",
            relevance_score=0.92,
            metadata={'word_count': 500}
        )

        assert snippet.chapter_id == 1
        assert snippet.chapter_number == 1
        assert snippet.relevance_score == 0.92
        assert snippet.metadata['word_count'] == 500

    def test_chapter_snippet_to_dict(self):
        """Test converting snippet to dictionary"""
        snippet = ChapterSnippet(
            chapter_id=1,
            chapter_number=1,
            title="测试章节",
            content_snippet="这是一段测试内容...",
            relevance_score=0.92,
            metadata={'word_count': 500}
        )

        snippet_dict = snippet.to_dict()

        assert isinstance(snippet_dict, dict)
        assert snippet_dict['chapter_id'] == 1
        assert snippet_dict['relevance_score'] == 0.92
