"""Tests for Reading Mode System"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from unittest.mock import AsyncMock
from app.services.reading_mode_system import (
    ThemeMode,
    ScrollMode,
    FocusMode,
    ReadingPreferences,
    ReadingSession,
    ReadingProgress,
    ThemePreset,
    ReadingStatistic,
    ReadingModeSystem
)


class TestThemeMode:
    def test_all_modes(self):
        assert ThemeMode.LIGHT == "light"
        assert ThemeMode.DARK == "dark"
        assert ThemeMode.SEPIA == "sepia"
        assert ThemeMode.NIGHT == "night"
        assert ThemeMode.HIGH_CONTRAST == "high_contrast"
        assert ThemeMode.EYE_COMFORT == "eye_comfort"
        assert ThemeMode.CUSTOM == "custom"


class TestScrollMode:
    def test_all_modes(self):
        assert ScrollMode.PAGINATED == "paginated"
        assert ScrollMode.CONTINUOUS == "continuous"
        assert ScrollMode.INFINITY == "infinity"


class TestFocusMode:
    def test_all_modes(self):
        assert FocusMode.NORMAL == "normal"
        assert FocusMode.FOCUS == "focus"
        assert FocusMode.IMMERSIVE == "immersive"
        assert FocusMode.DISTRACTION_FREE == "distraction_free"


class TestReadingPreferences:
    def test_create_preferences(self):
        prefs = ReadingPreferences(
            preference_id="pref_1",
            user_id="user_1",
            theme_mode=ThemeMode.DARK
        )
        assert prefs.theme_mode == ThemeMode.DARK


class TestReadingSession:
    def test_create_session(self):
        session = ReadingSession(
            session_id="session_1",
            user_id="user_1",
            novel_id="novel_1",
            start_chapter=5
        )
        assert session.start_chapter == 5


class TestReadingProgress:
    def test_create_progress(self):
        progress = ReadingProgress(
            progress_id="progress_1",
            user_id="user_1",
            novel_id="novel_1"
        )
        assert progress.completion_percentage == 0.0


class TestThemePreset:
    def test_create_preset(self):
        preset = ThemePreset(
            preset_id="preset_1",
            name="Night Mode",
            theme_mode=ThemeMode.DARK
        )
        assert preset.name == "Night Mode"


class TestReadingStatistic:
    def test_create_statistic(self):
        stat = ReadingStatistic(
            stat_id="stat_1",
            user_id="user_1",
            novel_id="novel_1"
        )
        assert stat.total_reading_time == 0


# Async tests

@pytest.mark.asyncio
async def test_get_preferences():
    system = ReadingModeSystem(AsyncMock())
    prefs = await system.get_preferences("user_1")
    assert prefs.user_id == "user_1"


@pytest.mark.asyncio
async def test_update_preferences():
    system = ReadingModeSystem(AsyncMock())
    prefs = await system.update_preferences("user_1", {"font_size": 18})
    assert prefs.user_id == "user_1"


@pytest.mark.asyncio
async def test_set_theme_mode():
    system = ReadingModeSystem(AsyncMock())
    prefs = await system.set_theme_mode("user_1", ThemeMode.DARK)
    assert prefs.theme_mode == ThemeMode.DARK


@pytest.mark.asyncio
async def test_adjust_font_size():
    system = ReadingModeSystem(AsyncMock())
    prefs = await system.adjust_font_size("user_1", 20)
    assert prefs.font_size == 20


@pytest.mark.asyncio
async def test_set_focus_mode():
    system = ReadingModeSystem(AsyncMock())
    prefs = await system.set_focus_mode("user_1", FocusMode.IMMERSIVE)
    assert prefs.focus_mode == FocusMode.IMMERSIVE


@pytest.mark.asyncio
async def test_start_reading_session():
    system = ReadingModeSystem(AsyncMock())
    session = await system.start_reading_session("user_1", "novel_1", 5)
    assert session.current_chapter == 5


@pytest.mark.asyncio
async def test_end_reading_session():
    system = ReadingModeSystem(AsyncMock())
    session = await system.end_reading_session("session_1", 10, 0.75)
    assert session.ended_at is not None


@pytest.mark.asyncio
async def test_get_reading_progress():
    system = ReadingModeSystem(AsyncMock())
    progress = await system.get_reading_progress("user_1", "novel_1")
    assert progress.user_id == "user_1"


@pytest.mark.asyncio
async def test_save_reading_position():
    system = ReadingModeSystem(AsyncMock())
    progress = await system.save_reading_position("user_1", "novel_1", 10, 0.5)
    assert progress.current_chapter == 10


@pytest.mark.asyncio
async def test_add_bookmark():
    system = ReadingModeSystem(AsyncMock())
    result = await system.add_bookmark("user_1", "novel_1", 5, 0.3, "Great scene!")
    assert result is True


@pytest.mark.asyncio
async def test_add_highlight():
    system = ReadingModeSystem(AsyncMock())
    result = await system.add_highlight("user_1", "novel_1", 5, 0.1, 0.2, "Amazing quote", "yellow")
    assert result is True


@pytest.mark.asyncio
async def test_add_note():
    system = ReadingModeSystem(AsyncMock())
    result = await system.add_note("user_1", "novel_1", 5, 0.5, "My thoughts here")
    assert result is True


@pytest.mark.asyncio
async def test_get_theme_presets():
    system = ReadingModeSystem(AsyncMock())
    presets = await system.get_theme_presets("user_1")
    assert isinstance(presets, list)


@pytest.mark.asyncio
async def test_create_custom_theme():
    system = ReadingModeSystem(AsyncMock())
    theme = await system.create_custom_theme("user_1", "My Theme", {"background": "#000"})
    assert theme.name == "My Theme"


@pytest.mark.asyncio
async def test_get_reading_statistics():
    system = ReadingModeSystem(AsyncMock())
    stats = await system.get_reading_statistics("user_1", "novel_1")
    assert stats.user_id == "user_1"


@pytest.mark.asyncio
async def test_calculate_reading_time():
    system = ReadingModeSystem(AsyncMock())
    time = await system.calculate_reading_time("novel_1", "user_1", 250)
    assert isinstance(time, int)


@pytest.mark.asyncio
async def test_get_continue_point():
    system = ReadingModeSystem(AsyncMock())
    chapter, position = await system.get_continue_point("user_1", "novel_1")
    assert isinstance(chapter, int)


@pytest.mark.asyncio
async def test_export_reading_data():
    system = ReadingModeSystem(AsyncMock())
    data = await system.export_reading_data("user_1", "novel_1")
    assert isinstance(data, dict)


@pytest.mark.asyncio
async def test_sync_reading_position():
    system = ReadingModeSystem(AsyncMock())
    result = await system.sync_reading_position("user_1", "novel_1", "device_123")
    assert result is True


@pytest.mark.asyncio
async def test_suggest_font_size():
    system = ReadingModeSystem(AsyncMock())
    size = await system.suggest_font_size("user_1", "mobile")
    assert size == 16


@pytest.mark.asyncio
async def test_apply_accessibility_preset():
    system = ReadingModeSystem(AsyncMock())
    prefs = await system.apply_accessibility_preset("user_1", "dyslexic")
    assert prefs.user_id == "user_1"


@pytest.mark.asyncio
async def test_get_reading_goals():
    system = ReadingModeSystem(AsyncMock())
    goals = await system.get_reading_goals("user_1", "novel_1")
    assert isinstance(goals, dict)


@pytest.mark.asyncio
async def test_set_reading_goal():
    system = ReadingModeSystem(AsyncMock())
    result = await system.set_reading_goal("user_1", "novel_1", 3)
    assert result is True


@pytest.mark.asyncio
async def test_generate_reading_report():
    system = ReadingModeSystem(AsyncMock())
    report = await system.generate_reading_report("user_1", "novel_1")
    assert isinstance(report, dict)
