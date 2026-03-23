"""Tests for Author Analytics"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import date
from unittest.mock import AsyncMock

from app.services.author_analytics_system import AuthorMetrics, AuthorAnalyticsSystem


@pytest.mark.asyncio
async def test_get_metrics():
    system = AuthorAnalyticsSystem(AsyncMock())
    metrics = await system.get_metrics(
        author_id="author_1",
        period_start=date(2026, 1, 1),
        period_end=date(2026, 1, 31)
    )
    assert metrics.author_id == "author_1"
