"""
Intelligent Accessibility and Reading Experience System

This system provides accessibility features and reading customization.
"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import random

from sqlalchemy.ext.asyncio import AsyncSession


class FontType(str, Enum):
    """Font options"""
    SANS = "sans"
    SERIF = "serif"
    MONO = "mono"
    DYSLEXIC = "dyslexic"
    CUSTOM = "custom"


class ThemeMode(str, Enum):
    """Theme modes"""
    LIGHT = "light"
    DARK = "dark"
    SEPIA = "sepia"
    HIGH_CONTRAST = "high_contrast"
    CUSTOM = "custom"


class ReadingSpeed(str, Enum):
    """Reading speed presets"""
    SLOW = "slow"  # 100 wpm
    NORMAL = "normal"  # 200 wpm
    FAST = "fast"  # 400 wpm
    CUSTOM = "custom"


@dataclass
class AccessibilitySettings:
    """User's accessibility settings"""
    settings_id: str
    user_id: str

    # Font
    font_family: FontType = FontType.SANS
    font_size: int = 16  # px
    line_height: float = 1.6
    letter_spacing: float = 0.0
    word_spacing: float = 0.0

    # Theme
    theme_mode: ThemeMode = ThemeMode.LIGHT
    background_color: str = "#FFFFFF"
    text_color: str = "#000000"
    custom_css: str = ""

    # Text-to-speech
    tts_enabled: bool = False
    tts_voice: str = "default"
    tts_speed: float = 1.0  # 0.5 to 2.0

    # Reading
    auto_scroll: bool = False
    scroll_speed: ReadingSpeed = ReadingSpeed.NORMAL

    # Accessibility
    high_contrast: bool = False
    reduced_motion: bool = False
    screen_reader_support: bool = False

    # Dyslexia support
    dyslexia_font: bool = False
    highlight_text: bool = False

    # Metadata
    updated_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class ReadingSession:
    """Active reading session"""
    session_id: str
    user_id: str
    novel_id: str

    # Progress
    current_position: int = 0
    chapter_number: int = 1
    percentage: float = 0.0

    # Settings snapshot
    settings: AccessibilitySettings = field(default_factory=AccessibilitySettings)

    # Time tracking
    time_spent_seconds: int = 0
    estimated_time_remaining: int = 0

    # Status
    active: bool = True
    paused: bool = False

    # Metadata
    started_at: datetime = field(default_factory=datetime.utcnow)


class AccessibilitySystem:
    """Main accessibility system"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_settings(
        self,
        user_id: str
    ) -> AccessibilitySettings:
        """Get user's accessibility settings"""

        return AccessibilitySettings(
            settings_id=f"settings_{random.randint(1000, 9999)}",
            user_id=user_id
        )

    async def update_settings(
        self,
        user_id: str,
        updates: Dict[str, Any]
    ) -> AccessibilitySettings:
        """Update accessibility settings"""

        settings = await self.get_settings(user_id)

        for key, value in updates.items():
            if hasattr(settings, key):
                setattr(settings, key, value)

        settings.updated_at = datetime.utcnow()

        return settings

    async def apply_preset(
        self,
        user_id: str,
        preset: str
    ) -> AccessibilitySettings:
        """Apply accessibility preset"""

        settings = await self.get_settings(user_id)

        presets = {
            "dyslexia": {
                "font_family": FontType.DYSLEXIC,
                "font_size": 18,
                "line_height": 2.0,
                "highlight_text": True
            },
            "low_vision": {
                "font_size": 24,
                "theme_mode": ThemeMode.HIGH_CONTRAST,
                "high_contrast": True
            },
            "default": {
                "font_family": FontType.SANS,
                "font_size": 16,
                "line_height": 1.6,
                "theme_mode": ThemeMode.LIGHT
            }
        }

        if preset in presets:
            for key, value in presets[preset].items():
                if hasattr(settings, key):
                    setattr(settings, key, value)

        return settings

    async def create_reading_session(
        self,
        user_id: str,
        novel_id: str,
        chapter_number: int = 1
    ) -> ReadingSession:
        """Create reading session with accessibility settings"""

        settings = await self.get_settings(user_id)

        session = ReadingSession(
            session_id=f"session_{random.randint(1000, 9999)}",
            user_id=user_id,
            novel_id=novel_id,
            chapter_number=chapter_number,
            settings=settings
        )

        return session

    async def update_reading_progress(
        self,
        session_id: str,
        position: int,
        time_spent: int
    ) -> ReadingSession:
        """Update reading progress"""

        return ReadingSession(
            session_id=session_id,
            user_id="",
            novel_id="",
            current_position=position,
            time_spent_seconds=time_spent
        )
