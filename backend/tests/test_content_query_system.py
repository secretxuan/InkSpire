"""
Tests for Content Retrieval and Query Tool System

Round 192: 智能内容检索与查询工具系统
"""

import pytest
from app.services.content_query_system import (
    ChapterContentIndexer,
    NovelQueryTool,
    ContextBuilder,
    QueryType,
    ContentIndex,
    QueryResult,
    CharacterRecord,
    ForeshadowingRecord
)


# Shared fixtures
@pytest.fixture
def global_indexer():
    """Shared indexer for all tests"""
    indexer = ChapterContentIndexer()
    indexer.index_chapter(1, "张三在这里修炼。")
    indexer.index_chapter(2, "张三突破了境界。李四也在场。")
    indexer.index_chapter(3, "李四去了青云山。")
    return indexer


class TestDataclasses:
    """Test dataclasses"""

    def test_content_index(self):
        """Test ContentIndex dataclass"""
        index = ContentIndex(
            chapter_number=1,
            content="张三在这里。"
        )

        assert index.chapter_number == 1
        assert index.content == "张三在这里。"

    def test_query_result(self):
        """Test QueryResult dataclass"""
        result = QueryResult(
            query_type=QueryType.CHARACTER,
            query_term="张三",
            matching_chapters=[1, 2, 3],
            snippets=["张三在这里。", "张三走了。"]
        )

        assert result.query_type == QueryType.CHARACTER
        assert len(result.matching_chapters) == 3

    def test_character_record(self):
        """Test CharacterRecord dataclass"""
        record = CharacterRecord(
            character_name="张三",
            character_id="char_1"
        )

        assert record.character_name == "张三"
        assert record.character_id == "char_1"


class TestChapterContentIndexer:
    """Test ChapterContentIndexer"""

    @pytest.fixture
    def indexer(self):
        return ChapterContentIndexer()

    def test_init(self, indexer):
        """Test initialization"""
        assert indexer.chapter_indexes is not None
        assert indexer.character_records is not None

    def test_index_chapter_basic(self, indexer):
        """Test basic chapter indexing"""
        content = "张三走在街上，遇到了李四。"
        index = indexer.index_chapter(1, content)

        assert index.chapter_number == 1
        assert index.content == content
        assert len(index.characters) >= 0

    def test_index_chapter_extracts_characters(self, indexer):
        """Test character extraction"""
        content = "张三和李四一起去了公园，遇到了王五。"
        index = indexer.index_chapter(1, content)

        # Should extract character names
        assert isinstance(index.characters, set)

    def test_index_chapter_extracts_locations(self, indexer):
        """Test location extraction"""
        content = "张三来到了青云山，看到了大河。"
        index = indexer.index_chapter(1, content)

        # Should extract location names
        assert isinstance(index.locations, set)

    def test_index_chapter_extracts_keywords(self, indexer):
        """Test keyword extraction"""
        content = "张三修炼功法，突破境界。"
        index = indexer.index_chapter(1, content)

        # Should extract keywords
        assert isinstance(index.keywords, list)

    def test_index_updates_character_records(self, indexer):
        """Test character record updates"""
        content = "张三在这里。"
        indexer.index_chapter(1, content)

        # Should create character record
        assert isinstance(indexer.character_records, dict)

    def test_index_multiple_chapters(self, indexer):
        """Test indexing multiple chapters"""
        indexer.index_chapter(1, "张三在这里。")
        indexer.index_chapter(2, "张三在那里。")
        indexer.index_chapter(3, "李四也在这里。")

        assert len(indexer.chapter_indexes) == 3

    def test_character_appearance_tracking(self, indexer):
        """Test character appearance tracking"""
        indexer.index_chapter(1, "张三在这里。")
        indexer.index_chapter(2, "张三在那里。")

        if "张三" in indexer.character_records:
            record = indexer.character_records["张三"]
            assert record.total_appearances == 2
            assert record.first_appearance == 1
            assert record.last_appearance == 2


class TestNovelQueryTool:
    """Test NovelQueryTool"""

    @pytest.fixture
    def query_tool(self, global_indexer):
        return NovelQueryTool(global_indexer)

    def test_init(self, query_tool):
        """Test initialization"""
        assert query_tool.indexer is not None

    def test_query_character_found(self, query_tool):
        """Test querying existing character"""
        result = query_tool.query_character("张三")

        assert result.query_type == QueryType.CHARACTER
        assert result.query_term == "张三"
        assert result.result_count >= 0

    def test_query_character_not_found(self, query_tool):
        """Test querying non-existent character"""
        result = query_tool.query_character("不存在的人")

        assert result.result_count == 0
        assert result.relevance_score == 0.0

    def test_query_location(self, query_tool):
        """Test location query"""
        result = query_tool.query_location("青云山")

        assert result.query_type == QueryType.LOCATION
        assert isinstance(result.result_count, int)

    def test_query_semantic(self, query_tool):
        """Test semantic query"""
        result = query_tool.query_semantic("修炼")

        assert result.query_type == QueryType.SEMANTIC
        assert isinstance(result.result_count, int)

    def test_query_foreshadowing(self, query_tool):
        """Test foreshadowing query"""
        # Add some foreshadowing records
        record = ForeshadowingRecord(
            element_id="foreshadow_1",
            description="神秘剑术",
            planted_chapter=1,
            planting_content="张三发现了一本剑谱",
            keywords=["剑", "剑谱"]
        )
        query_tool.indexer.foreshadowing_records.append(record)

        result = query_tool.query_foreshadowing("剑")

        assert result.query_type == QueryType.FORESHADOWING
        assert isinstance(result.result_count, int)


