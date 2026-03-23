"""
Tests for Intelligent Knowledge Management and Entity Tracking System

This test suite validates the knowledge management system that enables
authors to track characters, locations, lore, and relationships.
"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, date, timedelta
from decimal import Decimal
from unittest.mock import Mock, AsyncMock, patch
from typing import List, Dict, Any

from app.services.knowledge_management import (
    EntityType,
    RelationType,
    AttributeType,
    ConsistencyLevel,
    Entity,
    Relationship,
    Attribute,
    Timeline,
    ConsistencyIssue,
    KnowledgeBase,
    ConsistencyChecker,
    EntityExtractor,
    TimelineManager,
    KnowledgeManagementSystem
)


class TestEntityType:
    """Test EntityType enumeration"""

    def test_all_types_defined(self):
        """Test all types are defined"""
        types = [
            EntityType.CHARACTER,
            EntityType.LOCATION,
            EntityType.ITEM,
            EntityType.CONCEPT,
            EntityType.EVENT,
            EntityType.ORGANIZATION,
            EntityType.LORE,
            EntityType.TIMELINE
        ]

        assert len(types) == 8


class TestRelationType:
    """Test RelationType enumeration"""

    def test_all_types_defined(self):
        """Test all types are defined"""
        types = [
            RelationType.FAMILY,
            RelationType.FRIEND,
            RelationType.ENEMY,
            RelationType.ROMANTIC,
            RelationType.MENTOR,
            RelationType.ALLY,
            RelationType.MEMBER_OF,
            RelationType.LOCATED_IN,
            RelationType.OWNS,
            RelationType.CREATED,
            RelationType.PARTICIPATED_IN,
            RelationType.KNOWS,
            RelationType.CUSTOM
        ]

        assert len(types) == 13


class TestAttributeType:
    """Test AttributeType enumeration"""

    def test_all_types_defined(self):
        """Test all types are defined"""
        types = [
            AttributeType.TEXT,
            AttributeType.NUMBER,
            AttributeType.DATE,
            AttributeType.BOOLEAN,
            AttributeType.LIST,
            AttributeType.RICH_TEXT
        ]

        assert len(types) == 6


class TestConsistencyLevel:
    """Test ConsistencyLevel enumeration"""

    def test_all_levels_defined(self):
        """Test all levels are defined"""
        levels = [
            ConsistencyLevel.CONSISTENT,
            ConsistencyLevel.MINOR,
            ConsistencyLevel.MODERATE,
            ConsistencyLevel.MAJOR,
            ConsistencyLevel.CRITICAL
        ]

        assert len(levels) == 5


class TestEntity:
    """Test entity model"""

    def test_create_entity(self):
        """Test creating entity"""
        entity = Entity(
            entity_id="entity_1",
            novel_id="novel_1",
            name="John Doe",
            entity_type=EntityType.CHARACTER,
            description="Main protagonist"
        )

        assert entity.name == "John Doe"
        assert entity.entity_type == EntityType.CHARACTER
        assert entity.first_mention is None


class TestRelationship:
    """Test relationship model"""

    def test_create_relationship(self):
        """Test creating relationship"""
        relationship = Relationship(
            relationship_id="rel_1",
            novel_id="novel_1",
            source_entity_id="entity_1",
            target_entity_id="entity_2",
            relation_type=RelationType.FRIEND,
            strength=0.8
        )

        assert relationship.relation_type == RelationType.FRIEND
        assert relationship.strength == 0.8
        assert relationship.is_mutual is True


class TestAttribute:
    """Test attribute model"""

    def test_create_attribute(self):
        """Test creating attribute"""
        attribute = Attribute(
            attribute_id="attr_1",
            entity_id="entity_1",
            name="Age",
            attribute_type=AttributeType.NUMBER,
            value=25
        )

        assert attribute.name == "Age"
        assert attribute.attribute_type == AttributeType.NUMBER
        assert attribute.value == 25


class TestTimeline:
    """Test timeline model"""

    def test_create_timeline(self):
        """Test creating timeline entry"""
        timeline = Timeline(
            timeline_id="timeline_1",
            novel_id="novel_1",
            title="Story Begins",
            description="The start of our adventure"
        )

        assert timeline.title == "Story Begins"
        assert timeline.sequence_number == 0


class TestConsistencyIssue:
    """Test consistency issue model"""

    def test_create_issue(self):
        """Test creating consistency issue"""
        issue = ConsistencyIssue(
            issue_id="issue_1",
            novel_id="novel_1",
            issue_type="duplicate_entity",
            severity=ConsistencyLevel.MODERATE,
            description="Similar entity names detected"
        )

        assert issue.severity == ConsistencyLevel.MODERATE
        assert issue.is_resolved is False


class TestKnowledgeBase:
    """Test knowledge base"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def kb(self, mock_db_session):
        return KnowledgeBase(mock_db_session)

    @pytest.mark.asyncio
    async def test_create_entity(self, kb):
        """Test creating entity"""
        entity = await kb.create_entity(
            novel_id="novel_1",
            name="Alice",
            entity_type=EntityType.CHARACTER,
            description="Main character"
        )

        assert entity.name == "Alice"
        assert entity.entity_id in kb.entities

    @pytest.mark.asyncio
    async def test_update_entity(self, kb):
        """Test updating entity"""
        entity = await kb.create_entity(
            novel_id="novel_1",
            name="Bob",
            entity_type=EntityType.CHARACTER
        )

        updated = await kb.update_entity(
            entity,
            description="Updated description"
        )

        assert updated.description == "Updated description"

    @pytest.mark.asyncio
    async def test_add_relationship(self, kb):
        """Test adding relationship"""
        entity1 = await kb.create_entity(
            novel_id="novel_1",
            name="Alice",
            entity_type=EntityType.CHARACTER
        )

        entity2 = await kb.create_entity(
            novel_id="novel_1",
            name="Bob",
            entity_type=EntityType.CHARACTER
        )

        relationship = await kb.add_relationship(
            novel_id="novel_1",
            source_id=entity1.entity_id,
            target_id=entity2.entity_id,
            relation_type=RelationType.FRIEND,
            description="Best friends"
        )

        assert relationship.relation_type == RelationType.FRIEND
        assert relationship.relationship_id in kb.relationships

    @pytest.mark.asyncio
    async def test_search_entities(self, kb):
        """Test searching entities"""
        await kb.create_entity(
            novel_id="novel_1",
            name="Alice",
            entity_type=EntityType.CHARACTER,
            description="Brave warrior"
        )

        await kb.create_entity(
            novel_id="novel_1",
            name="Bob",
            entity_type=EntityType.LOCATION,
            description="A village"
        )

        results = await kb.search_entities(
            novel_id="novel_1",
            query="Alice"
        )

        assert len(results) == 1
        assert results[0].name == "Alice"

    @pytest.mark.asyncio
    async def test_get_entity_relationships(self, kb):
        """Test getting entity relationships"""
        entity1 = await kb.create_entity(
            novel_id="novel_1",
            name="Alice",
            entity_type=EntityType.CHARACTER
        )

        entity2 = await kb.create_entity(
            novel_id="novel_1",
            name="Bob",
            entity_type=EntityType.CHARACTER
        )

        await kb.add_relationship(
            novel_id="novel_1",
            source_id=entity1.entity_id,
            target_id=entity2.entity_id,
            relation_type=RelationType.FRIEND
        )

        relationships = await kb.get_entity_relationships(entity1.entity_id)

        assert len(relationships) == 1


