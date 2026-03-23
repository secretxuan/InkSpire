"""Chapter Version Control System"""

from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import random
from sqlalchemy.ext.asyncio import AsyncSession


class ChangeType(str, Enum):
    CREATE = "create"
    EDIT = "edit"
    DELETE = "delete"
    REVERT = "revert"
    BRANCH = "branch"
    MERGE = "merge"


@dataclass
class ChapterVersion:
    """A version of a chapter"""
    version_id: str
    chapter_id: str
    novel_id: str
    version_number: int
    content: str
    word_count: int = 0
    
    # Metadata
    created_by: str = ""  # user_id or "ai_generated"
    created_at: datetime = field(default_factory=datetime.utcnow)
    change_description: str = ""
    change_type: ChangeType = ChangeType.EDIT
    parent_version_id: Optional[str] = None
    is_current: bool = False
    
    # Branch support
    branch_name: str = "main"


@dataclass
class VersionDiff:
    """Difference between two versions"""
    diff_id: str
    from_version_id: str
    to_version_id: str
    
    # Changes
    additions: int = 0
    deletions: int = 0
    modifications: int = 0
    
    # Visual diff
    unified_diff: str = ""
    html_diff: str = ""
    
    # Summary
    change_summary: str = ""
    
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class VersionBranch:
    """A branch for experimental changes"""
    branch_id: str
    chapter_id: str
    branch_name: str
    parent_version_id: str
    
    created_by: str = ""
    created_at: datetime = field(default_factory=datetime.utcnow)
    is_merged: bool = False


class VersionControlSystem:
    """Chapter version control system"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_version(
        self,
        chapter_id: str,
        content: str,
        user_id: str,
        change_description: str = ""
    ) -> ChapterVersion:
        """Create a new version of a chapter"""
        return ChapterVersion(
            version_id=f"ver_{random.randint(1000, 9999)}",
            chapter_id=chapter_id,
            novel_id="",
            version_number=1,
            content=content,
            word_count=len(content.split()),
            created_by=user_id,
            change_description=change_description
        )

    async def get_version_history(
        self,
        chapter_id: str,
        limit: int = 50
    ) -> List[ChapterVersion]:
        """Get version history for a chapter"""
        return []

    async def compare_versions(
        self,
        version1_id: str,
        version2_id: str
    ) -> VersionDiff:
        """Compare two versions and return diff"""
        return VersionDiff(
            diff_id=f"diff_{random.randint(1000, 9999)}",
            from_version_id=version1_id,
            to_version_id=version2_id,
            change_summary="Changes detected"
        )

    async def revert_to_version(
        self,
        chapter_id: str,
        version_id: str,
        user_id: str
    ) -> ChapterVersion:
        """Revert chapter to a specific version"""
        return ChapterVersion(
            version_id=f"ver_{random.randint(1000, 9999)}",
            chapter_id=chapter_id,
            novel_id="",
            version_number=1,
            content="",
            created_by=user_id,
            change_type=ChangeType.REVERT
        )

    async def create_branch(
        self,
        chapter_id: str,
        from_version_id: str,
        branch_name: str,
        user_id: str
    ) -> VersionBranch:
        """Create a branch for experimental changes"""
        return VersionBranch(
            branch_id=f"branch_{random.randint(1000, 9999)}",
            chapter_id=chapter_id,
            branch_name=branch_name,
            parent_version_id=from_version_id,
            created_by=user_id
        )

    async def merge_branch(
        self,
        branch_id: str,
        target_version_id: str,
        user_id: str
    ) -> Optional[ChapterVersion]:
        """Merge a branch back to main"""
        return None

    async def get_current_version(
        self,
        chapter_id: str
    ) -> Optional[ChapterVersion]:
        """Get the current active version of a chapter"""
        return None

    async def restore_deleted_version(
        self,
        version_id: str
    ) -> ChapterVersion:
        """Restore a deleted version"""
        return ChapterVersion(
            version_id=version_id,
            chapter_id="",
            novel_id="",
            version_number=1,
            content=""
        )

    async def get_version_by_number(
        self,
        chapter_id: str,
        version_number: int
    ) -> Optional[ChapterVersion]:
        """Get a specific version by number"""
        return None

    async def calculate_version_statistics(
        self,
        chapter_id: str
    ) -> Dict:
        """Calculate statistics about version history"""
        return {
            "total_versions": 0,
            "total_edits": 0,
            "contributors": [],
            "word_count_evolution": []
        }

    async def auto_save_draft(
        self,
        chapter_id: str,
        content: str,
        user_id: str
    ) -> ChapterVersion:
        """Auto-save draft changes (not a full version)"""
        return ChapterVersion(
            version_id=f"draft_{random.randint(1000, 9999)}",
            chapter_id=chapter_id,
            novel_id="",
            version_number=1,
            content=content,
            change_description="Auto-saved draft"
        )
