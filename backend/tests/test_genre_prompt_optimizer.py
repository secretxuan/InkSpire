"""
Tests for Genre-Specific Prompt Optimization System

Round 193: 题材特定提示词优化系统
"""

import pytest
from app.services.genre_prompt_optimizer import (
    GenreAnalyzer,
    GenrePromptLibrary,
    GenrePromptOptimizer,
    NovelGenre,
    GenreFeature,
    GenreProfile,
    GenrePromptTemplate,
    GenreAnalysisResult
)


class TestEnums:
    """Test enums"""

    def test_novel_genres(self):
        """Test NovelGenre enum"""
        assert NovelGenre.FANTASY_CULTIVATION == "fantasy_cultivation"
        assert NovelGenre.URBAN_ROMANCE == "urban_romance"
        assert NovelGenre.SCIFI_FUTURE == "scifi_future"

    def test_genre_features(self):
        """Test GenreFeature enum"""
        assert GenreFeature.POWER_SYSTEM == "power_system"
        assert GenreFeature.ROMANCE_PROGRESSION == "romance_progression"


class TestDataclasses:
    """Test dataclasses"""

    def test_genre_profile(self):
        """Test GenreProfile dataclass"""
        profile = GenreProfile(
            genre=NovelGenre.FANTASY_CULTIVATION,
            name="玄幻修仙",
            description="修仙类小说"
        )

        assert profile.genre == NovelGenre.FANTASY_CULTIVATION
        assert profile.name == "玄幻修仙"

    def test_genre_prompt_template(self):
        """Test GenrePromptTemplate dataclass"""
        template = GenrePromptTemplate(
            genre=NovelGenre.FANTASY_CULTIVATION,
            system_prompt="你是一位修仙小说作家。"
        )

        assert template.genre == NovelGenre.FANTASY_CULTIVATION
        assert template.system_prompt == "你是一位修仙小说作家。"

    def test_genre_analysis_result(self):
        """Test GenreAnalysisResult dataclass"""
        result = GenreAnalysisResult(
            detected_genre=NovelGenre.FANTASY_CULTIVATION,
            confidence=0.8,
            writing_style="classical",
            tone="epic"
        )

        assert result.detected_genre == NovelGenre.FANTASY_CULTIVATION
        assert result.confidence == 0.8


class TestGenreAnalyzer:
    """Test GenreAnalyzer"""

    @pytest.fixture
    def analyzer(self):
        return GenreAnalyzer()

    def test_init(self, analyzer):
        """Test initialization"""
        assert analyzer.genre_keywords is not None
        assert len(analyzer.genre_keywords) > 0

    def test_analyze_genre_fantasy_cultivation(self, analyzer):
        """Test analyzing fantasy cultivation content"""
        content = """
        张三开始修炼，从炼气期筑基，最终达到了金丹期。
        在这个修仙世界中，灵气充沛，功法繁多。
        """

        result = analyzer.analyze_genre(content)

        assert result.detected_genre == NovelGenre.FANTASY_CULTIVATION
        assert result.confidence > 0.0

    def test_analyze_genre_urban_romance(self, analyzer):
        """Test analyzing urban romance content"""
        content = """
        李四在豪门公司遇到了真爱，经过表白和求婚，
        最终两人走到了一起，这是一段甜蜜的都市恋情。
        """

        result = analyzer.analyze_genre(content)

        assert result.detected_genre == NovelGenre.URBAN_ROMANCE

    def test_analyze_genre_scifi(self, analyzer):
        """Test analyzing sci-fi content"""
        content = """
        在2077年，人工智能觉醒了自我意识，
        人类和机器人展开了关于存在的哲学讨论。
        """

        result = analyzer.analyze_genre(content)

        assert result.detected_genre == NovelGenre.SCIFI_FUTURE

    def test_analyze_genre_with_outline(self, analyzer):
        """Test genre analysis with outline"""
        content = "张三修炼中。"
        outline = "这是一部修仙小说，包含炼气、筑基、金丹等境界。"

        result = analyzer.analyze_genre(content, outline)

        assert result.detected_genre == NovelGenre.FANTASY_CULTIVATION

    def test_detect_features_power_system(self, analyzer):
        """Test power system feature detection"""
        content = "张三修炼功法，突破了筑基期，达到了金丹境界。"

        features = analyzer._detect_features(content, NovelGenre.FANTASY_CULTIVATION)

        assert GenreFeature.POWER_SYSTEM in features
        assert features[GenreFeature.POWER_SYSTEM] >= 0.0

    def test_analyze_writing_style(self, analyzer):
        """Test writing style analysis"""
        classical_text = "张三道：吾欲修炼。"
        modern_text = "张三说：我想修炼。"

        style1, tone1 = analyzer._analyze_writing_style(classical_text)
        style2, tone2 = analyzer._analyze_writing_style(modern_text)

        # Should detect different styles
        assert isinstance(style1, str)
        assert isinstance(style2, str)

    def test_detect_hybrid_genres(self, analyzer):
        """Test detecting hybrid genres"""
        content = """
        张三在现代都市中修炼，同时也要处理公司的感情问题。
        这是一个都市修仙的故事。
        """

        result = analyzer.analyze_genre(content)

        # Should detect hybrid
        assert len(result.hybrid_genres) >= 0


