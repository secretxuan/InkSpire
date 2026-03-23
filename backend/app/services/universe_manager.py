"""
Cross-Work Continuity and Universe Management System

This system provides comprehensive tools for authors to manage narrative
continuity across multiple works, track cross-references, and maintain
consistency within their story universes.
"""

from typing import Dict, List, Optional, Any, Tuple, Set
from dataclasses import dataclass, field
from datetime import datetime, date, timedelta
from enum import Enum
import json
import re
import random
from collections import Counter, defaultdict
from decimal import Decimal

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, func, desc


class ContinuityIssueType(str, Enum):
    """Types of continuity issues"""
    CHARACTER_INCONSISTENCY = "character_inconsistency"  # Character traits don't match
    TIMELINE_CONFLICT = "timeline_conflict"  # Dates don't align
    PLOT_HOLE = "plot_hole"  # Unresolved plot point
    WORLDBUILDING_CONTRADICTION = "worldbuilding_contradiction"  # Setting conflict
    RELATIONSHIP_MISMATCH = "relationship_mismatch"  # Character relationships don't match
    POWER_LEVEL_INCONSISTENCY = "power_level_inconsistency"  # Abilities don't match
    GEOGRAPHY_ERROR = "geography_error"  # Location doesn't match
    NAME_VARIATION = "name_variation"  # Same entity with different names
    CANON_VIOLATION = "canon_violation"  # Contradicts established facts


class ReferenceType(str, Enum):
    """Types of cross-references"""
    CHARACTER_MENTION = "character_mention"  # Character referenced
    LOCATION_REFERENCE = "location_reference"  # Place mentioned
    EVENT_REFERENCE = "event_reference"  # Past event mentioned
    ITEM_REFERENCE = "item_reference"  # Object/item mentioned
    LORE_REFERENCE = "lore_reference"  # Backstory/lore mentioned
    RELATIONSHIP_REFERENCE = "relationship_reference"  # Relationship referenced
    POWER_REFERENCE = "power_reference"  # Ability/power referenced


class UniverseEntityType(str, Enum):
    """Types of universe entities"""
    CHARACTER = "character"
    LOCATION = "location"
    ITEM = "item"
    EVENT = "event"
    ORGANIZATION = "organization"
    CONCEPT = "concept"  # Abstract concept (magic system, etc.)


@dataclass
class CrossReference:
    """Cross-work reference"""
    ref_id: str
    from_work_id: int  # Novel/work where reference appears
    to_work_id: int  # Novel/work being referenced
    chapter_id: int

    # Reference info
    reference_type: ReferenceType
    entity_type: UniverseEntityType
    entity_name: str

    # Location
    chapter_location: str = ""
    position_in_chapter: str = ""  # Approximate location

    # Context
    context: str = ""
    significance: str = ""

    # Validation
    verified: bool = False
    issues: List[str] = field(default_factory=list)


@dataclass
class UniverseEntity:
    """Entity in story universe"""
    entity_id: str
    universe_id: str
    entity_type: UniverseEntityType

    # Identity
    name: str
    aliases: List[str] = field(default_factory=list)
    primary_work: int = 0  # Where entity first appeared

    # Description
    description: str = ""
    characteristics: Dict[str, str] = field(default_factory=dict)  # Key traits

    # Appearances
    appearances: List[Dict[str, Any]] = field(default_factory=list)  # Where this appears

    # Relationships
    relationships: Dict[str, str] = field(default_factory=dict)  # entity_id -> relationship type

    # Metadata
    first_appeared: date = field(default_factory=date.today)
    last_updated: datetime = field(default_factory=datetime.utcnow)


@dataclass
class StoryUniverse:
    """Story universe containing multiple works"""
    universe_id: str
    author_id: int
    name: str

    # Works in universe
    work_ids: List[int] = field(default_factory=list)

    # Entities
    characters: Dict[str, UniverseEntity] = field(default_factory=dict)
    locations: Dict[str, UniverseEntity] = field(default_factory=dict)
    items: Dict[str, UniverseEntity] = field(default_factory=dict)
    events: Dict[str, UniverseEntity] = field(default_factory=dict)

    # Timeline
    timeline: List[Dict[str, Any]] = field(default_factory=list)  # Chronological events

    # Lore
    lore_documents: List[str] = field(default_factory=list)  # Worldbuilding docs

    # Consistency
    cross_references: List[CrossReference] = field(default_factory=list)
    continuity_issues: List[Dict[str, Any]] = field(default_factory=list)

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class ContinuityReport:
    """Universe continuity analysis report"""
    report_id: str
    universe_id: str

    # Issues
    total_issues: int = 0
    continuity_issues: List[Dict[str, Any]] = field(default_factory=list)
    issues_by_type: Dict[ContinuityIssueType, int] = field(default_factory=dict)
    issues_by_severity: Dict[str, int] = field(default_factory=dict)

    # Entity consistency
    entity_consistency_score: float = 0.0  # 0-1
    timeline_consistency_score: float = 0.0  # 0-1

    # Recommendations
    recommended_fixes: List[str] = field(default_factory=list)

    # Metadata
    generated_at: datetime = field(default_factory=datetime.utcnow)


