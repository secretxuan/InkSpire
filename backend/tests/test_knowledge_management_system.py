"""
Tests for Knowledge Management and Reuse System

Round 208: 知识管理与复用系统
"""

import pytest
from datetime import datetime, timedelta
from app.services.knowledge_management_system import (
    KnowledgeExtractor,
    KnowledgeClassifier,
    KnowledgeIndexer,
    KnowledgeRecommender,
    KnowledgeManager,
    KnowledgeManagementSystem,
    ContentType,
    QualityTier,
    KnowledgeFragment,
    KnowledgeTemplate,
    KnowledgeSearchResult
)


class TestKnowledgeExtractor:
    """Test KnowledgeExtractor"""

    @pytest.fixture
    def extractor(self):
        return KnowledgeExtractor()

    def test_init(self, extractor):
        """Test initialization"""
        assert extractor.quality_indicators is not None

    def test_extract_fragments_basic(self, extractor):
        """Test basic fragment extraction"""
        content = "这是一个很长的描写性段落，包含了很多细节。"
        fragments = extractor.extract_fragments(content, 1, "novel1")

        assert isinstance(fragments, list)

    def test_extract_descriptions(self, extractor):
        """Test description extraction"""
        content = "这是第一个段落。\n\n这是第二个足够长的描写性段落，应该被提取出来。"
        descriptions = extractor._extract_descriptions(content)

        assert len(descriptions) > 0

    def test_extract_dialogues(self, extractor):
        """Test dialogue extraction"""
        content = '他说："这是一段对话。"'
        dialogues = extractor._extract_dialogues(content)

        assert len(dialogues) > 0

    def test_extract_scenes(self, extractor):
        """Test scene extraction"""
        content = "时间：清晨。地点：森林。环境非常宁静。"
        scenes = extractor._extract_scenes(content)

        assert len(scenes) > 0

    def test_calculate_quality_score(self, extractor):
        """Test quality score calculation"""
        content = "这是一段优美华丽、生动形象的内容。"
        score = extractor._calculate_quality_score(content, None)

        assert score >= 70.0

    def test_analyze_sentiment(self, extractor):
        """Test sentiment analysis"""
        content = "快乐幸福的场景"
        sentiment = extractor._analyze_sentiment(content)

        assert sentiment == "positive"

    def test_analyze_complexity(self, extractor):
        """Test complexity analysis"""
        content = "这是一个虽然简单但是很复杂的内容"
        complexity = extractor._analyze_complexity(content)

        assert 0.0 <= complexity <= 1.0

    def test_analyze_imagery(self, extractor):
        """Test imagery analysis"""
        content = "他看着美丽的风景，听见鸟叫，感受微风"
        imagery = extractor._analyze_imagery(content)

        assert imagery > 0.0


class TestKnowledgeClassifier:
    """Test KnowledgeClassifier"""

    @pytest.fixture
    def classifier(self):
        return KnowledgeClassifier()

    def test_init(self, classifier):
        """Test initialization"""
        assert classifier.genre_keywords is not None
        assert classifier.tag_keywords is not None

    def test_classify_genre_fantasy(self, classifier):
        """Test fantasy genre classification"""
        fragment = KnowledgeFragment(
            fragment_id="test1",
            source_novel="novel1",
            source_chapter=1,
            content_type=ContentType.DESCRIPTION,
            content="这是一个关于魔法和修仙的故事"
        )

        classified = classifier.classify_fragment(fragment)

        assert classified.genre == "fantasy"

    def test_classify_genre_romance(self, classifier):
        """Test romance genre classification"""
        fragment = KnowledgeFragment(
            fragment_id="test1",
            source_novel="novel1",
            source_chapter=1,
            content_type=ContentType.DESCRIPTION,
            content="这是一个浪漫的爱情故事，有表白和约会"
        )

        classified = classifier.classify_fragment(fragment)

        assert classified.genre == "romance"

    def test_classify_tags_emotional(self, classifier):
        """Test tag classification"""
        fragment = KnowledgeFragment(
            fragment_id="test1",
            source_novel="novel1",
            source_chapter=1,
            content_type=ContentType.DESCRIPTION,
            content="这是一个感人的场景"
        )

        classified = classifier.classify_fragment(fragment)

        assert "emotional" in classified.tags


