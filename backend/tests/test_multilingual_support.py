"""
Tests for Multi-Language Support System

This test suite validates the multilingual system that enables
novel generation in multiple languages with cultural adaptation.
"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime
from unittest.mock import Mock, AsyncMock, patch
from typing import List, Dict, Any

from app.services.multilingual_support import (
    Language,
    LiteraryTradition,
    LanguageProfile,
    TranslationContext,
    MultiLanguageRouter,
    CulturalAdaptationEngine,
    GenreLocalizationEngine,
    MultilingualPromptEngine,
    CrossLanguageReferenceSystem,
    MultilingualQualityAssurance
)


class TestLanguageEnum:
    """Test Language enumeration"""

    def test_all_languages_defined(self):
        """Test all supported languages are defined"""
        languages = [
            Language.ZH_CN,
            Language.EN_US,
            Language.JA_JP,
            Language.KO_KR,
            Language.ES_ES,
            Language.FR_FR,
            Language.DE_DE,
            Language.RU_RU,
            Language.PT_BR,
            Language.IT_IT
        ]

        assert len(languages) == 10


class TestLiteraryTraditionEnum:
    """Test LiteraryTradition enumeration"""

    def test_all_traditions_defined(self):
        """Test all literary traditions are defined"""
        traditions = [
            LiteraryTradition.CHINESE_WUXIA,
            LiteraryTradition.CHINESE_XIANXIA,
            LiteraryTradition.JAPANESE_LIGHT_NOVEL,
            LiteraryTradition.JAPANESE_MANGA,
            LiteraryTradition.KOREAN_WEBNOVEL,
            LiteraryTradition.WESTERN_FANTASY,
            LiteraryTradition.WESTERN_ROMANCE,
            LiteraryTradition.FRENCH_BELLETERRE,
            LiteraryTradition.RUSSIAN_CLASSICAL
        ]

        assert len(traditions) == 9


class TestLanguageProfile:
    """Test language profile model"""

    def test_create_chinese_profile(self):
        """Test creating Chinese language profile"""
        profile = LanguageProfile(
            language=Language.ZH_CN,
            literary_tradition=LiteraryTradition.CHINESE_WUXIA,
            cultural_elements=["江湖", "武功", "门派"],
            narrative_conventions=["章回体标题", "诗词开篇"],
            stylistic_devices=["成语运用", "诗词穿插"],
            common_tropes=["复仇主线", "秘籍传承"],
            honorifics_system=None,
            reading_direction="left_to_right"
        )

        assert profile.language == Language.ZH_CN
        assert "江湖" in profile.cultural_elements

    def test_create_japanese_profile(self):
        """Test creating Japanese language profile"""
        profile = LanguageProfile(
            language=Language.JA_JP,
            literary_tradition=LiteraryTradition.JAPANESE_LIGHT_NOVEL,
            cultural_elements=["部活", "文化祭"],
            narrative_conventions=["第一人称视角"],
            stylistic_devices=["敬语体系", "拟声词"],
            common_tropes=["异世界転生"],
            honorifics_system="complex_keigo",
            reading_direction="right_to_left"
        )

        assert profile.language == Language.JA_JP
        assert profile.reading_direction == "right_to_left"


class TestMultiLanguageRouter:
    """Test multilingual routing system"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def router(self, mock_db_session):
        return MultiLanguageRouter(mock_db_session)

    def test_detect_chinese(self, router):
        """Test detecting Chinese text"""
        text = "这是一个中文故事"
        language = router.detect_language(text)

        assert language == Language.ZH_CN

    def test_detect_japanese(self, router):
        """Test detecting Japanese text"""
        text = "これは日本語の小説です"
        language = router.detect_language(text)

        assert language == Language.JA_JP

    def test_detect_korean(self, router):
        """Test detecting Korean text"""
        text = "이것은 한국어 소설입니다"
        language = router.detect_language(text)

        assert language == Language.KO_KR

    def test_detect_english(self, router):
        """Test detecting English text"""
        text = "This is an English novel"
        language = router.detect_language(text)

        assert language == Language.EN_US

    def test_select_llm_for_chinese(self, router):
        """Test selecting LLM for Chinese"""
        llm = router.select_llm_for_language(
            Language.ZH_CN,
            LiteraryTradition.CHINESE_WUXIA
        )

        assert llm == "claude-3-opus"

    def test_select_llm_for_japanese(self, router):
        """Test selecting LLM for Japanese"""
        llm = router.select_llm_for_language(
            Language.JA_JP,
            LiteraryTradition.JAPANESE_LIGHT_NOVEL
        )

        assert llm == "gpt-4"

    @pytest.mark.asyncio
    async def test_get_chinese_wuxia_profile(self, router):
        """Test getting Chinese wuxia profile"""
        profile = await router.get_language_profile(
            Language.ZH_CN,
            LiteraryTradition.CHINESE_WUXIA
        )

        assert profile.language == Language.ZH_CN
        assert len(profile.cultural_elements) > 0
        assert "江湖" in profile.cultural_elements

    @pytest.mark.asyncio
    async def test_get_japanese_light_novel_profile(self, router):
        """Test getting Japanese light novel profile"""
        profile = await router.get_language_profile(
            Language.JA_JP,
            LiteraryTradition.JAPANESE_LIGHT_NOVEL
        )

        assert profile.language == Language.JA_JP
        assert profile.honorifics_system == "complex_keigo"
        assert profile.reading_direction == "right_to_left"