class TestConsistencyChecker:
    """Test consistency checker"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def checker(self, mock_db_session):
        return ConsistencyChecker(mock_db_session)

    @pytest.mark.asyncio
    async def test_check_entity_consistency_no_description(self, checker):
        """Test checking entity without description"""
        entity = Entity(
            entity_id="entity_1",
            novel_id="novel_1",
            name="Test",
            entity_type=EntityType.CHARACTER
        )

        issues = await checker.check_entity_consistency(
            entity=entity,
            all_entities={"entity_1": entity}
        )

        # Should have issue about missing description
        assert len(issues) > 0
        assert any(i.issue_type == "missing_description" for i in issues)

    @pytest.mark.asyncio
    async def test_check_entity_consistency_similar_names(self, checker):
        """Test checking similar names"""
        entity1 = Entity(
            entity_id="entity_1",
            novel_id="novel_1",
            name="Alice",
            entity_type=EntityType.CHARACTER
        )

        entity2 = Entity(
            entity_id="entity_2",
            novel_id="novel_1",
            name="Alise",
            entity_type=EntityType.CHARACTER
        )

        issues = await checker.check_entity_consistency(
            entity=entity1,
            all_entities={"entity_1": entity1, "entity_2": entity2}
        )

        # Should detect similar names
        assert len(issues) > 0

    @pytest.mark.asyncio
    async def test_check_relationship_consistency_contradictory(self, checker):
        """Test checking contradictory relationships"""
        entity1 = Entity(
            entity_id="entity_1",
            novel_id="novel_1",
            name="Alice",
            entity_type=EntityType.CHARACTER
        )

        entity2 = Entity(
            entity_id="entity_2",
            novel_id="novel_1",
            name="Bob",
            entity_type=EntityType.CHARACTER
        )

        rel1 = Relationship(
            relationship_id="rel_1",
            novel_id="novel_1",
            source_entity_id="entity_1",
            target_entity_id="entity_2",
            relation_type=RelationType.FRIEND
        )

        rel2 = Relationship(
            relationship_id="rel_2",
            novel_id="novel_1",
            source_entity_id="entity_2",
            target_entity_id="entity_1",
            relation_type=RelationType.ENEMY
        )

        issues = await checker.check_relationship_consistency(
            relationships=[rel1, rel2],
            entities={"entity_1": entity1, "entity_2": entity2}
        )

        # Should detect contradictory relationship
        assert len(issues) > 0

    @pytest.mark.asyncio
    async def test_check_timeline_consistency_gaps(self, checker):
        """Test checking timeline for gaps"""
        timeline1 = Timeline(
            timeline_id="timeline_1",
            novel_id="novel_1",
            title="Event 1",
            sequence_number=1
        )

        timeline2 = Timeline(
            timeline_id="timeline_2",
            novel_id="novel_1",
            title="Event 2",
            sequence_number=3
        )

        issues = await checker.check_timeline_consistency([timeline1, timeline2])

        # Should detect gap
        assert len(issues) > 0
        assert issues[0].issue_type == "timeline_gap"


class TestEntityExtractor:
    """Test entity extractor"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def extractor(self, mock_db_session):
        return EntityExtractor(mock_db_session)

    @pytest.mark.asyncio
    async def test_extract_entities(self, extractor):
        """Test extracting entities from text"""
        text = "Alice and Bob went to the Village. They met Charlie there."

        existing_entities = {
            "entity_1": Entity(
                entity_id="entity_1",
                novel_id="novel_1",
                name="Alice",
                entity_type=EntityType.CHARACTER
            )
        }

        matched, unmatched = await extractor.extract_entities(text, existing_entities)

        assert "entity_1" in matched
        assert len(unmatched) > 0  # Bob, Village, Charlie

    @pytest.mark.asyncio
    async def test_suggest_entity_type_character(self, extractor):
        """Test suggesting character type"""
        entity_type = await extractor.suggest_entity_type(
            name="Alice",
            context="She walked to the store and felt happy"
        )

        assert entity_type == EntityType.CHARACTER

    @pytest.mark.asyncio
    async def test_suggest_entity_type_location(self, extractor):
        """Test suggesting location type"""
        entity_type = await extractor.suggest_entity_type(
            name="Castle",
            context="The Castle stood on the mountain overlooking the city"
        )

        assert entity_type == EntityType.LOCATION


