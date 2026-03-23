"""
Intelligent Content Organization and Navigation System

This system provides smart organization tools for managing long novels
with scene detection, chapter grouping, narrative arc visualization,
and intelligent navigation.
"""

from typing import Dict, List, Optional, Any, Tuple, Set
from dataclasses import dataclass, field
from datetime import datetime, date, timedelta
from enum import Enum
import json
import re
from collections import Counter, defaultdict
from decimal import Decimal

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, func, desc


class SceneType(str, Enum):
    """Scene types"""
    ACTION = "action"  # Action sequences
    DIALOGUE = "dialogue"  # Dialogue-heavy
    DESCRIPTION = "description"  # Descriptive prose
    TRANSITION = "transition"  # Scene transitions
    CLIMAX = "climax"  # Climax scenes
    RESOLUTION = "resolution"  # Resolution scenes
    EXPOSITION = "exposition"  # Information delivery
    REFLECTION = "reflection"  # Character reflection
    FLASHBACK = "flashback"  # Flashback scenes
    DREAM = "dream"  # Dream sequences


class GroupType(str, Enum):
    """Chapter grouping types"""
    ARC = "arc"  # Story arc
    VOLUME = "volume"  # Volume/book
    PART = "part"  # Part/section
    ACT = "act"  # Act (3-act structure)
    SEASON = "season"  # Season (for web serials)
    CUSTOM = "custom"  # Custom grouping


class NarrativeEventType(str, Enum):
    """Narrative event types"""
    INCITING_INCIDENT = "inciting_incident"  # Story kickoff
    PLOT_POINT_1 = "plot_point_1"  # First major plot point
    MIDPOINT = "midpoint"  # Story midpoint
    PLOT_POINT_2 = "plot_point_2"  # Second major plot point
    CLIMAX = "climax"  # Story climax
    RESOLUTION = "resolution"  # Story resolution
    CHARACTER_INTRO = "character_intro"  # Character introduced
    CONFLICT = "conflict"  # Conflict introduced
    TWIST = "twist"  # Plot twist
    REVELATION = "revelation"  # Major revelation


@dataclass
class Scene:
    """Individual scene within a chapter"""
    scene_id: str
    chapter_id: int
    scene_number: int
    start_pos: int
    end_pos: int
    content: str

    # Scene classification
    scene_type: SceneType
    characters_present: List[str] = field(default_factory=list)
    location: Optional[str] = None
    time_of_day: Optional[str] = None

    # Features
    dialogue_ratio: float = 0.0
    action_ratio: float = 0.0
    description_ratio: float = 0.0

    # Tags
    tags: List[str] = field(default_factory=list)

    # Metadata
    word_count: int = 0


@dataclass
class ChapterGroup:
    """Group of related chapters"""
    group_id: str
    novel_id: int
    group_type: GroupType
    name: str
    description: str = ""

    # Structure
    chapter_ids: List[int] = field(default_factory=list)
    start_chapter: int = 0
    end_chapter: int = 0

    # Narrative position
    position_in_story: int = 0  # 1, 2, 3...

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)
    color_code: str = "#3498db"  # For UI visualization


@dataclass
class NarrativeArc:
    """Narrative arc structure"""
    arc_id: str
    novel_id: int
    name: str

    # Structure
    acts: List[str] = field(default_factory=list)  # Act names
    act_boundaries: List[int] = field(default_factory=list)  # Chapter numbers

    # Events
    key_events: Dict[NarrativeEventType, int] = field(default_factory=dict)  # Event -> chapter

    # Pacing
    pacing_curve: List[float] = field(default_factory=list)  # Tension per chapter

    # Themes
    main_themes: List[str] = field(default_factory=list)


@dataclass
class TimelineEntry:
    """Story timeline entry"""
    entry_id: str
    chapter_id: int
    scene_id: Optional[str] = None

    # Time information
    story_time: Optional[str] = None  # "Day 1", "3 months later", etc.
    story_date: Optional[date] = None  # If specific date
    relative_time: Optional[str] = None  # "2 days after previous"

    # Duration
    duration: Optional[str] = None  # "2 hours", "3 days"

    # Context
    description: str = ""
    simultaneous_with: List[str] = field(default_factory=list)  # Other entry IDs


