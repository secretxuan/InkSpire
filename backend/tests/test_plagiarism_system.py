"""Tests for Plagiarism System"""
import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from unittest.mock import AsyncMock
from app.services.plagiarism_system import PlagiarismMatch, PlagiarismReport, SimilarityLevel, PlagiarismSystem

class TestSimilarityLevel:
    def test_all_levels(self):
        assert SimilarityLevel.LOW == "low"
        assert SimilarityLevel.MEDIUM == "medium"
        assert SimilarityLevel.HIGH == "high"
        assert SimilarityLevel.VERY_HIGH == "very_high"

@pytest.mark.asyncio
async def test_check_novel_for_plagiarism():
    system = PlagiarismSystem(AsyncMock())
    report = await system.check_novel_for_plagiarism("novel_1")
    assert report.novel_id == "novel_1"

@pytest.mark.asyncio
async def test_check_chapter():
    system = PlagiarismSystem(AsyncMock())
    matches = await system.check_chapter(1, "Original chapter content...")
    assert isinstance(matches, list)

@pytest.mark.asyncio
async def test_compare_with_database():
    system = PlagiarismSystem(AsyncMock())
    matches = await system.compare_with_database("Text to check...")
    assert isinstance(matches, list)

@pytest.mark.asyncio
async def test_check_internet_sources():
    system = PlagiarismSystem(AsyncMock())
    matches = await system.check_internet_sources("Text to check...")
    assert isinstance(matches, list)

@pytest.mark.asyncio
async def test_generate_citations():
    system = PlagiarismSystem(AsyncMock())
    citations = await system.generate_citations([])
    assert isinstance(citations, list)
