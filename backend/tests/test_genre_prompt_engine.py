"""
Tests for Genre Prompt Engine System

Round 177: 题材特定提示词系统
"""

import pytest
from app.services.genre_prompt_engine import (
    GenrePromptEngine,
    Genre,
    GenreCharacteristics,
    GenrePrompt
)


class TestGenre:
    """Test Genre enum"""

    def test_all_genres_defined(self):
        """Test all genre enums are defined"""
        assert Genre.XIANXIA == "xianxia"
        assert Genre.FANTASY == "fantasy"
        assert Genre.URBAN == "urban"
        assert Genre.SCIFI == "scifi"
        assert Genre.ROMANCE == "romance"
        assert Genre.MYSTERY == "mystery"
        assert Genre.HORROR == "horror"
        assert Genre.HISTORICAL == "historical"
        assert Genre.WUXIA == "wuxia"
        assert Genre.LITRPG == "litrpg"


class TestGenreCharacteristics:
    """Test GenreCharacteristics dataclass"""

    def test_create_genre_characteristics(self):
        """Test creating genre characteristics"""
        chars = GenreCharacteristics(
            name="test",
            display_name="测试",
            description="测试类型",
            narrative_voice="第三人称",
            pacing="中速",
            tone="轻松"
        )

        assert chars.name == "test"
        assert chars.display_name == "测试"
        assert chars.key_elements == []
        assert chars.typical_chapter_length == 3000


class TestGenrePrompt:
    """Test GenrePrompt dataclass"""

    def test_create_genre_prompt(self):
        """Test creating genre prompt"""
        prompt = GenrePrompt(
            genre=Genre.XIANXIA,
            system_prompt="系统提示",
            outline_prompt="大纲提示",
            chapter_prompt="章节提示",
            character_prompt="角色提示",
            dialogue_prompt="对话提示",
            action_prompt="动作提示",
            description_prompt="描写提示"
        )

        assert prompt.genre == Genre.XIANXIA
        assert prompt.system_prompt == "系统提示"
        assert prompt.style_guidelines == []
        assert prompt.quality_checklist == []


