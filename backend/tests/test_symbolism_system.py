"""Tests for Symbolism System"""
import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from unittest.mock import AsyncMock
from app.services.symbolism_system import SymbolismSystem

@pytest.mark.asyncio
async def test_analyze_symbols():
    system = SymbolismSystem(AsyncMock())
    symbols = await system.analyze_symbols("novel_1")
    assert isinstance(symbols, list)