class TestCulturalAdaptationEngine:
    """Test cultural adaptation system"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def engine(self, mock_db_session):
        return CulturalAdaptationEngine(mock_db_session)

    @pytest.mark.asyncio
    async def test_adapt_chinese_to_english(self, engine):
        """Test adapting Chinese elements to English"""
        context = TranslationContext(
            source_language=Language.ZH_CN,
            target_language=Language.EN_US
        )

        result = await engine.adapt_cultural_elements(
            "江湖中有一个门派",
            context,
            Language.EN_US
        )

        assert "adapted_content" in result
        assert "adaptations" in result

    @pytest.mark.asyncio
    async def test_identify_cultural_elements(self, engine):
        """Test identifying cultural elements"""
        content = "在江湖中，各门派争夺武功秘籍"

        elements = engine._identify_cultural_elements(content)

        assert len(elements) > 0
        assert "jianghu" in elements or "wuxia_terms" in elements


class TestGenreLocalizationEngine:
    """Test genre localization system"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def engine(self, mock_db_session):
        return GenreLocalizationEngine(mock_db_session)

    @pytest.mark.asyncio
    async def test_map_fantasy_to_chinese(self, engine):
        """Test mapping fantasy genre to Chinese"""
        result = await engine.map_genre_to_local(
            "fantasy",
            Language.ZH_CN
        )

        assert result["local_genre"] == "玄幻"

    @pytest.mark.asyncio
    async def test_map_fantasy_to_japanese(self, engine):
        """Test mapping fantasy genre to Japanese"""
        result = await engine.map_genre_to_local(
            "fantasy",
            Language.JA_JP
        )

        assert result["local_genre"] == "ファンタジー"

    @pytest.mark.asyncio
    async def test_get_chinese_fantasy_conventions(self, engine):
        """Test getting Chinese fantasy conventions"""
        conventions = await engine.get_local_conventions(
            "玄幻",
            Language.ZH_CN
        )

        assert "typical_length" in conventions
        assert "reader_expectations" in conventions
        assert len(conventions["reader_expectations"]) > 0

    @pytest.mark.asyncio
    async def test_get_japanese_fantasy_conventions(self, engine):
        """Test getting Japanese fantasy conventions"""
        conventions = await engine.get_local_conventions(
            "ファンタジー",
            Language.JA_JP
        )

        assert "platforms" in conventions
        assert "小説家になろう" in str(conventions["platforms"])