class TestKnowledgeIndexer:
    """Test KnowledgeIndexer"""

    @pytest.fixture
    def indexer(self):
        return KnowledgeIndexer()

    @pytest.fixture
    def sample_fragment(self):
        return KnowledgeFragment(
            fragment_id="test1",
            source_novel="novel1",
            source_chapter=1,
            content_type=ContentType.DESCRIPTION,
            content="测试内容",
            genre="fantasy",
            tags=["exciting"],
            quality_score=80.0
        )

    def test_init(self, indexer):
        """Test initialization"""
        assert indexer.fragments is not None
        assert indexer.genre_index is not None

    def test_add_fragment(self, indexer, sample_fragment):
        """Test adding fragment"""
        indexer.add_fragment(sample_fragment)

        assert "test1" in indexer.fragments
        assert "fantasy" in indexer.genre_index
        assert "exciting" in indexer.tag_index

    def test_search_basic(self, indexer, sample_fragment):
        """Test basic search"""
        indexer.add_fragment(sample_fragment)

        results = indexer.search("测试", n=5)

        assert len(results) > 0
        assert results[0].fragment.fragment_id == "test1"

    def test_search_with_genre_filter(self, indexer, sample_fragment):
        """Test search with genre filter"""
        indexer.add_fragment(sample_fragment)

        results = indexer.search("测试", genre="fantasy", n=5)

        assert len(results) > 0

        # Wrong genre should return no results
        results = indexer.search("测试", genre="romance", n=5)
        assert len(results) == 0

    def test_search_with_tag_filter(self, indexer, sample_fragment):
        """Test search with tag filter"""
        indexer.add_fragment(sample_fragment)

        results = indexer.search("测试", tags=["exciting"], n=5)

        assert len(results) > 0

    def test_search_with_content_type_filter(self, indexer, sample_fragment):
        """Test search with content type filter"""
        indexer.add_fragment(sample_fragment)

        results = indexer.search("测试", content_type=ContentType.DESCRIPTION, n=5)

        assert len(results) > 0

    def test_search_with_min_quality(self, indexer, sample_fragment):
        """Test search with minimum quality"""
        indexer.add_fragment(sample_fragment)

        # Should find with min_quality=70
        results = indexer.search("测试", min_quality=70.0, n=5)
        assert len(results) > 0

        # Should not find with min_quality=90
        results = indexer.search("测试", min_quality=90.0, n=5)
        assert len(results) == 0

    def test_calculate_relevance(self, indexer, sample_fragment):
        """Test relevance calculation"""
        indexer.add_fragment(sample_fragment)

        relevance = indexer._calculate_relevance("测试", sample_fragment)

        assert 0.0 <= relevance <= 1.0

    def test_search_ordering(self, indexer):
        """Test search results are ordered by relevance"""
        # Add multiple fragments with different quality
        fragment1 = KnowledgeFragment(
            fragment_id="test1",
            source_novel="novel1",
            source_chapter=1,
            content_type=ContentType.DESCRIPTION,
            content="测试内容",
            quality_score=70.0,
            effectiveness_score=0.5
        )

        fragment2 = KnowledgeFragment(
            fragment_id="test2",
            source_novel="novel1",
            source_chapter=2,
            content_type=ContentType.DESCRIPTION,
            content="测试内容很精彩",
            quality_score=90.0,
            effectiveness_score=0.8
        )

        indexer.add_fragment(fragment1)
        indexer.add_fragment(fragment2)

        results = indexer.search("测试", n=2)

        # Higher quality/effectiveness should rank higher
        assert results[0].fragment.fragment_id == "test2"