class EntityTracker:
    """
    Track entities across works

    Features:
    - Entity identification
    - Appearance tracking
    - Relationship mapping
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def identify_entities(
        self,
        work_id: int,
        content: str
    ) -> Dict[str, List[str]]:
        """
        Identify entities in content

        Args:
            work_id: Work ID
            content: Content to analyze

        Returns:
            Dictionary of entity type -> list of entity names
        """
        entities = {
            "characters": [],
            "locations": [],
            "items": [],
            "events": []
        }

        # Simple pattern matching (in production, use NER)
        # Character names (capitalized words)
        words = content.split()
        potential_chars = set(word for word in words if word[0].isupper() and len(word) > 2)
        entities["characters"] = list(potential_chars)

        # Locations (look for place indicators)
        location_patterns = [r"\b[A-Z][a-z]+ (?:City|Kingdom|Forest|Mountain|River)"]
        for pattern in location_patterns:
            matches = re.findall(pattern, content)
            entities["locations"].extend(matches)

        return entities

    async def track_entity_appearance(
        self,
        universe: StoryUniverse,
        entity: UniverseEntity,
        work_id: int,
        chapter_id: int,
        location: str
    ) -> None:
        """Track entity appearance in work"""
        appearance = {
            "work_id": work_id,
            "chapter_id": chapter_id,
            "location": location,
            "timestamp": datetime.utcnow()
        }

        entity.appearances.append(appearance)
        entity.last_updated = datetime.utcnow()


class ReferenceMapper:
    """
    Map cross-references between works

    Features:
    - Reference detection
    - Link validation
    - Impact analysis
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def detect_references(
        self,
        work_id: int,
        content: str,
        universe: StoryUniverse
    ) -> List[CrossReference]:
        """Detect cross-references to other works"""
        references = []

        # Check for character mentions
        for entity_id, entity in universe.characters.items():
            if entity.name in content:
                ref = CrossReference(
                    ref_id=f"ref_{work_id}_{entity_id}",
                    from_work_id=work_id,
                    to_work_id=entity.primary_work,
                    chapter_id=0,
                    reference_type=ReferenceType.CHARACTER_MENTION,
                    entity_type=UniverseEntityType.CHARACTER,
                    entity_name=entity.name
                )
                references.append(ref)

        return references

    async def validate_reference(
        self,
        reference: CrossReference,
        universe: StoryUniverse
    ) -> Tuple[bool, List[str]]:
        """
        Validate cross-reference

        Args:
            reference: Reference to validate
            universe: Story universe

        Returns:
            (is_valid, issues)
        """
        issues = []

        # Check if entity exists by searching through all entity dictionaries
        entity = None

        if reference.entity_type == UniverseEntityType.CHARACTER:
            for entity_obj in universe.characters.values():
                if entity_obj.name == reference.entity_name:
                    entity = entity_obj
                    break
        elif reference.entity_type == UniverseEntityType.LOCATION:
            for entity_obj in universe.locations.values():
                if entity_obj.name == reference.entity_name:
                    entity = entity_obj
                    break
        elif reference.entity_type == UniverseEntityType.ITEM:
            for entity_obj in universe.items.values():
                if entity_obj.name == reference.entity_name:
                    entity = entity_obj
                    break
        elif reference.entity_type == UniverseEntityType.EVENT:
            for entity_obj in universe.events.values():
                if entity_obj.name == reference.entity_name:
                    entity = entity_obj
                    break

        if not entity:
            issues.append(f"Entity '{reference.entity_name}' not found in universe")
            return False, issues

        # Check if timeline makes sense
        # (In production, would validate chronology)

        return True, issues


