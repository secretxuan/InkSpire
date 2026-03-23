"""Reading Mode System"""

from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import random
from sqlalchemy.ext.asyncio import AsyncSession


class ThemeMode(str, Enum):
    LIGHT = "light"
    DARK = "dark"
    SEPIA = "sepia"
    NIGHT = "night"
    HIGH_CONTRAST = "high_contrast"
    EYE_COMFORT = "eye_comfort"
    CUSTOM = "custom"


class ScrollMode(str, Enum):
    PAGINATED = "paginated"  # 分页
    CONTINUOUS = "continuous"  # 连续滚动
    INFINITY = "infinity"  # 无限滚动


class FocusMode(str, Enum):
    NORMAL = "normal"
    FOCUS = "focus"  # 隐藏 distractions
    IMMERSIVE = "immersive"  # 全屏沉浸
    DISTRACTION_FREE = "distraction_free"


@dataclass
class ReadingPreferences:
    """User's reading preferences"""
    preference_id: str
    user_id: str

    # Theme
    theme_mode: ThemeMode = ThemeMode.LIGHT
    custom_theme: Dict[str, str] = field(default_factory=dict)  # For custom themes

    # Font
    font_family: str = "Georgia"
    font_size: int = 16
    line_height: float = 1.6
    letter_spacing: float = 0.0

    # Layout
    margin_width: str = "medium"  # "narrow", "medium", "wide"
    paragraph_spacing: float = 1.0
    text_alignment: str = "left"  # "left", "justify"

    # Display
    scroll_mode: ScrollMode = ScrollMode.CONTINUOUS
    focus_mode: FocusMode = FocusMode.NORMAL

    # Features
    auto_bookmark: bool = True
    show_progress_bar: bool = True
    show_chapter_titles: bool = True
    enable_tts: bool = False

    # Accessibility
    dyslexic_font: bool = False
    high_contrast_text: bool = False

    updated_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class ReadingSession:
    """A reading session"""
    session_id: str
    user_id: str
    novel_id: str

    # Start
    started_at: datetime = field(default_factory=datetime.utcnow)
    start_chapter: int = 0
    start_position: int = 0

    # Progress
    current_chapter: int = 0
    current_position: int = 0
    pages_read: int = 0
    time_spent_minutes: int = 0

    # End
    ended_at: Optional[datetime] = None
    end_chapter: Optional[int] = None
    finished_chapter: bool = False

    # Mode used
    theme_used: ThemeMode = ThemeMode.LIGHT
    font_size_used: int = 16


@dataclass
class ReadingProgress:
    """Reading progress tracking"""
    progress_id: str
    user_id: str
    novel_id: str

    # Overall
    total_chapters: int = 0
    chapters_completed: int = 0
    completion_percentage: float = 0.0

    # Current position
    current_chapter: int = 0
    current_position: float = 0.0  # 0-1 (progress through chapter)

    # Bookmarks
    bookmarks: List[Dict] = field(default_factory=list)  # {chapter, position, note, created_at}

    # Highlights
    highlights: List[Dict] = field(default_factory=list)  # {chapter, position, text, color, created_at}

    # Notes
    notes: List[Dict] = field(default_factory=list)  # {chapter, position, text, created_at}

    # Reading speed
    avg_reading_speed: float = 0.0  # words per minute
    estimated_time_remaining: int = 0  # minutes

    # Last read
    last_read_chapter: int = 0
    last_read_position: float = 0.0
    last_read_at: Optional[datetime] = None


@dataclass
class ThemePreset:
    """A theme preset"""
    preset_id: str
    name: str
    theme_mode: ThemeMode

    # Colors
    background_color: str = "#ffffff"
    text_color: str = "#000000"
    accent_color: str = "#007bff"
    link_color: str = "#007bff"
    quote_color: str = "#6c757d"

    # Fonts
    heading_font: str = "Georgia"
    body_font: str = "Georgia"
    mono_font: str = "Courier New"

    # Accessibility
    wcag_aa_compliant: bool = True
    wcag_aaa_compliant: bool = False


@dataclass
class ReadingStatistic:
    """Reading statistics"""
    stat_id: str
    user_id: str
    novel_id: str

    # Time
    total_reading_time: int = 0  # minutes
    total_sessions: int = 0
    avg_session_length: float = 0.0

    # Completion
    fastest_completion: int = 0  # days
    current_streak: int = 0  # consecutive days

    # Engagement
    highlights_count: int = 0
    bookmarks_count: int = 0
    notes_count: int = 0

    # Preferences used
    favorite_theme: ThemeMode = ThemeMode.LIGHT
    favorite_font_size: int = 16