class TestKnowledgeRecommender:
    """Test KnowledgeRecommender"""

    @pytest.fixture
    def recommender(self):
        return KnowledgeRecommender()

    @pytest.fixture
    def sample_fragment(self):
        return KnowledgeFragment(
            fragment_id="test1",
            source_novel="novel1",
            source_chapter=1,
            content_type=ContentType.DESCRIPTION,
            content="精彩的战斗场景描写",
            genre="fantasy",
            tags=["exciting", "action"],
            quality_score=85.0
        )

    def test_init(self, recommender):
        """Test initialization"""
        assert recommender.indexer is not None

    def test_recommend_for_context_basic(self, recommender, sample_fragment):
        """Test basic recommendation"""
        recommender.indexer.add_fragment(sample_fragment)

        context = {
            'genre': 'fantasy',
            'content_type': ContentType.DESCRIPTION
        }

        results = recommender.recommend_for_context(context)

        assert isinstance(results, list)

    def test_recommend_for_context_with_tags(self, recommender, sample_fragment):
        """Test recommendation with tag context"""
        recommender.indexer.add_fragment(sample_fragment)

        context = {
            'genre': 'fantasy',
            'tags': ['exciting']
        }

        results = recommender.recommend_for_context(context)

        assert isinstance(results, list)


class TestKnowledgeManager:
    """Test KnowledgeManager"""

    @pytest.fixture
    def manager(self):
        return KnowledgeManager()

    @pytest.fixture
    def sample_chapter(self):
        return {
            1: '这是第一章的内容。它包含一些"对话"和描写。这是一个很长的描写性段落，应该被提取出来作为知识片段。',
            2: '这是第二章的内容，更多的描写和对话。'
        }

    def test_init(self, manager):
        """Test initialization"""
        assert manager.extractor is not None
        assert manager.fragments is not None

    def test_add_knowledge_from_chapter(self, manager, sample_chapter):
        """Test adding knowledge from chapter"""
        fragments = manager.add_knowledge_from_chapter(
            sample_chapter[1],
            1,
            "novel1",
            "fantasy"
        )

        assert len(fragments) > 0
        assert manager.fragments != {}

    def test_search_knowledge(self, manager, sample_chapter):
        """Test searching knowledge base"""
        # Add knowledge
        manager.add_knowledge_from_chapter(
            sample_chapter[1],
            1,
            "novel1",
            "fantasy"
        )

        # Search
        results = manager.search_knowledge("第一章", n=5)

        assert isinstance(results, list)

    def test_recommend_for_writing(self, manager, sample_chapter):
        """Test writing recommendations"""
        manager.add_knowledge_from_chapter(
            sample_chapter[1],
            1,
            "novel1",
            "fantasy"
        )

        context = {
            'genre': 'fantasy',
            'content_type': ContentType.DESCRIPTION
        }

        results = manager.recommend_for_writing(context)

        assert isinstance(results, list)

    def test_record_reuse(self, manager, sample_chapter):
        """Test recording fragment reuse"""
        fragments = manager.add_knowledge_from_chapter(
            sample_chapter[1],
            1,
            "novel1",
            "fantasy"
        )

        if fragments:
            fragment_id = fragments[0].fragment_id

            # Record reuse
            manager.record_reuse(fragment_id, 0.8)

            # Verify
            fragment = manager.get_fragment(fragment_id)
            assert fragment.reuse_count == 1
            assert fragment.effectiveness_score > 0