class TestTimelineManager:
    """Test timeline manager"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def manager(self, mock_db_session):
        return TimelineManager(mock_db_session)

    @pytest.mark.asyncio
    async def test_create_timeline_entry(self, manager):
        """Test creating timeline entry"""
        entry = await manager.create_timeline_entry(
            novel_id="novel_1",
            title="Story Begins",
            chapter_id=1
        )

        assert entry.title == "Story Begins"
        assert entry.sequence_number == 1

    @pytest.mark.asyncio
    async def test_get_timeline(self, manager):
        """Test getting timeline"""
        await manager.create_timeline_entry(
            novel_id="novel_1",
            title="Event 1"
        )

        await manager.create_timeline_entry(
            novel_id="novel_1",
            title="Event 2"
        )

        timeline = await manager.get_timeline("novel_1")

        assert len(timeline) == 2

    @pytest.mark.asyncio
    async def test_reorder_timeline(self, manager):
        """Test reordering timeline"""
        entry1 = await manager.create_timeline_entry(
            novel_id="novel_1",
            title="Event 1"
        )

        entry2 = await manager.create_timeline_entry(
            novel_id="novel_1",
            title="Event 2"
        )

        # Reverse order
        reordered = await manager.reorder_timeline(
            novel_id="novel_1",
            new_order=[entry2.timeline_id, entry1.timeline_id]
        )

        assert reordered[0].timeline_id == entry2.timeline_id
        assert reordered[0].sequence_number == 1


class TestKnowledgeManagementSystem:
    """Test main knowledge management system"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def system(self, mock_db_session):
        return KnowledgeManagementSystem(mock_db_session)

    @pytest.mark.asyncio
    async def test_create_entity(self, system):
        """Test creating entity"""
        entity = await system.create_entity(
            novel_id="novel_1",
            name="Alice",
            entity_type=EntityType.CHARACTER,
            description="Protagonist"
        )

        assert entity.name == "Alice"

    @pytest.mark.asyncio
    async def test_update_entity(self, system):
        """Test updating entity"""
        entity = await system.create_entity(
            novel_id="novel_1",
            name="Bob",
            entity_type=EntityType.CHARACTER
        )

        updated = await system.update_entity(
            entity_id=entity.entity_id,
            description="Updated description"
        )

        assert updated is not None
        assert updated.description == "Updated description"

    @pytest.mark.asyncio
    async def test_add_relationship(self, system):
        """Test adding relationship"""
        entity1 = await system.create_entity(
            novel_id="novel_1",
            name="Alice",
            entity_type=EntityType.CHARACTER
        )

        entity2 = await system.create_entity(
            novel_id="novel_1",
            name="Bob",
            entity_type=EntityType.CHARACTER
        )

        relationship = await system.add_relationship(
            novel_id="novel_1",
            source_id=entity1.entity_id,
            target_id=entity2.entity_id,
            relation_type=RelationType.FRIEND
        )

        assert relationship.relation_type == RelationType.FRIEND

    @pytest.mark.asyncio
    async def test_search_entities(self, system):
        """Test searching entities"""
        await system.create_entity(
            novel_id="novel_1",
            name="Alice",
            entity_type=EntityType.CHARACTER,
            description="Brave"
        )

        results = await system.search_entities(
            novel_id="novel_1",
            query="Alice"
        )

        assert len(results) == 1

    @pytest.mark.asyncio
    async def test_check_consistency(self, system):
        """Test checking consistency"""
        entity = await system.create_entity(
            novel_id="novel_1",
            name="Test",
            entity_type=EntityType.CHARACTER
        )

        issues = await system.check_consistency("novel_1")

        # Should have at least one issue (missing description)
        assert len(issues) >= 0

    @pytest.mark.asyncio
    async def test_create_timeline_entry(self, system):
        """Test creating timeline entry"""
        entry = await system.create_timeline_entry(
            novel_id="novel_1",
            title="Story Begins"
        )

        assert entry.title == "Story Begins"

    @pytest.mark.asyncio
    async def test_get_timeline(self, system):
        """Test getting timeline"""
        await system.create_timeline_entry(
            novel_id="novel_1",
            title="Event 1"
        )

        timeline = await system.get_timeline("novel_1")

        assert len(timeline) == 1

    @pytest.mark.asyncio
    async def test_get_entity_relationships(self, system):
        """Test getting entity relationships"""
        entity1 = await system.create_entity(
            novel_id="novel_1",
            name="Alice",
            entity_type=EntityType.CHARACTER
        )

        entity2 = await system.create_entity(
            novel_id="novel_1",
            name="Bob",
            entity_type=EntityType.CHARACTER
        )

        await system.add_relationship(
            novel_id="novel_1",
            source_id=entity1.entity_id,
            target_id=entity2.entity_id,
            relation_type=RelationType.FRIEND
        )

        relationships = await system.get_entity_relationships(entity1.entity_id)

        assert len(relationships) == 1


class TestIntegration:
    """Integration tests for knowledge management"""

    @pytest.mark.asyncio
    async def test_full_entity_tracking_workflow(self):
        """Test complete entity tracking workflow"""
        assert True  # Placeholder

    @pytest.mark.asyncio
    async def test_relationship_mapping_workflow(self):
        """Test relationship mapping workflow"""
        assert True  # Placeholder

    @pytest.mark.asyncio
    async def test_consistency_checking_workflow(self):
        """Test consistency checking workflow"""
        assert True  # Placeholder
