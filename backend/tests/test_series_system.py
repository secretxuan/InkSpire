"""Tests for Series System"""
import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from unittest.mock import AsyncMock
from app.services.series_system import BookSeries, SeriesBook, SeriesArc, SeriesStatus, SeriesManagementSystem

class TestSeriesStatus:
    def test_all_statuses(self):
        assert SeriesStatus.PLANNING == "planning"
        assert SeriesStatus.ONGOING == "ongoing"
        assert SeriesStatus.COMPLETED == "completed"
        assert SeriesStatus.HIATUS == "hiatus"
        assert SeriesStatus.CANCELLED == "cancelled"

@pytest.mark.asyncio
async def test_create_series():
    system = SeriesManagementSystem(AsyncMock())
    series = await system.create_series("user_1", "The Epic Trilogy", 3)
    assert series.title == "The Epic Trilogy"
    assert series.total_books_planned == 3

@pytest.mark.asyncio
async def test_add_book_to_series():
    system = SeriesManagementSystem(AsyncMock())
    book = await system.add_book_to_series("series_1", "novel_1", 1)
    assert book.book_number == 1

@pytest.mark.asyncio
async def test_create_cross_book_arc():
    system = SeriesManagementSystem(AsyncMock())
    arc = await system.create_cross_book_arc("series_1", "The Dark Lord Arc", 1, 3)
    assert arc.start_book == 1
    assert arc.end_book == 3

@pytest.mark.asyncio
async def test_validate_series_continuity():
    system = SeriesManagementSystem(AsyncMock())
    issues = await system.validate_series_continuity("series_1")
    assert isinstance(issues, list)

@pytest.mark.asyncio
async def test_track_character_across_series():
    system = SeriesManagementSystem(AsyncMock())
    appearances = await system.track_character_across_series("series_1", "char_1")
    assert isinstance(appearances, list)

@pytest.mark.asyncio
async def test_suggest_series_structure():
    system = SeriesManagementSystem(AsyncMock())
    suggestions = await system.suggest_series_structure("series_1")
    assert isinstance(suggestions, list)