class ReadingModeSystem:
    """Reading mode system"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_preferences(
        self,
        user_id: str
    ) -> ReadingPreferences:
        """Get user's reading preferences"""
        return ReadingPreferences(
            preference_id=f"pref_{random.randint(1000, 9999)}",
            user_id=user_id
        )

    async def update_preferences(
        self,
        user_id: str,
        updates: Dict
    ) -> ReadingPreferences:
        """Update reading preferences"""
        return ReadingPreferences(
            preference_id=f"pref_{random.randint(1000, 9999)}",
            user_id=user_id
        )

    async def set_theme_mode(
        self,
        user_id: str,
        theme_mode: ThemeMode
    ) -> ReadingPreferences:
        """Set theme mode"""
        return ReadingPreferences(
            preference_id=f"pref_{random.randint(1000, 9999)}",
            user_id=user_id,
            theme_mode=theme_mode
        )

    async def adjust_font_size(
        self,
        user_id: str,
        font_size: int
    ) -> ReadingPreferences:
        """Adjust font size"""
        return ReadingPreferences(
            preference_id=f"pref_{random.randint(1000, 9999)}",
            user_id=user_id,
            font_size=font_size
        )

    async def set_focus_mode(
        self,
        user_id: str,
        focus_mode: FocusMode
    ) -> ReadingPreferences:
        """Set focus mode"""
        return ReadingPreferences(
            preference_id=f"pref_{random.randint(1000, 9999)}",
            user_id=user_id,
            focus_mode=focus_mode
        )

    async def start_reading_session(
        self,
        user_id: str,
        novel_id: str,
        chapter_number: int
    ) -> ReadingSession:
        """Start a reading session"""
        return ReadingSession(
            session_id=f"session_{random.randint(1000, 9999)}",
            user_id=user_id,
            novel_id=novel_id,
            current_chapter=chapter_number,
            start_chapter=chapter_number
        )

    async def end_reading_session(
        self,
        session_id: str,
        current_chapter: int,
        current_position: int
    ) -> ReadingSession:
        """End reading session"""
        return ReadingSession(
            session_id=session_id,
            user_id="",
            novel_id="",
            ended_at=datetime.utcnow(),
            current_chapter=current_chapter
        )

    async def get_reading_progress(
        self,
        user_id: str,
        novel_id: str
    ) -> ReadingProgress:
        """Get reading progress"""
        return ReadingProgress(
            progress_id=f"progress_{random.randint(1000, 9999)}",
            user_id=user_id,
            novel_id=novel_id
        )

    async def save_reading_position(
        self,
        user_id: str,
        novel_id: str,
        chapter_number: int,
        position: float
    ) -> ReadingProgress:
        """Save reading position"""
        return ReadingProgress(
            progress_id=f"progress_{random.randint(1000, 9999)}",
            user_id=user_id,
            novel_id=novel_id,
            current_chapter=chapter_number,
            current_position=position
        )

    async def add_bookmark(
        self,
        user_id: str,
        novel_id: str,
        chapter_number: int,
        position: float,
        note: str = ""
    ) -> bool:
        """Add a bookmark"""
        return True

    async def add_highlight(
        self,
        user_id: str,
        novel_id: str,
        chapter_number: int,
        start_position: float,
        end_position: float,
        text: str,
        color: str = "yellow"
    ) -> bool:
        """Add a highlight"""
        return True

    async def add_note(
        self,
        user_id: str,
        novel_id: str,
        chapter_number: int,
        position: float,
        text: str
    ) -> bool:
        """Add a note"""
        return True

    async def get_theme_presets(
        self,
        user_id: str
    ) -> List[ThemePreset]:
        """Get available theme presets"""
        return []

    async def create_custom_theme(
        self,
        user_id: str,
        name: str,
        colors: Dict[str, str]
    ) -> ThemePreset:
        """Create custom theme"""
        return ThemePreset(
            preset_id=f"theme_{random.randint(1000, 9999)}",
            name=name,
            theme_mode=ThemeMode.CUSTOM
        )

    async def get_reading_statistics(
        self,
        user_id: str,
        novel_id: str
    ) -> ReadingStatistic:
        """Get reading statistics"""
        return ReadingStatistic(
            stat_id=f"stat_{random.randint(1000, 9999)}",
            user_id=user_id,
            novel_id=novel_id
        )

    async def calculate_reading_time(
        self,
        novel_id: str,
        user_id: str,
        words_per_minute: Optional[float] = None
    ) -> int:
        """Calculate estimated reading time in minutes"""
        return 0

    async def get_continue_point(
        self,
        user_id: str,
        novel_id: str
    ) -> Tuple[int, float]:
        """Get where to continue reading"""
        return 0, 0.0

    async def export_reading_data(
        self,
        user_id: str,
        novel_id: str
    ) -> Dict:
        """Export reading data (highlights, notes, bookmarks)"""
        return {
            "highlights": [],
            "notes": [],
            "bookmarks": [],
            "progress": {}
        }

    async def sync_reading_position(
        self,
        user_id: str,
        novel_id: str,
        device_id: str
    ) -> bool:
        """Sync reading position across devices"""
        return True

    async def suggest_font_size(
        self,
        user_id: str,
        screen_size: str
    ) -> int:
        """Suggest optimal font size for screen"""
        return 16

    async def apply_accessibility_preset(
        self,
        user_id: str,
        preset: str
    ) -> ReadingPreferences:
        """Apply accessibility preset"""
        return ReadingPreferences(
            preference_id=f"pref_{random.randint(1000, 9999)}",
            user_id=user_id
        )

    async def get_reading_goals(
        self,
        user_id: str,
        novel_id: str
    ) -> Dict:
        """Get reading goals and progress"""
        return {
            "daily_chapter_goal": 0,
            "daily_progress": 0,
            "weekly_goal": 0,
            "weekly_progress": 0
        }

    async def set_reading_goal(
        self,
        user_id: str,
        novel_id: str,
        daily_chapters: int
    ) -> bool:
        """Set daily reading goal"""
        return True

    async def generate_reading_report(
        self,
        user_id: str,
        novel_id: str
    ) -> Dict:
        """Generate reading report"""
        return {
            "total_time": 0,
            "sessions": 0,
            "completion": 0.0,
            "highlights_count": 0,
            "notes_count": 0
        }
