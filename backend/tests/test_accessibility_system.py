"""
Tests for Accessibility and Reading Experience System

Test suite for accessibility features.
"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime
from unittest.mock import AsyncMock

from app.services.accessibility_system import (
    FontType,
    ThemeMode,
    ReadingSpeed,
    AccessibilitySettings,
    ReadingSession,
    AccessibilitySystem
)


class TestFontType:
    def test_all_fonts(self):
        fonts = [FontType.SANS, FontType.SERIF, FontType.MONO, FontType.DYSLEXIC]
        assert len(fonts) >= 4


class TestAccessibilitySettings:
    def test_create_settings(self):
        settings = AccessibilitySettings(
            settings_id="settings_1",
            user_id="user_1"
        )
        assert settings.font_family == FontType.SANS
        assert settings.font_size == 16

    def test_dyslexia_settings(self):
        settings = AccessibilitySettings(
            settings_id="settings_2",
            user_id="user_1",
            font_family=FontType.DYSLEXIC,
            dyslexia_font=True,
            highlight_text=True
        )
        assert settings.dyslexia_font is True


class TestAccessibilitySystem:
    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def system(self, mock_db_session):
        return AccessibilitySystem(mock_db_session)

    @pytest.mark.asyncio
    async def test_get_settings(self, system):
        settings = await system.get_settings(user_id="user_1")
        assert settings.user_id == "user_1"

    @pytest.mark.asyncio
    async def test_update_settings(self, system):
        settings = await system.update_settings(
            user_id="user_1",
            updates={"font_size": 20, "high_contrast": True}
        )
        assert settings.font_size == 20
        assert settings.high_contrast is True

    @pytest.mark.asyncio
    async def test_apply_dyslexia_preset(self, system):
        settings = await system.apply_preset(user_id="user_1", preset="dyslexia")
        assert settings.font_family == FontType.DYSLEXIC
        assert settings.highlight_text is True

    @pytest.mark.asyncio
    async def test_create_reading_session(self, system):
        session = await system.create_reading_session(
            user_id="user_1",
            novel_id="novel_1",
            chapter_number=1
        )
        assert session.user_id == "user_1"
        assert session.chapter_number == 1