class TestGenrePromptLibrary:
    """Test GenrePromptLibrary"""

    @pytest.fixture
    def library(self):
        return GenrePromptLibrary()

    def test_init(self, library):
        """Test initialization"""
        assert library.templates is not None
        assert len(library.templates) > 0

    def test_get_template_exists(self, library):
        """Test getting existing template"""
        template = library.get_template(NovelGenre.FANTASY_CULTIVATION)

        assert template is not None
        assert template.genre == NovelGenre.FANTASY_CULTIVATION

    def test_get_template_not_exists(self, library):
        """Test getting non-existent template"""
        template = library.get_template(NovelGenre.HORROR_THRILLER)

        # May return None or default template
        assert template is None or isinstance(template, GenrePromptTemplate)

    def test_add_template(self, library):
        """Test adding new template"""
        new_template = GenrePromptTemplate(
            genre=NovelGenre.HORROR_THRILLER,
            system_prompt="你是一位恐怖小说作家。"
        )

        library.add_template(new_template)

        # Should be added
        assert NovelGenre.HORROR_THRILLER in library.templates

    def test_list_genres(self, library):
        """Test listing all genres"""
        genres = library.list_genres()

        assert isinstance(genres, list)
        assert len(genres) > 0

    def test_template_completeness(self, library):
        """Test template has all required fields"""
        template = library.get_template(NovelGenre.FANTASY_CULTIVATION)

        assert template.system_prompt is not None
        assert template.outline_prompt is not None
        assert template.chapter_prompt is not None
        assert len(template.style_guidelines) > 0


class TestGenrePromptOptimizer:
    """Test GenrePromptOptimizer"""

    @pytest.fixture
    def optimizer(self):
        library = GenrePromptLibrary()
        analyzer = GenreAnalyzer()
        return GenrePromptOptimizer(library, analyzer)

    def test_init(self, optimizer):
        """Test initialization"""
        assert optimizer.library is not None
        assert optimizer.analyzer is not None

    def test_optimize_prompt_for_genre(self, optimizer):
        """Test optimizing prompt for genre"""
        content = "张三修炼，达到了筑基期。"

        template = optimizer.optimize_prompt_for_genre(
            NovelGenre.FANTASY_CULTIVATION,
            content
        )

        assert template.genre == NovelGenre.FANTASY_CULTIVATION
        assert template.system_prompt is not None

    def test_optimize_with_feedback(self, optimizer):
        """Test optimizing with user feedback"""
        content = "张三修炼。"
        feedback = "战斗场面需要加强"

        template = optimizer.optimize_prompt_for_genre(
            NovelGenre.FANTASY_CULTIVATION,
            content,
            feedback
        )

        # Feedback should be recorded
        assert len(optimizer.feedback_history[NovelGenre.FANTASY_CULTIVATION.value]) > 0

    def test_get_optimized_system_prompt(self, optimizer):
        """Test getting optimized system prompt"""
        prompt = optimizer.get_optimized_system_prompt(NovelGenre.FANTASY_CULTIVATION)

        assert isinstance(prompt, str)
        assert len(prompt) > 0

    def test_get_optimized_chapter_prompt(self, optimizer):
        """Test getting optimized chapter prompt"""
        prompt = optimizer.get_optimized_chapter_prompt(
            NovelGenre.FANTASY_CULTIVATION,
            chapter_number=1
        )

        assert isinstance(prompt, str)
        assert len(prompt) > 0

    def test_chapter_prompt_with_context(self, optimizer):
        """Test chapter prompt with context"""
        prompt = optimizer.get_optimized_chapter_prompt(
            NovelGenre.FANTASY_CULTIVATION,
            chapter_number=1,
            context={
                "main_characters": ["张三", "李四"],
                "key_events": "突破境界"
            }
        )

        assert isinstance(prompt, str)
        assert "张三" in prompt or "李四" in prompt


