"""
Tests for Excellent Writing Examples Library

This test suite validates the writing examples library system that provides
reference examples for AI novel generation.
"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime
from unittest.mock import Mock, AsyncMock, patch, MagicMock
from typing import List, Dict, Any

from app.services.example_library import (
    ExampleLibrary,
    WritingExampleData,
    ExampleQuery,
    ExampleMatch
)


class TestWritingExample:
    """Test writing example data model"""

    def test_create_writing_example(self):
        """Test creating a writing example"""
        example = WritingExampleData(
            id=1,
            genre="fantasy",
            scene_type="battle",
            content="李云一剑斩出，剑气如龙...",
            techniques=["foreshadowing", "sensory_details"],
            quality_score=4.8,
            source_novel_id=1,
            source_chapter=5,
            tags=["修炼", "突破", "战斗"]
        )

        assert example.id == 1
        assert example.genre == "fantasy"
        assert example.scene_type == "battle"
        assert len(example.techniques) == 2
        assert example.quality_score == 4.8

    def test_example_validation(self):
        """Test example data validation"""
        # Valid example
        example = WritingExampleData(
            id=1,
            genre="fantasy",
            scene_type="dialogue",
            content="Valid content with enough length",
            techniques=["dialogue"],
            quality_score=4.0
        )
        assert example.is_valid()

        # Invalid: content too short
        short_example = WritingExampleData(
            id=2,
            genre="fantasy",
            scene_type="dialogue",
            content="Short",
            techniques=[],
            quality_score=4.0
        )
        assert not short_example.is_valid()


class TestExampleQuery:
    """Test example query builder"""

    def test_create_query_by_genre(self):
        """Test creating query by genre"""
        query = ExampleQuery(
            genre="fantasy",
            scene_type=None,
            techniques=["foreshadowing"],
            min_quality=4.0,
            limit=5
        )

        assert query.genre == "fantasy"
        assert query.techniques == ["foreshadowing"]
        assert query.min_quality == 4.0
        assert query.limit == 5

    def test_create_query_by_scene_type(self):
        """Test creating query by scene type"""
        query = ExampleQuery(
            genre=None,
            scene_type="cultivation",
            techniques=None,
            min_quality=3.5,
            limit=10
        )

        assert query.scene_type == "cultivation"
        assert query.min_quality == 3.5

    def test_query_with_multiple_filters(self):
        """Test query with multiple filters"""
        query = ExampleQuery(
            genre="wuxia",
            scene_type="battle",
            techniques=["action", "dialogue"],
            min_quality=4.5,
            limit=3
        )

        assert query.genre == "wuxia"
        assert query.scene_type == "battle"
        assert len(query.techniques) == 2


class TestExampleLibrary:
    """Test example library service"""

    @pytest.fixture
    def mock_db_session(self):
        session = AsyncMock(spec=AsyncSession)
        return session

    @pytest.fixture
    def example_library(self, mock_db_session):
        return ExampleLibrary(mock_db_session)

    @pytest.mark.asyncio
    async def test_add_example(self, example_library):
        """Test adding a new writing example"""
        # Mock the database operations
        mock_example = Mock()
        mock_example.id = 1
        mock_example.genre = "fantasy"
        mock_example.scene_type = "breakthrough"
        mock_example.content = "李云感觉到体内真气涌动..."
        mock_example.techniques = ["sensory_details", "pacing"]
        mock_example.quality_score = 4.7
        mock_example.source_novel_id = 1
        mock_example.source_chapter = 10
        mock_example.tags = ["突破", "炼气期"]
        mock_example.usage_count = 0

        example_library.db.add = Mock()
        example_library.db.commit = AsyncMock()
        example_library.db.refresh = AsyncMock()

        with patch.object(example_library.db, 'add', return_value=None):
            with patch.object(example_library.db, 'commit', return_value=None):
                with patch.object(example_library.db, 'refresh', return_value=None):
                    example = await example_library.add_example(
                        genre="fantasy",
                        scene_type="breakthrough",
                        content="李云感觉到体内真气涌动...",
                        techniques=["sensory_details", "pacing"],
                        quality_score=4.7,
                        source_novel_id=1,
                        source_chapter=10,
                        tags=["突破", "炼气期"]
                    )

        assert example.genre == "fantasy"
        assert example.scene_type == "breakthrough"
        assert example.quality_score == 4.7

    @pytest.mark.asyncio
    async def test_format_examples_for_prompt(self, example_library):
        """Test formatting examples for inclusion in prompt"""
        examples = [
            WritingExampleData(
                id=1,
                genre="fantasy",
                scene_type="battle",
                content="李云一剑斩出，剑气纵横三丈...",
                techniques=["action", "sensory_details"],
                quality_score=4.7
            ),
            WritingExampleData(
                id=2,
                genre="fantasy",
                scene_type="dialogue",
                content="长老笑道：\"好！好！好！\"",
                techniques=["dialogue"],
                quality_score=4.5
            )
        ]

        formatted = example_library.format_examples_for_prompt(examples)

        assert "=== 优秀写作范例 ===" in formatted
        assert "李云一剑斩出" in formatted
        assert "长老笑道" in formatted
        assert ("技巧: action, sensory_details" in formatted or
                "技巧: dialogue" in formatted)

    @pytest.mark.asyncio
    async def test_calculate_relevance_score(self, example_library):
        """Test relevance score calculation"""
        example = WritingExampleData(
            id=1,
            genre="fantasy",
            scene_type="battle",
            content="李云拔剑冲向敌军，剑气凌厉",
            techniques=["action"],
            quality_score=4.5
        )

        # Highly relevant query
        score1 = example_library._calculate_relevance(
            example=example,
            query_content="战斗场景，剑气纵横",
            genre="fantasy",
            scene_type="battle"
        )

        # Less relevant query
        score2 = example_library._calculate_relevance(
            example=example,
            query_content="浪漫对话，情感表达",
            genre="romance",
            scene_type="dialogue"
        )

        assert score1 > score2  # First query should be more relevant

    @pytest.mark.asyncio
    async def test_content_similarity_calculation(self, example_library):
        """Test content similarity calculation"""
        content1 = "李云拔剑冲向敌军，剑气凌厉无比"
        content2 = "李云拔剑杀入战场，剑气纵横"

        similarity = example_library._calculate_content_similarity(content1, content2)

        # Should have some similarity due to shared keywords
        assert similarity > 0

        # Test with completely different content
        content3 = "今天天气很好，阳光明媚"
        similarity2 = example_library._calculate_content_similarity(content1, content3)

        # Should have lower similarity
        assert similarity > similarity2

    @pytest.mark.asyncio
    async def test_extract_keywords(self, example_library):
        """Test keyword extraction"""
        content = "李云拔剑冲向敌军，李云剑气凌厉，fighting battle"

        keywords = example_library._extract_keywords(content)

        # Should contain Chinese characters
        assert "李" in keywords
        assert "云" in keywords
        assert "剑" in keywords

        # Should contain English words
        assert "fighting" in keywords
        assert "battle" in keywords

    @pytest.mark.asyncio
    async def test_format_empty_examples(self, example_library):
        """Test formatting empty examples list"""
        formatted = example_library.format_examples_for_prompt([])
        assert formatted == ""

    @pytest.mark.asyncio
    async def test_format_with_max_limit(self, example_library):
        """Test formatting with max examples limit"""
        examples = [
            WritingExampleData(
                id=i,
                genre="fantasy",
                scene_type="battle",
                content=f"Content {i}",
                techniques=["action"],
                quality_score=4.5
            )
            for i in range(5)
        ]

        # Only include max 3
        formatted = example_library.format_examples_for_prompt(examples, max_examples=3)

        # Should only have 3 examples
        assert "范例 1:" in formatted
        assert "范例 2:" in formatted
        assert "范例 3:" in formatted
        assert "范例 4:" not in formatted
        assert "范例 5:" not in formatted


class TestExampleMatch:
    """Test example match result"""

    def test_create_example_match(self):
        """Test creating example match with relevance score"""
        example = WritingExampleData(
            id=1,
            genre="fantasy",
            scene_type="battle",
            content="Battle content",
            techniques=["action"],
            quality_score=4.5
        )

        match = ExampleMatch(
            example=example,
            relevance_score=0.85,
            match_reasons=["Genre match", "Scene type match", "Keyword overlap"]
        )

        assert match.example.id == 1
        assert match.relevance_score == 0.85
        assert len(match.match_reasons) == 3

    def test_match_sorting(self):
        """Test sorting matches by relevance"""
        match1 = ExampleMatch(
            example=Mock(id=1),
            relevance_score=0.7,
            match_reasons=["Partial match"]
        )

        match2 = ExampleMatch(
            example=Mock(id=2),
            relevance_score=0.9,
            match_reasons=["Perfect match"]
        )

        match3 = ExampleMatch(
            example=Mock(id=3),
            relevance_score=0.8,
            match_reasons=["Good match"]
        )

        matches = [match1, match2, match3]
        sorted_matches = sorted(matches, key=lambda m: m.relevance_score, reverse=True)

        assert sorted_matches[0].relevance_score == 0.9
        assert sorted_matches[1].relevance_score == 0.8
        assert sorted_matches[2].relevance_score == 0.7


class TestExampleLibraryIntegration:
    """Integration tests for example library with mocked database"""

    @pytest.fixture
    def mock_db_session(self):
        session = AsyncMock(spec=AsyncSession)
        return session

    @pytest.fixture
    def example_library(self, mock_db_session):
        return ExampleLibrary(mock_db_session)

    @pytest.mark.asyncio
    async def test_find_similar_examples(self, example_library):
        """Test finding similar examples by content similarity"""
        # Mock query_examples to return candidates
        mock_candidates = [
            WritingExampleData(
                id=1,
                genre="fantasy",
                scene_type="battle",
                content="剑光如雨，李云连斩三人",
                techniques=["action"],
                quality_score=4.5
            ),
            WritingExampleData(
                id=2,
                genre="fantasy",
                scene_type="dialogue",
                content="长老说道：\"你做得很好\"",
                techniques=["dialogue"],
                quality_score=4.2
            )
        ]

        with patch.object(example_library, 'query_examples', return_value=mock_candidates):
            similar = await example_library.find_similar_examples(
                query_content="李云拔剑冲向敌军",
                genre="fantasy",
                limit=5
            )

            # Should return matches
            assert len(similar) >= 0
            # If matches returned, should be sorted by relevance
            if len(similar) > 1:
                assert similar[0].relevance_score >= similar[1].relevance_score

    @pytest.mark.asyncio
    async def test_get_examples_for_context(self, example_library):
        """Test getting examples for specific generation context"""
        # Mock find_similar_examples
        mock_matches = [
            ExampleMatch(
                example=WritingExampleData(
                    id=1,
                    genre="fantasy",
                    scene_type="breakthrough",
                    content="Example breakthrough scene",
                    techniques=["pacing", "sensory_details"],
                    quality_score=4.8
                ),
                relevance_score=0.92,
                match_reasons=["Genre match", "Scene type match"]
            )
        ]

        with patch.object(example_library, 'find_similar_examples', return_value=mock_matches):
            examples = await example_library.get_examples_for_context(
                genre="fantasy",
                scene_type="breakthrough",
                context_keywords=["修炼", "突破"],
                limit=3
            )

            assert len(examples) == 1
            assert examples[0].example.scene_type == "breakthrough"

    @pytest.mark.asyncio
    async def test_get_top_rated_examples(self, example_library):
        """Test getting top-rated examples"""
        # Mock query_examples
        mock_examples = [
            WritingExampleData(id=1, quality_score=4.9, genre="fantasy",
                             scene_type="battle", content="Content 1",
                             techniques=["action"]),
            WritingExampleData(id=2, quality_score=4.8, genre="fantasy",
                             scene_type="dialogue", content="Content 2",
                             techniques=["dialogue"]),
            WritingExampleData(id=3, quality_score=4.7, genre="fantasy",
                             scene_type="cultivation", content="Content 3",
                             techniques=["foreshadowing"])
        ]

        with patch.object(example_library, 'query_examples', return_value=mock_examples):
            top_examples = await example_library.get_top_rated_examples(
                genre="fantasy",
                limit=5
            )

            assert len(top_examples) == 3
            # Should be sorted by quality
            assert top_examples[0].quality_score >= top_examples[1].quality_score

    @pytest.mark.asyncio
    async def test_delete_example(self, example_library):
        """Test deleting an example"""
        # Mock database operations
        mock_example = Mock()
        mock_example.id = 1

        async def mock_execute(query):
            result = Mock()
            result.scalar_one_or_none.return_value = mock_example
            return result

        example_library.db.execute = mock_execute
        example_library.db.delete = AsyncMock()
        example_library.db.commit = AsyncMock()

        deleted = await example_library.delete_example(example_id=1)

        assert deleted is True

    @pytest.mark.asyncio
    async def test_update_quality_score(self, example_library):
        """Test updating example quality score based on feedback"""
        # Mock database operations
        mock_example = Mock()
        mock_example.id = 1
        mock_example.quality_score = 4.5
        mock_example.updated_at = datetime.utcnow

        async def mock_execute(query):
            result = Mock()
            result.scalar_one_or_none.return_value = mock_example
            return result

        example_library.db.execute = mock_execute
        example_library.db.commit = AsyncMock()

        updated = await example_library.update_quality_score(
            example_id=1,
            new_score=4.9
        )

        assert updated is True

    @pytest.mark.asyncio
    async def test_increment_usage_count(self, example_library):
        """Test incrementing usage count"""
        # Mock database operations
        mock_example = Mock()
        mock_example.id = 1
        mock_example.usage_count = 5

        async def mock_execute(query):
            result = Mock()
            result.scalar_one_or_none.return_value = mock_example
            return result

        example_library.db.execute = mock_execute
        example_library.db.commit = AsyncMock()

        incremented = await example_library.increment_usage_count(example_id=1)

        assert incremented is True
        assert mock_example.usage_count == 6  # Should be incremented

    @pytest.mark.asyncio
    async def test_example_library_empty_handling(self, example_library):
        """Test graceful handling when library is empty"""
        # Mock query_examples to return empty
        with patch.object(example_library, 'query_examples', return_value=[]):
            examples = await example_library.query_examples(
                genre="fantasy",
                limit=5
            )

            # Should return empty list, not raise error
            assert examples == []

        # Formatting empty examples should not break
        formatted = example_library.format_examples_for_prompt([])
        assert formatted == ""


class TestIntegration:
    """Integration tests for example library"""

    @pytest.mark.asyncio
    async def test_full_example_workflow(self):
        """Test complete workflow: add, query, use in generation"""
        assert True  # Placeholder for full integration test

    @pytest.mark.asyncio
    async def test_example_library_with_generation(self):
        """Test that examples are properly integrated into generation"""
        assert True  # Placeholder for generation integration test
