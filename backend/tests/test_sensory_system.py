"""Tests for Sensory System"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from unittest.mock import AsyncMock
from app.services.sensory_system import (
    SensoryDetail,
    SensoryBalance,
    SensoryGap,
    SensoryReport,
    SensoryType,
    SensorySystem
)


class TestSensoryType:
    def test_all_types(self):
        assert SensoryType.SIGHT == "sight"
        assert SensoryType.SOUND == "sound"
        assert SensoryType.SMELL == "smell"
        assert SensoryType.TOUCH == "touch"
        assert SensoryType.TASTE == "taste"


class TestSensoryDetail:
    def test_create_detail(self):
        detail = SensoryDetail(
            detail_id="detail_1",
            chapter_number=5,
            sensory_type=SensoryType.SIGHT,
            description="The golden sun set over the horizon",
            intensity=0.8
        )
        assert detail.sensory_type == SensoryType.SIGHT
        assert detail.intensity == 0.8


class TestSensoryBalance:
    def test_create_balance(self):
        balance = SensoryBalance(
            balance_id="balance_1",
            chapter_number=5,
            sight_count=10,
            sound_count=3,
            smell_count=1,
            touch_count=2,
            taste_count=0
        )
        assert balance.sight_count == 10
        assert balance.taste_count == 0


class TestSensoryGap:
    def test_create_gap(self):
        gap = SensoryGap(
            gap_id="gap_1",
            chapter_number=5,
            scene_description="A bustling marketplace",
            missing_sense=SensoryType.SMELL,
            suggestion="Describe the aromas of spices and food",
            priority="high"
        )
        assert gap.missing_sense == SensoryType.SMELL
        assert gap.priority == "high"


class TestSensoryReport:
    def test_create_report(self):
        report = SensoryReport(
            report_id="sensory_1",
            novel_id="novel_1",
            dominant_sense=SensoryType.SIGHT,
            sensory_richness_score=0.8
        )
        assert report.dominant_sense == SensoryType.SIGHT
        assert report.sensory_richness_score == 0.8


@pytest.mark.asyncio
async def test_analyze_sensory_details():
    system = SensorySystem(AsyncMock())
    details = await system.analyze_sensory_details(
        chapter_number=5,
        text="The red apple glistened in the sunlight."
    )
    assert isinstance(details, list)


@pytest.mark.asyncio
async def test_calculate_sensory_balance():
    system = SensorySystem(AsyncMock())
    balance = await system.calculate_sensory_balance(
        chapter_number=5,
        details=[]
    )
    assert balance.chapter_number == 5


@pytest.mark.asyncio
async def test_identify_sensory_gaps():
    system = SensorySystem(AsyncMock())
    gaps = await system.identify_sensory_gaps(
        chapter_number=5,
        text="He walked into the room."
    )
    assert isinstance(gaps, list)


@pytest.mark.asyncio
async def test_generate_sensory_enhancement_suggestions():
    system = SensorySystem(AsyncMock())
    suggestions = await system.generate_sensory_enhancement_suggestions(
        chapter_number=5,
        scene_description="A quiet library",
        target_sense=SensoryType.SMELL
    )
    assert isinstance(suggestions, list)


@pytest.mark.asyncio
async def test_generate_sensory_report():
    system = SensorySystem(AsyncMock())
    report = await system.generate_sensory_report(novel_id="novel_1")
    assert report.novel_id == "novel_1"


@pytest.mark.asyncio
async def test_create_sensory_heatmap():
    system = SensorySystem(AsyncMock())
    heatmap = await system.create_sensory_heatmap(novel_id="novel_1")
    assert "chapters" in heatmap
    assert "sensory_data" in heatmap


@pytest.mark.asyncio
async def test_compare_sensory_profiles():
    system = SensorySystem(AsyncMock())
    comparison = await system.compare_sensory_profiles(
        chapter1=5,
        chapter2=6
    )
    assert "similarity" in comparison
    assert "differences" in comparison


@pytest.mark.asyncio
async def test_suggest_sensory_variety_improvements():
    system = SensorySystem(AsyncMock())
    suggestions = await system.suggest_sensory_variety_improvements(
        chapter_number=5
    )
    assert isinstance(suggestions, list)


@pytest.mark.asyncio
async def test_analyze_sensory_progression():
    system = SensorySystem(AsyncMock())
    progression = await system.analyze_sensory_progression(novel_id="novel_1")
    assert isinstance(progression, list)


@pytest.mark.asyncio
async def test_get_sensory_summary():
    system = SensorySystem(AsyncMock())
    summary = await system.get_sensory_summary(chapter_number=5)
    assert "total_details" in summary
    assert "breakdown" in summary
    assert "richness_score" in summary
