"""Tests for Voice System"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from unittest.mock import AsyncMock
from app.services.voice_system import (
    VoiceInput,
    Transcription,
    AudioGeneration,
    VoiceProfile,
    Voice,
    AudioQuality,
    TranscriptionStatus,
    VoiceSystem
)


class TestVoice:
    def test_all_voices(self):
        assert Voice.MALE_1 == "male_1"
        assert Voice.MALE_2 == "male_2"
        assert Voice.FEMALE_1 == "female_1"
        assert Voice.FEMALE_2 == "female_2"
        assert Voice.NEUTRAL == "neutral"


class TestAudioQuality:
    def test_all_qualities(self):
        assert AudioQuality.LOW == "low"
        assert AudioQuality.MEDIUM == "medium"
        assert AudioQuality.HIGH == "high"


class TestTranscriptionStatus:
    def test_all_statuses(self):
        assert TranscriptionStatus.PENDING == "pending"
        assert TranscriptionStatus.IN_PROGRESS == "in_progress"
        assert TranscriptionStatus.COMPLETED == "completed"
        assert TranscriptionStatus.FAILED == "failed"


class TestVoiceInput:
    def test_create_input(self):
        input_data = VoiceInput(
            input_id="input_1",
            user_id="user_1",
            audio_data="base64data...",
            duration=30.5,
            language="zh"
        )
        assert input_data.duration == 30.5
        assert input_data.language == "zh"


class TestTranscription:
    def test_create_transcription(self):
        transcription = Transcription(
            transcription_id="trans_1",
            input_id="input_1",
            transcribed_text="这是一段测试文本",
            confidence=0.95
        )
        assert transcription.transcribed_text == "这是一段测试文本"
        assert transcription.confidence == 0.95


class TestAudioGeneration:
    def test_create_generation(self):
        generation = AudioGeneration(
            generation_id="audio_1",
            text_id="chapter_1",
            text="Chapter content here",
            voice=Voice.FEMALE_1,
            speed=1.2
        )
        assert generation.voice == Voice.FEMALE_1
        assert generation.speed == 1.2


class TestVoiceProfile:
    def test_create_profile(self):
        profile = VoiceProfile(
            profile_id="voice_1",
            character_id="char_1",
            novel_id="novel_1",
            voice_type=Voice.MALE_1,
            emphasis="energetic"
        )
        assert profile.character_id == "char_1"
        assert profile.emphasis == "energetic"


@pytest.mark.asyncio
async def test_transcribe_voice_input():
    system = VoiceSystem(AsyncMock())
    transcription = await system.transcribe_voice_input("audio_data", "user_1", "zh")
    assert transcription.status == TranscriptionStatus.PENDING


@pytest.mark.asyncio
async def test_generate_speech():
    system = VoiceSystem(AsyncMock())
    audio = await system.generate_speech("Hello world", Voice.FEMALE_1, 1.0, AudioQuality.HIGH)
    assert audio.text == "Hello world"
    assert audio.voice == Voice.FEMALE_1


@pytest.mark.asyncio
async def test_generate_chapter_audio():
    system = VoiceSystem(AsyncMock())
    audio = await system.generate_chapter_audio("chapter_1")
    assert audio.text_id == "chapter_1"


@pytest.mark.asyncio
async def test_create_character_voice_profile():
    system = VoiceSystem(AsyncMock())
    profile = await system.create_character_voice_profile("char_1", "novel_1", Voice.MALE_2, {})
    assert profile.character_id == "char_1"
    assert profile.voice_type == Voice.MALE_2


@pytest.mark.asyncio
async def test_generate_dialogue_audio():
    system = VoiceSystem(AsyncMock())
    profile = VoiceProfile(
        profile_id="voice_1",
        character_id="char_1",
        novel_id="novel_1",
        voice_type=Voice.FEMALE_1
    )
    audio = await system.generate_dialogue_audio("Hello!", profile)
    assert audio.text == "Hello!"


@pytest.mark.asyncio
async def test_batch_generate_audio():
    system = VoiceSystem(AsyncMock())
    audios = await system.batch_generate_audio(["chapter_1", "chapter_2"], Voice.NEUTRAL)
    assert isinstance(audios, list)


@pytest.mark.asyncio
async def test_get_transcription_progress():
    system = VoiceSystem(AsyncMock())
    progress = await system.get_transcription_progress("trans_1")
    assert "status" in progress
    assert "progress" in progress


@pytest.mark.asyncio
async def test_get_audio_generation_progress():
    system = VoiceSystem(AsyncMock())
    progress = await system.get_audio_generation_progress("audio_1")
    assert "status" in progress
    assert "duration_so_far" in progress


@pytest.mark.asyncio
async def test_optimize_voice_settings():
    system = VoiceSystem(AsyncMock())
    settings = await system.optimize_voice_settings("Chapter text", "children")
    assert "voice" in settings
    assert "speed" in settings


@pytest.mark.asyncio
async def test_detect_speaker():
    system = VoiceSystem(AsyncMock())
    speakers = await system.detect_speaker("audio_data")
    assert isinstance(speakers, list)


@pytest.mark.asyncio
async def test_add_pauses_for_emphasis():
    system = VoiceSystem(AsyncMock())
    text_with_pauses = await system.add_pauses_for_emphasis("Important text here", "automatic")
    assert isinstance(text_with_pauses, str)


@pytest.mark.asyncio
async def test_generate_audiobook_metadata():
    system = VoiceSystem(AsyncMock())
    metadata = await system.generate_audiobook_metadata("novel_1")
    assert "title" in metadata
    assert "chapters" in metadata


@pytest.mark.asyncio
async def test_validate_pronunciation():
    system = VoiceSystem(AsyncMock())
    issues = await system.validate_pronunciation("Text to validate", "en")
    assert isinstance(issues, list)


@pytest.mark.asyncio
async def test_create_voice_preview():
    system = VoiceSystem(AsyncMock())
    preview = await system.create_voice_preview(Voice.FEMALE_1, "Sample text")
    assert preview.voice == Voice.FEMALE_1


@pytest.mark.asyncio
async def test_analyze_speaking_patterns():
    system = VoiceSystem(AsyncMock())
    patterns = await system.analyze_speaking_patterns("user_1")
    assert "avg_speed" in patterns
    assert "common_phrases" in patterns


@pytest.mark.asyncio
async def test_suggest_voice_for_character():
    system = VoiceSystem(AsyncMock())
    voice = await system.suggest_voice_for_character("char_1", "A brave hero")
    assert isinstance(voice, Voice)
