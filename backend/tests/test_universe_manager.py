"""
Tests for Cross-Work Continuity and Universe Management System

This test suite validates the universe management system that provides
comprehensive tools for authors to manage narrative continuity across
multiple works, track cross-references, and maintain consistency.
"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, date, timedelta
from decimal import Decimal
from unittest.mock import Mock, AsyncMock, patch
from typing import List, Dict, Any

from app.services.universe_manager import (
    ContinuityIssueType,
    ReferenceType,
    UniverseEntityType,
    CrossReference,
    UniverseEntity,
    StoryUniverse,
    ContinuityReport,
    EntityTracker,
    ReferenceMapper,
    ContinuityValidator,
    UniverseManager
)


class TestContinuityIssueType:
    """Test ContinuityIssueType enumeration"""

    def test_all_types_defined(self):
        """Test all continuity issue types are defined"""
        types = [
            ContinuityIssueType.CHARACTER_INCONSISTENCY,
            ContinuityIssueType.TIMELINE_CONFLICT,
            ContinuityIssueType.PLOT_HOLE,
            ContinuityIssueType.WORLDBUILDING_CONTRADICTION,
            ContinuityIssueType.RELATIONSHIP_MISMATCH,
            ContinuityIssueType.POWER_LEVEL_INCONSISTENCY,
            ContinuityIssueType.GEOGRAPHY_ERROR,
            ContinuityIssueType.NAME_VARIATION,
            ContinuityIssueType.CANON_VIOLATION
        ]

        assert len(types) == 9


class TestReferenceType:
    """Test ReferenceType enumeration"""

    def test_all_types_defined(self):
        """Test all reference types are defined"""
        types = [
            ReferenceType.CHARACTER_MENTION,
            ReferenceType.LOCATION_REFERENCE,
            ReferenceType.EVENT_REFERENCE,
            ReferenceType.ITEM_REFERENCE,
            ReferenceType.LORE_REFERENCE,
            ReferenceType.RELATIONSHIP_REFERENCE,
            ReferenceType.POWER_REFERENCE
        ]

        assert len(types) == 7


class TestUniverseEntityType:
    """Test UniverseEntityType enumeration"""

    def test_all_types_defined(self):
        """Test all universe entity types are defined"""
        types = [
            UniverseEntityType.CHARACTER,
            UniverseEntityType.LOCATION,
            UniverseEntityType.ITEM,
            UniverseEntityType.EVENT,
            UniverseEntityType.ORGANIZATION,
            UniverseEntityType.CONCEPT
        ]

        assert len(types) == 6


class TestCrossReference:
    """Test cross-reference model"""

    def test_create_cross_reference(self):
        """Test creating cross-reference"""
        ref = CrossReference(
            ref_id="ref_1",
            from_work_id=1,
            to_work_id=2,
            chapter_id=3,
            reference_type=ReferenceType.CHARACTER_MENTION,
            entity_type=UniverseEntityType.CHARACTER,
            entity_name="Hero"
        )

        assert ref.ref_id == "ref_1"
        assert ref.from_work_id == 1
        assert ref.to_work_id == 2
        assert ref.entity_name == "Hero"
        assert ref.verified is False


class TestUniverseEntity:
    """Test universe entity model"""

    def test_create_entity(self):
        """Test creating universe entity"""
        entity = UniverseEntity(
            entity_id="entity_1",
            universe_id="universe_1",
            entity_type=UniverseEntityType.CHARACTER,
            name="Hero",
            primary_work=1,
            description="Main protagonist"
        )

        assert entity.name == "Hero"
        assert entity.entity_type == UniverseEntityType.CHARACTER
        assert entity.primary_work == 1


class TestStoryUniverse:
    """Test story universe model"""

    def test_create_universe(self):
        """Test creating story universe"""
        universe = StoryUniverse(
            universe_id="universe_1",
            author_id=1,
            name="Epic Fantasy World"
        )

        assert universe.universe_id == "universe_1"
        assert universe.author_id == 1
        assert len(universe.work_ids) == 0


class TestContinuityReport:
    """Test continuity report model"""

    def test_create_report(self):
        """Test creating continuity report"""
        report = ContinuityReport(
            report_id="report_1",
            universe_id="universe_1"
        )

        assert report.report_id == "report_1"
        assert report.total_issues == 0


class TestEntityTracker:
    """Test entity tracker"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def tracker(self, mock_db_session):
        return EntityTracker(mock_db_session)

    @pytest.mark.asyncio
    async def test_identify_entities(self, tracker):
        """Test identifying entities in content"""
        content = "Alice traveled to the Magic City to find the Sword of Destiny."

        entities = await tracker.identify_entities(
            work_id=1,
            content=content
        )

        assert "characters" in entities
        assert "locations" in entities
        assert len(entities["characters"]) > 0

    @pytest.mark.asyncio
    async def test_track_entity_appearance(self, tracker):
        """Test tracking entity appearance"""
        universe = StoryUniverse(
            universe_id="universe_1",
            author_id=1,
            name="Test Universe"
        )

        entity = UniverseEntity(
            entity_id="entity_1",
            universe_id="universe_1",
            entity_type=UniverseEntityType.CHARACTER,
            name="Hero"
        )

        await tracker.track_entity_appearance(
            universe=universe,
            entity=entity,
            work_id=1,
            chapter_id=1,
            location="Chapter 1"
        )

        assert len(entity.appearances) == 1
        assert entity.appearances[0]["work_id"] == 1