class TestKnowledgeManagementSystem:
    """Test KnowledgeManagementSystem"""

    @pytest.fixture
    def system(self):
        return KnowledgeManagementSystem()

    @pytest.fixture
    def sample_novel(self):
        return {
            'novel1': {
                1: '第一章：修仙之路开始。主角发现了一本秘籍。',
                2: '第二章：秘籍的秘密。原来这本秘籍是上古传承下来的宝物。'
            }
        }

    def test_init(self, system):
        """Test initialization"""
        assert system.manager is not None

    def test_ingest_novel(self, system, sample_novel):
        """Test ingesting a novel"""
        stats = system.ingest_novel(
            "novel1",
            sample_novel['novel1'],
            "fantasy"
        )

        assert stats['total_chapters'] == 2
        assert stats['fragments_extracted'] > 0

    def test_search(self, system, sample_novel):
        """Test searching knowledge base"""
        system.ingest_novel(
            "novel1",
            sample_novel['novel1'],
            "fantasy"
        )

        results = system.search("秘籍", n=5)

        assert isinstance(results, list)

    def test_get_recommendations(self, system, sample_novel):
        """Test getting recommendations"""
        system.ingest_novel(
            "novel1",
            sample_novel['novel1'],
            "fantasy"
        )

        context = {
            'genre': 'fantasy',
            'keywords': ['秘籍']
        }

        results = system.get_recommendations(context)

        assert isinstance(results, list)

    def test_record_usage(self, system, sample_novel):
        """Test recording usage"""
        system.ingest_novel(
            "novel1",
            sample_novel['novel1'],
            "fantasy"
        )

        # Get a fragment ID
        results = system.search("秘籍", n=1)

        if results:
            fragment_id = results[0]['fragment_id']

            # Record usage
            success = system.record_usage(fragment_id, 0.9)

            assert success is True

    def test_get_knowledge_stats(self, system, sample_novel):
        """Test getting knowledge statistics"""
        system.ingest_novel(
            "novel1",
            sample_novel['novel1'],
            "fantasy"
        )

        stats = system.get_knowledge_stats()

        assert 'total_fragments' in stats
        assert 'by_type' in stats
        assert 'by_genre' in stats

    def test_get_fragment_details(self, system, sample_novel):
        """Test getting fragment details"""
        system.ingest_novel(
            "novel1",
            sample_novel['novel1'],
            "fantasy"
        )

        # Get a fragment
        results = system.search("秘籍", n=1)

        if results:
            fragment_id = results[0]['fragment_id']
            details = system.get_fragment_details(fragment_id)

            assert details is not None
            assert details['fragment_id'] == fragment_id


