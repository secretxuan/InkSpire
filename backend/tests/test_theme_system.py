"""Tests for Theme System"""
import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from unittest.mock import AsyncMock
from app.services.theme_system import ThemeSystem

@pytest.mark.asyncio
async def test_identify_themes():
    system = ThemeSystem(AsyncMock())
    themes = await system.identify_themes("novel_1")
    assert isinstance(themes, list)