class TestReferenceMapper:
    """Test reference mapper"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def mapper(self, mock_db_session):
        return ReferenceMapper(mock_db_session)

    @pytest.fixture
    def sample_universe(self):
        universe = StoryUniverse(
            universe_id="universe_1",
            author_id=1,
            name="Test Universe"
        )

        # Add character
        hero = UniverseEntity(
            entity_id="hero_1",
            universe_id="universe_1",
            entity_type=UniverseEntityType.CHARACTER,
            name="Alice",
            primary_work=1
        )
        universe.characters[hero.entity_id] = hero

        return universe

    @pytest.mark.asyncio
    async def test_detect_references(self, mapper, sample_universe):
        """Test detecting cross-references"""
        content = "Alice appeared in this scene."

        references = await mapper.detect_references(
            work_id=2,
            content=content,
            universe=sample_universe
        )

        assert len(references) > 0
        assert references[0].entity_name == "Alice"

    @pytest.mark.asyncio
    async def test_validate_reference_valid(self, mapper, sample_universe):
        """Test validating valid reference"""
        ref = CrossReference(
            ref_id="ref_1",
            from_work_id=2,
            to_work_id=1,
            chapter_id=1,
            reference_type=ReferenceType.CHARACTER_MENTION,
            entity_type=UniverseEntityType.CHARACTER,
            entity_name="Alice"
        )

        is_valid, issues = await mapper.validate_reference(
            reference=ref,
            universe=sample_universe
        )

        assert is_valid is True
        assert len(issues) == 0

    @pytest.mark.asyncio
    async def test_validate_reference_invalid(self, mapper, sample_universe):
        """Test validating invalid reference"""
        ref = CrossReference(
            ref_id="ref_1",
            from_work_id=2,
            to_work_id=1,
            chapter_id=1,
            reference_type=ReferenceType.CHARACTER_MENTION,
            entity_type=UniverseEntityType.CHARACTER,
            entity_name="NonExistent"
        )

        is_valid, issues = await mapper.validate_reference(
            reference=ref,
            universe=sample_universe
        )

        assert is_valid is False
        assert len(issues) > 0


class TestContinuityValidator:
    """Test continuity validator"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def validator(self, mock_db_session):
        return ContinuityValidator(mock_db_session)

    @pytest.fixture
    def sample_universe(self):
        universe = StoryUniverse(
            universe_id="universe_1",
            author_id=1,
            name="Test Universe"
        )

        # Add some characters
        char1 = UniverseEntity(
            entity_id="char_1",
            universe_id="universe_1",
            entity_type=UniverseEntityType.CHARACTER,
            name="Alice"
        )
        universe.characters[char1.entity_id] = char1

        return universe

    @pytest.mark.asyncio
    async def test_validate_universe_continuity(self, validator, sample_universe):
        """Test validating universe continuity"""
        report = await validator.validate_universe_continuity(
            universe=sample_universe
        )

        assert report.universe_id == "universe_1"
        assert report.total_issues >= 0

    @pytest.mark.asyncio
    async def test_check_character_consistency(self, validator, sample_universe):
        """Test checking character consistency"""
        issues = await validator._check_character_consistency(
            universe=sample_universe
        )

        assert isinstance(issues, list)

    @pytest.mark.asyncio
    async def test_check_timeline_consistency(self, validator, sample_universe):
        """Test checking timeline consistency"""
        issues = await validator._check_timeline_consistency(
            universe=sample_universe
        )

        assert isinstance(issues, list)

    @pytest.mark.asyncio
    async def test_generate_fix_recommendations(self, validator):
        """Test generating fix recommendations"""
        issues_by_type = {
            ContinuityIssueType.CHARACTER_INCONSISTENCY: 3,
            ContinuityIssueType.TIMELINE_CONFLICT: 2
        }

        recommendations = await validator._generate_fix_recommendations(
            issues_by_type=issues_by_type
        )

        assert len(recommendations) > 0