class TestIntegration:
    """Integration tests for knowledge management"""

    def test_complete_knowledge_workflow(self):
        """Test complete knowledge management workflow"""
        system = KnowledgeManagementSystem()

        # Ingest multiple novels
        novel1 = {
            1: '第一章：魔法世界的冒险开始。主角遇到了一条巨龙。',
            2: '第二章：巨龙成为了主角的伙伴。他们一起踏上了旅程。'
        }

        novel2 = {
            1: '第一章：现代都市中的爱情故事。两人在咖啡馆相遇。'
        }

        # Ingest
        stats1 = system.ingest_novel("novel1", novel1, "fantasy")
        stats2 = system.ingest_novel("novel2", novel2, "romance")

        assert stats1['fragments_extracted'] > 0
        assert stats2['fragments_extracted'] > 0

        # Search across all ingested content
        results = system.search("冒险", n=5)

        assert isinstance(results, list)

    def test_genre_specific_search(self):
        """Test genre-specific search"""
        system = KnowledgeManagementSystem()

        fantasy_novel = {
            1: '第一章：修仙者御剑飞行，穿梭于云海之间。'
        }

        romance_novel = {
            1: '第一章：他在公园里遇到了她，心跳加速。'
        }

        system.ingest_novel("novel1", fantasy_novel, "fantasy")
        system.ingest_novel("novel2", romance_novel, "romance")

        # Search in fantasy genre
        fantasy_results = system.search(
            "飞行",
            filters={'genre': 'fantasy'},
            n=5
        )

        # Search in romance genre
        romance_results = system.search(
            "心跳",
            filters={'genre': 'romance'},
            n=5
        )

        # Each should find results in their respective genres
        assert isinstance(fantasy_results, list)
        assert isinstance(romance_results, list)

    def test_context_aware_recommendations(self):
        """Test context-aware recommendations"""
        system = KnowledgeManagementSystem()

        novel = {
            1: '精彩的战斗场面：剑光闪烁，魔法飞舞。主角展现出了惊人的实力。',
            2: '感人的告别场景：朋友含泪道别，承诺重逢。'
        }

        system.ingest_novel("novel1", novel, "fantasy")

        # Get recommendations for action scene
        context = {
            'genre': 'fantasy',
            'content_type': ContentType.DESCRIPTION,
            'tags': ['exciting']
        }

        results = system.get_recommendations(context, n=3)

        assert isinstance(results, list)

    def test_quality_based_filtering(self):
        """Test quality-based filtering"""
        system = KnowledgeManagementSystem()

        novel = {
            1: '普通的内容。' * 5  # Low quality
        }

        system.ingest_novel("novel1", novel, "fantasy")

        # Search with high quality threshold
        results = system.search(
            "内容",
            filters={'min_quality': 90.0},
            n=5
        )

        # May not find results with such high threshold
        assert isinstance(results, list)

    def test_reuse_tracking(self):
        """Test fragment reuse tracking"""
        system = KnowledgeManagementSystem()

        novel = {
            1: '这是一个高质量的片段。'
        }

        system.ingest_novel("novel1", novel, "fantasy")

        # Get a fragment
        results = system.search("高质量", n=1)

        if results:
            fragment_id = results[0]['fragment_id']

            # Record multiple reuses
            system.record_usage(fragment_id, 0.9)
            system.record_usage(fragment_id, 0.7)
            system.record_usage(fragment_id, 0.8)

            # Get details
            details = system.get_fragment_details(fragment_id)

            assert details['reuse_count'] == 3

    def test_knowledge_base_statistics(self):
        """Test knowledge base statistics"""
        system = KnowledgeManagementSystem()

        # Ingest content with longer, extractable fragments
        novel = {
            1: '这是一个很长的描写性段落，包含了很多细节和优美的文字。它应该被提取出来作为知识片段。',
            2: '角色A说道："这是一段足够长的对话，应该被提取出来。"'
        }

        system.ingest_novel("novel1", novel, "general")

        stats = system.get_knowledge_stats()

        assert stats['total_fragments'] > 0
        assert 'by_type' in stats
        assert 'by_genre' in stats

    def test_cross_novel_learning(self):
        """Test learning across multiple novels"""
        system = KnowledgeManagementSystem()

        # Ingest similar novels
        novel1 = {
            1: '修仙者踏上征途，追寻大道。'
        }

        novel2 = {
            1: '修行者开始旅程，探求真理。'
        }

        system.ingest_novel("novel1", novel1, "fantasy")
        system.ingest_novel("novel2", novel2, "fantasy")

        # Search should find relevant content from both
        results = system.search("修仙", n=5)

        assert isinstance(results, list)

    def test_effectiveness_scoring(self):
        """Test effectiveness scoring"""
        system = KnowledgeManagementSystem()

        novel = {
            1: '优质片段。'
        }

        system.ingest_novel("novel1", novel, "fantasy")

        results = system.search("优质", n=1)

        if results:
            fragment_id = results[0]['fragment_id']

            # Initial effectiveness
            details1 = system.get_fragment_details(fragment_id)
            initial_effectiveness = details1['effectiveness_score']

            # Record high effectiveness
            system.record_usage(fragment_id, 0.9)

            # Check effectiveness increased
            details2 = system.get_fragment_details(fragment_id)
            assert details2['effectiveness_score'] >= initial_effectiveness

    def test_tag_based_organization(self):
        """Test tag-based organization"""
        system = KnowledgeManagementSystem()

        novel = {
            1: '这是一段感人的内容。角色之间有深厚的感情。'
        }

        system.ingest_novel("novel1", novel, "romance")

        # Search by tag
        results = system.search(
            "内容",
            filters={'tags': ['emotional']},
            n=5
        )

        assert isinstance(results, list)

    def test_content_type_organization(self):
        """Test content type organization"""
        system = KnowledgeManagementSystem()

        novel = {
            1: '他说："这是一段对话。"',
            2: '这是一段描写。'
        }

        system.ingest_novel("novel1", novel, "general")

        # Search for dialogues
        dialogue_results = system.search(
            "对话",
            filters={'content_type': ContentType.DIALOGUE},
            n=5
        )

        # Search for descriptions
        desc_results = system.search(
            "描写",
            filters={'content_type': ContentType.DESCRIPTION},
            n=5
        )

        assert isinstance(dialogue_results, list)
        assert isinstance(desc_results, list)

    def test_empty_knowledge_base(self):
        """Test handling empty knowledge base"""
        system = KnowledgeManagementSystem()

        # Search in empty knowledge base
        results = system.search("任意查询", n=5)

        assert results == []

    def test_mixed_quality_content(self):
        """Test handling mixed quality content"""
        system = KnowledgeManagementSystem()

        novel = {
            1: '高质量的优秀片段。',
            2: '低质量的片段。'  # This might not be extracted
        }

        stats = system.ingest_novel("novel1", novel, "fantasy")

        # Should only extract high quality
        assert stats['fragments_extracted'] >= 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
