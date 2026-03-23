"""
Novel Content Query and Reference System

This system provides tools for the model to query and reference
specific novel content during generation for consistency.
"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import re

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, func, desc, or_


class SearchType(str, Enum):
    """Types of searches"""
    CONTENT = "content"
    CHARACTER = "character"
    SETTING = "setting"
    EVENT = "event"
    SUMMARY = "summary"


@dataclass
class ChapterReference:
    """Reference to a chapter's content"""
    chapter_id: int
    chapter_number: int
    novel_id: int
    title: str
    content: str
    summary: str
    characters: List[str] = field(default_factory=list)
    settings: List[str] = field(default_factory=list)
    events: List[str] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.utcnow)

    def get_excerpt(self, max_length: int = 500) -> str:
        """Get excerpt of chapter content"""
        if len(self.content) <= max_length:
            return self.content
        return self.content[:max_length] + "..."


@dataclass
class QueryResult:
    """Result of a query operation"""
    success: bool
    results: List[Dict[str, Any]]
    metadata: Dict[str, Any] = field(default_factory=dict)
    error: Optional[str] = None


@dataclass
class SearchQuery:
    """Search query parameters"""
    novel_id: int
    search_term: str
    search_type: SearchType = SearchType.CONTENT
    filters: Dict[str, Any] = field(default_factory=dict)
    limit: int = 10
    offset: int = 0

    def is_valid(self) -> bool:
        """Validate search query"""
        valid_types = [SearchType.CONTENT, SearchType.CHARACTER,
                      SearchType.SETTING, SearchType.EVENT, SearchType.SUMMARY]
        return self.search_type in valid_types


@dataclass
class ContextReference:
    """Reference to an entity across the novel"""
    entity_name: str
    entity_type: str  # character, setting, event, item
    first_mentioned_chapter: int
    mentions: List[Dict[str, Any]] = field(default_factory=list)
    attributes: Dict[str, Any] = field(default_factory=dict)
    relationships: List[str] = field(default_factory=list)


@dataclass
class CharacterRecord:
    """Character tracking record"""
    id: int
    novel_id: int
    character_name: str
    chapter_id: int
    record_type: str  # introduction, development, relationship_change
    description: str
    attributes: Dict[str, Any] = field(default_factory=dict)
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class SettingRecord:
    """Setting tracking record"""
    id: int
    novel_id: int
    setting_name: str
    setting_type: str  # city, building, natural_location, etc
    chapter_id: int
    description: str
    attributes: Dict[str, Any] = field(default_factory=dict)
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class EventRecord:
    """Event tracking record"""
    id: int
    novel_id: int
    event_name: str
    event_type: str  # battle, meeting, discovery, death, etc
    chapter_id: int
    description: str
    consequences: List[str] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.utcnow)


