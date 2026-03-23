"""Book Series Management System"""

from typing import Dict, List, Optional
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import random
from sqlalchemy.ext.asyncio import AsyncSession


class SeriesStatus(str, Enum):
    PLANNING = "planning"
    ONGOING = "ongoing"
    COMPLETED = "completed"
    HIATUS = "hiatus"
    CANCELLED = "cancelled"


@dataclass
class BookSeries:
    """A book series"""
    series_id: str
    user_id: str
    title: str
    description: str = ""
    
    # Series info
    status: SeriesStatus = SeriesStatus.PLANNING
    total_books_planned: int = 3
    genre: str = ""
    
    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class SeriesBook:
    """A book within a series"""
    series_book_id: str
    series_id: str
    novel_id: str
    book_number: int  # 1, 2, 3...
    title: str = ""
    
    # Timeline
    timeline_position: str = ""  # Where this fits in overall timeline
    time_jump_from_previous: str = ""  # e.g., "2 years later"
    
    # Connections
    cliffhanger_resolved: bool = False
    setup_for_next: List[str] = field(default_factory=list)
    
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class SeriesArc:
    """An arc spanning multiple books"""
    arc_id: str
    series_id: str
    title: str
    description: str = ""
    
    # Which books
    start_book: int = 1
    end_book: int = 3
    
    # Arc details
    main_plot: str = ""
    key_characters: List[str] = field(default_factory=list)
    
    created_at: datetime = field(default_factory=datetime.utcnow)


class SeriesManagementSystem:
    """Book series management system"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_series(self, user_id: str, title: str, total_books: int) -> BookSeries:
        return BookSeries(series_id=f"series_{random.randint(1000, 9999)}", user_id=user_id, title=title, total_books_planned=total_books)

    async def add_book_to_series(self, series_id: str, novel_id: str, book_number: int) -> SeriesBook:
        return SeriesBook(series_book_id=f"sb_{random.randint(1000, 9999)}", series_id=series_id, novel_id=novel_id, book_number=book_number)

    async def create_cross_book_arc(self, series_id: str, title: str, start_book: int, end_book: int) -> SeriesArc:
        return SeriesArc(arc_id=f"arc_{random.randint(1000, 9999)}", series_id=series_id, title=title, start_book=start_book, end_book=end_book)

    async def validate_series_continuity(self, series_id: str) -> List[Dict]:
        return []

    async def track_character_across_series(self, series_id: str, character_id: str) -> List[Dict]:
        return []

    async def suggest_series_structure(self, series_id: str) -> List[str]:
        return []
