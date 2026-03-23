"""
Intelligent Knowledge Management and Entity Tracking System

This system provides comprehensive knowledge management with character tracking,
location management, lore organization, and relationship mapping for long-form works.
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


class EntityType(str, Enum):
    """Types of entities in knowledge base"""
    CHARACTER = "character"  # Person/being
    LOCATION = "location"  # Place
    ITEM = "item"  # Object
    CONCEPT = "concept"  # Idea/theory
    EVENT = "event"  # Happening
    ORGANIZATION = "organization"  # Group
    LORE = "lore"  # World-building info
    TIMELINE = "timeline"  # Time-related


class RelationType(str, Enum):
    """Types of relationships between entities"""
    FAMILY = "family"  # Family relationship
    FRIEND = "friend"  # Friendship
    ENEMY = "enemy"  # Hostile
    ROMANTIC = "romantic"  # Romantic interest
    MENTOR = "mentor"  # Teacher-student
    ALLY = "ally"  # Alliance
    MEMBER_OF = "member_of"  # Group membership
    LOCATED_IN = "located_in"  # Location
    OWNS = "owns"  # Possession
    CREATED = "created"  # Creation
    PARTICIPATED_IN = "participated_in"  # Event participation
    KNOWS = "knows"  # Knowledge
    CUSTOM = "custom"  # Custom relationship


class AttributeType(str, Enum):
    """Types of attributes"""
    TEXT = "text"  # String value
    NUMBER = "number"  # Numeric value
    DATE = "date"  # Date value
    BOOLEAN = "boolean"  # Yes/No
    LIST = "list"  # Array of values
    RICH_TEXT = "rich_text"  # Formatted text


class ConsistencyLevel(str, Enum):
    """Consistency checking levels"""
    CONSISTENT = "consistent"  # No issues
    MINOR = "minor"  # Small inconsistencies
    MODERATE = "moderate"  # Notable issues
    MAJOR = "major"  # Significant problems
    CRITICAL = "critical"  # Breaking consistency


@dataclass
class Entity:
    """Entity in knowledge base"""
    entity_id: str
    novel_id: str
    name: str
    entity_type: EntityType

    # Description
    description: str = ""
    notes: str = ""

    # Attributes
    attributes: Dict[str, Any] = field(default_factory=dict)

    # References
    first_mention: Optional[int] = None  # Chapter number
    appearances: List[int] = field(default_factory=list)  # Chapter list

    # Tags
    tags: List[str] = field(default_factory=list)
    aliases: List[str] = field(default_factory=list)

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)
    created_by: int = 0


@dataclass
class Relationship:
    """Relationship between entities"""
    relationship_id: str
    novel_id: str

    # Entities
    source_entity_id: str
    target_entity_id: str
    relation_type: RelationType

    # Details
    description: str = ""
    strength: float = 0.5  # 0-1, relationship strength
    is_mutual: bool = True

    # Timeline
    start_chapter: Optional[int] = None
    end_chapter: Optional[int] = None

    # Attributes
    attributes: Dict[str, Any] = field(default_factory=dict)

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class Attribute:
    """Custom attribute for entity"""
    attribute_id: str
    entity_id: str
    name: str
    attribute_type: AttributeType

    # Value
    value: Any = None

    # Validation
    is_required: bool = False
    validation_pattern: str = ""

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class Timeline:
    """Timeline entry"""
    timeline_id: str
    novel_id: str

    # Event details
    title: str
    description: str = ""
    chapter_id: Optional[int] = None

    # Timeline position
    sequence_number: int = 0  # Order in timeline
    in_story_date: Optional[str] = None  # In-universe date

    # Related entities
    participating_entities: List[str] = field(default_factory=list)

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class ConsistencyIssue:
    """Consistency issue detected"""
    issue_id: str
    novel_id: str

    # Issue details
    issue_type: str  # Type of inconsistency
    severity: ConsistencyLevel
    description: str

    # Location
    chapter_id: Optional[int] = None
    entity_ids: List[str] = field(default_factory=list)

    # Resolution
    suggestions: List[str] = field(default_factory=list)
    is_resolved: bool = False

    # Metadata
    detected_at: datetime = field(default_factory=datetime.utcnow)


class KnowledgeBase:
    """
    Manage story knowledge base

    Features:
    - Entity tracking
    - Relationship mapping
    - Attribute management
    """

    def __init__(self, db: AsyncSession):
        self.db = db
        self.entities: Dict[str, Entity] = {}
        self.relationships: Dict[str, Relationship] = {}

    async def create_entity(
        self,
        novel_id: str,
        name: str,
        entity_type: EntityType,
        description: str = "",
        created_by: int = 0
    ) -> Entity:
        """Create new entity"""
        entity = Entity(
            entity_id=f"entity_{random.randint(1000, 9999)}",
            novel_id=novel_id,
            name=name,
            entity_type=entity_type,
            description=description,
            created_by=created_by
        )

        self.entities[entity.entity_id] = entity
        return entity

    async def update_entity(
        self,
        entity: Entity,
        **updates
    ) -> Entity:
        """Update entity"""
        for key, value in updates.items():
            if hasattr(entity, key):
                setattr(entity, key, value)

        entity.updated_at = datetime.utcnow()
        return entity

    async def add_relationship(
        self,
        novel_id: str,
        source_id: str,
        target_id: str,
        relation_type: RelationType,
        description: str = "",
        strength: float = 0.5
    ) -> Relationship:
        """Add relationship between entities"""
        relationship = Relationship(
            relationship_id=f"rel_{random.randint(1000, 9999)}",
            novel_id=novel_id,
            source_entity_id=source_id,
            target_entity_id=target_id,
            relation_type=relation_type,
            description=description,
            strength=strength
        )

        self.relationships[relationship.relationship_id] = relationship
        return relationship

    async def get_entity_relationships(
        self,
        entity_id: str
    ) -> List[Relationship]:
        """Get all relationships for entity"""
        relationships = []
        for rel in self.relationships.values():
            if rel.source_entity_id == entity_id or rel.target_entity_id == entity_id:
                relationships.append(rel)
        return relationships

    async def search_entities(
        self,
        novel_id: str,
        query: str = "",
        entity_type: Optional[EntityType] = None,
        tags: List[str] = None
    ) -> List[Entity]:
        """Search entities"""
        results = []
        query_lower = query.lower()

        for entity in self.entities.values():
            if entity.novel_id != novel_id:
                continue

            if entity_type and entity.entity_type != entity_type:
                continue

            if query and query_lower not in entity.name.lower() and query_lower not in entity.description.lower():
                continue

            if tags and not any(tag in entity.tags for tag in tags):
                continue

            results.append(entity)

        return results


class ConsistencyChecker:
    """
    Check story consistency

    Features:
    - Entity consistency
    - Timeline validation
    - Relationship tracking
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def check_entity_consistency(
        self,
        entity: Entity,
        all_entities: Dict[str, Entity],
        chapter_content: str = ""
    ) -> List[ConsistencyIssue]:
        """Check entity for consistency issues"""
        issues = []

        # Check if entity has description
        if not entity.description:
            issues.append(ConsistencyIssue(
                issue_id=f"issue_{random.randint(1000, 9999)}",
                novel_id=entity.novel_id,
                issue_type="missing_description",
                severity=ConsistencyLevel.MINOR,
                description=f"Entity '{entity.name}' lacks description",
                entity_ids=[entity.entity_id],
                suggestions=["Add a detailed description for this entity"]
            ))

        # Check for similar names (potential duplicates)
        for other_id, other in all_entities.items():
            if other_id != entity.entity_id:
                similarity = self._calculate_name_similarity(entity.name, other.name)
                if similarity > 0.8:
                    issues.append(ConsistencyIssue(
                        issue_id=f"issue_{random.randint(1000, 9999)}",
                        novel_id=entity.novel_id,
                        issue_type="similar_names",
                        severity=ConsistencyLevel.MODERATE,
                        description=f"Entity '{entity.name}' has similar name to '{other.name}'",
                        entity_ids=[entity.entity_id, other_id],
                        suggestions=["Verify if these are the same entity or intentionally similar"]
                    ))

        return issues

    async def check_relationship_consistency(
        self,
        relationships: List[Relationship],
        entities: Dict[str, Entity]
    ) -> List[ConsistencyIssue]:
        """Check relationships for consistency"""
        issues = []

        # Check for contradictory relationships
        for rel1 in relationships:
            for rel2 in relationships:
                if (rel1.source_entity_id == rel2.target_entity_id and
                    rel1.target_entity_id == rel2.source_entity_id):

                    # Check for contradictory types
                    contradictory_pairs = [
                        (RelationType.FRIEND, RelationType.ENEMY),
                        (RelationType.ALLY, RelationType.ENEMY),
                    ]

                    for type1, type2 in contradictory_pairs:
                        if (rel1.relation_type == type1 and rel2.relation_type == type2):
                            issues.append(ConsistencyIssue(
                                issue_id=f"issue_{random.randint(1000, 9999)}",
                                novel_id=rel1.novel_id,
                                issue_type="contradictory_relationship",
                                severity=ConsistencyLevel.MODERATE,
                                description=f"Contradictory relationship between {entities[rel1.source_entity_id].name} and {entities[rel1.target_entity_id].name}",
                                entity_ids=[rel1.source_entity_id, rel1.target_entity_id],
                                suggestions=["Resolve the contradictory relationship status"]
                            ))

        return issues

    async def check_timeline_consistency(
        self,
        timeline_entries: List[Timeline]
    ) -> List[ConsistencyIssue]:
        """Check timeline for consistency"""
        issues = []

        # Check for gaps in sequence numbers
        if timeline_entries:
            sorted_entries = sorted(timeline_entries, key=lambda t: t.sequence_number)
            for i in range(len(sorted_entries) - 1):
                current = sorted_entries[i]
                next_entry = sorted_entries[i + 1]

                if next_entry.sequence_number - current.sequence_number > 1:
                    issues.append(ConsistencyIssue(
                        issue_id=f"issue_{random.randint(1000, 9999)}",
                        novel_id=current.novel_id,
                        issue_type="timeline_gap",
                        severity=ConsistencyLevel.MINOR,
                        description=f"Gap in timeline between sequence {current.sequence_number} and {next_entry.sequence_number}",
                        suggestions=["Fill in missing events or adjust sequence numbers"]
                    ))

        return issues

    def _calculate_name_similarity(self, name1: str, name2: str) -> float:
        """Calculate similarity between two names"""
        name1_lower = name1.lower()
        name2_lower = name2.lower()

        if name1_lower == name2_lower:
            return 1.0

        # Simple Jaccard similarity on character bigrams
        def get_bigrams(s):
            return {s[i:i+2] for i in range(len(s)-1)}

        bigrams1 = get_bigrams(name1_lower)
        bigrams2 = get_bigrams(name2_lower)

        if not bigrams1 or not bigrams2:
            return 0.0

        intersection = len(bigrams1 & bigrams2)
        union = len(bigrams1 | bigrams2)

        return intersection / union if union > 0 else 0.0


