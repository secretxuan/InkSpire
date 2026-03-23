"""Tests for Backup System"""
import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from unittest.mock import AsyncMock
from app.services.backup_system import Backup, RestoreJob, BackupType, BackupSystem

class TestBackupType:
    def test_all_types(self):
        assert BackupType.FULL == "full"
        assert BackupType.INCREMENTAL == "incremental"
        assert BackupType.CHAPTER == "chapter"
        assert BackupType.SNAPSHOT == "snapshot"

@pytest.mark.asyncio
async def test_create_backup():
    system = BackupSystem(AsyncMock())
    backup = await system.create_backup("novel_1", BackupType.FULL, "user_1")
    assert backup.novel_id == "novel_1"
    assert backup.backup_type == BackupType.FULL

@pytest.mark.asyncio
async def test_schedule_auto_backups():
    system = BackupSystem(AsyncMock())
    result = await system.schedule_auto_backups("novel_1", "daily")
    assert result is True

@pytest.mark.asyncio
async def test_restore_from_backup():
    system = BackupSystem(AsyncMock())
    job = await system.restore_from_backup("backup_1", "novel_1")
    assert job.backup_id == "backup_1"

@pytest.mark.asyncio
async def test_list_backups():
    system = BackupSystem(AsyncMock())
    backups = await system.list_backups("novel_1")
    assert isinstance(backups, list)

@pytest.mark.asyncio
async def test_delete_old_backups():
    system = BackupSystem(AsyncMock())
    deleted = await system.delete_old_backups("novel_1", 10)
    assert isinstance(deleted, int)
