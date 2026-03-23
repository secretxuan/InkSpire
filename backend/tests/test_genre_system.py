"""
Tests for Genre System and Prompt Engine

This test suite validates the genre-specific prompt system that ensures
different novel types (fantasy, romance, sci-fi, etc.) get appropriate
writing guidance and style instructions.
"""

import pytest
from app.core.genres import Genre, GenreProfile
from app.core.prompt_engine import PromptEngine


class TestGenreEnum:
    """Test Genre enumeration"""

    def test_genre_values(self):
        """Test that all expected genres are defined"""
        assert Genre.FANTASY.value == "玄幻"
        assert Genre.ROMANCE.value == "言情"
        assert Genre.SCIFI.value == "科幻"
        assert Genre.MYSTERY.value == "悬疑"
        assert Genre.WUXIA.value == "武侠"
        assert Genre.URBAN.value == "都市"

    def test_genre_from_string(self):
        """Test creating Genre from string"""
        assert Genre("玄幻") == Genre.FANTASY
        assert Genre("言情") == Genre.ROMANCE
        assert Genre("科幻") == Genre.SCIFI

    def test_invalid_genre(self):
        """Test that invalid genre raises error"""
        with pytest.raises(ValueError):
            Genre("invalid")


class TestGenreProfile:
    """Test genre profile data structure"""

    def test_fantasy_profile_structure(self):
        """Test that fantasy profile has required fields"""
        profile = GenreProfile.get_profile(Genre.FANTASY)

        assert 'name' in profile
        assert 'cultivation_systems' in profile
        assert 'world_building' in profile
        assert 'combat_style' in profile
        assert 'growth_pattern' in profile
        assert 'key_elements' in profile

    def test_fantasy_cultivation_systems(self):
        """Test fantasy cultivation systems are defined"""
        profile = GenreProfile.get_profile(Genre.FANTASY)

        cultivation = profile['cultivation_systems']
        assert '炼气' in str(cultivation)
        assert '筑基' in str(cultivation)
        assert '金丹' in str(cultivation)
        assert '元婴' in str(cultivation)
        assert '化神' in str(cultivation)

    def test_fantasy_world_building(self):
        """Test fantasy world building elements"""
        profile = GenreProfile.get_profile(Genre.FANTASY)

        world = profile['world_building']
        assert '宗门' in str(world) or 'sect' in str(world).lower()
        assert '秘境' in str(world) or 'secret realm' in str(world).lower()

    def test_romance_profile_structure(self):
        """Test that romance profile focuses on emotions"""
        profile = GenreProfile.get_profile(Genre.ROMANCE)

        assert 'name' in profile
        assert 'emotional_depth' in profile or '情感描写' in str(profile)
        assert 'character_relationships' in profile or '人物关系' in str(profile)

    def test_scifi_profile_structure(self):
        """Test that sci-fi profile focuses on technology"""
        profile = GenreProfile.get_profile(Genre.SCIFI)

        assert 'name' in profile
        assert 'technology' in profile or '科技' in str(profile)
        assert 'logic' in profile or '逻辑' in str(profile)

    def test_wuxia_profile_structure(self):
        """Test that wuxia profile focuses on martial arts"""
        profile = GenreProfile.get_profile(Genre.WUXIA)

        assert 'name' in profile
        assert 'martial_arts' in profile or '武功' in str(profile)
        assert 'jianghu' in profile or '江湖' in str(profile)


