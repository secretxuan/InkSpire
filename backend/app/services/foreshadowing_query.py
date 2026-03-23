"""
Foreshadowing Query Service

This module provides a query interface for LLMs to check unpaid foreshadowings
and ensure proper payoff during novel generation.

Key features:
- Get all unpaid foreshadowings for current chapter
- Calculate urgency (critical, high, medium, low)
- Provide payoff suggestions
- Retrieve planting context
- Batch query multiple foreshadowings
"""

from typing import Optional, List, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
import logging
from dataclasses import dataclass, field

from app.models.chapter_dependency import Foreshadowing, ForeshadowingStatus
from app.models.chapter import Chapter


logger = logging.getLogger(__name__)


def _chapter_no(chapter: Chapter) -> int:
    chapter_number = getattr(chapter, "chapter_number", None)
    if isinstance(chapter_number, int):
        return chapter_number
    legacy_number = getattr(chapter, "number", None)
    if isinstance(legacy_number, int):
        return legacy_number
    return 0


@dataclass
class ForeshadowingContext:
    """Complete foreshadowing context for a chapter"""
    current_chapter: int
    urgent_foreshadowings: List[Dict[str, Any]] = field(default_factory=list)
    upcoming_foreshadowings: List[Dict[str, Any]] = field(default_factory=list)
    total_unpaid: int = 0
    suggestions: List[str] = field(default_factory=list)

    @property
    def pending(self) -> List[Dict[str, Any]]:
        """Compatibility alias used by context integration."""
        return [*self.urgent_foreshadowings, *self.upcoming_foreshadowings]


@dataclass
class ForeshadowingDetail:
    """Detailed foreshadowing information"""
    id: int
    planted_chapter: int
    description: str
    expected_payoff: str
    urgency: str
    overdue_by: Optional[int] = None
    distance_to_payoff: Optional[int] = None
    suggested_payoff_chapter: Optional[int] = None
    planting_context: Optional[Dict[str, Any]] = None