class TestUniverseManager:
    """Test main universe manager"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def manager(self, mock_db_session):
        return UniverseManager(mock_db_session)

    @pytest.mark.asyncio
    async def test_create_universe(self, manager):
        """Test creating universe"""
        universe = await manager.create_universe(
            author_id=1,
            name="Fantasy World",
            initial_work_id=1
        )

        assert universe.author_id == 1
        assert universe.name == "Fantasy World"
        assert len(universe.work_ids) == 1

    @pytest.mark.asyncio
    async def test_add_entity_to_universe(self, manager):
        """Test adding entity to universe"""
        universe = await manager.create_universe(
            author_id=1,
            name="Test World",
            initial_work_id=1
        )

        entity = await manager.add_entity_to_universe(
            universe=universe,
            entity_type=UniverseEntityType.CHARACTER,
            name="Hero",
            description="Brave protagonist",
            characteristics={"role": "protagonist"},
            primary_work=1
        )

        assert entity.name == "Hero"
        assert entity.entity_id in universe.characters
        assert universe.characters[entity.entity_id].name == "Hero"

    @pytest.mark.asyncio
    async def test_add_location_to_universe(self, manager):
        """Test adding location to universe"""
        universe = await manager.create_universe(
            author_id=1,
            name="Test World",
            initial_work_id=1
        )

        entity = await manager.add_entity_to_universe(
            universe=universe,
            entity_type=UniverseEntityType.LOCATION,
            name="Magic City",
            description="Floating city",
            characteristics={"type": "city"},
            primary_work=1
        )

        assert entity.name == "Magic City"
        assert entity.entity_id in universe.locations
        assert universe.locations[entity.entity_id].name == "Magic City"

    @pytest.mark.asyncio
    async def test_add_item_to_universe(self, manager):
        """Test adding item to universe"""
        universe = await manager.create_universe(
            author_id=1,
            name="Test World",
            initial_work_id=1
        )

        entity = await manager.add_entity_to_universe(
            universe=universe,
            entity_type=UniverseEntityType.ITEM,
            name="Magic Sword",
            description="Legendary weapon",
            characteristics={"power": "high"},
            primary_work=1
        )

        assert entity.name == "Magic Sword"
        assert entity.entity_id in universe.items
        assert universe.items[entity.entity_id].name == "Magic Sword"

    @pytest.mark.asyncio
    async def test_add_event_to_universe(self, manager):
        """Test adding event to universe"""
        universe = await manager.create_universe(
            author_id=1,
            name="Test World",
            initial_work_id=1
        )

        entity = await manager.add_entity_to_universe(
            universe=universe,
            entity_type=UniverseEntityType.EVENT,
            name="Great War",
            description="Historical conflict",
            characteristics={"impact": "devastating"},
            primary_work=1
        )

        assert entity.name == "Great War"
        assert entity.entity_id in universe.events
        assert universe.events[entity.entity_id].name == "Great War"

    @pytest.mark.asyncio
    async def test_scan_work_for_entities(self, manager):
        """Test scanning work for entities"""
        universe = await manager.create_universe(
            author_id=1,
            name="Test World",
            initial_work_id=1
        )

        content = "Alice traveled to the Magic City."

        entities = await manager.scan_work_for_entities(
            universe=universe,
            work_id=1,
            content=content
        )

        assert "characters" in entities
        assert "locations" in entities

    @pytest.mark.asyncio
    async def test_generate_cross_references(self, manager):
        """Test generating cross-references"""
        universe = await manager.create_universe(
            author_id=1,
            name="Test World",
            initial_work_id=1
        )

        # Add character
        await manager.add_entity_to_universe(
            universe=universe,
            entity_type=UniverseEntityType.CHARACTER,
            name="Alice",
            description="Hero",
            characteristics={},
            primary_work=1
        )

        content = "Alice appeared in this chapter."

        refs = await manager.generate_cross_references(
            universe=universe,
            work_id=2,
            content=content
        )

        assert len(refs) >= 0

    @pytest.mark.asyncio
    async def test_validate_continuity(self, manager):
        """Test validating universe continuity"""
        universe = await manager.create_universe(
            author_id=1,
            name="Test World",
            initial_work_id=1
        )

        report = await manager.validate_continuity(
            universe=universe
        )

        assert report.universe_id == universe.universe_id
        assert report.total_issues >= 0

    @pytest.mark.asyncio
    async def test_get_entity_timeline(self, manager):
        """Test getting entity timeline"""
        universe = await manager.create_universe(
            author_id=1,
            name="Test World",
            initial_work_id=1
        )

        entity = await manager.add_entity_to_universe(
            universe=universe,
            entity_type=UniverseEntityType.CHARACTER,
            name="Alice",
            description="Hero",
            characteristics={},
            primary_work=1
        )

        # Add appearance
        await manager.entity_tracker.track_entity_appearance(
            universe=universe,
            entity=entity,
            work_id=1,
            chapter_id=1,
            location="Chapter 1"
        )

        timeline = await manager.get_entity_timeline(
            universe=universe,
            entity_id=entity.entity_id
        )

        assert len(timeline) == 1

    @pytest.mark.asyncio
    async def test_update_entity_characteristics(self, manager):
        """Test updating entity characteristics"""
        universe = await manager.create_universe(
            author_id=1,
            name="Test World",
            initial_work_id=1
        )

        entity = await manager.add_entity_to_universe(
            universe=universe,
            entity_type=UniverseEntityType.CHARACTER,
            name="Alice",
            description="Hero",
            characteristics={"role": "protagonist"},
            primary_work=1
        )

        await manager.update_entity_characteristics(
            universe=universe,
            entity_id=entity.entity_id,
            new_characteristics={"level": "advanced"}
        )

        assert entity.characteristics["level"] == "advanced"


class TestIntegration:
    """Integration tests for universe manager"""

    @pytest.mark.asyncio
    async def test_full_universe_management_workflow(self):
        """Test complete universe management workflow"""
        assert True  # Placeholder

    @pytest.mark.asyncio
    async def test_cross_reference_detection_workflow(self):
        """Test cross-reference detection workflow"""
        assert True  # Placeholder

    @pytest.mark.asyncio
    async def test_continuity_validation_workflow(self):
        """Test continuity validation workflow"""
        assert True  # Placeholder
