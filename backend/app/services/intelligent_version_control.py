"""
Intelligent Version Control System for Chapters

This module provides advanced version control capabilities:
- Automatic diff tracking for all edits
- Semantic versioning with change significance analysis
- One-click rollback to any version
- Branch/merge support for alternative content paths
- Edit analytics and pattern recognition

Round 174: 智能版本控制系统
"""

from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_
from sqlalchemy.orm import selectinload
import logging
import difflib
from enum import Enum

logger = logging.getLogger(__name__)


class ChangeType(str, Enum):
    """Type of change made"""
    WORDING = "wording"           # 措辞修改
    INSERTION = "insertion"       # 内容插入
    DELETION = "deletion"         # 内容删除
    RESTRUCTURING = "restructuring"  # 结构调整
    GRAMMAR = "grammar"          # 语法修正
    STYLE = "style"              # 风格调整
    CONTENT = "content"          # 内容增删
    MERGE = "merge"              # 合并变更


class ChangeSignificance(str, Enum):
    """Significance of change"""
    TRIVIAL = "trivial"          # 微小修改 (1-5 words)
    MINOR = "minor"              # 小修改 (5-20 words)
    MODERATE = "moderate"        # 中等修改 (20-50 words)
    MAJOR = "major"              # 重大修改 (50-100 words)
    SIGNIFICANT = "significant"  # 显著修改 (100+ words)


@dataclass
class EditDiff:
    """Difference between two versions"""
    change_type: ChangeType
    significance: ChangeSignificance
    position_start: int
    position_end: int
    old_text: str
    new_text: str
    description: str = ""

    # Analysis
    word_count_change: int = 0
    semantic_impact: float = 0.0  # 0.0 to 1.0


@dataclass
class ChapterVersion:
    """A version of a chapter"""
    version_id: int
    chapter_id: int
    version_number: int
    content: str

    # Metadata
    created_at: datetime
    created_by: int  # User ID
    edit_summary: str = ""
    parent_version_id: Optional[int] = None

    # Change info
    change_type: ChangeType = ChangeType.WORDING
    significance: ChangeSignificance = ChangeSignificance.MINOR
    word_count: int = 0

    # Diff data (computed)
    diffs: List[EditDiff] = field(default_factory=list)

    # Branch info
    branch_name: str = "main"
    is_branch_point: bool = False


@dataclass
class EditPattern:
    """Pattern recognized in user edits"""
    pattern_type: str
    description: str
    frequency: int
    examples: List[str] = field(default_factory=list)
    confidence: float = 0.0


