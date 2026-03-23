"""Tests for Version Control System"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from unittest.mock import AsyncMock
from app.services.version_control_system import (
    ChapterVersion,
    VersionDiff,
    VersionBranch,
    ChangeType,
    VersionControlSystem
)


class TestChangeType:
    def test_all_types(self):
        assert ChangeType.CREATE == "create"
        assert ChangeType.EDIT == "edit"
        assert ChangeType.DELETE == "delete"
        assert ChangeType.REVERT == "revert"
        assert ChangeType.BRANCH == "branch"
        assert ChangeType.MERGE == "merge"


class TestChapterVersion:
    def test_create_version(self):
        version = ChapterVersion(
            version_id="ver_1",
            chapter_id="chapter_1",
            novel_id="novel_1",
            version_number=1,
            content="Chapter content here",
            word_count=3,
            created_by="user_1",
            change_description="Initial version"
        )
        assert version.version_number == 1
        assert version.created_by == "user_1"


class TestVersionDiff:
    def test_create_diff(self):
        diff = VersionDiff(
            diff_id="diff_1",
            from_version_id="ver_1",
            to_version_id="ver_2",
            additions=10,
            deletions=5,
            change_summary="Added new scene"
        )
        assert diff.additions == 10
        assert diff.deletions == 5


class TestVersionBranch:
    def test_create_branch(self):
        branch = VersionBranch(
            branch_id="branch_1",
            chapter_id="chapter_1",
            branch_name="experimental",
            parent_version_id="ver_1",
            created_by="user_1"
        )
        assert branch.branch_name == "experimental"


@pytest.mark.asyncio
async def test_create_version():
    system = VersionControlSystem(AsyncMock())
    version = await system.create_version(
        chapter_id="chapter_1",
        content="New content here",
        user_id="user_1",
        change_description="Fixed dialogue"
    )
    assert version.chapter_id == "chapter_1"
    assert version.created_by == "user_1"


@pytest.mark.asyncio
async def test_get_version_history():
    system = VersionControlSystem(AsyncMock())
    history = await system.get_version_history("chapter_1", limit=10)
    assert isinstance(history, list)


@pytest.mark.asyncio
async def test_compare_versions():
    system = VersionControlSystem(AsyncMock())
    diff = await system.compare_versions("ver_1", "ver_2")
    assert diff.from_version_id == "ver_1"
    assert diff.to_version_id == "ver_2"


@pytest.mark.asyncio
async def test_revert_to_version():
    system = VersionControlSystem(AsyncMock())
    version = await system.revert_to_version("chapter_1", "ver_5", "user_1")
    assert version.chapter_id == "chapter_1"
    assert version.change_type == ChangeType.REVERT


@pytest.mark.asyncio
async def test_create_branch():
    system = VersionControlSystem(AsyncMock())
    branch = await system.create_branch("chapter_1", "ver_3", "alternate_ending", "user_1")
    assert branch.branch_name == "alternate_ending"
    assert branch.parent_version_id == "ver_3"


@pytest.mark.asyncio
async def test_merge_branch():
    system = VersionControlSystem(AsyncMock())
    merged = await system.merge_branch("branch_1", "ver_10", "user_1")
    # Returns None if merge not successful
    assert merged is None


@pytest.mark.asyncio
async def test_get_current_version():
    system = VersionControlSystem(AsyncMock())
    current = await system.get_current_version("chapter_1")
    # Returns None if no versions exist
    assert current is None


@pytest.mark.asyncio
async def test_restore_deleted_version():
    system = VersionControlSystem(AsyncMock())
    version = await system.restore_deleted_version("ver_1")
    assert version.version_id == "ver_1"


@pytest.mark.asyncio
async def test_get_version_by_number():
    system = VersionControlSystem(AsyncMock())
    version = await system.get_version_by_number("chapter_1", 5)
    # Returns None if version doesn't exist
    assert version is None


@pytest.mark.asyncio
async def test_calculate_version_statistics():
    system = VersionControlSystem(AsyncMock())
    stats = await system.calculate_version_statistics("chapter_1")
    assert "total_versions" in stats
    assert "contributors" in stats


@pytest.mark.asyncio
async def test_auto_save_draft():
    system = VersionControlSystem(AsyncMock())
    draft = await system.auto_save_draft("chapter_1", "Draft content", "user_1")
    assert draft.chapter_id == "chapter_1"
    assert "Auto-saved" in draft.change_description
