"""Tests for Subplot System"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from unittest.mock import AsyncMock
from app.services.subplot_system import (
    Subplot,
    SubplotProgress,
    SubplotIssue,
    SubplotReport,
    SubplotStatus,
    SubplotType,
    SubplotSystem
)


class TestSubplotStatus:
    def test_all_statuses(self):
        assert SubplotStatus.INTRODUCED == "introduced"
        assert SubplotStatus.DEVELOPING == "developing"
        assert SubplotStatus.STALLED == "stalled"
        assert SubplotStatus.RESOLVED == "resolved"
        assert SubplotStatus.ABANDONED == "abandoned"


class TestSubplotType:
    def test_all_types(self):
        assert SubplotType.ROMANCE == "romance"
        assert SubplotType.MYSTERY == "mystery"
        assert SubplotType.CHARACTER_GROWTH == "character_growth"
        assert SubplotType.POLITICAL == "political"
        assert SubplotType.REVENGE == "revenge"
        assert SubplotType.FRIENDSHIP == "friendship"
        assert SubplotType.FAMILY == "family"
        assert SubplotType.COMPETITION == "competition"


class TestSubplot:
    def test_create_subplot(self):
        subplot = Subplot(
            subplot_id="sub_1",
            novel_id="novel_1",
            title="Romance with Maria",
            description="Slow-burn romance subplot",
            subplot_type=SubplotType.ROMANCE,
            main_characters=["char_1", "char_2"],
            introduction_chapter=3
        )
        assert subplot.title == "Romance with Maria"
        assert subplot.subplot_type == SubplotType.ROMANCE


class TestSubplotProgress:
    def test_create_progress(self):
        progress = SubplotProgress(
            progress_id="prog_1",
            subplot_id="sub_1",
            chapter_number=5,
            events=["First kiss", "Jealousy introduced"],
            development_score=0.7
        )
        assert progress.chapter_number == 5
        assert progress.development_score == 0.7


class TestSubplotIssue:
    def test_create_issue(self):
        issue = SubplotIssue(
            issue_id="issue_1",
            novel_id="novel_1",
            subplot_id="sub_1",
            severity="moderate",
            issue_type="abandoned",
            description="Romance subplot not mentioned in 10 chapters"
        )
        assert issue.severity == "moderate"
        assert issue.issue_type == "abandoned"


class TestSubplotReport:
    def test_create_report(self):
        report = SubplotReport(
            report_id="subrep_1",
            novel_id="novel_1",
            total_subplots=5,
            active_subplots=3,
            resolved_subplots=2
        )
        assert report.total_subplots == 5
        assert report.resolved_subplots == 2


@pytest.mark.asyncio
async def test_create_subplot():
    system = SubplotSystem(AsyncMock())
    subplot = await system.create_subplot(
        novel_id="novel_1",
        title="Mystery of the missing key",
        description="Protagonist searches for a mysterious key",
        subplot_type=SubplotType.MYSTERY,
        introduction_chapter=2
    )
    assert subplot.title == "Mystery of the missing key"


@pytest.mark.asyncio
async def test_track_subplot_progress():
    system = SubplotSystem(AsyncMock())
    progress = await system.track_subplot_progress(
        subplot_id="sub_1",
        chapter_number=5,
        events=["Found a clue", "Met a witness"]
    )
    assert progress.chapter_number == 5


@pytest.mark.asyncio
async def test_update_subplot_status():
    system = SubplotSystem(AsyncMock())
    result = await system.update_subplot_status(
        subplot_id="sub_1",
        status=SubplotStatus.RESOLVED,
        resolution_chapter=20
    )
    assert result is True


@pytest.mark.asyncio
async def test_detect_abandoned_subplots():
    system = SubplotSystem(AsyncMock())
    abandoned = await system.detect_abandoned_subplots(
        novel_id="novel_1",
        current_chapter=15
    )
    assert isinstance(abandoned, list)


@pytest.mark.asyncio
async def test_analyze_subplot_development():
    system = SubplotSystem(AsyncMock())
    analysis = await system.analyze_subplot_development(subplot_id="sub_1")
    assert "consistency" in analysis
    assert "adequacy" in analysis
    assert "pacing" in analysis


@pytest.mark.asyncio
async def test_suggest_subplot_resolution():
    system = SubplotSystem(AsyncMock())
    suggestions = await system.suggest_subplot_resolution(subplot_id="sub_1")
    assert isinstance(suggestions, list)


@pytest.mark.asyncio
async def test_check_subplot_integration():
    system = SubplotSystem(AsyncMock())
    integration = await system.check_subplot_integration(subplot_id="sub_1")
    assert integration == 0.8


@pytest.mark.asyncio
async def test_generate_subplot_report():
    system = SubplotSystem(AsyncMock())
    report = await system.generate_subplot_report(novel_id="novel_1")
    assert report.novel_id == "novel_1"


@pytest.mark.asyncio
async def test_identify_subplot_patterns():
    system = SubplotSystem(AsyncMock())
    patterns = await system.identify_subplot_patterns(novel_id="novel_1")
    assert "common_types" in patterns
    assert "resolution_patterns" in patterns


@pytest.mark.asyncio
async def test_suggest_new_subplots():
    system = SubplotSystem(AsyncMock())
    suggestions = await system.suggest_new_subplots(
        novel_id="novel_1",
        chapter_number=5
    )
    assert isinstance(suggestions, list)


@pytest.mark.asyncio
async def test_validate_subplot_arc():
    system = SubplotSystem(AsyncMock())
    is_valid, issues = await system.validate_subplot_arc(subplot_id="sub_1")
    assert is_valid is True
    assert isinstance(issues, list)


@pytest.mark.asyncio
async def test_get_subplot_timeline():
    system = SubplotSystem(AsyncMock())
    timeline = await system.get_subplot_timeline(subplot_id="sub_1")
    assert isinstance(timeline, list)