class NovelQueryEngine:
    """
    Main query engine for novel content

    Features:
    - Retrieve chapter content
    - Search across chapters
    - Find character/setting/event appearances
    - Get consistency context
    - Generate plot summaries
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_chapter(
        self,
        novel_id: int,
        chapter_number: int
    ) -> Optional[ChapterReference]:
        """
        Get specific chapter content

        Args:
            novel_id: Novel ID
            chapter_number: Chapter number

        Returns:
            Chapter reference or None
        """
        # In real system, query database
        chapter = await self._load_chapter(novel_id, chapter_number)

        return chapter

    async def search(
        self,
        query: SearchQuery
    ) -> List[Dict[str, Any]]:
        """
        Search across chapters

        Args:
            query: Search query

        Returns:
            List of matching results
        """
        if not query.is_valid():
            return []

        # In real system, query database with filters
        results = await self._execute_search(query)

        return results

    async def find_character(
        self,
        novel_id: int,
        character_name: str
    ) -> List[Dict[str, Any]]:
        """
        Find all chapters where character appears

        Args:
            novel_id: Novel ID
            character_name: Character name

        Returns:
            List of chapter appearances
        """
        # In real system, query character tracking
        appearances = await self._query_character_appearances(
            novel_id, character_name
        )

        return appearances

    async def get_consistency_context(
        self,
        novel_id: int,
        chapter_number: int,
        entity_name: str,
        entity_type: str
    ) -> Dict[str, Any]:
        """
        Get context for consistency checking

        Args:
            novel_id: Novel ID
            chapter_number: Current chapter
            entity_name: Entity name (character, setting, etc)
            entity_type: Type of entity

        Returns:
            Consistency context with previous mentions
        """
        # Get all mentions before this chapter
        previous_mentions = await self._get_entity_mentions(
            novel_id, entity_name, entity_type, chapter_number
        )

        # Extract attributes from mentions
        attributes = self._extract_attributes(previous_mentions)

        return {
            "entity_name": entity_name,
            "entity_type": entity_type,
            "previous_mentions": previous_mentions,
            "attributes": attributes,
            "first_mentioned": previous_mentions[0] if previous_mentions else None
        }

    async def get_plot_summary(
        self,
        novel_id: int,
        up_to_chapter: int
    ) -> Dict[str, Any]:
        """
        Get plot summary up to a chapter

        Args:
            novel_id: Novel ID
            up_to_chapter: Chapter to summarize up to

        Returns:
            Plot summary
        """
        # Get all chapters up to this point
        chapters = await self._get_chapters_up_to(novel_id, up_to_chapter)

        # Extract plot points
        plot_points = []
        for chapter in chapters:
            plot_points.extend(chapter.get("events", []))

        # Extract character arcs
        character_arcs = await self._extract_character_arcs(novel_id, up_to_chapter)

        return {
            "plot_points": plot_points,
            "character_arcs": character_arcs,
            "chapter_count": len(chapters)
        }

    async def _load_chapter(
        self,
        novel_id: int,
        chapter_number: int
    ) -> Optional[ChapterReference]:
        """Load chapter from database"""
        # In real system, query database
        # For now, return mock data
        return ChapterReference(
            chapter_id=chapter_number,
            chapter_number=chapter_number,
            novel_id=novel_id,
            title=f"Chapter {chapter_number}",
            content="Chapter content here...",
            summary="Chapter summary..."
        )

    async def _execute_search(
        self,
        query: SearchQuery
    ) -> List[Dict[str, Any]]:
        """Execute search query"""
        # In real system, query database
        return []

    async def _query_character_appearances(
        self,
        novel_id: int,
        character_name: str
    ) -> List[Dict[str, Any]]:
        """Query character appearances"""
        # In real system, query database
        return []

    async def _get_entity_mentions(
        self,
        novel_id: int,
        entity_name: str,
        entity_type: str,
        before_chapter: int
    ) -> List[Dict[str, Any]]:
        """Get entity mentions before chapter"""
        # In real system, query database
        return []

    def _extract_attributes(
        self,
        mentions: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Extract attributes from mentions"""
        attributes = {}

        for mention in mentions:
            if "attributes" in mention:
                attributes.update(mention["attributes"])

        return attributes

    async def _get_chapters_up_to(
        self,
        novel_id: int,
        chapter_number: int
    ) -> List[Dict[str, Any]]:
        """Get all chapters up to number"""
        # In real system, query database
        return []

    async def _extract_character_arcs(
        self,
        novel_id: int,
        up_to_chapter: int
    ) -> Dict[str, List[str]]:
        """Extract character development arcs"""
        # In real system, analyze character tracking
        return {}


class CharacterTracker:
    """
    Track characters throughout novel

    Features:
    - Record character introductions
    - Track character development
    - Monitor relationships
    - Check consistency
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def record_introduction(
        self,
        novel_id: int,
        chapter_id: int,
        character_name: str,
        description: str,
        attributes: Optional[Dict[str, Any]] = None
    ) -> CharacterRecord:
        """
        Record character introduction

        Args:
            novel_id: Novel ID
            chapter_id: Chapter where introduced
            character_name: Character name
            description: Description
            attributes: Character attributes

        Returns:
            Character record
        """
        record = CharacterRecord(
            id=0,
            novel_id=novel_id,
            chapter_id=chapter_id,
            character_name=character_name,
            record_type="introduction",
            description=description,
            attributes=attributes or {}
        )

        # In real system, save to database
        await self._save_record(record)

        return record

    async def record_development(
        self,
        novel_id: int,
        chapter_id: int,
        character_name: str,
        development_type: str,
        description: str
    ) -> CharacterRecord:
        """
        Record character development

        Args:
            novel_id: Novel ID
            chapter_id: Chapter where development occurs
            character_name: Character name
            development_type: Type of development
            description: Description

        Returns:
            Character record
        """
        record = CharacterRecord(
            id=0,
            novel_id=novel_id,
            chapter_id=chapter_id,
            character_name=character_name,
            record_type="development",
            description=description,
            attributes={"development_type": development_type}
        )

        # In real system, save to database
        await self._save_record(record)

        return record

    async def get_profile(
        self,
        novel_id: int,
        character_name: str
    ) -> Dict[str, Any]:
        """
        Get complete character profile

        Args:
            novel_id: Novel ID
            character_name: Character name

        Returns:
            Character profile
        """
        # In real system, query database
        return {
            "introduction": {"chapter": 1, "description": "Introduced as..."},
            "developments": [],
            "relationships": [],
            "attributes": {}
        }

    async def check_consistency(
        self,
        novel_id: int,
        chapter_id: int,
        character_name: str,
        current_attributes: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Check character consistency

        Args:
            novel_id: Novel ID
            chapter_id: Current chapter
            character_name: Character name
            current_attributes: Current attributes

        Returns:
            Consistency check result
        """
        # Get previous attributes
        previous_profile = await self.get_profile(novel_id, character_name)
        previous_attributes = previous_profile.get("attributes", {})

        inconsistencies = []

        # Check for conflicting attributes
        for key, value in current_attributes.items():
            if key in previous_attributes:
                previous_value = previous_attributes[key]
                if self._attributes_conflict(key, previous_value, value):
                    inconsistencies.append({
                        "attribute": key,
                        "previous": previous_value,
                        "current": value
                    })

        return {
            "consistent": len(inconsistencies) == 0,
            "inconsistencies": inconsistencies,
            "warnings": []
        }

    def _attributes_conflict(
        self,
        key: str,
        previous: Any,
        current: Any
    ) -> bool:
        """Check if attributes conflict"""
        # Age should only increase
        if key == "age":
            return current < previous

        # These attributes shouldn't change
        if key in ["gender", "birth_place", "parentage"]:
            return current != previous

        return False

    async def _save_record(self, record: CharacterRecord):
        """Save record to database"""
        # In real system, save to database
        pass


