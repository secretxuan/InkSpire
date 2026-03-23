"""Tests for Pacing Analysis"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from unittest.mock import AsyncMock
from app.services.pacing_analysis_system import PacingReport, PacingAnalysisSystem


@pytest.mark.asyncio
async def test_analyze_pacing():
    system = PacingAnalysisSystem(AsyncMock())
    report = await system.analyze_pacing("novel_1")
    assert report.overall_pace == "moderate"
