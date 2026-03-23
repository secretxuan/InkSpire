"""Worldbuilding and Lore Management System"""

from typing import Dict, List, Optional
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import random
from sqlalchemy.ext.asyncio import AsyncSession


class LoreType(str, Enum):
    HISTORY = "history"
    GEOGRAPHY = "geography"
    MAGIC_SYSTEM = "magic_system"
    CULTURE = "culture"
    TECHNOLOGY = "technology"
    POLITICS = "politics"


@dataclass
class LoreEntry:
    """Lore/worldbuilding entry"""
    lore_id: str
    novel_id: str
    title: str
    lore_type: LoreType
    content: str = ""
    connections: List[str] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.utcnow)


class WorldbuildingSystem:
    """Worldbuilding system"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_lore_entry(
        self,
        novel_id: str,
        title: str,
        lore_type: LoreType,
        content: str
    ) -> LoreEntry:
        """Create lore entry"""

        return LoreEntry(
            lore_id=f"lore_{random.randint(1000, 9999)}",
            novel_id=novel_id,
            title=title,
            lore_type=lore_type,
            content=content
        )