class TestGenrePromptEngine:
    """Test GenrePromptEngine"""

    @pytest.fixture
    def engine(self):
        return GenrePromptEngine()

    def test_init(self, engine):
        """Test initialization"""
        assert engine.genre_characteristics is not None
        assert engine.genre_prompts is not None
        assert len(engine.genre_characteristics) == 10
        assert len(engine.genre_prompts) == 10

    def test_get_genre_characteristics_xianxia(self, engine):
        """Test getting xianxia characteristics"""
        chars = engine.get_genre_characteristics(Genre.XIANXIA)

        assert chars is not None
        assert chars.name == "xianxia"
        assert chars.display_name == "仙侠"
        assert "修炼" in chars.key_elements[0]
        assert chars.narrative_voice == "第三人称"
        assert chars.typical_chapter_length == 3000
        assert len(chars.core_themes) > 0
        assert len(chars.protagonist_archetypes) > 0

    def test_get_genre_characteristics_urban(self, engine):
        """Test getting urban characteristics"""
        chars = engine.get_genre_characteristics(Genre.URBAN)

        assert chars is not None
        assert chars.name == "urban"
        assert chars.display_name == "都市"
        assert "职场" in chars.key_elements
        assert chars.typical_chapter_length == 2500
        assert chars.narrative_voice == "第一/第三人称"

    def test_get_genre_characteristics_invalid(self, engine):
        """Test getting characteristics for invalid genre"""
        # This test just ensures no error for missing genre
        result = engine.get_genre_characteristics("invalid")
        assert result is None

    def test_get_genre_prompt_xianxia(self, engine):
        """Test getting xianxia prompts"""
        prompt = engine.get_genre_prompt(Genre.XIANXIA)

        assert prompt is not None
        assert prompt.genre == Genre.XIANXIA
        assert "仙侠" in prompt.system_prompt
        assert "修炼" in prompt.outline_prompt
        assert len(prompt.style_guidelines) > 0
        assert len(prompt.quality_checklist) > 0

    def test_get_system_prompt(self, engine):
        """Test getting system prompt"""
        prompt = engine.get_system_prompt(Genre.FANTASY)

        assert "奇幻" in prompt
        assert "魔法" in prompt
        assert prompt is not None

    def test_get_outline_prompt(self, engine):
        """Test getting outline prompt"""
        prompt = engine.get_outline_prompt(Genre.ROMANCE)

        assert "言情" in prompt
        assert "大纲" in prompt
        assert prompt is not None

    def test_get_chapter_prompt(self, engine):
        """Test getting chapter prompt"""
        prompt = engine.get_chapter_prompt(Genre.SCIFI)

        assert "科幻" in prompt
        assert "章节" in prompt
        assert prompt is not None

    def test_get_character_prompt_protagonist(self, engine):
        """Test getting character prompt for protagonist"""
        prompt = engine.get_character_prompt(Genre.MYSTERY, "主角")

        assert "悬疑" in prompt
        assert "主角" in prompt or "侦探" in prompt
        assert prompt is not None

    def test_get_character_prompt_antagonist(self, engine):
        """Test getting character prompt for antagonist"""
        prompt = engine.get_character_prompt(Genre.HORROR, "反派")

        assert "恐怖" in prompt
        assert prompt is not None

    def test_get_dialogue_prompt(self, engine):
        """Test getting dialogue prompt"""
        prompt = engine.get_dialogue_prompt(
            Genre.WUXIA,
            "酒馆中对峙",
            "张三、李四"
        )

        assert "武侠" in prompt
        assert "酒馆中对峙" in prompt
        assert "张三、李四" in prompt
        assert prompt is not None

    def test_get_action_prompt(self, engine):
        """Test getting action prompt"""
        prompt = engine.get_action_prompt(
            Genre.LITRPG,
            "BOSS战，主角使用必杀技"
        )

        assert "游戏" in prompt
        assert "BOSS战" in prompt
        assert prompt is not None

    def test_get_description_prompt(self, engine):
        """Test getting description prompt"""
        prompt = engine.get_description_prompt(
            Genre.HISTORICAL,
            "皇宫大殿"
        )

        assert "历史" in prompt
        assert "皇宫大殿" in prompt
        assert prompt is not None

    def test_get_style_guidelines(self, engine):
        """Test getting style guidelines"""
        guidelines = engine.get_style_guidelines(Genre.XIANXIA)

        assert isinstance(guidelines, list)
        assert len(guidelines) > 0
        assert any("第三人称" in g for g in guidelines)

    def test_get_quality_checklist(self, engine):
        """Test getting quality checklist"""
        checklist = engine.get_quality_checklist(Genre.URBAN)

        assert isinstance(checklist, list)
        assert len(checklist) > 0
        assert any("都市" in c for c in checklist)

    def test_format_prompt_with_context_outline(self, engine):
        """Test formatting outline prompt with context"""
        prompt = engine.format_prompt_with_context(
            Genre.FANTASY,
            "outline",
            {}
        )

        assert "奇幻" in prompt
        assert prompt is not None

    def test_format_prompt_with_context_chapter(self, engine):
        """Test formatting chapter prompt with context"""
        prompt = engine.format_prompt_with_context(
            Genre.ROMANCE,
            "chapter",
            {
                "chapter_number": 5,
                "target_word_count": 2000
            }
        )

        assert "言情" in prompt
        assert "5" in prompt or "第五章" in prompt
        assert prompt is not None

    def test_format_prompt_with_context_character(self, engine):
        """Test formatting character prompt with context"""
        prompt = engine.format_prompt_with_context(
            Genre.MYSTERY,
            "character",
            {
                "role_type": "侦探"
            }
        )

        assert "悬疑" in prompt
        assert "侦探" in prompt
        assert prompt is not None

    def test_format_prompt_with_context_dialogue(self, engine):
        """Test formatting dialogue prompt with context"""
        prompt = engine.format_prompt_with_context(
            Genre.WUXIA,
            "dialogue",
            {
                "scene_description": "竹林对决",
                "characters": "令狐冲、东方不败"
            }
        )

        assert "武侠" in prompt
        assert "竹林对决" in prompt
        assert prompt is not None

    def test_format_prompt_with_context_action(self, engine):
        """Test formatting action prompt with context"""
        prompt = engine.format_prompt_with_context(
            Genre.SCIFI,
            "action",
            {
                "scene_description": "太空战"
            }
        )

        assert "科幻" in prompt
        assert "太空战" in prompt
        assert prompt is not None

    def test_format_prompt_with_context_description(self, engine):
        """Test formatting description prompt with context"""
        prompt = engine.format_prompt_with_context(
            Genre.HORROR,
            "description",
            {
                "target": "古堡大厅"
            }
        )

        assert "恐怖" in prompt
        assert "古堡大厅" in prompt
        assert prompt is not None

    def test_get_all_genres(self, engine):
        """Test getting all genres"""
        genres = engine.get_all_genres()

        assert isinstance(genres, list)
        assert len(genres) == 10
        assert Genre.XIANXIA in genres
        assert Genre.FANTASY in genres

    def test_get_genre_info_xianxia(self, engine):
        """Test getting comprehensive genre info for xianxia"""
        info = engine.get_genre_info(Genre.XIANXIA)

        assert info is not None
        assert info["name"] == "xianxia"
        assert info["display_name"] == "仙侠"
        assert "key_elements" in info
        assert "common_tropes" in info
        assert "core_themes" in info
        assert len(info["key_elements"]) > 0
        assert len(info["protagonist_archetypes"]) > 0

    def test_get_genre_info_urban(self, engine):
        """Test getting comprehensive genre info for urban"""
        info = engine.get_genre_info(Genre.URBAN)

        assert info is not None
        assert info["typical_chapter_length"] == 2500
        assert info["narrative_voice"] == "第一/第三人称"
        assert len(info["motivational_drivers"]) > 0

    def test_recommend_genre_xianxia(self, engine):
        """Test genre recommendation for xianxia"""
        description = "一个少年在修真界逆天改命，突破境界，最终飞升成仙"
        recommendations = engine.recommend_genre(description)

        assert isinstance(recommendations, list)
        assert len(recommendations) > 0
        assert Genre.XIANXIA in recommendations

    def test_recommend_genre_urban(self, engine):
        """Test genre recommendation for urban"""
        description = "都市职场爱情故事，主角在商场上打拼，寻找真爱"
        recommendations = engine.recommend_genre(description)

        assert isinstance(recommendations, list)
        assert len(recommendations) > 0
        assert Genre.URBAN in recommendations or Genre.ROMANCE in recommendations

    def test_recommend_genre_fantasy(self, engine):
        """Test genre recommendation for fantasy"""
        description = "魔法世界，勇者组队冒险，打倒魔王，拯救世界"
        recommendations = engine.recommend_genre(description)

        assert isinstance(recommendations, list)
        assert len(recommendations) > 0
        assert Genre.FANTASY in recommendations

    def test_recommend_genre_scifi(self, engine):
        """Test genre recommendation for scifi"""
        description = "未来世界，人工智能觉醒，太空旅行探索宇宙"
        recommendations = engine.recommend_genre(description)

        assert isinstance(recommendations, list)
        assert len(recommendations) > 0
        assert Genre.SCIFI in recommendations

    def test_recommend_genre_multiple_matches(self, engine):
        """Test genre recommendation with multiple matches"""
        description = "修真界的都市生活，既有修炼又有职场"
        recommendations = engine.recommend_genre(description)

        assert isinstance(recommendations, list)
        assert len(recommendations) >= 1
        # Should match both xianxia and urban
        assert Genre.XIANXIA in recommendations or Genre.URBAN in recommendations

    def test_recommend_genre_no_match(self, engine):
        """Test genre recommendation with no clear match"""
        description = "这是一个关于编程的故事"
        recommendations = engine.recommend_genre(description)

        # Should return empty list or very low relevance genres
        assert isinstance(recommendations, list)

    def test_all_genres_have_characteristics(self, engine):
        """Test all genres have characteristics defined"""
        for genre in Genre:
            chars = engine.get_genre_characteristics(genre)
            assert chars is not None
            assert chars.name is not None
            assert chars.display_name is not None
            assert len(chars.key_elements) > 0
            assert len(chars.core_themes) > 0

    def test_all_genres_have_prompts(self, engine):
        """Test all genres have prompts defined"""
        for genre in Genre:
            prompt = engine.get_genre_prompt(genre)
            assert prompt is not None
            assert prompt.system_prompt is not None
            assert prompt.outline_prompt is not None
            assert prompt.chapter_prompt is not None
            assert len(prompt.style_guidelines) > 0
            assert len(prompt.quality_checklist) > 0

    def test_xianxia_key_elements(self, engine):
        """Test xianxia has correct key elements"""
        chars = engine.get_genre_characteristics(Genre.XIANXIA)
        assert "修炼" in str(chars.key_elements)
        assert any("境界" in elem for elem in chars.key_elements)

    def test_fantasy_key_elements(self, engine):
        """Test fantasy has correct key elements"""
        chars = engine.get_genre_characteristics(Genre.FANTASY)
        assert "魔法" in str(chars.key_elements)
        assert any("种族" in elem or "神" in elem for elem in chars.key_elements)

    def test_romance_characteristics(self, engine):
        """Test romance genre characteristics"""
        chars = engine.get_genre_characteristics(Genre.ROMANCE)
        assert chars.typical_chapter_length == 2000
        assert "情感" in str(chars.key_elements)
        assert chars.narrative_voice == "第一人称为主"

    def test_litrpg_characteristics(self, engine):
        """Test litrpg genre characteristics"""
        chars = engine.get_genre_characteristics(Genre.LITRPG)
        assert "系统" in str(chars.key_elements)
        assert "等级" in str(chars.key_elements)
        assert chars.outline_density == "minimal"

    def test_horror_tone(self, engine):
        """Test horror genre tone"""
        chars = engine.get_genre_characteristics(Genre.HORROR)
        assert "恐怖" in chars.tone or "惊悚" in chars.tone or "压抑" in chars.tone

    def test_historical_narrative_voice(self, engine):
        """Test historical genre narrative voice"""
        chars = engine.get_genre_characteristics(Genre.HISTORICAL)
        assert chars.narrative_voice == "第三人称"

    def test_wuxia_key_elements(self, engine):
        """Test wuxia has correct key elements"""
        chars = engine.get_genre_characteristics(Genre.WUXIA)
        assert "武功" in str(chars.key_elements)
        assert "江湖" in str(chars.key_elements)
        assert "侠义" in str(chars.core_themes)


