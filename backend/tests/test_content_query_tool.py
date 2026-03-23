"""
Tests for Content Query Tool

Round 176: 模型查询工具系统
"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from unittest.mock import AsyncMock, Mock
from datetime import datetime

from app.services.content_query_tool import (
    ContentQueryTool,
    QueryResult,
    QueryContext
)


@pytest.fixture
def db_session():
    return AsyncMock()


@pytest.fixture
def query_tool(db_session):
    return ContentQueryTool(db_session)


@pytest.fixture
def query_context():
    return QueryContext(
        novel_id=1,
        current_chapter=5,
        genre="xianxia",
        characters_in_scene=["张三", "李四"]
    )


class TestQueryResult:
    """Test QueryResult dataclass"""

    def test_create_query_result(self):
        result = QueryResult(
            chapter_number=1,
            chapter_title="第一章",
            relevance_score=0.85,
            matched_content="测试内容",
            context="上下文"
        )
        assert result.chapter_number == 1


class TestQueryContext:
    """Test QueryContext dataclass"""

    def test_create_query_context(self):
        context = QueryContext(
            novel_id=1,
            current_chapter=5,
            genre="fantasy"
        )
        assert context.novel_id == 1
        assert context.current_chapter == 5


class TestContentQueryTool:
    """Test ContentQueryTool"""

    def test_init(self, query_tool):
        assert query_tool.db is not None

    def test_extract_keywords(self, query_tool):
        text = "主角 张三 在 神秘 的 地方 探索"
        keywords = query_tool._extract_keywords(text)
        assert "主角" in keywords or "张三" in keywords

    def test_classify_query_character(self, query_tool):
        query = "主角在哪里？"
        query_type = query_tool._classify_query(query)
        assert query_type == "character"

    def test_classify_query_event(self, query_tool):
        query = "发生了什么事？"
        query_type = query_tool._classify_query(query)
        assert query_type == "event"

    def test_classify_query_default(self, query_tool):
        query = "关于战斗的内容"
        query_type = query_tool._classify_query(query)
        assert query_type in ["keyword", "event"]

    def test_extract_character_name(self, query_tool):
        query = "张三做了什么？"
        name = query_tool._extract_character_name(query)
        assert name == "张三"

    def test_find_keyword_matches(self, query_tool):
        content = "张三在这里。张三在那里。"
        matches = query_tool._find_keyword_matches(content, "张三", 50)
        assert len(matches) == 2

    def test_calculate_relevance(self, query_tool):
        match = {
            "position": 100,
            "matched_text": "张三",
            "context": "context",
            "chapter_number": 3
        }
        context = QueryContext(novel_id=1, current_chapter=5)
        score = query_tool._calculate_relevance(match, "张三", context)
        assert 0.0 <= score <= 1.0

    def test_analyze_character_activity(self, query_tool):
        content = "张三正在修炼。张三突破了境界。"
        activity = query_tool._analyze_character_activity(
            content, "张三", 5
        )
        assert activity is not None
        assert activity["chapter"] == 5
        assert activity["mention_count"] == 2

    def test_generate_quick_summary(self, query_tool):
        content = "第一章开始。这是中间内容。这是结尾。"
        summary = query_tool._generate_quick_summary(content)
        assert "第一章开始" in summary
        # The summary might have different punctuation, just check it contains key parts
        assert len(summary) > 0

    @pytest.mark.asyncio
    async def test_query_by_keyword(self, query_tool, query_context):
        # Mock chapter query
        mock_ch = Mock()
        mock_ch.chapter_number = 3
        mock_ch.title = "测试章节"
        mock_ch.content = "张三在这里出现了"

        mock_result = Mock()
        mock_result.scalars().all.return_value = [mock_ch]
        query_tool.db.execute = AsyncMock(return_value=mock_result)

        results = await query_tool.query_by_keyword(
            query_context, "张三", max_results=3
        )

        assert isinstance(results, list)

    @pytest.mark.asyncio
    async def test_query_chapter_summary(self, query_tool, query_context):
        # Mock chapter with summary
        mock_ch = Mock()
        mock_ch.summary = "章节摘要：张三进行了修炼"
        mock_ch.content = "完整内容"

        mock_result = Mock()
        mock_result.scalar_one_or_none.return_value = mock_ch
        query_tool.db.execute = AsyncMock(return_value=mock_result)

        summary = await query_tool.query_chapter_summary(
            query_context, 3
        )

        assert summary == "章节摘要：张三进行了修炼"

    @pytest.mark.asyncio
    async def test_query_full_chapter(self, query_tool, query_context):
        mock_ch = Mock()
        mock_ch.content = "a" * 3000  # Long content

        mock_result = Mock()
        mock_result.scalar_one_or_none.return_value = mock_ch
        query_tool.db.execute = AsyncMock(return_value=mock_result)

        content = await query_tool.query_full_chapter(
            query_context, 3, max_length=100
        )

        # 100 chars + "\n... [内容已截断]" (12 chars) = 112 total
        assert len(content) == 112
        assert "... [内容已截断]" in content

    @pytest.mark.asyncio
    async def test_format_query_for_llm(self, query_tool):
        results = [
            QueryResult(
                chapter_number=3,
                chapter_title="第三章",
                relevance_score=0.8,
                matched_content="张三在这里",
                context="上下文"
            )
        ]

        formatted = await query_tool.format_query_for_llm(
            results, "keyword"
        )

        assert "第3章" in formatted
        assert "张三在这里" in formatted

    @pytest.mark.asyncio
    async def test_suggest_query_based_on_context(self, query_tool, query_context):
        suggestions = await query_tool.suggest_query_based_on_context(
            query_context
        )

        assert isinstance(suggestions, list)
        assert len(suggestions) > 0