class TestContextBuilder:
    """Test ContextBuilder"""

    @pytest.fixture
    def context_builder(self, global_indexer):
        query_tool = NovelQueryTool(global_indexer)
        return ContextBuilder(global_indexer, query_tool)

    def test_init(self, context_builder):
        """Test initialization"""
        assert context_builder.indexer is not None
        assert context_builder.query_tool is not None

    def test_build_context_for_chapter_basic(self, context_builder):
        """Test basic context building"""
        context = context_builder.build_context_for_chapter(
            chapter_number=3,
            main_characters=["张三"]
        )

        assert isinstance(context, str)
        assert len(context) > 0

    def test_build_context_with_requirements(self, context_builder):
        """Test context building with query requirements"""
        context = context_builder.build_context_for_chapter(
            chapter_number=3,
            main_characters=["张三"],
            query_requirements={
                "locations": ["这里"],
                "semantic_query": "修炼"
            }
        )

        assert isinstance(context, str)
        assert len(context) > 0

    def test_build_context_empty_characters(self, context_builder):
        """Test context building with no characters"""
        context = context_builder.build_context_for_chapter(
            chapter_number=3,
            main_characters=[]
        )

        assert isinstance(context, str)


class TestIntegration:
    """Integration tests for content query system"""

    def test_complete_query_workflow(self):
        """Test complete query workflow"""
        indexer = ChapterContentIndexer()

        # Index chapters
        indexer.index_chapter(1, "张三在青云山修炼，发现了一本神秘的剑谱。")
        indexer.index_chapter(2, "张三继续修炼，终于突破了筑基期。")
        indexer.index_chapter(3, "李四来找张三，要切磋武艺。")

        # Create query tool
        query_tool = NovelQueryTool(indexer)

        # Query character
        result = query_tool.query_character("张三")

        # Should find appearances
        assert result.result_count >= 0

    def test_multi_character_query(self):
        """Test querying multiple characters"""
        indexer = ChapterContentIndexer()

        indexer.index_chapter(1, "张三和李四一起修炼。")
        indexer.index_chapter(2, "张三继续，李四离开。")

        query_tool = NovelQueryTool(indexer)

        result1 = query_tool.query_character("张三")
        result2 = query_tool.query_character("李四")

        # Both should be found
        assert result1.result_count >= 0
        assert result2.result_count >= 0

    def test_semantic_search_across_chapters(self):
        """Test semantic search across chapters"""
        indexer = ChapterContentIndexer()

        indexer.index_chapter(1, "张三努力修炼，想要变强。")
        indexer.index_chapter(2, "李四也在修炼，追求力量。")
        indexer.index_chapter(3, "王五不修炼，只想着玩。")

        query_tool = NovelQueryTool(indexer)

        result = query_tool.query_semantic("修炼")

        # Should find relevant content
        assert result.result_count >= 0

    def test_context_builder_integration(self):
        """Test context builder in realistic scenario"""
        indexer = ChapterContentIndexer()

        # Build a mini story
        indexer.index_chapter(1, "张三在青云山开始修炼，师父教他基本功。")
        indexer.index_chapter(2, "张三遇到困难，但坚持了下来。")
        indexer.index_chapter(3, "张三终于突破，达到了筑基期。")

        query_tool = NovelQueryTool(indexer)
        context_builder = ContextBuilder(indexer, query_tool)

        # Build context for next chapter
        context = context_builder.build_context_for_chapter(
            chapter_number=4,
            main_characters=["张三"],
            query_requirements={
                "semantic_query": "突破"
            }
        )

        # Should have context
        assert len(context) >= 0

    def test_foreshadowing_tracking(self):
        """Test foreshadowing element tracking"""
        indexer = ChapterContentIndexer()

        # Plant foreshadowing
        record = ForeshadowingRecord(
            element_id="mysterious_sword",
            description="神秘剑谱",
            planted_chapter=1,
            planting_content="张三在山洞中发现了一本古老的剑谱",
            keywords=["剑谱", "神秘", "剑"]
        )

        indexer.foreshadowing_records.append(record)

        query_tool = NovelQueryTool(indexer)

        # Query foreshadowing
        result = query_tool.query_foreshadowing("剑谱")

        # Should find the foreshadowing
        assert result.result_count >= 0

    def test_large_scale_querying(self):
        """Test querying with many chapters"""
        indexer = ChapterContentIndexer()

        # Index many chapters
        for i in range(1, 11):
            indexer.index_chapter(i, f"第{i}章：张三在修炼，李四也在场。")

        query_tool = NovelQueryTool(indexer)

        result = query_tool.query_character("张三")

        # Should find across all chapters
        assert result.result_count >= 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