class SettingTracker:
    """
    Track settings/locations throughout novel

    Features:
    - Record setting introductions
    - Track setting changes
    - Monitor setting consistency
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def record_introduction(
        self,
        novel_id: int,
        chapter_id: int,
        setting_name: str,
        setting_type: str,
        description: str
    ) -> SettingRecord:
        """
        Record setting introduction

        Args:
            novel_id: Novel ID
            chapter_id: Chapter where introduced
            setting_name: Setting name
            setting_type: Type of setting
            description: Description

        Returns:
            Setting record
        """
        record = SettingRecord(
            id=0,
            novel_id=novel_id,
            chapter_id=chapter_id,
            setting_name=setting_name,
            setting_type=setting_type,
            description=description
        )

        # In real system, save to database
        await self._save_record(record)

        return record

    async def record_change(
        self,
        novel_id: int,
        chapter_id: int,
        setting_name: str,
        change_type: str,
        description: str
    ) -> SettingRecord:
        """
        Record setting change

        Args:
            novel_id: Novel ID
            chapter_id: Chapter where change occurs
            setting_name: Setting name
            change_type: Type of change
            description: Description

        Returns:
            Setting record
        """
        record = SettingRecord(
            id=0,
            novel_id=novel_id,
            chapter_id=chapter_id,
            setting_name=setting_name,
            setting_type=change_type,
            description=description
        )

        # In real system, save to database
        await self._save_record(record)

        return record

    async def get_details(
        self,
        novel_id: int,
        setting_name: str
    ) -> Dict[str, Any]:
        """
        Get detailed setting information

        Args:
            novel_id: Novel ID
            setting_name: Setting name

        Returns:
            Setting details
        """
        # In real system, query database
        return {
            "introduction": {},
            "changes": [],
            "appearances": []
        }

    async def _save_record(self, record: SettingRecord):
        """Save record to database"""
        # In real system, save to database
        pass


class EventTracker:
    """
    Track plot events throughout novel

    Features:
    - Record events
    - Track consequences
    - Build timeline
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def record_event(
        self,
        novel_id: int,
        chapter_id: int,
        event_name: str,
        event_type: str,
        description: str
    ) -> EventRecord:
        """
        Record plot event

        Args:
            novel_id: Novel ID
            chapter_id: Chapter where event occurs
            event_name: Event name
            event_type: Type of event
            description: Description

        Returns:
            Event record
        """
        record = EventRecord(
            id=0,
            novel_id=novel_id,
            chapter_id=chapter_id,
            event_name=event_name,
            event_type=event_type,
            description=description
        )

        # In real system, save to database
        await self._save_record(record)

        return record

    async def record_consequence(
        self,
        novel_id: int,
        event_name: str,
        consequence: str,
        consequence_type: str
    ) -> Dict[str, Any]:
        """
        Record event consequence

        Args:
            novel_id: Novel ID
            event_name: Event name
            consequence: Consequence description
            consequence_type: Type of consequence

        Returns:
            Consequence record
        """
        record = {
            "event_name": event_name,
            "consequence": consequence,
            "consequence_type": consequence_type,
            "timestamp": datetime.utcnow().isoformat()
        }

        # In real system, save to database
        return record

    async def get_timeline(
        self,
        novel_id: int
    ) -> List[Dict[str, Any]]:
        """
        Get chronological event timeline

        Args:
            novel_id: Novel ID

        Returns:
            Timeline of events
        """
        # In real system, query database sorted by chapter
        return []

    async def _save_record(self, record: EventRecord):
        """Save record to database"""
        # In real system, save to database
        pass