class ForeshadowingQuery:
    """
    Foreshadowing query service for LLMs

    Enables querying foreshadowings during generation:
    - Check unpaid foreshadowings
    - Calculate urgency levels
    - Get payoff suggestions
    - Retrieve planting context
    """

    def __init__(self, db: AsyncSession):
        """
        Initialize ForeshadowingQuery

        Args:
            db: Database session
        """
        self.db = db

    async def get_foreshadowing_context(
        self,
        novel_id: int,
        current_chapter: int,
        include_paid: bool = False,
        min_urgency: str = "medium"
    ) -> ForeshadowingContext:
        """
        Get complete foreshadowing context for current chapter

        Args:
            novel_id: The novel ID
            current_chapter: Current chapter number
            include_paid: Whether to include paid foreshadowings
            min_urgency: Minimum urgency level (low, medium, high, critical)

        Returns:
            ForeshadowingContext with all relevant foreshadowings
        """
        # Get unpaid foreshadowings
        foreshadowings = await self._get_unpaid_foreshadowings(
            novel_id=novel_id,
            current_chapter=current_chapter
        )

        # Calculate urgency for each
        urgent_foreshadowings = []
        upcoming_foreshadowings = []

        for foreshadowing in foreshadowings:
            urgency_info = await self._calculate_urgency(
                foreshadowing=foreshadowing,
                current_chapter=current_chapter
            )

            # Filter by minimum urgency
            urgency_levels = {"low": 0, "medium": 1, "high": 2, "critical": 3}
            if urgency_levels[urgency_info["level"]] < urgency_levels[min_urgency]:
                continue

            foreshadowing_dict = {
                "id": foreshadowing.id,
                "planted_chapter": foreshadowing.planted_chapter,
                "description": foreshadowing.description or "未描述",
                "expected_payoff": foreshadowing.expected_payoff or "未指定",
                "urgency": urgency_info["level"],
                "status": foreshadowing.status.value if hasattr(foreshadowing.status, 'value') else foreshadowing.status
            }

            # Add urgency-specific info
            # Put both critical and high urgency in urgent_foreshadowings
            if urgency_info["level"] in ["critical", "high"]:
                if "overdue_by" in urgency_info:
                    foreshadowing_dict["overdue_by"] = urgency_info["overdue_by"]
                if "distance_to_payoff" in urgency_info:
                    foreshadowing_dict["distance_to_payoff"] = urgency_info["distance_to_payoff"]
                urgent_foreshadowings.append(foreshadowing_dict)
            else:
                foreshadowing_dict["distance_to_payoff"] = urgency_info.get("distance_to_payoff", 0)
                upcoming_foreshadowings.append(foreshadowing_dict)

        # Generate suggestions
        suggestions = await self._generate_suggestions(
            urgent_foreshadowings=urgent_foreshadowings,
            current_chapter=current_chapter
        )

        return ForeshadowingContext(
            current_chapter=current_chapter,
            urgent_foreshadowings=urgent_foreshadowings,
            upcoming_foreshadowings=upcoming_foreshadowings,
            total_unpaid=len(foreshadowings),
            suggestions=suggestions
        )

    async def get_foreshadowing_detail(
        self,
        foreshadowing_id: int,
        current_chapter: int
    ) -> ForeshadowingDetail:
        """
        Get detailed information about a specific foreshadowing

        Args:
            foreshadowing_id: The foreshadowing ID
            current_chapter: Current chapter number

        Returns:
            ForeshadowingDetail with complete information
        """
        # Get foreshadowing from database
        query = select(Foreshadowing).where(Foreshadowing.id == foreshadowing_id)
        result = await self.db.execute(query)
        foreshadowing = result.scalar_one_or_none()

        if not foreshadowing:
            raise ValueError(f"Foreshadowing {foreshadowing_id} not found")

        # Calculate urgency
        urgency_info = await self._calculate_urgency(
            foreshadowing=foreshadowing,
            current_chapter=current_chapter
        )

        # Get payoff suggestion
        suggestion = await self._get_payoff_suggestions(
            foreshadowing=foreshadowing,
            current_chapter=current_chapter
        )

        # Get planting context
        planting_context = await self._get_planting_context(
            foreshadowing=foreshadowing
        )

        return ForeshadowingDetail(
            id=foreshadowing.id,
            planted_chapter=foreshadowing.planted_chapter,
            description=foreshadowing.description or "未描述",
            expected_payoff=foreshadowing.expected_payoff or "未指定",
            urgency=urgency_info["level"],
            overdue_by=urgency_info.get("overdue_by"),
            distance_to_payoff=urgency_info.get("distance_to_payoff"),
            suggested_payoff_chapter=suggestion.get("suggested_chapter"),
            planting_context=planting_context
        )

    async def batch_query_foreshadowings(
        self,
        novel_id: int,
        foreshadowing_ids: List[int],
        current_chapter: int
    ) -> List[Dict[str, Any]]:
        """
        Query multiple foreshadowings at once

        Args:
            novel_id: The novel ID
            foreshadowing_ids: List of foreshadowing IDs
            current_chapter: Current chapter number

        Returns:
            List of foreshadowing details
        """
        details = []

        for foreshadowing_id in foreshadowing_ids:
            try:
                detail = await self.get_foreshadowing_detail(
                    foreshadowing_id=foreshadowing_id,
                    current_chapter=current_chapter
                )
                # Convert ForeshadowingDetail to dict
                if hasattr(detail, '__dict__'):
                    details.append(detail.__dict__)
                elif isinstance(detail, dict):
                    details.append(detail)
                else:
                    logger.warning(f"Unexpected detail type for foreshadowing {foreshadowing_id}")
            except ValueError as e:
                logger.warning(f"Failed to get foreshadowing {foreshadowing_id}: {e}")
                continue

        return details

    async def _get_unpaid_foreshadowings(
        self,
        novel_id: int,
        current_chapter: int
    ) -> List[Foreshadowing]:
        """Get all unpaid foreshadowings for a novel"""
        query = select(Foreshadowing).where(
            and_(
                Foreshadowing.novel_id == novel_id,
                Foreshadowing.status == ForeshadowingStatus.UNPAID
            )
        )

        result = await self.db.execute(query)
        return result.scalars().all()

    async def _calculate_urgency(
        self,
        foreshadowing: Foreshadowing,
        current_chapter: int
    ) -> Dict[str, Any]:
        """
        Calculate urgency level for a foreshadowing

        Returns:
            Dict with urgency info:
            {
                "level": "critical" | "high" | "medium" | "low",
                "overdue_by": int (if critical),
                "distance_to_payoff": int (if not overdue)
            }
        """
        expected_chapter = foreshadowing.expected_payoff_chapter

        if not expected_chapter:
            # No expected chapter, default to medium urgency
            return {"level": "medium"}

        if current_chapter > expected_chapter:
            # Overdue
            overdue_by = current_chapter - expected_chapter
            if overdue_by >= 5:
                return {"level": "critical", "overdue_by": overdue_by}
            else:
                return {"level": "high", "overdue_by": overdue_by}
        else:
            # Not yet due
            distance = expected_chapter - current_chapter
            if distance <= 2:
                return {"level": "high", "distance_to_payoff": distance}
            elif distance <= 5:
                return {"level": "medium", "distance_to_payoff": distance}
            else:
                return {"level": "low", "distance_to_payoff": distance}

    async def _get_payoff_suggestions(
        self,
        foreshadowing: Foreshadowing,
        current_chapter: int
    ) -> Dict[str, Any]:
        """
        Suggest when and how to pay off this foreshadowing

        Returns:
            Dict with suggestion:
            {
                "suggested_chapter": int,
                "reason": str,
                "approach": str
            }
        """
        expected_chapter = foreshadowing.expected_payoff_chapter

        if not expected_chapter:
            # No expected chapter, suggest soon
            return {
                "suggested_chapter": current_chapter,
                "reason": "未指定预期章节，建议尽快回收",
                "approach": "当前章节"
            }

        if current_chapter > expected_chapter:
            # Already overdue, suggest immediately
            return {
                "suggested_chapter": current_chapter,
                "reason": f"已过期{current_chapter - expected_chapter}章，应立即回收",
                "approach": "当前章节（紧急）"
            }
        else:
            # Not yet due, suggest on schedule
            return {
                "suggested_chapter": expected_chapter,
                "reason": f"距离预期还有{expected_chapter - current_chapter}章",
                "approach": "按原计划"
            }

    async def _get_planting_context(
        self,
        foreshadowing: Foreshadowing
    ) -> Optional[Dict[str, Any]]:
        """
        Get the context where this foreshadowing was planted

        Returns:
            Dict with planting context or None
        """
        try:
            # Use _get_chapter_content to get the chapter
            chapter = await self._get_chapter_content(
                novel_id=foreshadowing.novel_id,
                chapter_number=foreshadowing.planted_chapter
            )

            if not chapter:
                return None

            # Extract relevant context around foreshadowing
            # For now, return the full chapter content
            # In production, could extract specific paragraphs
            return {
                "chapter": _chapter_no(chapter),
                "title": chapter.title or f"第{_chapter_no(chapter)}章",
                "content": chapter.content[:500] + "..." if len(chapter.content) > 500 else chapter.content
            }
        except Exception as e:
            logger.error(f"Failed to get planting context: {e}")
            return None

    async def _generate_suggestions(
        self,
        urgent_foreshadowings: List[Dict[str, Any]],
        current_chapter: int
    ) -> List[str]:
        """
        Generate suggestions for handling urgent foreshadowings

        Returns:
            List of suggestion strings
        """
        suggestions = []

        if not urgent_foreshadowings:
            return ["当前没有紧急伏笔需要回收"]

        critical_count = sum(1 for f in urgent_foreshadowings if f["urgency"] == "critical")
        high_count = sum(1 for f in urgent_foreshadowings if f["urgency"] == "high")

        if critical_count > 0:
            suggestions.append(f"⚠️ 有{critical_count}个伏笔已过期，应立即回收")

        if high_count > 0:
            suggestions.append(f"📌 有{high_count}个伏笔即将到期，建议近期处理")

        # Specific suggestions for each foreshadowing
        for foreshadowing in urgent_foreshadowings[:3]:  # Max 3 suggestions
            if foreshadowing["urgency"] == "critical":
                suggestions.append(
                    f"- 【{foreshadowing['description']}】已过期{foreshadowing.get('overdue_by', 0)}章"
                )
            elif foreshadowing["urgency"] == "high":
                suggestions.append(
                    f"- 【{foreshadowing['description']}】距离预期还有{foreshadowing.get('distance_to_payoff', 0)}章"
                )

        return suggestions

    async def _filter_by_urgency(
        self,
        foreshadowings: List[Foreshadowing],
        current_chapter: int,
        min_urgency: str = "medium"
    ) -> List[Dict[str, Any]]:
        """
        Filter foreshadowings by minimum urgency level

        Args:
            foreshadowings: List of foreshadowings
            current_chapter: Current chapter number
            min_urgency: Minimum urgency (low, medium, high, critical)

        Returns:
            Filtered list with urgency info
        """
        urgency_levels = {"low": 0, "medium": 1, "high": 2, "critical": 3}
        min_level = urgency_levels[min_urgency]

        filtered = []

        for foreshadowing in foreshadowings:
            urgency_info = await self._calculate_urgency(
                foreshadowing=foreshadowing,
                current_chapter=current_chapter
            )

            if urgency_levels[urgency_info["level"]] >= min_level:
                filtered.append({
                    "id": foreshadowing.id,
                    "planted_chapter": foreshadowing.planted_chapter,
                    "description": foreshadowing.description,
                    "urgency": urgency_info["level"]
                })

        return filtered

    async def _get_foreshadowing_with_context(
        self,
        foreshadowing: Foreshadowing
    ) -> Dict[str, Any]:
        """
        Get foreshadowing with planting context

        Args:
            foreshadowing: Foreshadowing object

        Returns:
            Dict with foreshadowing info and planting context
        """
        planting_context = await self._get_planting_context(foreshadowing)

        return {
            "id": foreshadowing.id,
            "planted_chapter": foreshadowing.planted_chapter,
            "description": foreshadowing.description,
            "expected_payoff_chapter": foreshadowing.expected_payoff_chapter,
            "status": foreshadowing.status.value if hasattr(foreshadowing.status, 'value') else foreshadowing.status,
            "planting_context": planting_context
        }

    async def _get_chapter_content(
        self,
        novel_id: int,
        chapter_number: int
    ) -> Optional[Chapter]:
        """Get chapter content"""
        query = select(Chapter).where(
            and_(
                Chapter.novel_id == novel_id,
                Chapter.chapter_number == chapter_number
            )
        )

        result = await self.db.execute(query)
        return result.scalar_one_or_none()