class EntityExtractor:
    """
    Extract entities from text

    Features:
    - Named entity recognition
    - Entity linking
    - Relationship extraction
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def extract_entities(
        self,
        text: str,
        existing_entities: Dict[str, Entity]
    ) -> Tuple[List[str], List[str]]:
        """Extract potential entities from text"""
        # Extract proper nouns (capitalized words)
        words = text.split()
        potential_names = set()

        for i, word in enumerate(words):
            # Check for capitalized words (potential names)
            if word and word[0].isupper() and len(word) > 2:
                # Filter out common words
                if word.lower() not in ['the', 'this', 'that', 'these', 'those', 'when', 'where', 'what', 'how', 'why']:
                    potential_names.add(word)

        # Remove punctuation
        clean_names = []
        for name in potential_names:
            clean = name.rstrip('.,!?;:')
            if clean:
                clean_names.append(clean)

        # Match against existing entities
        matched = []
        unmatched = []
        for name in clean_names:
            found = False
            for entity in existing_entities.values():
                if name.lower() in entity.name.lower() or name.lower() in [a.lower() for a in entity.aliases]:
                    matched.append(entity.entity_id)
                    found = True
                    break

            if not found:
                unmatched.append(name)

        return matched, unmatched

    async def suggest_entity_type(
        self,
        name: str,
        context: str
    ) -> EntityType:
        """Suggest entity type based on context"""
        context_lower = context.lower()
        words = set(context_lower.split())

        # Character indicators (check as whole words)
        character_indicators = ['he', 'she', 'said', 'walked', 'ran', 'felt', 'thought']
        if any(ind in words for ind in character_indicators):
            return EntityType.CHARACTER

        # Location indicators (check as whole words)
        location_indicators = ['in', 'at', 'room', 'building', 'city', 'forest', 'mountain', 'castle', 'village']
        if any(ind in words for ind in location_indicators):
            return EntityType.LOCATION

        # Item indicators
        item_indicators = ['picked', 'up', 'held', 'used', 'wielded', 'carried']
        if any(ind in words for ind in item_indicators):
            return EntityType.ITEM

        # Default to character
        return EntityType.CHARACTER


class TimelineManager:
    """
    Manage story timeline

    Features:
    - Timeline creation
    - Event ordering
    - Date tracking
    """

    def __init__(self, db: AsyncSession):
        self.db = db
        self.timelines: Dict[str, List[Timeline]] = {}

    async def create_timeline_entry(
        self,
        novel_id: str,
        title: str,
        description: str = "",
        chapter_id: Optional[int] = None,
        in_story_date: Optional[str] = None
    ) -> Timeline:
        """Create timeline entry"""
        # Get next sequence number
        if novel_id not in self.timelines:
            self.timelines[novel_id] = []

        sequence = len(self.timelines[novel_id]) + 1

        entry = Timeline(
            timeline_id=f"timeline_{random.randint(1000, 9999)}",
            novel_id=novel_id,
            title=title,
            description=description,
            chapter_id=chapter_id,
            sequence_number=sequence,
            in_story_date=in_story_date
        )

        self.timelines[novel_id].append(entry)
        return entry

    async def get_timeline(
        self,
        novel_id: str
    ) -> List[Timeline]:
        """Get timeline for novel"""
        return self.timelines.get(novel_id, [])

    async def reorder_timeline(
        self,
        novel_id: str,
        new_order: List[str]
    ) -> List[Timeline]:
        """Reorder timeline entries"""
        if novel_id not in self.timelines:
            return []

        # Create mapping of timeline_id to entry
        entry_map = {entry.timeline_id: entry for entry in self.timelines[novel_id]}

        # Reorder
        reordered = []
        for i, timeline_id in enumerate(new_order):
            if timeline_id in entry_map:
                entry = entry_map[timeline_id]
                entry.sequence_number = i + 1
                reordered.append(entry)

        self.timelines[novel_id] = reordered
        return reordered


class KnowledgeManagementSystem:
    """
    Main knowledge management system

    Features:
    - Knowledge base management
    - Entity extraction
    - Consistency checking
    - Timeline management
    """

    def __init__(self, db: AsyncSession):
        self.db = db
        self.knowledge_base = KnowledgeBase(db)
        self.consistency_checker = ConsistencyChecker(db)
        self.entity_extractor = EntityExtractor(db)
        self.timeline_manager = TimelineManager(db)

    async def create_entity(
        self,
        novel_id: str,
        name: str,
        entity_type: EntityType,
        description: str = "",
        created_by: int = 0
    ) -> Entity:
        """Create new entity"""
        return await self.knowledge_base.create_entity(
            novel_id=novel_id,
            name=name,
            entity_type=entity_type,
            description=description,
            created_by=created_by
        )

    async def update_entity(
        self,
        entity_id: str,
        **updates
    ) -> Optional[Entity]:
        """Update entity"""
        if entity_id not in self.knowledge_base.entities:
            return None

        entity = self.knowledge_base.entities[entity_id]
        return await self.knowledge_base.update_entity(entity, **updates)

    async def add_relationship(
        self,
        novel_id: str,
        source_id: str,
        target_id: str,
        relation_type: RelationType,
        description: str = "",
        strength: float = 0.5
    ) -> Relationship:
        """Add relationship"""
        return await self.knowledge_base.add_relationship(
            novel_id=novel_id,
            source_id=source_id,
            target_id=target_id,
            relation_type=relation_type,
            description=description,
            strength=strength
        )

    async def search_entities(
        self,
        novel_id: str,
        query: str = "",
        entity_type: Optional[EntityType] = None,
        tags: List[str] = None
    ) -> List[Entity]:
        """Search entities"""
        return await self.knowledge_base.search_entities(
            novel_id=novel_id,
            query=query,
            entity_type=entity_type,
            tags=tags
        )

    async def extract_entities_from_text(
        self,
        text: str,
        novel_id: str
    ) -> Tuple[List[str], List[str]]:
        """Extract entities from text"""
        return await self.entity_extractor.extract_entities(
            text=text,
            existing_entities=self.knowledge_base.entities
        )

    async def check_consistency(
        self,
        novel_id: str
    ) -> List[ConsistencyIssue]:
        """Check consistency of all entities and relationships"""
        all_issues = []

        # Check entity consistency
        for entity in self.knowledge_base.entities.values():
            if entity.novel_id == novel_id:
                issues = await self.consistency_checker.check_entity_consistency(
                    entity=entity,
                    all_entities=self.knowledge_base.entities
                )
                all_issues.extend(issues)

        # Check relationship consistency
        relationships = list(self.knowledge_base.relationships.values())
        issues = await self.consistency_checker.check_relationship_consistency(
            relationships=relationships,
            entities=self.knowledge_base.entities
        )
        all_issues.extend(issues)

        return all_issues

    async def create_timeline_entry(
        self,
        novel_id: str,
        title: str,
        description: str = "",
        chapter_id: Optional[int] = None,
        in_story_date: Optional[str] = None
    ) -> Timeline:
        """Create timeline entry"""
        return await self.timeline_manager.create_timeline_entry(
            novel_id=novel_id,
            title=title,
            description=description,
            chapter_id=chapter_id,
            in_story_date=in_story_date
        )

    async def get_timeline(
        self,
        novel_id: str
    ) -> List[Timeline]:
        """Get timeline"""
        return await self.timeline_manager.get_timeline(novel_id=novel_id)

    async def get_entity_relationships(
        self,
        entity_id: str
    ) -> List[Relationship]:
        """Get relationships for entity"""
        return await self.knowledge_base.get_entity_relationships(entity_id)