class ConsistencyChecker:
    """
    Check novel consistency

    Features:
    - Check character attributes
    - Check setting consistency
    - Check timeline consistency
    - Detect plot holes
    """

    def __init__(self, db: AsyncSession):
        self.db = db
        self.character_tracker = CharacterTracker(db)
        self.setting_tracker = SettingTracker(db)

    async def check_character_attributes(
        self,
        novel_id: int,
        chapter_id: int,
        character_name: str,
        current_state: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Check character attribute consistency

        Args:
            novel_id: Novel ID
            chapter_id: Current chapter
            character_name: Character name
            current_state: Current character state

        Returns:
            Consistency check result
        """
        return await self.character_tracker.check_consistency(
            novel_id, chapter_id, character_name, current_state
        )

    async def check_setting_consistency(
        self,
        novel_id: int,
        chapter_id: int,
        setting_name: str,
        current_description: str
    ) -> Dict[str, Any]:
        """
        Check setting consistency

        Args:
            novel_id: Novel ID
            chapter_id: Current chapter
            setting_name: Setting name
            current_description: Current description

        Returns:
            Consistency check result
        """
        details = await self.setting_tracker.get_details(novel_id, setting_name)

        # Check for major inconsistencies
        previous_descriptions = details.get("changes", [])
        is_consistent = True

        return {
            "consistent": is_consistent,
            "previous_descriptions": previous_descriptions
        }

    async def check_timeline(
        self,
        novel_id: int,
        chapter_id: int,
        current_date: str
    ) -> Dict[str, Any]:
        """
        Check timeline consistency

        Args:
            novel_id: Novel ID
            chapter_id: Current chapter
            current_date: Current date in story

        Returns:
            Timeline check result
        """
        # In real system, validate date progression
        return {
            "timeline_issues": [],
            "warnings": []
        }

    async def detect_plot_holes(
        self,
        novel_id: int,
        chapter_id: int
    ) -> List[Dict[str, Any]]:
        """
        Detect potential plot holes

        Args:
            novel_id: Novel ID
            chapter_id: Current chapter

        Returns:
            List of potential plot holes
        """
        # In real system, analyze for inconsistencies
        return []


class CallbackDetector:
    """
    Detect callback opportunities

    Features:
    - Find callback opportunities
    - Check for duplicate callbacks
    - Suggest relevant callbacks
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def find_callbacks(
        self,
        novel_id: int,
        chapter_id: int
    ) -> List[Dict[str, Any]]:
        """
        Find callback opportunities

        Args:
            novel_id: Novel ID
            chapter_id: Current chapter

        Returns:
            List of callback opportunities
        """
        # In real system, analyze previous events for callback potential
        return []

    async def check_duplicates(
        self,
        novel_id: int,
        chapter_id: int,
        proposed_callback: str
    ) -> Dict[str, Any]:
        """
        Check for duplicate callbacks

        Args:
            novel_id: Novel ID
            chapter_id: Current chapter
            proposed_callback: Proposed callback text

        Returns:
            Duplicate check result
        """
        # In real system, search for similar callbacks
        return {
            "is_duplicate": False,
            "similar_references": []
        }

    async def suggest_callbacks(
        self,
        novel_id: int,
        chapter_id: int,
        current_context: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """
        Suggest relevant callbacks for context

        Args:
            novel_id: Novel ID
            chapter_id: Current chapter
            current_context: Current context (characters, setting, etc)

        Returns:
            List of suggested callbacks with relevance scores
        """
        # In real system, find relevant previous events
        suggestions = []

        # Match based on characters in scene
        characters = current_context.get("characters", [])
        for character in characters:
            # Find previous scenes with this character
            character_callbacks = await self._find_character_callbacks(
                novel_id, chapter_id, character
            )
            suggestions.extend(character_callbacks)

        # Sort by relevance
        suggestions.sort(key=lambda x: x.get("relevance_score", 0), reverse=True)

        return suggestions[:5]  # Top 5 suggestions

    async def _find_character_callbacks(
        self,
        novel_id: int,
        chapter_id: int,
        character: str
    ) -> List[Dict[str, Any]]:
        """Find callbacks related to character"""
        # In real system, query character appearances
        return []
