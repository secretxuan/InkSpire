"""Tests for Show Don't Tell System"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from unittest.mock import AsyncMock
from app.services.show_dont_tell_system import ShowDontTellSystem


@pytest.mark.asyncio
async def test_analyze_passage():
    system = ShowDontTellSystem(AsyncMock())
    suggestions = await system.analyze_passage(chapter=1, text="He was angry.")
    assert isinstance(suggestions, list)
