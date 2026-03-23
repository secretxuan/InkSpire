"""Tests for Internationalization System"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from unittest.mock import AsyncMock
from app.services.internationalization_system import (
    LocalizedGenre,
    TranslationMemory,
    LocalizedPrompt,
    TranslationJob,
    Language,
    TranslationQuality,
    InternationalizationSystem
)


class TestLanguage:
    def test_all_languages(self):
        assert Language.CHINESE == "zh"
        assert Language.ENGLISH == "en"
        assert Language.SPANISH == "es"
        assert Language.FRENCH == "fr"
        assert Language.GERMAN == "de"
        assert Language.JAPANESE == "ja"
        assert Language.KOREAN == "ko"
        assert Language.PORTUGUESE == "pt"
        assert Language.RUSSIAN == "ru"
        assert Language.ITALIAN == "it"


class TestTranslationQuality:
    def test_all_qualities(self):
        assert TranslationQuality.EXCELLENT == "excellent"
        assert TranslationQuality.GOOD == "good"
        assert TranslationQuality.FAIR == "fair"
        assert TranslationQuality.POOR == "poor"


class TestLocalizedGenre:
    def test_create_localized_genre(self):
        genre = LocalizedGenre(
            localized_id="loc_1",
            genre_id="fantasy",
            language=Language.CHINESE,
            localized_name="奇幻",
            localized_conventions=["魔法系统", "龙与骑士"]
        )
        assert genre.language == Language.CHINESE
        assert genre.localized_name == "奇幻"


class TestTranslationMemory:
    def test_create_memory(self):
        memory = TranslationMemory(
            memory_id="mem_1",
            source_text="Hello",
            source_language=Language.ENGLISH,
            target_text="你好",
            target_language=Language.CHINESE,
            quality=TranslationQuality.EXCELLENT
        )
        assert memory.source_language == Language.ENGLISH
        assert memory.target_language == Language.CHINESE


class TestLocalizedPrompt:
    def test_create_localized_prompt(self):
        prompt = LocalizedPrompt(
            prompt_id="loc_1",
            original_prompt_id="prompt_1",
            language=Language.JAPANESE,
            localized_template="日本語のプロンプト"
        )
        assert prompt.language == Language.JAPANESE


class TestTranslationJob:
    def test_create_translation_job(self):
        job = TranslationJob(
            job_id="trans_1",
            novel_id="novel_1",
            source_language=Language.CHINESE,
            target_language=Language.ENGLISH,
            translate_full_novel=True,
            total_chapters=50
        )
        assert job.source_language == Language.CHINESE
        assert job.target_language == Language.ENGLISH
        assert job.total_chapters == 50


@pytest.mark.asyncio
async def test_get_localized_genre():
    system = InternationalizationSystem(AsyncMock())
    genre = await system.get_localized_genre("fantasy", Language.CHINESE)
    # Returns None if not found
    assert genre is None


@pytest.mark.asyncio
async def test_translate_text():
    system = InternationalizationSystem(AsyncMock())
    translated = await system.translate_text("Hello", Language.ENGLISH, Language.CHINESE)
    assert isinstance(translated, str)


@pytest.mark.asyncio
async def test_translate_chapter():
    system = InternationalizationSystem(AsyncMock())
    translated = await system.translate_chapter("chapter_1", Language.ENGLISH)
    assert isinstance(translated, str)


@pytest.mark.asyncio
async def test_create_translation_job():
    system = InternationalizationSystem(AsyncMock())
    job = await system.create_translation_job("novel_1", Language.CHINESE, Language.ENGLISH, True)
    assert job.novel_id == "novel_1"
    assert job.translate_full_novel is True


@pytest.mark.asyncio
async def test_get_translation_progress():
    system = InternationalizationSystem(AsyncMock())
    progress = await system.get_translation_progress("trans_1")
    assert "status" in progress
    assert "progress" in progress


@pytest.mark.asyncio
async def test_save_to_translation_memory():
    system = InternationalizationSystem(AsyncMock())
    memory = await system.save_to_translation_memory("Hello", "你好", Language.ENGLISH, Language.CHINESE)
    assert memory.source_text == "Hello"
    assert memory.target_text == "你好"


@pytest.mark.asyncio
async def test_get_from_translation_memory():
    system = InternationalizationSystem(AsyncMock())
    memory = await system.get_from_translation_memory("Hello", Language.ENGLISH, Language.CHINESE)
    # Returns None if not found
    assert memory is None


@pytest.mark.asyncio
async def test_localize_prompt():
    system = InternationalizationSystem(AsyncMock())
    prompt = await system.localize_prompt("prompt_1", Language.JAPANESE)
    assert prompt.language == Language.JAPANESE


@pytest.mark.asyncio
async def test_get_supported_languages():
    system = InternationalizationSystem(AsyncMock())
    languages = await system.get_supported_languages()
    assert isinstance(languages, list)
    assert Language.CHINESE in languages
    assert Language.ENGLISH in languages


@pytest.mark.asyncio
async def test_detect_language():
    system = InternationalizationSystem(AsyncMock())
    detected = await system.detect_language("这是一段中文")
    assert detected == Language.CHINESE


@pytest.mark.asyncio
async def test_adapt_to_literary_tradition():
    system = InternationalizationSystem(AsyncMock())
    adapted = await system.adapt_to_literary_tradition("Text", Language.JAPANESE, "fantasy")
    assert isinstance(adapted, str)


@pytest.mark.asyncio
async def test_get_localized_ui_strings():
    system = InternationalizationSystem(AsyncMock())
    strings = await system.get_localized_ui_strings(Language.CHINESE)
    assert isinstance(strings, dict)


@pytest.mark.asyncio
async def test_validate_translation_quality():
    system = InternationalizationSystem(AsyncMock())
    quality, issues = await system.validate_translation_quality("Hello", "你好", Language.ENGLISH, Language.CHINESE)
    assert quality == TranslationQuality.GOOD
    assert isinstance(issues, list)


@pytest.mark.asyncio
async def test_get_cultural_notes():
    system = InternationalizationSystem(AsyncMock())
    notes = await system.get_cultural_notes("fantasy", Language.JAPANESE)
    assert isinstance(notes, list)


@pytest.mark.asyncio
async def test_suggest_local_adaptations():
    system = InternationalizationSystem(AsyncMock())
    suggestions = await system.suggest_local_adaptations("novel_1", Language.ENGLISH)
    assert isinstance(suggestions, list)


@pytest.mark.asyncio
async def test_create_parallel_text():
    system = InternationalizationSystem(AsyncMock())
    result = await system.create_parallel_text("chapter_1", "Translated text", Language.ENGLISH)
    assert result is True


@pytest.mark.asyncio
async def test_export_localized_version():
    system = InternationalizationSystem(AsyncMock())
    path = await system.export_localized_version("novel_1", Language.ENGLISH, "pdf")
    # Returns None if export fails
    assert path is None


@pytest.mark.asyncio
async def test_get_language_specific_tropes():
    system = InternationalizationSystem(AsyncMock())
    tropes = await system.get_language_specific_tropes("fantasy", Language.JAPANESE)
    assert isinstance(tropes, list)
