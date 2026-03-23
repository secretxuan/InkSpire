"""
Timeline Plot Viewer Service

This module provides timeline viewing functionality for LLMs to understand
plot development chronologically and track character growth across chapters.

Key features:
- Chronological plot event viewing
- Event type classification
- Character progression tracking
- Turning point identification
- Timeline export
"""

from typing import Optional, List, Dict, Any, Union
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
import logging
from dataclasses import dataclass, field
from datetime import datetime
import re

from app.models.chapter import Chapter


logger = logging.getLogger(__name__)


@dataclass
class PlotEvent:
    """A plot event in the timeline"""
    chapter: int
    event_type: str  # cultivation, battle, dialogue, plot_twist, etc.
    description: str
    participants: List[str] = field(default_factory=list)
    outcome: Optional[str] = None
    power_level: Optional[str] = None
    significance: str = "medium"  # low, medium, high, critical


@dataclass
class TimelineView:
    """Complete timeline view"""
    novel_id: int
    start_chapter: int
    end_chapter: int
    total_chapters: int
    events: List[PlotEvent] = field(default_factory=list)
    character_arcs: Dict[str, List[str]] = field(default_factory=dict)
    turning_points: List[Dict[str, Any]] = field(default_factory=list)
    plot_summary: Optional[Dict[str, Any]] = None


