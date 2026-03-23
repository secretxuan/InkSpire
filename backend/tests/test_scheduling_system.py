"""Tests for Scheduling System"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, timedelta
from unittest.mock import AsyncMock

from app.services.scheduling_system import ScheduledContent, SchedulingSystem, ScheduleStatus


@pytest.mark.asyncio
async def test_schedule_content():
    system = SchedulingSystem(AsyncMock())
    scheduled = await system.schedule_content(
        content_id="content_1",
        author_id="author_1",
        publish_at=datetime.utcnow() + timedelta(days=1)
    )
    assert scheduled.content_id == "content_1"
    assert scheduled.status == ScheduleStatus.SCHEDULED
