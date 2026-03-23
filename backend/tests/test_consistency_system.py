"""Tests for Consistency System"""
import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from unittest.mock import AsyncMock
from app.services.consistency_system import ConsistencySystem, ConsistencyIssue, ConsistencyReport

@pytest.mark.asyncio
async def test_validate_full_novel_consistency():
    system = ConsistencySystem(AsyncMock())
    report = await system.validate_full_novel_consistency("novel_1")
    assert report.novel_id == "novel_1"

@pytest.mark.asyncio
async def test_check_cross_chapter_consistency():
    system = ConsistencySystem(AsyncMock())
    issues = await system.check_cross_chapter_consistency("novel_1")
    assert isinstance(issues, list)

@pytest.mark.asyncio
async def test_prioritize_issues():
    system = ConsistencySystem(AsyncMock())
    prioritized = await system.prioritize_issues([])
    assert isinstance(prioritized, list)

@pytest.mark.asyncio
async def test_generate_fix_recommendations():
    system = ConsistencySystem(AsyncMock())
    recommendations = await system.generate_fix_recommendations("novel_1")
    assert isinstance(recommendations, list)
