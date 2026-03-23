"""Content Scheduling System"""

from typing import Dict, List, Optional
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import random
from sqlalchemy.ext.asyncio import AsyncSession


class ScheduleStatus(str, Enum):
    DRAFT = "draft"
    SCHEDULED = "scheduled"
    PUBLISHED = "published"
    FAILED = "failed"


@dataclass
class ScheduledContent:
    """Scheduled content"""
    schedule_id: str
    content_id: str
    author_id: str

    publish_at: datetime
    status: ScheduleStatus = ScheduleStatus.SCHEDULED

    created_at: datetime = field(default_factory=datetime.utcnow)


class SchedulingSystem:
    """Content scheduling system"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def schedule_content(
        self,
        content_id: str,
        author_id: str,
        publish_at: datetime
    ) -> ScheduledContent:
        """Schedule content for publication"""

        return ScheduledContent(
            schedule_id=f"schedule_{random.randint(1000, 9999)}",
            content_id=content_id,
            author_id=author_id,
            publish_at=publish_at
        )