class TimelineViewer:
    """
    Timeline viewing service for LLMs

    Enables viewing plot development chronologically:
    - Events by chapter order
    - Character growth tracking
    - Turning point identification
    - Plot gap detection
    """

    def __init__(self, db: AsyncSession):
        """
        Initialize TimelineViewer

        Args:
            db: Database session
        """
        self.db = db

    @staticmethod
    def _chapter_no(chapter: Chapter) -> int:
        return getattr(chapter, "chapter_number", getattr(chapter, "number", 0))

    async def get_timeline_view(
        self,
        novel_id: int,
        start_chapter: int,
        end_chapter: int,
        focus_characters: Optional[List[str]] = None
    ) -> TimelineView:
        """
        Get timeline view for a chapter range

        Args:
            novel_id: The novel ID
            start_chapter: Starting chapter
            end_chapter: Ending chapter
            focus_characters: Characters to track specifically

        Returns:
            TimelineView with events and character arcs
        """
        # Get chapters
        chapters = await self._get_chapters(
            novel_id=novel_id,
            start_chapter=start_chapter,
            end_chapter=end_chapter
        )

        events = []

        # Process each chapter
        for chapter in chapters:
            # Classify event type
            event_type = await self._classify_event(chapter.content)

            # Extract participants
            participants = await self._extract_participants(chapter.content)

            # Detect power level (if mentioned)
            power_level = await self._detect_power_level(chapter.content)

            # Determine significance
            significance = await self._determine_significance(
                content=chapter.content,
                event_type=event_type
            )

            event = PlotEvent(
                chapter=self._chapter_no(chapter),
                event_type=event_type,
                description=chapter.title or f"第{self._chapter_no(chapter)}章",
                participants=participants,
                outcome=None,  # Could be extracted from content
                power_level=power_level,
                significance=significance
            )

            events.append(event)

        # Build character arcs if requested
        character_arcs = {}
        if focus_characters:
            for character in focus_characters:
                arc = await self._build_character_arc(
                    events=events,
                    character_name=character
                )
                if arc:
                    character_arcs[character] = arc

        return TimelineView(
            novel_id=novel_id,
            start_chapter=start_chapter,
            end_chapter=end_chapter,
            total_chapters=len(chapters),
            events=events,
            character_arcs=character_arcs
        )

    async def identify_turning_points(
        self,
        novel_id: int,
        start_chapter: int,
        end_chapter: int,
        min_significance: str = "high"
    ) -> List[Dict[str, Any]]:
        """
        Identify key plot turning points

        Args:
            novel_id: The novel ID
            start_chapter: Starting chapter
            end_chapter: Ending chapter
            min_significance: Minimum significance level

        Returns:
            List of turning point events
        """
        timeline = await self.get_timeline_view(
            novel_id=novel_id,
            start_chapter=start_chapter,
            end_chapter=end_chapter
        )

        significance_levels = {"low": 0, "medium": 1, "high": 2, "critical": 3}
        min_level = significance_levels[min_significance]

        turning_points = [
            {
                "chapter": event.chapter,
                "event": event.description,
                "type": event.event_type,
                "significance": event.significance
            }
            for event in timeline.events
            if significance_levels.get(event.significance, 0) >= min_level
        ]

        return turning_points

    async def get_plot_summary(
        self,
        timeline: TimelineView
    ) -> Dict[str, Any]:
        """
        Get summary of plot from timeline view

        Args:
            timeline: TimelineView object

        Returns:
            Plot summary
        """
        # Count event types
        event_counts = {}
        for event in timeline.events:
            event_counts[event.event_type] = event_counts.get(event.event_type, 0) + 1

        # Identify main characters
        all_participants = set()
        for event in timeline.events:
            # Check if event has participants attribute
            if hasattr(event, 'participants') and event.participants:
                all_participants.update(event.participants)

        # Count milestones
        breakthrough_count = sum(
            1 for event in timeline.events
            if event.event_type == "cultivation" and event.significance in ["high", "critical"]
        )

        return {
            "total_events": len(timeline.events),
            "event_distribution": event_counts,
            "main_characters": list(all_participants),
            "growth_milestones": {
                "breakthrough_count": breakthrough_count,
                "battle_count": event_counts.get("battle", 0),
                "dialogue_count": event_counts.get("dialogue", 0)
            },
            "chapter_range": f"{timeline.start_chapter}-{timeline.end_chapter}"
        }

    async def export_timeline(
        self,
        timeline: TimelineView,
        format: str = "json"
    ) -> Union[Dict[str, Any], str]:
        """
        Export timeline in specified format

        Args:
            timeline: TimelineView object
            format: Export format (json, text, markdown)

        Returns:
            Exported timeline data
        """
        if format == "json":
            return {
                "novel_id": getattr(timeline, "novel_id", None),
                "chapter_range": f"{getattr(timeline, 'start_chapter', 0)}-{getattr(timeline, 'end_chapter', 0)}",
                "total_chapters": getattr(timeline, "total_chapters", len(getattr(timeline, "events", []))),
                "events": [
                    {
                        "chapter": getattr(e, "chapter", None),
                        "type": getattr(e, "event_type", None),
                        "description": getattr(e, "description", None),
                        "participants": getattr(e, "participants", []),
                        "significance": getattr(e, "significance", "medium")
                    }
                    for e in getattr(timeline, "events", [])
                ],
                "character_arcs": getattr(timeline, "character_arcs", {}),
                "turning_points": getattr(timeline, "turning_points", [])
            }

        elif format == "text":
            lines = [
                f"时间线视图 - 第{getattr(timeline, 'start_chapter', 0)}章到第{getattr(timeline, 'end_chapter', 0)}章",
                f"总章节数: {getattr(timeline, 'total_chapters', len(getattr(timeline, 'events', [])))}",
                "",
                "剧情事件:"
            ]

            for event in getattr(timeline, "events", []):
                lines.append(
                    f"第{getattr(event, 'chapter', '?')}章 [{getattr(event, 'event_type', 'unknown')}] "
                    f"{getattr(event, 'description', '')}"
                )

            if getattr(timeline, "character_arcs", None):
                lines.append("")
                lines.append("角色成长:")
                for char, arc in timeline.character_arcs.items():
                    lines.append(f"{char}: {' → '.join(arc)}")

            return "\n".join(lines)

        elif format == "markdown":
            lines = [
                f"# 剧情时间线 (第{getattr(timeline, 'start_chapter', 0)}-{getattr(timeline, 'end_chapter', 0)}章)",
                "",
                "## 剧情事件"
            ]

            for event in getattr(timeline, "events", []):
                lines.append(f"### 第{getattr(event, 'chapter', '?')}章 - {getattr(event, 'description', '')}")
                lines.append(f"- **类型**: {getattr(event, 'event_type', 'unknown')}")
                lines.append(f"- **重要性**: {getattr(event, 'significance', 'medium')}")
                participants = getattr(event, "participants", [])
                if participants:
                    lines.append(f"- **参与者**: {', '.join(participants)}")
                lines.append("")

            return "\n".join(lines)

    async def _get_chapters(
        self,
        novel_id: int,
        start_chapter: int,
        end_chapter: int
    ) -> List[Chapter]:
        """Get chapters from database"""
        query = select(Chapter).where(
            and_(
                Chapter.novel_id == novel_id,
                Chapter.chapter_number >= start_chapter,
                Chapter.chapter_number <= end_chapter
            )
        ).order_by(Chapter.chapter_number)

        result = await self.db.execute(query)
        return result.scalars().all()

    async def _classify_event(self, content: str) -> str:
        """
        Classify the type of plot event

        Returns:
            Event type string
        """
        # Battle indicators
        battle_keywords = [
            "战斗", "击败", "胜利", "失败", "交手", "比试",
            "拔剑", "剑气", "法术", "攻击", "防御", "出鞘"
        ]

        # Cultivation indicators
        cultivation_keywords = [
            "修炼", "突破", "炼气", "筑基", "金丹", "元婴",
            "运转", "吸收", "灵气", "境界", "层次", "盘膝"
        ]

        # Dialogue indicators
        dialogue_keywords = [
            "说道", "道", "问", "答", "笑道",
            "「", "「", """, """, "对话"
        ]

        # Plot development
        plot_keywords = [
            "意外", "突然", "没想到", "竟然", "原来"
        ]

        # Count matches
        battle_count = sum(1 for kw in battle_keywords if kw in content)
        cultivation_count = sum(1 for kw in cultivation_keywords if kw in content)
        dialogue_count = sum(1 for kw in dialogue_keywords if kw in content)
        plot_count = sum(1 for kw in plot_keywords if kw in content)

        # Determine type (lower threshold for battle)
        if battle_count >= 1:
            return "battle"
        elif cultivation_count >= 1:
            return "cultivation"
        elif dialogue_count >= 1:
            return "dialogue"
        elif plot_count >= 1:
            return "plot_twist"
        else:
            return "development"

    async def _extract_participants(self, content: str) -> List[str]:
        """
        Extract character names from content

        Returns:
            List of participant names
        """
        # This is a simplified implementation
        # In production, would use NER or integrate with CharacterTracker
        participants = []

        # Filter out common non-name patterns (locations, common words)
        invalid_patterns = [
            r'在[\u4e00-\u9fa5]+中',  # 在XXX中 (locations)
            r'[\u4e00-\u9fa5]*洞[\u4e00-\u9fa5]*',  # XXX洞 (cave/room names)
            r'[\u4e00-\u9fa5]*山[\u4e00-\u9fa5]*',  # XXX山 (mountain names)
        ]

        # Common name patterns - match names followed by common verbs/particles
        # Support 2-4 character names
        name_pattern = r'([\u4e00-\u9fa5]{2,4})(?:是|的|说|道|想|看|和|与|遇到|了)'

        matches = re.findall(name_pattern, content)

        # Filter out common non-name words and invalid patterns
        invalid_names = {"一个", "这个", "那个", "山洞", "山洞中", "张三在", "李云和", "在山洞"}

        # Deduplicate while preserving order
        seen = set()
        for name in matches:
            # Check if name matches invalid patterns
            is_invalid = False
            for pattern in invalid_patterns:
                if re.search(pattern, name):
                    is_invalid = True
                    break

            if not is_invalid and name not in seen and name not in invalid_names:
                participants.append(name)
                seen.add(name)

        # Also extract names that appear after "和" or "与" or "遇到"
        connector_pattern = r'[和与遇到]([\u4e00-\u9fa5]{2,4})(?:是|的|说|道|想|看|在|了)'
        connector_matches = re.findall(connector_pattern, content)
        for name in connector_matches:
            is_invalid = False
            for pattern in invalid_patterns:
                if re.search(pattern, name):
                    is_invalid = True
                    break

            if not is_invalid and name not in seen and name not in invalid_names:
                participants.append(name)
                seen.add(name)

        # Extract names at the end of sentences (after 遇到/了)
        end_pattern = r'[遇到啦]了?([\u4e00-\u9fa5]{2,4})$'
        end_matches = re.findall(end_pattern, content)
        for name in end_matches:
            if name not in seen and name not in invalid_names:
                participants.append(name)
                seen.add(name)

        return participants

    async def _detect_power_level(self, content: str) -> Optional[str]:
        """
        Detect cultivation level mentioned in content

        Returns:
            Power level string or None
        """
        # Look for cultivation level mentions
        levels = [
            r'炼气期[一二三四五六七八九十]+层',
            r'筑基期[一二三四五六七八九十]+层',
            r'金丹期[一二三四五六七八九十]+层',
            r'元婴期[一二三四五六七八九十]+层'
        ]

        for pattern in levels:
            match = re.search(pattern, content)
            if match:
                return match.group(0)

        return None

    async def _determine_significance(
        self,
        content: str,
        event_type: str
    ) -> str:
        """
        Determine the significance of an event

        Returns:
            Significance level
        """
        # High significance keywords
        critical_keywords = ["突破", "渡劫", "生死战", "大决战", "第一"]
        high_keywords = ["击败", "胜利", "受伤", "中毒"]

        # Check content length (longer = more significant)
        content_length = len(content)

        score = 0.5  # Base score

        # Add points for keywords
        for kw in critical_keywords:
            if kw in content:
                score += 0.3

        for kw in high_keywords:
            if kw in content:
                score += 0.2

        # Add points for content length
        if content_length > 500:
            score += 0.2

        # Determine level
        if score >= 0.8:
            return "critical"
        elif score >= 0.6:
            return "high"
        elif score >= 0.4:
            return "medium"
        else:
            return "low"

    async def _build_character_arc(
        self,
        events: List[PlotEvent],
        character_name: str
    ) -> List[str]:
        """
        Build character progression arc

        Args:
            events: List of plot events
            character_name: Character to track

        Returns:
            List of states/levels
        """
        arc = []

        for event in events:
            # Check if character participated
            if character_name in event.participants:
                # Add power level if available
                if event.power_level:
                    arc.append(event.power_level)
                elif event.event_type == "cultivation":
                    # Try to extract from description
                    arc.append("修炼")

        return arc

    async def _filter_by_event_type(
        self,
        events: List[PlotEvent],
        event_types: List[str]
    ) -> List[PlotEvent]:
        """Filter events by type"""
        return [
            event for event in events
            if event.event_type in event_types
        ]

    async def _detect_plot_gaps(
        self,
        character_arcs: Dict[str, List[str]]
    ) -> List[Dict[str, Any]]:
        """
        Detect gaps or inconsistencies in character progression

        Args:
            character_arcs: Character progression arcs

        Returns:
            List of gap descriptions
        """
        gaps = []

        # Check for cultivation level gaps
        for character, arc in character_arcs.items():
            # Check for obvious gaps
            for i in range(len(arc) - 1):
                current = arc[i]
                next_level = arc[i + 1]

                # If it's cultivation levels, check for gaps
                if "期" in current and "期" in next_level:
                    # Simple heuristic: check if levels are far apart
                    levels = ["炼气", "筑基", "金丹", "元婴", "化神"]
                    try:
                        current_idx = levels.index(current.split("期")[0])
                        next_idx = levels.index(next_level.split("期")[0])

                        if next_idx - current_idx > 1:
                            gaps.append({
                                "character": character,
                                "from": current,
                                "to": next_level,
                                "issue": "missing_intermediate_levels",
                                "severity": "medium"
                            })
                    except (ValueError, IndexError):
                        pass

        return gaps

    async def _get_chapter_diff(
        self,
        chapter_a: Chapter,
        chapter_b: Chapter
    ) -> Dict[str, Any]:
        """
        Get differences between two chapters

        Args:
            chapter_a: First chapter
            chapter_b: Second chapter

        Returns:
            Dictionary of differences
        """
        diffs = {}

        # Check for power level changes - extract from content
        power_a = await self._detect_power_level(chapter_a.content)
        power_b = await self._detect_power_level(chapter_b.content)

        if power_a and power_b and power_a != power_b:
            diffs["power_level"] = {
                "from": power_a,
                "to": power_b,
                "chapter_a": self._chapter_no(chapter_a),
                "chapter_b": self._chapter_no(chapter_b)
            }

        return diffs