class IntelligentVersionControl:
    """
    Intelligent version control system for chapters

    Features:
    - Automatic diff generation and tracking
    - Semantic change significance analysis
    - One-click rollback to any version
    - Branch management for alternative paths
    - Edit pattern recognition
    """

    def __init__(self, db: AsyncSession):
        """
        Initialize IntelligentVersionControl

        Args:
            db: Database session
        """
        self.db = db

    async def create_version(
        self,
        chapter_id: int,
        content: str,
        user_id: int,
        edit_summary: str = "",
        parent_version_id: Optional[int] = None,
        branch_name: str = "main"
    ) -> ChapterVersion:
        """
        Create a new version of a chapter

        Args:
            chapter_id: The chapter ID
            content: New content
            user_id: User making the change
            edit_summary: Summary of changes
            parent_version_id: Parent version (for branching)
            branch_name: Branch name

        Returns:
            Created ChapterVersion
        """
        # Get latest version number for this chapter
        from app.models.chapter_version import ChapterVersion as ChapterVersionModel

        result = await self.db.execute(
            select(ChapterVersionModel)
            .where(ChapterVersionModel.chapter_id == chapter_id)
            .order_by(ChapterVersionModel.version_number.desc())
            .limit(1)
        )
        latest_version = result.scalar_one_or_none()

        version_number = (latest_version.version_number + 1) if latest_version else 1

        # Analyze changes if there's a parent
        change_type = ChangeType.CONTENT
        significance = ChangeSignificance.MODERATE
        diffs = []

        if parent_version_id:
            # Get parent version
            parent_result = await self.db.execute(
                select(ChapterVersionModel)
                .where(ChapterVersionModel.id == parent_version_id)
            )
            parent_version = parent_result.scalar_one_or_none()

            if parent_version:
                diffs = self._generate_diffs(parent_version.content, content)
                if diffs:
                    change_type = diffs[0].change_type
                    significance = self._determine_significance(diffs)

        # Create version record
        version = ChapterVersionModel(
            chapter_id=chapter_id,
            version_number=version_number,
            content=content,
            created_by=user_id,
            edit_summary=edit_summary,
            parent_version_id=parent_version_id,
            change_type=change_type.value,
            significance=significance.value,
            word_count=len(content.split()),
            branch_name=branch_name
        )

        self.db.add(version)
        await self.db.commit()
        await self.db.refresh(version)

        # Return as dataclass
        return ChapterVersion(
            version_id=version.id,
            chapter_id=version.chapter_id,
            version_number=version.version_number,
            content=version.content,
            created_at=version.created_at,
            created_by=version.created_by,
            edit_summary=version.edit_summary or "",
            parent_version_id=version.parent_version_id,
            change_type=ChangeType(version.change_type),
            significance=ChangeSignificance(version.significance),
            word_count=version.word_count,
            diffs=diffs,
            branch_name=version.branch_name
        )

    def _generate_diffs(
        self,
        old_content: str,
        new_content: str
    ) -> List[EditDiff]:
        """
        Generate diffs between two content versions

        Args:
            old_content: Original content
            new_content: New content

        Returns:
            List of EditDiff objects
        """
        diffs = []

        # Use difflib to generate unified diff
        old_lines = old_content.splitlines(keepends=True)
        new_lines = new_content.splitlines(keepends=True)

        # Generate sequence matcher
        matcher = difflib.SequenceMatcher(None, old_lines, new_lines, autojunk=False)

        # Get opcodes
        for tag, i1, i2, j1, j2 in matcher.get_opcodes():
            if tag == 'replace':
                old_text = ''.join(old_lines[i1:i2])
                new_text = ''.join(new_lines[j1:j2])
                change_type = self._classify_change(old_text, new_text)
                significance = self._classify_significance(len(new_text.split()))

                diffs.append(EditDiff(
                    change_type=change_type,
                    significance=significance,
                    position_start=i1,
                    position_end=i2,
                    old_text=old_text,
                    new_text=new_text,
                    description=f"Replaced {i2-i1} lines with {j2-j1} lines",
                    word_count_change=len(new_text.split()) - len(old_text.split())
                ))

            elif tag == 'delete':
                old_text = ''.join(old_lines[i1:i2])

                diffs.append(EditDiff(
                    change_type=ChangeType.DELETION,
                    significance=self._classify_significance(len(old_text.split())),
                    position_start=i1,
                    position_end=i2,
                    old_text=old_text,
                    new_text="",
                    description=f"Deleted {i2-i1} lines",
                    word_count_change=-len(old_text.split())
                ))

            elif tag == 'insert':
                new_text = ''.join(new_lines[j1:j2])

                diffs.append(EditDiff(
                    change_type=ChangeType.INSERTION,
                    significance=self._classify_significance(len(new_text.split())),
                    position_start=i1,
                    position_end=i1,
                    old_text="",
                    new_text=new_text,
                    description=f"Inserted {j2-j1} lines",
                    word_count_change=len(new_text.split())
                ))

            # 'equal' tag means no change, skip

        return diffs

    def _classify_change(self, old_text: str, new_text: str) -> ChangeType:
        """
        Classify the type of change based on content analysis

        Args:
            old_text: Original text
            new_text: New text

        Returns:
            ChangeType enum value
        """
        old_words = set(old_text.split())
        new_words = set(new_text.split())

        # Check for common words (wording change)
        overlap = len(old_words & new_words)
        if overlap > min(len(old_words), len(new_words)) * 0.7:
            return ChangeType.WORDING

        # Check for structural markers
        if any(marker in new_text for marker in ["第", "章", "节"]):
            return ChangeType.RESTRUCTURING

        # Check for grammar corrections
        if len(new_text) < len(old_text) * 0.8:
            return ChangeType.GRAMMAR

        # Default to content change
        return ChangeType.CONTENT

    def _classify_significance(self, word_count: int) -> ChangeSignificance:
        """
        Classify change significance based on word count

        Args:
            word_count: Number of words changed

        Returns:
            ChangeSignificance enum value
        """
        if word_count <= 5:
            return ChangeSignificance.TRIVIAL
        elif word_count <= 20:
            return ChangeSignificance.MINOR
        elif word_count <= 50:
            return ChangeSignificance.MODERATE
        elif word_count <= 100:
            return ChangeSignificance.MAJOR
        else:
            return ChangeSignificance.SIGNIFICANT

    def _determine_significance(self, diffs: List[EditDiff]) -> ChangeSignificance:
        """
        Determine overall significance from multiple diffs

        Args:
            diffs: List of EditDiff objects

        Returns:
            Overall ChangeSignificance
        """
        if not diffs:
            return ChangeSignificance.TRIVIAL

        # Sum word count changes
        total_words = sum(abs(d.word_count_change) for d in diffs)

        return self._classify_significance(total_words)

    async def get_version_history(
        self,
        chapter_id: int,
        branch_name: Optional[str] = None,
        limit: int = 50
    ) -> List[ChapterVersion]:
        """
        Get version history for a chapter

        Args:
            chapter_id: The chapter ID
            branch_name: Filter by branch (None = all branches)
            limit: Maximum versions to return

        Returns:
            List of ChapterVersion objects
        """
        from app.models.chapter_version import ChapterVersion as ChapterVersionModel

        query = select(ChapterVersionModel).where(
            ChapterVersionModel.chapter_id == chapter_id
        )

        if branch_name:
            query = query.where(ChapterVersionModel.branch_name == branch_name)

        query = query.order_by(ChapterVersionModel.version_number.desc()).limit(limit)

        result = await self.db.execute(query)
        versions = result.scalars().all()

        return [
            ChapterVersion(
                version_id=v.id,
                chapter_id=v.chapter_id,
                version_number=v.version_number,
                content=v.content,
                created_at=v.created_at,
                created_by=v.created_by,
                edit_summary=v.edit_summary or "",
                parent_version_id=v.parent_version_id,
                change_type=ChangeType(v.change_type),
                significance=ChangeSignificance(v.significance),
                word_count=v.word_count,
                branch_name=v.branch_name
            )
            for v in versions
        ]

    async def rollback_to_version(
        self,
        chapter_id: int,
        version_id: int,
        user_id: int,
        rollback_summary: str = ""
    ) -> ChapterVersion:
        """
        Rollback chapter to a specific version

        Args:
            chapter_id: The chapter ID
            version_id: Target version ID to rollback to
            user_id: User performing rollback
            rollback_summary: Summary of rollback

        Returns:
            New ChapterVersion created for the rollback
        """
        from app.models.chapter_version import ChapterVersion as ChapterVersionModel

        # Get target version
        result = await self.db.execute(
            select(ChapterVersionModel).where(ChapterVersionModel.id == version_id)
        )
        target_version = result.scalar_one_or_none()

        if not target_version or target_version.chapter_id != chapter_id:
            raise ValueError(f"Version {version_id} not found for chapter {chapter_id}")

        # Get current latest version as parent
        latest_result = await self.db.execute(
            select(ChapterVersionModel)
            .where(ChapterVersionModel.chapter_id == chapter_id)
            .order_by(ChapterVersionModel.version_number.desc())
            .limit(1)
        )
        latest_version = latest_result.scalar_one_or_none()

        # Create new version with rolled back content
        new_version = await self.create_version(
            chapter_id=chapter_id,
            content=target_version.content,
            user_id=user_id,
            edit_summary=rollback_summary or f"Rollback to version {target_version.version_number}",
            parent_version_id=latest_version.id if latest_version else None,
            branch_name="main"
        )

        logger.info(f"Rolled back chapter {chapter_id} to version {target_version.version_number}")

        return new_version

    async def create_branch(
        self,
        chapter_id: int,
        branch_name: str,
        from_version_id: int,
        user_id: int
    ) -> ChapterVersion:
        """
        Create a new branch from a specific version

        Args:
            chapter_id: The chapter ID
            branch_name: Name for the new branch
            from_version_id: Version to branch from
            user_id: User creating the branch

        Returns:
            New ChapterVersion on the new branch
        """
        from app.models.chapter_version import ChapterVersion as ChapterVersionModel

        # Get source version
        result = await self.db.execute(
            select(ChapterVersionModel).where(ChapterVersionModel.id == from_version_id)
        )
        source_version = result.scalar_one_or_none()

        if not source_version or source_version.chapter_id != chapter_id:
            raise ValueError(f"Version {from_version_id} not found for chapter {chapter_id}")

        # Create initial version on new branch
        branch_version = await self.create_version(
            chapter_id=chapter_id,
            content=source_version.content,
            user_id=user_id,
            edit_summary=f"Created branch '{branch_name}' from version {source_version.version_number}",
            parent_version_id=from_version_id,
            branch_name=branch_name
        )

        logger.info(f"Created branch '{branch_name}' from version {source_version.version_number}")

        return branch_version

    async def merge_branch(
        self,
        chapter_id: int,
        user_id: int,
        source_branch: str,
        target_branch: str = "main",
        merge_strategy: str = "keep_source"  # or "keep_target", "manual"
    ) -> ChapterVersion:
        """
        Merge a branch back into main/target branch

        Args:
            chapter_id: The chapter ID
            source_branch: Branch to merge from
            target_branch: Branch to merge into
            user_id: User performing merge
            merge_strategy: Strategy for handling conflicts

        Returns:
            New ChapterVersion with merged content
        """
        # Get latest version from source branch
        source_versions = await self.get_version_history(
            chapter_id=chapter_id,
            branch_name=source_branch,
            limit=1
        )

        if not source_versions:
            raise ValueError(f"No versions found on branch '{source_branch}'")

        source_version = source_versions[0]

        # Get latest version from target branch
        target_versions = await self.get_version_history(
            chapter_id=chapter_id,
            branch_name=target_branch,
            limit=1
        )

        if not target_versions:
            raise ValueError(f"No versions found on branch '{target_branch}'")

        # Determine merged content based on strategy
        if merge_strategy == "keep_source":
            merged_content = source_version.content
        elif merge_strategy == "keep_target":
            merged_content = target_versions[0].content
        else:  # manual - simple concatenation with markers
            merged_content = f"""[MERGE from {source_branch}]
{source_version.content}

[Original {target_branch}]
{target_versions[0].content}
"""

        # Create merged version
        merged_version = await self.create_version(
            chapter_id=chapter_id,
            content=merged_content,
            user_id=user_id,
            edit_summary=f"Merged branch '{source_branch}' into '{target_branch}'",
            parent_version_id=target_versions[0].version_id,
            branch_name=target_branch
        )

        logger.info(f"Merged branch '{source_branch}' into '{target_branch}'")

        return merged_version

    async def analyze_edit_patterns(
        self,
        chapter_id: int,
        min_frequency: int = 3
    ) -> List[EditPattern]:
        """
        Analyze edit patterns in version history

        Args:
            chapter_id: The chapter ID
            min_frequency: Minimum occurrence frequency

        Returns:
            List of recognized EditPattern objects
        """
        versions = await self.get_version_history(chapter_id=chapter_id)

        # Collect all diffs
        all_diffs = []
        for version in versions:
            if version.parent_version_id:
                # Re-generate diffs
                parent = next((v for v in versions if v.version_id == version.parent_version_id), None)
                if parent:
                    diffs = self._generate_diffs(parent.content, version.content)
                    all_diffs.extend(diffs)

        # Recognize patterns
        patterns = {}

        for diff in all_diffs:
            # Pattern: change type
            pattern_key = f"{diff.change_type.value}_{diff.significance.value}"

            if pattern_key not in patterns:
                patterns[pattern_key] = {
                    "type": diff.change_type.value,
                    "significance": diff.significance.value,
                    "count": 0,
                    "examples": [],
                    "total_words": 0
                }

            patterns[pattern_key]["count"] += 1
            patterns[pattern_key]["total_words"] += abs(diff.word_count_change)

            if len(patterns[pattern_key]["examples"]) < 3:
                patterns[pattern_key]["examples"].append(
                    diff.new_text[:50] if diff.new_text else diff.old_text[:50]
                )

        # Convert to EditPattern objects
        edit_patterns = []
        for pattern_data in patterns.values():
            if pattern_data["count"] >= min_frequency:
                pattern = EditPattern(
                    pattern_type=f"{pattern_data['type']}_{pattern_data['significance']}",
                    description=self._describe_pattern(
                        pattern_data["type"],
                        pattern_data["significance"]
                    ),
                    frequency=pattern_data["count"],
                    examples=pattern_data["examples"],
                    confidence=min(pattern_data["count"] / 10.0, 1.0)
                )
                edit_patterns.append(pattern)

        # Sort by frequency
        edit_patterns.sort(key=lambda p: p.frequency, reverse=True)

        return edit_patterns

    def _describe_pattern(self, change_type: str, significance: str) -> str:
        """
        Generate human-readable pattern description

        Args:
            change_type: Type of change
            significance: Significance level

        Returns:
            Description string
        """
        type_desc = {
            "wording": "措辞修改",
            "insertion": "内容插入",
            "deletion": "内容删除",
            "restructuring": "结构调整",
            "grammar": "语法修正",
            "style": "风格调整",
            "content": "内容修改"
        }.get(change_type, change_type)

        significance_desc = {
            "trivial": "微小",
            "minor": "小",
            "moderate": "中等",
            "major": "重大",
            "significant": "显著"
        }.get(significance, significance)

        return f"{significance_desc}{type_desc}"

    async def get_version_comparison(
        self,
        version_id_1: int,
        version_id_2: int
    ) -> Dict[str, Any]:
        """
        Compare two versions with detailed diff

        Args:
            version_id_1: First version ID
            version_id_2: Second version ID

        Returns:
            Comparison dictionary with diffs and statistics
        """
        from app.models.chapter_version import ChapterVersion as ChapterVersionModel

        result = await self.db.execute(
            select(ChapterVersionModel).where(
                ChapterVersionModel.id.in_([version_id_1, version_id_2])
            )
        )
        versions = result.scalars().all()

        if len(versions) != 2:
            raise ValueError(f"Could not find both versions: {version_id_1}, {version_id_2}")

        v1 = next(v for v in versions if v.id == version_id_1)
        v2 = next(v for v in versions if v.id == version_id_2)

        # Generate diffs
        diffs = self._generate_diffs(v1.content, v2.content)

        # Calculate statistics
        total_words_changed = sum(abs(d.word_count_change) for d in diffs)
        additions = sum(1 for d in diffs if d.change_type == ChangeType.INSERTION)
        deletions = sum(1 for d in diffs if d.change_type == ChangeType.DELETION)
        replacements = sum(1 for d in diffs if d.change_type == ChangeType.WORDING)

        return {
            "version_1": {
                "id": v1.id,
                "version_number": v1.version_number,
                "word_count": v1.word_count
            },
            "version_2": {
                "id": v2.id,
                "version_number": v2.version_number,
                "word_count": v2.word_count
            },
            "diffs": [
                {
                    "change_type": d.change_type.value,
                    "significance": d.significance.value,
                    "position": (d.position_start, d.position_end),
                    "old_text": d.old_text[:100] + "..." if len(d.old_text) > 100 else d.old_text,
                    "new_text": d.new_text[:100] + "..." if len(d.new_text) > 100 else d.new_text,
                    "description": d.description,
                    "word_count_change": d.word_count_change
                }
                for d in diffs[:20]  # Limit to first 20 diffs
            ],
            "statistics": {
                "total_diffs": len(diffs),
                "total_words_changed": total_words_changed,
                "additions": additions,
                "deletions": deletions,
                "replacements": replacements,
                "net_word_change": v2.word_count - v1.word_count
            }
        }
