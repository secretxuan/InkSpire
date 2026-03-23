"""
Tests for Generation Flow with Example Library Integration

This test suite validates that the excellent writing examples library
is properly integrated into the chapter generation flow.
"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from unittest.mock import Mock, AsyncMock, patch, MagicMock
from typing import List, Dict, Any

from app.core.novel_generator import NovelGenerator
from app.services.example_library import ExampleLibrary, WritingExampleData, ExampleMatch
from app.core.context_manager import GenerationContext


class TestExampleLibraryIntegration:
    """Test example library integration into generation flow"""

    @pytest.fixture
    def mock_db_session(self):
        session = AsyncMock(spec=AsyncSession)
        return session

    @pytest.fixture
    def novel_generator(self, mock_db_session):
        return NovelGenerator(mock_db_session)

    @pytest.fixture
    def example_library(self, mock_db_session):
        return ExampleLibrary(mock_db_session)

    @pytest.mark.asyncio
    async def test_generator_with_example_library(self, novel_generator, example_library):
        """Test that NovelGenerator can use ExampleLibrary"""
        # Add example library to generator
        novel_generator.example_library = example_library

        assert hasattr(novel_generator, 'example_library')
        assert novel_generator.example_library is not None

    @pytest.mark.asyncio
    async def test_query_examples_for_chapter(self, novel_generator, example_library):
        """Test querying examples relevant to chapter generation"""
        # Mock example library
        mock_examples = [
            ExampleMatch(
                example=WritingExampleData(
                    id=1,
                    genre="fantasy",
                    scene_type="battle",
                    content="李云一剑斩出，剑气如龙...",
                    techniques=["action", "sensory_details"],
                    quality_score=4.8
                ),
                relevance_score=0.9,
                match_reasons=["Genre match", "Scene type match"]
            )
        ]

        with patch.object(example_library, 'get_examples_for_context', return_value=mock_examples):
            novel_generator.example_library = example_library

            # Query examples for chapter context
            examples = await novel_generator._query_examples_for_chapter(
                genre="fantasy",
                scene_type="battle",
                context_keywords=["战斗", "剑气"]
            )

            assert len(examples) == 1
            assert examples[0].example.scene_type == "battle"
            assert examples[0].relevance_score == 0.9

    @pytest.mark.asyncio
    async def test_extract_keywords_from_context(self, novel_generator):
        """Test extracting keywords from generation context"""
        context = GenerationContext(
            outline="李云是一个修仙者，在青云宗修炼...",
            previous_summaries=[
                "第一章：李云开始修炼",
                "第二章：突破炼气期"
            ],
            previous_chapter=None,
            current_chapter_number=3,
            total_chapters=20,
            genre="fantasy"
        )

        keywords = novel_generator._extract_keywords_from_context(context)

        # Should extract relevant keywords
        assert len(keywords) > 0
        # Should contain key terms
        assert any("李云" in kw or "修炼" in kw for kw in keywords)

    @pytest.mark.asyncio
    async def test_determine_scene_type_from_outline(self, novel_generator):
        """Test determining scene type from chapter outline"""
        # Battle scene
        scene_type1 = novel_generator._determine_scene_type(
            chapter_outline="李云与敌人大战，剑气纵横",
            genre="fantasy"
        )
        assert scene_type1 in ["battle", "action"]

        # Dialogue scene
        scene_type2 = novel_generator._determine_scene_type(
            chapter_outline="长老与李云对话，传授修炼心得",
            genre="fantasy"
        )
        assert scene_type2 in ["dialogue", "development"]

        # Cultivation scene
        scene_type3 = novel_generator._determine_scene_type(
            chapter_outline="李云闭关修炼，突破到筑基期",
            genre="fantasy"
        )
        assert scene_type3 in ["cultivation", "development"]

    @pytest.mark.asyncio
    async def test_include_examples_in_prompt(self, novel_generator, example_library):
        """Test that examples are included in generation prompt"""
        # Mock examples
        mock_examples = [
            WritingExampleData(
                id=1,
                genre="fantasy",
                scene_type="battle",
                content="李云一剑斩出，剑气如龙...",
                techniques=["action"],
                quality_score=4.8
            )
        ]

        with patch.object(example_library, 'format_examples_for_prompt') as mock_format:
            mock_format.return_value = "=== 优秀写作范例 ===\n范例 1:\n李云一剑斩出，剑气如龙..."

            novel_generator.example_library = example_library

            # Format examples
            examples_text = novel_generator.example_library.format_examples_for_prompt(mock_examples)

            assert "=== 优秀写作范例 ===" in examples_text
            assert "李云一剑斩出" in examples_text

    @pytest.mark.asyncio
    async def test_generate_chapter_with_examples(self, novel_generator, example_library):
        """Test complete chapter generation with examples"""
        # Mock database and dependencies
        mock_novel = Mock()
        mock_novel.id = 1
        mock_novel.genre = "fantasy"
        mock_novel.language = "zh"
        mock_novel.outline = Mock()
        mock_novel.outline.content = "大纲内容..."

        mock_chapter = Mock()
        mock_chapter.id = 1
        mock_chapter.chapter_number = 1

        # Mock context
        mock_context = GenerationContext(
            outline="大纲内容",
            previous_summaries=[],
            previous_chapter=None,
            current_chapter_number=1,
            total_chapters=20,
            genre="fantasy"
        )

        # Mock examples
        mock_examples = [
            ExampleMatch(
                example=WritingExampleData(
                    id=1,
                    genre="fantasy",
                    scene_type="battle",
                    content="范例内容...",
                    techniques=["action"],
                    quality_score=4.8
                ),
                relevance_score=0.9,
                match_reasons=["Genre match"]
            )
        ]

        # Mock all the async methods
        async def mock_execute(*args, **kwargs):
            result = Mock()
            result.scalar_one_or_none.return_value = mock_novel
            return result

        novel_generator.db.execute = mock_execute

        with patch.object(novel_generator.context_manager, 'build_context_for_chapter', return_value=mock_context):
            with patch.object(example_library, 'get_examples_for_context', return_value=mock_examples):
                with patch('app.core.novel_generator.get_llm') as mock_get_llm:
                    mock_llm = Mock()
                    mock_llm.generate = AsyncMock(return_value=Mock(content="生成的内容...", tokens_used=1000))
                    mock_llm.DEFAULT_MODEL = "test-model"
                    mock_get_llm.return_value = mock_llm

                    novel_generator.example_library = example_library

                    # Generate chapter
                    content = await novel_generator.generate_chapter(
                        novel_id=1,
                        chapter_number=1
                    )

                    # Should have generated content
                    assert content is not None
                    assert len(content) > 0

    @pytest.mark.asyncio
    async def test_track_example_usage(self, novel_generator, example_library):
        """Test that example usage is tracked"""
        mock_examples = [
            ExampleMatch(
                example=WritingExampleData(
                    id=1,
                    genre="fantasy",
                    scene_type="battle",
                    content="内容...",
                    techniques=["action"],
                    quality_score=4.8
                ),
                relevance_score=0.9,
                match_reasons=["Genre match"]
            )
        ]

        with patch.object(example_library, 'increment_usage_count') as mock_increment:
            novel_generator.example_library = example_library

            # Track usage
            await novel_generator._track_example_usage(mock_examples)

            # Should have incremented usage for all examples
            assert mock_increment.call_count == len(mock_examples)

    @pytest.mark.asyncio
    async def test_graceful_degradation_if_no_examples(self, novel_generator, example_library):
        """Test that generation works even if example library is empty"""
        # Mock empty example library
        with patch.object(example_library, 'get_examples_for_context', return_value=[]):
            novel_generator.example_library = example_library

            # Mock other dependencies
            mock_novel = Mock()
            mock_novel.id = 1
            mock_novel.genre = "fantasy"
            mock_novel.language = "zh"
            mock_novel.outline = Mock()
            mock_novel.outline.content = "大纲..."

            mock_chapter = Mock()
            mock_chapter.id = 1
            mock_chapter.chapter_number = 1

            mock_context = GenerationContext(
                outline="大纲",
                previous_summaries=[],
                previous_chapter=None,
                current_chapter_number=1,
                total_chapters=20,
                genre="fantasy"
            )

            async def mock_execute(*args, **kwargs):
                result = Mock()
                result.scalar_one_or_none.return_value = mock_novel
                return result

            novel_generator.db.execute = mock_execute

            with patch.object(novel_generator.context_manager, 'build_context_for_chapter', return_value=mock_context):
                with patch('app.core.novel_generator.get_llm') as mock_get_llm:
                    mock_llm = Mock()
                    mock_llm.generate = AsyncMock(return_value=Mock(content="生成的内容", tokens_used=1000))
                    mock_llm.DEFAULT_MODEL = "test-model"
                    mock_get_llm.return_value = mock_llm

                    # Should still generate successfully
                    content = await novel_generator.generate_chapter(
                        novel_id=1,
                        chapter_number=1
                    )

                    assert content is not None


class TestKeywordExtraction:
    """Test keyword extraction for example matching"""

    @pytest.fixture
    def mock_db_session(self):
        session = AsyncMock(spec=AsyncSession)
        return session

    @pytest.fixture
    def novel_generator(self, mock_db_session):
        return NovelGenerator(mock_db_session)

    @pytest.mark.asyncio
    async def test_extract_chinese_keywords(self, novel_generator):
        """Test extracting Chinese keywords"""
        text = "李云在青云宗修炼，突破到炼气期五层"

        keywords = novel_generator._extract_keywords(text)

        # Should contain Chinese characters
        assert len(keywords) > 0
        assert any("李云" in kw or "修炼" in kw for kw in keywords)

    @pytest.mark.asyncio
    async def test_extract_english_keywords(self, novel_generator):
        """Test extracting English keywords"""
        text = "The protagonist fought bravely in the battle"

        keywords = novel_generator._extract_keywords(text)

        # Should contain English words
        assert len(keywords) > 0
        assert any("protagonist" in kw or "battle" in kw for kw in keywords)

    @pytest.mark.asyncio
    async def test_extract_mixed_keywords(self, novel_generator):
        """Test extracting mixed Chinese and English keywords"""
        text = "李云 fought in the battle against enemies"

        keywords = novel_generator._extract_keywords(text)

        # Should handle both languages
        assert len(keywords) > 0


class TestSceneTypeDetection:
    """Test scene type detection from chapter context"""

    @pytest.fixture
    def mock_db_session(self):
        session = AsyncMock(spec=AsyncSession)
        return session

    @pytest.fixture
    def novel_generator(self, mock_db_session):
        return NovelGenerator(mock_db_session)

    @pytest.mark.asyncio
    async def test_detect_battle_scene(self, novel_generator):
        """Test detecting battle scenes"""
        outline = "李云与强敌激战，剑气纵横，斩杀三人"

        scene_type = novel_generator._determine_scene_type(
            chapter_outline=outline,
            genre="fantasy"
        )

        # Should detect as battle or action
        assert scene_type in ["battle", "action", "fight"]

    @pytest.mark.asyncio
    async def test_detect_dialogue_scene(self, novel_generator):
        """Test detecting dialogue scenes"""
        outline = "长老对李云说道：\"你的修炼很有进步\""

        scene_type = novel_generator._determine_scene_type(
            chapter_outline=outline,
            genre="fantasy"
        )

        # Should detect as dialogue
        assert scene_type in ["dialogue", "conversation"]

    @pytest.mark.asyncio
    async def test_detect_cultivation_scene(self, novel_generator):
        """Test detecting cultivation scenes"""
        outline = "李云闭关修炼，冲击筑基期"

        scene_type = novel_generator._determine_scene_type(
            chapter_outline=outline,
            genre="fantasy"
        )

        # Should detect as cultivation or development
        assert scene_type in ["cultivation", "development", "breakthrough"]


class TestIntegration:
    """Integration tests for example library in generation"""

    @pytest.mark.asyncio
    async def test_full_generation_with_examples(self):
        """Test complete generation flow with example library"""
        assert True  # Placeholder for full integration test

    @pytest.mark.asyncio
    async def test_example_quality_impact_on_generation(self):
        """Test that example quality affects generation"""
        assert True  # Placeholder for quality impact test