class TestIntegration:
    """Integration tests for genre prompt engine"""

    def test_full_workflow_xianxia(self):
        """Test complete workflow for xianxia genre"""
        engine = GenrePromptEngine()

        # 1. Get characteristics
        chars = engine.get_genre_characteristics(Genre.XIANXIA)
        assert chars is not None

        # 2. Get system prompt
        system = engine.get_system_prompt(Genre.XIANXIA)
        assert "仙侠" in system

        # 3. Get outline prompt
        outline = engine.get_outline_prompt(Genre.XIANXIA)
        assert "大纲" in outline

        # 4. Get chapter prompt with context
        chapter = engine.format_prompt_with_context(
            Genre.XIANXIA,
            "chapter",
            {"chapter_number": 1, "target_word_count": 3000}
        )
        assert "仙侠" in chapter

        # 5. Get style guidelines
        guidelines = engine.get_style_guidelines(Genre.XIANXIA)
        assert len(guidelines) > 0

        # 6. Get quality checklist
        checklist = engine.get_quality_checklist(Genre.XIANXIA)
        assert len(checklist) > 0

    def test_compare_xianxia_and_wuxia(self):
        """Test differences between xianxia and wuxia"""
        engine = GenrePromptEngine()

        xianxia = engine.get_genre_characteristics(Genre.XIANXIA)
        wuxia = engine.get_genre_characteristics(Genre.WUXIA)

        # Both should be different
        assert xianxia.display_name == "仙侠"
        assert wuxia.display_name == "武侠"

        # Check key elements differ
        xianxia_elements = str(xianxia.key_elements)
        wuxia_elements = str(wuxia.key_elements)

        # Xianxia focuses on cultivation
        assert "修炼" in xianxia_elements or "境界" in xianxia_elements

        # Wuxia focuses on martial arts
        assert "武功" in wuxia_elements or "江湖" in wuxia_elements

    def test_genre_recommendation_accuracy(self):
        """Test genre recommendation accuracy"""
        engine = GenrePromptEngine()

        # Clear xianxia case
        xianxia_desc = "主角修真炼气，筑基成功，金丹大道"
        xianxia_recs = engine.recommend_genre(xianxia_desc)
        assert Genre.XIANXIA in xianxia_recs

        # Clear urban case
        urban_desc = "都市白领职场奋斗，买房买车"
        urban_recs = engine.recommend_genre(urban_desc)
        assert Genre.URBAN in urban_recs

        # Clear romance case
        romance_desc = "甜蜜恋爱，情感纠葛，最终走到一起"
        romance_recs = engine.recommend_genre(romance_desc)
        assert Genre.ROMANCE in romance_recs