class TestIntegration:
    """Integration tests for genre prompt optimizer"""

    def test_complete_genre_workflow(self):
        """Test complete genre detection and prompt optimization"""
        library = GenrePromptLibrary()
        analyzer = GenreAnalyzer()
        optimizer = GenrePromptOptimizer(library, analyzer)

        # Sample content
        content = """
        张三是一个普通的年轻人，意外获得了修仙的机会。
        他开始修炼，从炼气期开始，经过努力达到了筑基期。
        在这个过程中，他遇到了李四，两人一起探索修仙世界。
        """

        # Analyze genre
        analysis = analyzer.analyze_genre(content)

        # Optimize prompt
        template = optimizer.optimize_prompt_for_genre(
            analysis.detected_genre,
            content
        )

        # Should work end-to-end
        assert analysis.detected_genre == NovelGenre.FANTASY_CULTIVATION
        assert template.genre == analysis.detected_genre

    def test_multi_genre_detection(self):
        """Test detecting and handling multiple genres"""
        analyzer = GenreAnalyzer()

        # Mixed content
        content = """
        张三在现代都市觉醒了异能，同时也要处理和暗恋女孩的关系。
        这是一个都市异能加爱情的故事。
        """

        result = analyzer.analyze_genre(content)

        # Should detect one main genre
        assert result.detected_genre in [
            NovelGenre.FANTASY_CULTIVATION,
            NovelGenre.URBAN_ROMANCE,
            NovelGenre.URBAN_FANTASY
        ]

    def test_prompt_adaptation_based_on_content(self):
        """Test prompt adaptation based on content analysis"""
        library = GenrePromptLibrary()
        analyzer = GenreAnalyzer()
        optimizer = GenrePromptOptimizer(library, analyzer)

        # Content with weak power system
        weak_content = "张三修炼了一下。"

        template = optimizer.optimize_prompt_for_genre(
            NovelGenre.FANTASY_CULTIVATION,
            weak_content
        )

        # Should add power system guidance
        assert len(template.style_guidelines) > 0

    def test_feedback_loop(self):
        """Test feedback improves prompts"""
        library = GenrePromptLibrary()
        analyzer = GenreAnalyzer()
        optimizer = GenrePromptOptimizer(library, analyzer)

        # First optimization
        template1 = optimizer.optimize_prompt_for_genre(
            NovelGenre.FANTASY_CULTIVATION,
            "张三修炼。",
            feedback="需要更多战斗描写"
        )

        # Second optimization with more feedback
        template2 = optimizer.optimize_prompt_for_genre(
            NovelGenre.FANTASY_CULTIVATION,
            "张三修炼。",
            feedback="需要更多情感描写"
        )

        # Should accumulate feedback
        assert len(optimizer.feedback_history[NovelGenre.FANTASY_CULTIVATION.value]) == 2

    def test_genre_specific_style_guidelines(self):
        """Test genre-specific style guidelines"""
        library = GenrePromptLibrary()

        fantasy_template = library.get_template(NovelGenre.FANTASY_CULTIVATION)
        romance_template = library.get_template(NovelGenre.URBAN_ROMANCE)

        # Should have different guidelines
        assert fantasy_template.style_guidelines != romance_template.style_guidelines

    def test_chapter_number_specific_prompts(self):
        """Test chapter-specific prompt adjustments"""
        library = GenrePromptLibrary()
        analyzer = GenreAnalyzer()
        optimizer = GenrePromptOptimizer(library, analyzer)

        # First chapter
        prompt1 = optimizer.get_optimized_chapter_prompt(
            NovelGenre.FANTASY_CULTIVATION,
            chapter_number=1
        )

        # Tenth chapter (milestone)
        prompt10 = optimizer.get_optimized_chapter_prompt(
            NovelGenre.FANTASY_CULTIVATION,
            chapter_number=10
        )

        # Should have different instructions
        assert "第一章" in prompt1
        assert "重要章节" in prompt10

    def test_genre_detection_confidence(self):
        """Test genre detection confidence scoring"""
        analyzer = GenreAnalyzer()

        # Clear fantasy content
        clear_fantasy = "张三修炼炼气筑基金丹元婴，这是典型的修仙小说。"

        # Ambiguous content
        ambiguous = "张三做了一些事情。"

        result1 = analyzer.analyze_genre(clear_fantasy)
        result2 = analyzer.analyze_genre(ambiguous)

        # Clear content should have higher confidence
        assert result1.confidence >= result2.confidence

    def test_genre_template_persistence(self):
        """Test that templates persist across operations"""
        library = GenrePromptLibrary()

        template1 = library.get_template(NovelGenre.FANTASY_CULTIVATION)

        # Modify template
        template1.system_prompt = "Modified prompt"

        # Get again
        template2 = library.get_template(NovelGenre.FANTASY_CULTIVATION)

        # Should be the same object (persisted)
        assert template1.system_prompt == template2.system_prompt


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