class TestMultilingualPromptEngine:
    """Test multilingual prompt generation"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def engine(self, mock_db_session):
        return MultilingualPromptEngine(mock_db_session)

    @pytest.mark.asyncio
    async def test_generate_chinese_prompt(self, engine):
        """Test generating Chinese prompt"""
        prompt = await engine.generate_prompt(
            task="生成一个武侠章节",
            language=Language.ZH_CN,
            literary_tradition=LiteraryTradition.CHINESE_WUXIA,
            context={}
        )

        assert "武侠" in prompt or "wuxia" in prompt.lower()
        assert len(prompt) > 0

    @pytest.mark.asyncio
    async def test_generate_japanese_prompt(self, engine):
        """Test generating Japanese prompt"""
        prompt = await engine.generate_prompt(
            task="Generate a light novel chapter",
            language=Language.JA_JP,
            literary_tradition=LiteraryTradition.JAPANESE_LIGHT_NOVEL,
            context={}
        )

        assert "日本語" in prompt or "light novel" in prompt.lower()

    @pytest.mark.asyncio
    async def test_generate_korean_prompt(self, engine):
        """Test generating Korean prompt"""
        prompt = await engine.generate_prompt(
            task="Generate a webnovel chapter",
            language=Language.KO_KR,
            literary_tradition=LiteraryTradition.KOREAN_WEBNOVEL,
            context={}
        )

        assert "한국" in prompt or "webnovel" in prompt.lower()


class TestCrossLanguageReferenceSystem:
    """Test cross-language reference system"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def system(self, mock_db_session):
        return CrossLanguageReferenceSystem(mock_db_session)

    @pytest.mark.asyncio
    async def test_create_cross_language_reference(self, system):
        """Test creating cross-language reference"""
        reference = await system.create_cross_language_reference(
            source_novel_id=100,
            target_language=Language.EN_US,
            target_novel_id=200
        )

        assert reference["source_novel_id"] == 100
        assert reference["target_language"] == Language.EN_US
        assert reference["target_novel_id"] == 200

    @pytest.mark.asyncio
    async def test_maintain_consistency(self, system):
        """Test maintaining consistency across languages"""
        consistency = await system.maintain_consistency(
            novel_id=100,
            language_versions=[Language.ZH_CN, Language.EN_US, Language.JA_JP]
        )

        assert "consistency_score" in consistency
        assert 0 <= consistency["consistency_score"] <= 1


class TestMultilingualQualityAssurance:
    """Test multilingual quality assurance"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def qa(self, mock_db_session):
        return MultilingualQualityAssurance(mock_db_session)

    @pytest.mark.asyncio
    async def test_check_chinese_quality(self, qa):
        """Test checking Chinese content quality"""
        content = "这是一个很好的章节"

        quality = await qa.check_language_quality(content, Language.ZH_CN)

        assert "score" in quality
        assert quality["score"] > 0

    @pytest.mark.asyncio
    async def test_check_japanese_quality(self, qa):
        """Test checking Japanese content quality"""
        content = "これは良い章です"

        quality = await qa.check_language_quality(content, Language.JA_JP)

        assert "score" in quality
        assert "honorifics" in quality

    @pytest.mark.asyncio
    async def test_check_korean_quality(self, qa):
        """Test checking Korean content quality"""
        content = "이것은 좋은 장입니다"

        quality = await qa.check_language_quality(content, Language.KO_KR)

        assert "score" in quality
        assert "honorifics" in quality

    @pytest.mark.asyncio
    async def test_check_english_quality(self, qa):
        """Test checking English content quality"""
        content = "This is a good chapter"

        quality = await qa.check_language_quality(content, Language.EN_US)

        assert "score" in quality
        assert quality["score"] > 0.5


class TestTranslationContext:
    """Test translation context model"""

    def test_create_translation_context(self):
        """Test creating translation context"""
        context = TranslationContext(
            source_language=Language.ZH_CN,
            target_language=Language.EN_US,
            cultural_notes=["武侠文化", "江湖概念"],
            untranslatable_terms={"江湖": "martial arts world"},
            adaptation_needed=["门派名称", "武功招式"]
        )

        assert context.source_language == Language.ZH_CN
        assert context.target_language == Language.EN_US
        assert len(context.cultural_notes) == 2


class TestIntegration:
    """Integration tests for multilingual support"""

    @pytest.mark.asyncio
    async def test_full_multilingual_generation_workflow(self):
        """Test complete multilingual generation workflow"""
        assert True  # Placeholder

    @pytest.mark.asyncio
    async def test_cross_language_novel_consistency(self):
        """Test consistency across language versions"""
        assert True  # Placeholder

    @pytest.mark.asyncio
    async def test_cultural_adaptation_preservation(self):
        """Test cultural adaptation while preserving meaning"""
        assert True  # Placeholder