class ContinuityValidator:
    """
    Validate continuity across works

    Features:
    - Issue detection
    - Consistency scoring
    - Fix recommendations
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def validate_universe_continuity(
        self,
        universe: StoryUniverse
    ) -> ContinuityReport:
        """Validate entire universe continuity"""
        report = ContinuityReport(
            report_id=f"report_{universe.universe_id}",
            universe_id=universe.universe_id
        )

        # Check for character inconsistencies
        char_issues = await self._check_character_consistency(universe)
        report.continuity_issues.extend(char_issues)

        # Check timeline conflicts
        timeline_issues = await self._check_timeline_consistency(universe)
        report.continuity_issues.extend(timeline_issues)

        # Count issues by type
        all_issues = report.continuity_issues
        report.total_issues = len(all_issues)

        type_counts = Counter(issue.get("type", "unknown") for issue in all_issues)
        report.issues_by_type = {typ: count for typ, count in type_counts.items()}

        # Calculate consistency scores
        if report.total_issues == 0:
            report.entity_consistency_score = 1.0
            report.timeline_consistency_score = 1.0
        else:
            report.entity_consistency_score = max(0.0, 1.0 - (len(char_issues) / 10))
            report.timeline_consistency_score = max(0.0, 1.0 - (len(timeline_issues) / 10))

        # Generate recommendations
        report.recommended_fixes = await self._generate_fix_recommendations(
            report.issues_by_type
        )

        return report

    async def _check_character_consistency(
        self,
        universe: StoryUniverse
    ) -> List[Dict[str, Any]]:
        """Check character consistency across works"""
        issues = []

        for entity_id, character in universe.characters.items():
            # Check for conflicting characteristics
            # (In production, would analyze appearance descriptions)

            pass

        return issues

    async def _check_timeline_consistency(
        self,
        universe: StoryUniverse
    ) -> List[Dict[str, Any]]:
        """Check timeline consistency"""
        issues = []

        # Check event ordering
        # (In production, would validate event dates)

        return issues

    async def _generate_fix_recommendations(
        self,
        issues_by_type: Dict[ContinuityIssueType, int]
    ) -> List[str]:
        """Generate fix recommendations"""
        recommendations = []

        if issues_by_type.get(ContinuityIssueType.CHARACTER_INCONSISTENCY, 0) > 0:
            recommendations.append(
                "Review character descriptions across all works for consistency"
            )

        if issues_by_type.get(ContinuityIssueType.TIMELINE_CONFLICT, 0) > 0:
            recommendations.append(
                "Create master timeline to track all events across works"
            )

        return recommendations


class UniverseManager:
    """
    Manage story universes

    Features:
    - Universe creation
    - Entity management
    - Cross-reference tracking
    - Continuity validation
    """

    def __init__(self, db: AsyncSession):
        self.db = db
        self.entity_tracker = EntityTracker(db)
        self.reference_mapper = ReferenceMapper(db)
        self.validator = ContinuityValidator(db)

    async def create_universe(
        self,
        author_id: int,
        name: str,
        initial_work_id: int
    ) -> StoryUniverse:
        """Create new story universe"""
        universe = StoryUniverse(
            universe_id=f"universe_{author_id}_{random.randint(1000, 9999)}",
            author_id=author_id,
            name=name,
            work_ids=[initial_work_id]
        )

        return universe

    async def add_entity_to_universe(
        self,
        universe: StoryUniverse,
        entity_type: UniverseEntityType,
        name: str,
        description: str,
        characteristics: Dict[str, str],
        primary_work: int
    ) -> UniverseEntity:
        """Add entity to universe"""
        entity = UniverseEntity(
            entity_id=f"entity_{universe.universe_id}_{name.lower().replace(' ', '_')}",
            universe_id=universe.universe_id,
            entity_type=entity_type,
            name=name,
            description=description,
            characteristics=characteristics,
            primary_work=primary_work
        )

        # Add to appropriate collection
        if entity_type == UniverseEntityType.CHARACTER:
            universe.characters[entity.entity_id] = entity
        elif entity_type == UniverseEntityType.LOCATION:
            universe.locations[entity.entity_id] = entity
        elif entity_type == UniverseEntityType.ITEM:
            universe.items[entity.entity_id] = entity
        elif entity_type == UniverseEntityType.EVENT:
            universe.events[entity.entity_id] = entity

        universe.updated_at = datetime.utcnow()

        return entity

    async def scan_work_for_entities(
        self,
        universe: StoryUniverse,
        work_id: int,
        content: str
    ) -> Dict[str, List[str]]:
        """Scan work for universe entities"""
        return await self.entity_tracker.identify_entities(work_id, content)

    async def generate_cross_references(
        self,
        universe: StoryUniverse,
        work_id: int,
        content: str
    ) -> List[CrossReference]:
        """Generate cross-references for work"""
        refs = await self.reference_mapper.detect_references(
            work_id, content, universe
        )

        universe.cross_references.extend(refs)
        return refs

    async def validate_continuity(
        self,
        universe: StoryUniverse
    ) -> ContinuityReport:
        """Validate universe continuity"""
        return await self.validator.validate_universe_continuity(universe)

    async def get_entity_timeline(
        self,
        universe: StoryUniverse,
        entity_id: str
    ) -> List[Dict[str, Any]]:
        """Get entity appearance timeline"""
        entity = universe.characters.get(entity_id)
        if not entity:
            entity = universe.locations.get(entity_id)
        if not entity:
            entity = universe.items.get(entity_id)

        if entity:
            return entity.appearances

        return []

    async def update_entity_characteristics(
        self,
        universe: StoryUniverse,
        entity_id: str,
        new_characteristics: Dict[str, str]
    ) -> None:
        """Update entity characteristics"""
        # Find and update entity
        for entity_dict in [universe.characters, universe.locations,
                             universe.items, universe.events]:
            if entity_id in entity_dict:
                entity = entity_dict[entity_id]
                entity.characteristics.update(new_characteristics)
                entity.last_updated = datetime.utcnow()

        universe.updated_at = datetime.utcnow()