class TestPromptEngine:
    """Test prompt generation for different genres"""

    @pytest.fixture
    def prompt_engine(self):
        """Create a PromptEngine instance"""
        return PromptEngine()

    def test_get_fantasy_prompt(self, prompt_engine):
        """Test fantasy prompt generation"""
        prompt = prompt_engine.get_genre_specific_prompt(Genre.FANTASY)

        assert '修炼' in prompt or 'cultivation' in prompt.lower()
        assert '世界观' in prompt or 'world' in prompt.lower()
        assert '伏笔' in prompt or 'foreshadowing' in prompt.lower()
        assert len(prompt) > 200  # Should be detailed

    def test_get_romance_prompt(self, prompt_engine):
        """Test romance prompt generation"""
        prompt = prompt_engine.get_genre_specific_prompt(Genre.ROMANCE)

        assert '情感' in prompt or 'emotion' in prompt.lower()
        assert '心理' in prompt or 'psychology' in prompt.lower() or 'mental' in prompt.lower()
        assert len(prompt) > 200

    def test_get_scifi_prompt(self, prompt_engine):
        """Test sci-fi prompt generation"""
        prompt = prompt_engine.get_genre_specific_prompt(Genre.SCIFI)

        assert '科技' in prompt or 'technology' in prompt.lower()
        assert '科学' in prompt or 'science' in prompt.lower()
        assert '逻辑' in prompt or 'logic' in prompt.lower()
        assert len(prompt) > 200

    def test_build_complete_generation_prompt(self, prompt_engine):
        """Test building a complete generation prompt"""
        prompt = prompt_engine.build_generation_prompt(
            genre=Genre.FANTASY,
            chapter_number=5,
            outline="第五章：李云突破筑基期",
            previous_summaries=[
                "第一章：李云获得传承玉佩",
                "第二章：突破炼气一层",
                "第三章：发现神秘洞府",
                "第四章：修炼太上忘情诀"
            ],
            context_tools=[
                "search_chapters(query)",
                "get_character_info(character_name)"
            ]
        )

        # Check all components are present
        assert '题材设定' in prompt or 'Genre' in prompt
        assert '第五章' in prompt or 'Chapter 5' in prompt
        assert '李云突破筑基期' in prompt
        assert '传承玉佩' in prompt
        assert '太上忘情诀' in prompt
        assert 'search_chapters' in prompt
        assert 'get_character_info' in prompt

    def test_prompt_includes_tool_instructions(self, prompt_engine):
        """Test that prompt includes tool usage instructions"""
        prompt = prompt_engine.build_generation_prompt(
            genre=Genre.FANTASY,
            chapter_number=3,
            outline="测试大纲",
            previous_summaries=[],
            context_tools=["search_chapters", "get_character_info"]
        )

        assert '工具' in prompt or 'tool' in prompt.lower()
        assert 'search_chapters' in prompt
        assert 'get_character_info' in prompt

    def test_prompt_includes_consistency_reminder(self, prompt_engine):
        """Test that prompt reminds about consistency"""
        prompt = prompt_engine.build_generation_prompt(
            genre=Genre.FANTASY,
            chapter_number=5,
            outline="测试大纲",
            previous_summaries=["前文概要"],
            context_tools=[]
        )

        # Should remind about checking previous content
        assert '前文' in prompt or 'previous' in prompt.lower() or 'consistent' in prompt.lower()

    def test_different_genres_produce_different_prompts(self, prompt_engine):
        """Test that different genres produce different prompts"""
        fantasy_prompt = prompt_engine.get_genre_specific_prompt(Genre.FANTASY)
        romance_prompt = prompt_engine.get_genre_specific_prompt(Genre.ROMANCE)
        scifi_prompt = prompt_engine.get_genre_specific_prompt(Genre.SCIFI)

        # Prompts should be different
        assert fantasy_prompt != romance_prompt
        assert fantasy_prompt != scifi_prompt
        assert romance_prompt != scifi_prompt

        # Each should contain genre-specific keywords
        assert '修炼' in fantasy_prompt or 'cultivation' in fantasy_prompt.lower()
        assert '情感' in romance_prompt or 'emotion' in romance_prompt.lower()
        assert '科技' in scifi_prompt or 'technology' in scifi_prompt.lower()


class TestGenrePromptQuality:
    """Test quality of genre-specific prompts"""

    @pytest.fixture
    def prompt_engine(self):
        return PromptEngine()

    def test_fantasy_prompt_mentions_key_elements(self, prompt_engine):
        """Test fantasy prompt mentions all key elements"""
        prompt = prompt_engine.get_genre_specific_prompt(Genre.FANTASY)

        key_elements = [
            '修炼体系', '世界观', '战斗', '成长', '伏笔'
        ]

        # At least 3 out of 5 key elements should be mentioned
        mentions = sum(1 for elem in key_elements if elem in prompt)
        assert mentions >= 3, f"Fantasy prompt should mention key elements, only found {mentions}/5"

    def test_romance_prompt_mentions_emotional_aspects(self, prompt_engine):
        """Test romance prompt emphasizes emotional aspects"""
        prompt = prompt_engine.get_genre_specific_prompt(Genre.ROMANCE)

        emotional_keywords = ['情感', '心理', '关系', '细腻', '甜', '虐']
        mentions = sum(1 for kw in emotional_keywords if kw in prompt)

        assert mentions >= 3, f"Romance prompt should emphasize emotions, only found {mentions}/6"

    def test_scifi_prompt_mentions_technological_aspects(self, prompt_engine):
        """Test sci-fi prompt emphasizes technological aspects"""
        prompt = prompt_engine.get_genre_specific_prompt(Genre.SCIFI)

        tech_keywords = ['科技', '科学', '逻辑', '原理', '设定']
        mentions = sum(1 for kw in tech_keywords if kw in prompt)

        assert mentions >= 3, f"Sci-fi prompt should emphasize technology, only found {mentions}/5"

    def test_prompt_length_is_appropriate(self, prompt_engine):
        """Test that prompts are neither too short nor too long"""
        for genre in [Genre.FANTASY, Genre.ROMANCE, Genre.SCIFI, Genre.WUXIA]:
            prompt = prompt_engine.get_genre_specific_prompt(genre)

            # Prompt should be substantial but not overwhelming
            assert 200 <= len(prompt) <= 3000, f"{genre} prompt length is {len(prompt)}, expected 200-3000"


class TestPromptTemplates:
    """Test prompt template system"""

    @pytest.fixture
    def prompt_engine(self):
        return PromptEngine()

    def test_fantasy_cultivation_system_template(self, prompt_engine):
        """Test fantasy cultivation system is properly templated"""
        prompt = prompt_engine.get_genre_specific_prompt(Genre.FANTASY)

        # Should mention specific cultivation realms
        expected_realms = ['金丹', '元婴', '化神']
        found_realms = [realm for realm in expected_realms if realm in prompt]

        assert len(found_realms) >= 2, f"Should mention at least 2 cultivation realms, found: {found_realms}"

    def test_fantasy_avoid_power_leakage(self, prompt_engine):
        """Test fantasy prompt warns about power leakage"""
        prompt = prompt_engine.get_genre_specific_prompt(Genre.FANTASY)

        # Should mention avoiding power inconsistency
        warnings = ['崩坏', '一致', '逻辑']
        found = sum(1 for warn in warnings if warn in prompt)

        assert found >= 1, "Fantasy prompt should warn about power consistency issues"
