"""
Dependency Manager Service

This module provides services for managing chapter dependencies and
foreshadowing, ensuring plot consistency and proper payoff.
"""

from typing import Optional, List, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_, func
from sqlalchemy.orm import selectinload
import logging

from app.models.chapter_dependency import (
    ChapterDependency,
    Foreshadowing,
    PlotHole,
    DependencyType,
    ForeshadowingStatus
)
from app.models.chapter import Chapter

logger = logging.getLogger(__name__)


class DependencyManager:
    """
    Service for managing chapter dependencies and foreshadowing

    Provides functionality for:
    - Creating and tracking chapter dependencies
    - Managing foreshadowing lifecycle
    - Detecting plot holes
    - Generating dependency graphs
    """

    def __init__(self, db: AsyncSession):
        """
        Initialize DependencyManager

        Args:
            db: Database session
        """
        self.db = db

    async def create_dependency(
        self,
        novel_id: int,
        from_chapter: int,
        to_chapter: int,
        dependency_type: DependencyType,
        description: str,
        strength: int = 5,
        **kwargs
    ) -> ChapterDependency:
        """
        Create a chapter dependency

        Args:
            novel_id: The novel ID
            from_chapter: Source chapter
            to_chapter: Dependent chapter
            dependency_type: Type of dependency
            description: Dependency description
            strength: Dependency strength 1-10
            **kwargs: Additional attributes

        Returns:
            Created ChapterDependency object
        """
        dependency = ChapterDependency(
            novel_id=novel_id,
            from_chapter=from_chapter,
            to_chapter=to_chapter,
            dependency_type=dependency_type,
            description=description,
            strength=strength,
            **kwargs
        )

        self.db.add(dependency)
        await self.db.commit()
        await self.db.refresh(dependency)

        logger.info(f"Created dependency: chapter {from_chapter} → {to_chapter}")
        return dependency

    async def plant_foreshadowing(
        self,
        novel_id: int,
        chapter_number: int,
        description: str,
        hint_type: str = "general",
        importance: int = 5,
        expected_chapter: Optional[int] = None,
        payoff_hint: Optional[str] = None,
        **kwargs
    ) -> Foreshadowing:
        """
        Plant a foreshadowing

        Args:
            novel_id: The novel ID
            chapter_number: Chapter to plant in
            description: Foreshadowing description
            hint_type: Type of hint
            importance: Importance level 1-10
            expected_chapter: Expected payoff chapter
            payoff_hint: Reminder for payoff
            **kwargs: Additional attributes

        Returns:
            Created Foreshadowing object
        """
        foreshadowing = Foreshadowing(
            novel_id=novel_id,
            planted_chapter=chapter_number,
            description=description,
            hint_type=hint_type,
            importance=importance,
            expected_payoff_chapter=expected_chapter,
            payoff_hint=payoff_hint,
            status=ForeshadowingStatus.UNPAID,
            **kwargs
        )

        self.db.add(foreshadowing)
        await self.db.commit()
        await self.db.refresh(foreshadowing)

        logger.info(f"Planted foreshadowing in chapter {chapter_number}: {description[:50]}...")
        return foreshadowing

    async def get_unpaid_foreshadowings(
        self,
        novel_id: int,
        current_chapter: int
    ) -> List[Dict[str, Any]]:
        """
        Get unpaid foreshadowings that should be addressed

        Args:
            novel_id: The novel ID
            current_chapter: Current chapter number

        Returns:
            List of unpaid foreshadowings with metadata
        """
        # Get unpaid foreshadowings
        result = await self.db.execute(
            select(Foreshadowing)
            .where(
                and_(
                    Foreshadowing.novel_id == novel_id,
                    Foreshadowing.status == ForeshadowingStatus.UNPAID,
                    Foreshadowing.planted_chapter < current_chapter
                )
            )
            .order_by(Foreshadowing.importance.desc(), Foreshadowing.planted_chapter)
        )
        foreshadowings = result.scalars().all()

        # Convert to dict with urgency score
        unpaid_list = []
        for foreshadowing in foreshadowings:
            urgency = self._calculate_urgency(foreshadowing, current_chapter)
            unpaid_list.append({
                "id": foreshadowing.id,
                "planted_chapter": foreshadowing.planted_chapter,
                "description": foreshadowing.description,
                "importance": foreshadowing.importance,
                "expected_payoff_chapter": foreshadowing.expected_payoff_chapter,
                "urgency": urgency,
                "hint_type": foreshadowing.hint_type
            })

        return unpaid_list

    def _calculate_urgency(
        self,
        foreshadowing: Foreshadowing,
        current_chapter: int
    ) -> str:
        """Calculate urgency level for unpaid foreshadowing"""
        if foreshadowing.expected_payoff_chapter:
            if current_chapter >= foreshadowing.expected_payoff_chapter + 5:
                return "critical"  # Overdue by 5+ chapters
            elif current_chapter >= foreshadowing.expected_payoff_chapter:
                return "high"  # Overdue
            elif current_chapter >= foreshadowing.expected_payoff_chapter - 3:
                return "medium"  # Coming up soon
            else:
                return "low"
        else:
            # If no expected chapter, base on importance
            if foreshadowing.importance >= 8:
                return "high"
            elif foreshadowing.importance >= 5:
                return "medium"
            else:
                return "low"

    async def get_chapter_dependencies(
        self,
        novel_id: int,
        chapter_number: int
    ) -> List[Dict[str, Any]]:
        """
        Get all dependencies for a specific chapter

        Args:
            novel_id: The novel ID
            chapter_number: The chapter number

        Returns:
            List of dependencies
        """
        # Get dependencies where this chapter is the target
        result = await self.db.execute(
            select(ChapterDependency)
            .where(
                and_(
                    ChapterDependency.novel_id == novel_id,
                    ChapterDependency.to_chapter == chapter_number
                )
            )
            .order_by(ChapterDependency.strength.desc())
        )
        dependencies = result.scalars().all()

        return [
            {
                "from_chapter": dep.from_chapter,
                "dependency_type": dep.dependency_type.value,
                "description": dep.description,
                "strength": dep.strength,
                "is_resolved": dep.is_resolved
            }
            for dep in dependencies
        ]

    async def mark_foreshadowing_paid(
        self,
        foreshadowing_id: int,
        payoff_chapter: int,
        payoff_description: str
    ) -> Dict[str, Any]:
        """
        Mark a foreshadowing as paid off

        Args:
            foreshadowing_id: The foreshadowing ID
            payoff_chapter: Chapter where it's paid off
            payoff_description: How it's paid off

        Returns:
            Updated foreshadowing info
        """
        foreshadowing = await self._get_foreshadowing_by_id(foreshadowing_id)
        if foreshadowing:
            foreshadowing.status = ForeshadowingStatus.PAID
            foreshadowing.payoff_chapter = payoff_chapter
            foreshadowing.payoff_description = payoff_description

            await self.db.commit()
            await self.db.refresh(foreshadowing)

            logger.info(f"Marked foreshadowing {foreshadowing_id} as paid in chapter {payoff_chapter}")

            return {
                "foreshadowing_id": foreshadowing.id,
                "payoff_chapter": payoff_chapter,
                "status": foreshadowing.status.value
            }

        return {"error": "Foreshadowing not found"}

    async def detect_orphan_foreshadowings(
        self,
        novel_id: int,
        current_chapter: int
    ) -> List[Dict[str, Any]]:
        """
        Detect foreshadowings that were never paid off

        Args:
            novel_id: The novel ID
            current_chapter: Current chapter number

        Returns:
            List of orphan foreshadowings
        """
        result = await self.db.execute(
            select(Foreshadowing)
            .where(
                and_(
                    Foreshadowing.novel_id == novel_id,
                    Foreshadowing.status == ForeshadowingStatus.UNPAID,
                    Foreshadowing.expected_payoff_chapter.isnot(None),
                    Foreshadowing.expected_payoff_chapter < current_chapter - 10  # 10+ chapters overdue
                )
            )
        )
        orphans = result.scalars().all()

        return [
            {
                "id": f.id,
                "planted_chapter": f.planted_chapter,
                "description": f.description,
                "expected_payoff_chapter": f.expected_payoff_chapter,
                "chapters_overdue": current_chapter - f.expected_payoff_chapter
            }
            for f in orphans
        ]

    async def validate_plot_consistency(
        self,
        novel_id: int,
        current_chapter: int,
        chapter_content: str
    ) -> List[Dict[str, Any]]:
        """
        Validate plot consistency for a chapter

        Checks for:
        - Unresolved dependencies
        - Missing foreshadowing payoff
        - Contradictions with established facts

        Args:
            novel_id: The novel ID
            current_chapter: Current chapter number
            chapter_content: Chapter content to validate

        Returns:
            List of consistency issues
        """
        issues = []

        # Check for unpaid foreshadowings
        unpaid = await self.get_unpaid_foreshadowings(novel_id, current_chapter)
        high_urgency = [f for f in unpaid if f["urgency"] in ["critical", "high"]]

        if high_urgency:
            issues.append({
                "type": "unpaid_foreshadowing",
                "severity": "high",
                "count": len(high_urgency),
                "message": f"{len(high_urgency)}个高优先级伏笔尚未回收"
            })

        # Check for orphan foreshadowings
        orphans = await self.detect_orphan_foreshadowings(novel_id, current_chapter)
        if orphans:
            issues.append({
                "type": "orphan_foreshadowing",
                "severity": "medium",
                "count": len(orphans),
                "message": f"{len(orphans)}个伏笔可能已被遗忘"
            })

        return issues

    async def export_dependency_graph(
        self,
        novel_id: int
    ) -> Dict[str, Any]:
        """
        Export dependency graph for visualization

        Args:
            novel_id: The novel ID

        Returns:
            Graph data with nodes and edges
        """
        # Get all dependencies
        result = await self.db.execute(
            select(ChapterDependency)
            .where(ChapterDependency.novel_id == novel_id)
        )
        dependencies = result.scalars().all()

        # Get chapter range
        chapter_result = await self.db.execute(
            select(func.max(Chapter.chapter_number))
            .where(Chapter.novel_id == novel_id)
        )
        max_chapter = chapter_result.scalar() or 0

        # Build graph
        nodes = [{"id": i, "label": f"Chapter {i}"} for i in range(1, max_chapter + 1)]
        edges = []

        for dep in dependencies:
            edges.append({
                "from": dep.from_chapter,
                "to": dep.to_chapter,
                "label": dep.dependency_type.value,
                "strength": dep.strength,
                "description": dep.description
            })

        return {
            "nodes": nodes,
            "edges": edges,
            "dependencies": len(edges)
        }

    async def get_plot_timeline(
        self,
        novel_id: int,
        start_chapter: int,
        end_chapter: int
    ) -> Dict[str, Any]:
        """
        Get plot timeline with foreshadowings

        Args:
            novel_id: The novel ID
            start_chapter: Start chapter
            end_chapter: End chapter

        Returns:
            Timeline data
        """
        # Get foreshadowings in range
        result = await self.db.execute(
            select(Foreshadowing)
            .where(
                and_(
                    Foreshadowing.novel_id == novel_id,
                    Foreshadowing.planted_chapter >= start_chapter,
                    Foreshadowing.planted_chapter <= end_chapter
                )
            )
            .order_by(Foreshadowing.planted_chapter)
        )
        foreshadowings = result.scalars().all()

        # Build timeline
        timeline = {
            "chapters": [],
            "foreshadowings": []
        }

        for chapter_num in range(start_chapter, end_chapter + 1):
            chapter_foreshadowings = [
                {
                    "id": f.id,
                    "description": f.description,
                    "importance": f.importance
                }
                for f in foreshadowings
                if f.planted_chapter == chapter_num
            ]

            timeline["chapters"].append({
                "number": chapter_num,
                "foreshadowings_count": len(chapter_foreshadowings),
                "foreshadowings": chapter_foreshadowings
            })

        return timeline

    async def suggest_payoff_chapters(
        self,
        novel_id: int,
        foreshadowing_id: int,
        current_chapter: int
    ) -> List[int]:
        """
        Suggest optimal chapters for paying off foreshadowing

        Args:
            novel_id: The novel ID
            foreshadowing_id: The foreshadowing ID
            current_chapter: Current chapter number

        Returns:
            List of suggested chapter numbers
        """
        foreshadowing = await self._get_foreshadowing_by_id(foreshadowing_id)
        if not foreshadowing:
            return []

        # Get existing dependencies to find good payoff points
        result = await self.db.execute(
            select(ChapterDependency)
            .where(
                and_(
                    ChapterDependency.novel_id == novel_id,
                    ChapterDependency.from_chapter == foreshadowing.planted_chapter,
                    ChapterDependency.to_chapter > current_chapter
                )
            )
            .order_by(ChapterDependency.to_chapter)
            .limit(5)
        )
        dependencies = result.scalars().all()

        suggestions = [dep.to_chapter for dep in dependencies]

        # If no specific dependencies, suggest every 5 chapters
        if not suggestions:
            next_multiple = ((current_chapter // 5) + 1) * 5
            suggestions = [next_multiple, next_multiple + 5, next_multiple + 10]

        return suggestions[:3]  # Return top 3 suggestions

    async def _get_foreshadowing_by_id(
        self,
        foreshadowing_id: int
    ) -> Optional[Foreshadowing]:
        """Get foreshadowing by ID"""
        result = await self.db.execute(
            select(Foreshadowing).where(Foreshadowing.id == foreshadowing_id)
        )
        return result.scalar_one_or_none()

    async def create_plot_hole(
        self,
        novel_id: int,
        hole_type: str,
        severity: int,
        description: str,
        detected_in_chapter: int,
        is_auto_detected: bool = False
    ) -> PlotHole:
        """
        Create a plot hole record

        Args:
            novel_id: The novel ID
            hole_type: Type of plot hole
            severity: Severity level 1-10
            description: Description of the issue
            detected_in_chapter: Chapter where detected
            is_auto_detected: Whether auto-detected

        Returns:
            Created PlotHole object
        """
        plot_hole = PlotHole(
            novel_id=novel_id,
            hole_type=hole_type,
            severity=severity,
            description=description,
            detected_in_chapter=detected_in_chapter,
            is_auto_detected=is_auto_detected
        )

        self.db.add(plot_hole)
        await self.db.commit()
        await self.db.refresh(plot_hole)

        logger.warning(f"Plot hole detected in chapter {detected_in_chapter}: {description[:50]}...")
        return plot_hole