@dataclass
class CharacterAppearance:
    """Character appearance tracking"""
    character_id: int
    character_name: str

    # Appearances
    appearances: List[Tuple[int, Optional[str]]] = field(default_factory=list)  # (chapter_id, scene_id)

    # First appearance
    first_appearance_chapter: int = 0
    first_appearance_scene: Optional[str] = None

    # Statistics
    total_appearances: int = 0
    appearance_frequency: float = 0.0  # Appearances per chapter


@dataclass
class PlotThread:
    """Plot thread tracking"""
    thread_id: str
    novel_id: int
    name: str
    description: str = ""

    # Thread progression
    introduced_chapter: int = 0
    resolved_chapter: Optional[int] = None
    status: str = "active"  # active, resolved, abandoned

    # Key chapters
    key_chapters: List[int] = field(default_factory=list)

    # Related characters
    main_characters: List[int] = field(default_factory=list)

    # Tags
    tags: List[str] = field(default_factory=list)


@dataclass
class NavigationSuggestion:
    """Navigation suggestion"""
    # Required fields (no defaults)
    suggestion_type: str  # "similar_content", "plot_continuation", "character_focus"
    target_chapter: int
    reason: str

    # Optional fields (with defaults)
    target_scene: Optional[str] = None
    confidence: float = 0.0


@dataclass
class ContentMap:
    """Content organization map"""
    novel_id: int
    total_chapters: int
    total_scenes: int
    total_words: int

    # Structure
    scenes: List[Scene] = field(default_factory=list)
    chapter_groups: List[ChapterGroup] = field(default_factory=list)
    narrative_arc: Optional[NarrativeArc] = None
    timeline: List[TimelineEntry] = field(default_factory=list)

    # Tracking
    character_appearances: List[CharacterAppearance] = field(default_factory=list)
    plot_threads: List[PlotThread] = field(default_factory=list)

    # Metadata
    generated_at: datetime = field(default_factory=datetime.utcnow)
    map_version: int = 1


class SceneDetector:
    """
    Scene boundary detection

    Features:
    - Automatic scene detection
    - Scene type classification
    - Character presence detection
    """

    def __init__(self, db: AsyncSession):
        self.db = db

        # Scene break patterns
        self.scene_break_patterns = [
            r'\n\n\n+',  # Multiple blank lines
            r'\*{3,}',  # *** separators
            r'-{3,}',  # --- separators
            r'~{3,}',  # ~~~ separators
        ]

    async def detect_scenes(
        self,
        chapter_content: str,
        chapter_id: int
    ) -> List[Scene]:
        """
        Detect scenes in chapter

        Args:
            chapter_content: Chapter text
            chapter_id: Chapter ID

        Returns:
            List of scenes
        """
        scenes = []

        # Find scene breaks
        break_positions = [0]

        for pattern in self.scene_break_patterns:
            for match in re.finditer(pattern, chapter_content):
                break_positions.append(match.end())

        break_positions.append(len(chapter_content))
        break_positions = sorted(set(break_positions))

        # Create scenes
        for idx in range(len(break_positions) - 1):
            start = break_positions[idx]
            end = break_positions[idx + 1]
            content = chapter_content[start:end].strip()

            if not content:
                continue

            # Classify scene
            scene_type = await self._classify_scene(content)

            # Extract features
            dialogue_ratio = self._calculate_dialogue_ratio(content)
            action_ratio = self._calculate_action_ratio(content)
            description_ratio = self._calculate_description_ratio(content)

            scene = Scene(
                scene_id=f"ch{chapter_id}_s{idx}",
                chapter_id=chapter_id,
                scene_number=idx + 1,
                start_pos=start,
                end_pos=end,
                content=content,
                scene_type=scene_type,
                dialogue_ratio=dialogue_ratio,
                action_ratio=action_ratio,
                description_ratio=description_ratio,
                word_count=len(content.split())
            )

            scenes.append(scene)

        return scenes

    async def _classify_scene(self, content: str) -> SceneType:
        """Classify scene type"""
        dialogue_ratio = self._calculate_dialogue_ratio(content)
        action_indicators = ["ran", "jumped", "fought", "chased", "attacked"]
        reflection_indicators = ["thought", "wondered", "reflected", "remembered"]

        words = content.lower().split()

        if dialogue_ratio > 0.5:
            return SceneType.DIALOGUE
        elif any(w in words for w in action_indicators):
            return SceneType.ACTION
        elif any(w in words for w in reflection_indicators):
            return SceneType.REFLECTION
        elif "dream" in words or "nightmare" in words:
            return SceneType.DREAM
        elif "flashback" in words or "remembered" in words:
            return SceneType.FLASHBACK
        else:
            return SceneType.DESCRIPTION

    def _calculate_dialogue_ratio(self, content: str) -> float:
        """Calculate dialogue ratio"""
        quote_count = content.count('"')
        dialogue_chars = quote_count * 10  # Estimate
        return dialogue_chars / len(content) if content else 0

    def _calculate_action_ratio(self, content: str) -> float:
        """Calculate action ratio (simplified)"""
        action_verbs = ["ran", "jumped", "fought", "moved", "grabbed"]
        count = sum(1 for w in content.lower().split() if w in action_verbs)
        return count / len(content.split()) if content.split() else 0

    def _calculate_description_ratio(self, content: str) -> float:
        """Calculate description ratio (simplified)"""
        # If not dialogue or action, it's description
        return 1.0 - self._calculate_dialogue_ratio(content)


