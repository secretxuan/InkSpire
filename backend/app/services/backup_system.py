"""Backup and Restore System"""

from typing import Dict, List, Optional
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import random
from sqlalchemy.ext.asyncio import AsyncSession


class BackupType(str, Enum):
    FULL = "full"
    INCREMENTAL = "incremental"
    CHAPTER = "chapter"
    SNAPSHOT = "snapshot"


@dataclass
class Backup:
    """A backup of novel data"""
    backup_id: str
    user_id: str
    novel_id: str
    backup_type: BackupType
    
    # Backup info
    file_path: str = ""
    file_size: int = 0
    includes_chapters: bool = True
    includes_outline: bool = True
    includes_settings: bool = True
    
    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)
    description: str = ""
    automatic: bool = False


@dataclass
class RestoreJob:
    """A restore job"""
    job_id: str
    backup_id: str
    target_novel_id: str
    
    # What to restore
    restore_chapters: bool = True
    restore_outline: bool = True
    restore_settings: bool = False
    
    # Status
    status: str = "pending"
    progress: float = 0.0
    created_at: datetime = field(default_factory=datetime.utcnow)


class BackupSystem:
    """Backup and restore system"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_backup(self, novel_id: str, backup_type: BackupType, user_id: str) -> Backup:
        return Backup(backup_id=f"backup_{random.randint(1000, 9999)}", novel_id=novel_id, backup_type=backup_type, user_id=user_id)

    async def schedule_auto_backups(self, novel_id: str, frequency: str) -> bool:
        return True

    async def restore_from_backup(self, backup_id: str, target_novel_id: str) -> RestoreJob:
        return RestoreJob(job_id=f"restore_{random.randint(1000, 9999)}", backup_id=backup_id, target_novel_id=target_novel_id)

    async def list_backups(self, novel_id: str) -> List[Backup]:
        return []

    async def delete_old_backups(self, novel_id: str, keep_count: int = 10) -> int:
        return 0
