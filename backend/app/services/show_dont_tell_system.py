"""Show Don't Tell Analysis System"""

from typing import List
from dataclasses import dataclass
from datetime import datetime
import random
from sqlalchemy.ext.asyncio import AsyncSession


@dataclass
class ShowDontTellSuggestion:
    suggestion_id: str
    chapter_number: int
    passage: str
    suggestion: str
    explanation: str
    severity: str = "suggestion"
    created_at: datetime = None

    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.utcnow()


class ShowDontTellSystem:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def analyze_passage(self, chapter: int, text: str) -> List[ShowDontTellSuggestion]:
        return []