class ChapterGrouper:
    """
    Chapter grouping manager

    Features:
    - Automatic grouping
    - Custom groups
    - Group visualization
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_group(
        self,
        novel_id: int,
        group_type: GroupType,
        name: str,
        chapter_ids: List[int],
        description: str = ""
    ) -> ChapterGroup:
        """
        Create chapter group

        Args:
            novel_id: Novel ID
            group_type: Group type
            name: Group name
            chapter_ids: Chapter IDs to include
            description: Group description

        Returns:
            Created group
        """
        chapter_ids = sorted(chapter_ids)

        return ChapterGroup(
            group_id=f"group_{novel_id}_{len(chapter_ids)}",
            novel_id=novel_id,
            group_type=group_type,
            name=name,
            description=description,
            chapter_ids=chapter_ids,
            start_chapter=min(chapter_ids),
            end_chapter=max(chapter_ids)
        )

    async def auto_group_chapters(
        self,
        novel_id: int,
        total_chapters: int,
        group_size: int = 10
    ) -> List[ChapterGroup]:
        """
        Automatically group chapters

        Args:
            novel_id: Novel ID
            total_chapters: Total chapters
            group_size: Chapters per group

        Returns:
            List of groups
        """
        groups = []

        for idx in range(0, total_chapters, group_size):
            end_idx = min(idx + group_size, total_chapters)
            chapter_ids = list(range(idx + 1, end_idx + 1))

            group = await self.create_group(
                novel_id=novel_id,
                group_type=GroupType.VOLUME,
                name=f"Volume {len(groups) + 1}",
                chapter_ids=chapter_ids,
                description=f"Chapters {idx + 1}-{end_idx}"
            )

            groups.append(group)

        return groups


class NarrativeArcBuilder:
    """
    Narrative arc visualization

    Features:
    - Story structure analysis
    - Event mapping
    - Pacing curves
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def build_arc(
        self,
        novel_id: int,
        total_chapters: int,
        key_events: Dict[NarrativeEventType, int]
    ) -> NarrativeArc:
        """
        Build narrative arc

        Args:
            novel_id: Novel ID
            total_chapters: Total chapters
            key_events: Key plot events

        Returns:
            Narrative arc
        """
        # Determine act structure (3-act)
        act_boundaries = [
            1,
            total_chapters // 3,
            (total_chapters // 3) * 2,
            total_chapters
        ]

        # Generate pacing curve (simplified)
        pacing_curve = []
        for i in range(total_chapters):
            # Build toward climax at 75%
            position = i / total_chapters
            if position < 0.75:
                tension = position * 1.3  # Rising
            else:
                tension = 1.0 - ((position - 0.75) * 4)  # Falling
            pacing_curve.append(max(0, min(1, tension)))

        return NarrativeArc(
            arc_id=f"arc_{novel_id}",
            novel_id=novel_id,
            name="Main Story Arc",
            acts=["Act 1: Setup", "Act 2: Confrontation", "Act 3: Resolution"],
            act_boundaries=act_boundaries,
            key_events=key_events,
            pacing_curve=pacing_curve,
            main_themes=[]  # Would extract in production
        )


class TimelineManager:
    """
    Story timeline management

    Features:
    - Timeline tracking
    - Date/time recording
    - Duration tracking
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_timeline_entry(
        self,
        chapter_id: int,
        scene_id: Optional[str],
        story_time: str,
        description: str = ""
    ) -> TimelineEntry:
        """
        Create timeline entry

        Args:
            chapter_id: Chapter ID
            scene_id: Scene ID (optional)
            story_time: Time in story
            description: Entry description

        Returns:
            Timeline entry
        """
        return TimelineEntry(
            entry_id=f"timeline_{chapter_id}",
            chapter_id=chapter_id,
            scene_id=scene_id,
            story_time=story_time,
            description=description
        )

    async def build_timeline(
        self,
        chapters: List[Dict[str, Any]]
    ) -> List[TimelineEntry]:
        """
        Build complete timeline

        Args:
            chapters: List of chapters with time info

        Returns:
            Timeline entries
        """
        timeline = []

        for chapter in chapters:
            entry = await self.create_timeline_entry(
                chapter_id=chapter.get("id", 0),
                scene_id=None,
                story_time=chapter.get("story_time", "Unknown"),
                description=chapter.get("summary", "")
            )
            timeline.append(entry)

        return timeline


class CharacterAppearanceTracker:
    """
    Character appearance tracking

    Features:
    - Appearance recording
    - Frequency calculation
    - First appearance tracking
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def track_appearance(
        self,
        character_id: int,
        character_name: str,
        chapter_id: int,
        scene_id: Optional[str] = None
    ) -> None:
        """
        Track character appearance

        Args:
            character_id: Character ID
            character_name: Character name
            chapter_id: Chapter ID
            scene_id: Scene ID
        """
        # In production, would save to database
        pass

    async def get_character_appearances(
        self,
        novel_id: int
    ) -> List[CharacterAppearance]:
        """
        Get all character appearances

        Args:
            novel_id: Novel ID

        Returns:
            List of appearances
        """
        # In production, would query database
        return []


class PlotThreadTracker:
    """
    Plot thread tracking

    Features:
    - Thread creation
    - Progression tracking
    - Resolution tracking
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_thread(
        self,
        novel_id: int,
        name: str,
        introduced_chapter: int,
        description: str = ""
    ) -> PlotThread:
        """
        Create plot thread

        Args:
            novel_id: Novel ID
            name: Thread name
            introduced_chapter: Chapter where introduced
            description: Thread description

        Returns:
            Created thread
        """
        return PlotThread(
            thread_id=f"thread_{novel_id}_{introduced_chapter}",
            novel_id=novel_id,
            name=name,
            description=description,
            introduced_chapter=introduced_chapter,
            status="active"
        )

    async def update_thread(
        self,
        thread_id: str,
        chapter_id: int,
        status: Optional[str] = None
    ) -> None:
        """
        Update plot thread

        Args:
            thread_id: Thread ID
            chapter_id: Current chapter
            status: New status (optional)
        """
        # In production, would update database
        pass


class NavigationEngine:
    """
    Intelligent navigation

    Features:
    - Similar chapter suggestion
    - Plot continuation
    - Character focus navigation
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def suggest_navigation(
        self,
        current_chapter: int,
        content_map: ContentMap
    ) -> List[NavigationSuggestion]:
        """
        Suggest navigation options

        Args:
            current_chapter: Current chapter number
            content_map: Content organization map

        Returns:
            List of navigation suggestions
        """
        suggestions = []

        # Suggest next chapter
        if current_chapter < content_map.total_chapters:
            suggestions.append(NavigationSuggestion(
                suggestion_type="plot_continuation",
                target_chapter=current_chapter + 1,
                reason="Continue reading next chapter",
                confidence=0.9
            ))

        # Suggest chapters with similar content (simplified)
        similar_chapters = [
            c for c in range(1, content_map.total_chapters + 1)
            if c != current_chapter and abs(c - current_chapter) <= 3
        ]

        for chapter in similar_chapters[:3]:
            suggestions.append(NavigationSuggestion(
                suggestion_type="similar_content",
                target_chapter=chapter,
                reason=f"Chapter {chapter} has similar narrative elements",
                confidence=0.7
            ))

        return suggestions


class ContentOrganizer:
    """
    Main content organization system

    Features:
    - Unified organization interface
    - Content mapping
    - Navigation assistance
    """

    def __init__(self, db: AsyncSession):
        self.db = db
        self.scene_detector = SceneDetector(db)
        self.chapter_grouper = ChapterGrouper(db)
        self.arc_builder = NarrativeArcBuilder(db)
        self.timeline_manager = TimelineManager(db)
        self.character_tracker = CharacterAppearanceTracker(db)
        self.plot_tracker = PlotThreadTracker(db)
        self.navigation_engine = NavigationEngine(db)

    async def create_content_map(
        self,
        novel_id: int,
        chapters: List[Dict[str, Any]]
    ) -> ContentMap:
        """
        Create complete content organization map

        Args:
            novel_id: Novel ID
            chapters: List of chapters with content

        Returns:
            Complete content map
        """
        content_map = ContentMap(
            novel_id=novel_id,
            total_chapters=len(chapters),
            total_scenes=0,
            total_words=0
        )

        # Process each chapter
        for chapter in chapters:
            chapter_id = chapter.get("id", 0)
            chapter_content = chapter.get("content", "")

            # Detect scenes
            scenes = await self.scene_detector.detect_scenes(
                chapter_content=chapter_content,
                chapter_id=chapter_id
            )
            content_map.scenes.extend(scenes)
            content_map.total_scenes += len(scenes)

            # Count words
            content_map.total_words += len(chapter_content.split())

        # Create chapter groups
        content_map.chapter_groups = await self.chapter_grouper.auto_group_chapters(
            novel_id=novel_id,
            total_chapters=content_map.total_chapters,
            group_size=10
        )

        # Build narrative arc
        content_map.narrative_arc = await self.arc_builder.build_arc(
            novel_id=novel_id,
            total_chapters=content_map.total_chapters,
            key_events={}
        )

        return content_map

    async def get_navigation_suggestions(
        self,
        novel_id: int,
        current_chapter: int,
        content_map: ContentMap
    ) -> List[NavigationSuggestion]:
        """
        Get navigation suggestions

        Args:
            novel_id: Novel ID
            current_chapter: Current chapter
            content_map: Content map

        Returns:
            Navigation suggestions
        """
        return await self.navigation_engine.suggest_navigation(
            current_chapter=current_chapter,
            content_map=content_map
        )

    async def reorganize_chapters(
        self,
        novel_id: int,
        new_order: List[int]
    ) -> bool:
        """
        Reorder chapters

        Args:
            novel_id: Novel ID
            new_order: New chapter order

        Returns:
            Success status
        """
        # In production, would update database
        return True

    async def search_content(
        self,
        novel_id: int,
        query: str,
        content_map: ContentMap
    ) -> List[Dict[str, Any]]:
        """
        Search content map

        Args:
            novel_id: Novel ID
            query: Search query
            content_map: Content map

        Returns:
            Search results
        """
        results = []

        # Search scenes
        for scene in content_map.scenes:
            if query.lower() in scene.content.lower():
                results.append({
                    "type": "scene",
                    "scene_id": scene.scene_id,
                    "chapter_id": scene.chapter_id,
                    "preview": scene.content[:200]
                })

        return results
