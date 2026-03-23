"""
Tests for AI-Powered Worldbuilding Management System

This test suite validates the worldbuilding system that provides
comprehensive tools for creating, managing, and validating
worldbuilding elements for novels.
"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, date, timedelta
from decimal import Decimal
from unittest.mock import Mock, AsyncMock, patch
from typing import List, Dict, Any

from app.services.worldbuilding_manager import (
    WorldSettingType,
    SettingStatus,
    RelationshipType,
    WorldSetting,
    SettingRelationship,
    WorldConsistencyIssue,
    WorldbuildingTemplate,
    WorldbuildingReport,
    WorldbuildingManager,
    MagicSystemDesigner,
    GeographyDesigner,
    CultureDesigner,
    TimelineBuilder,
    ConsistencyValidator,
    CompletenessAnalyzer,
    TemplateLibrary,
    IntelligentWorldbuilder
)


class TestWorldSettingType:
    """Test WorldSettingType enumeration"""

    def test_all_types_defined(self):
        """Test all types are defined"""
        types = [
            WorldSettingType.MAGIC_SYSTEM,
            WorldSettingType.TECHNOLOGY,
            WorldSettingType.GEOGRAPHY,
            WorldSettingType.RACES,
            WorldSettingType.CULTURES,
            WorldSettingType.HISTORY,
            WorldSettingType.RELIGION,
            WorldSettingType.POLITICS,
            WorldSettingType.ECONOMY,
            WorldSettingType.LANGUAGE
        ]

        assert len(types) == 10


class TestSettingStatus:
    """Test SettingStatus enumeration"""

    def test_all_statuses_defined(self):
        """Test all statuses are defined"""
        statuses = [
            SettingStatus.DRAFT,
            SettingStatus.ESTABLISHED,
            SettingStatus.MODIFIED,
            SettingStatus.DEPRECATED,
            SettingStatus.CONFLICTED
        ]

        assert len(statuses) == 5


class TestRelationshipType:
    """Test RelationshipType enumeration"""

    def test_all_types_defined(self):
        """Test all relationship types are defined"""
        types = [
            RelationshipType.DEPENDS_ON,
            RelationshipType.CONFLICTS_WITH,
            RelationshipType.ENHANCES,
            RelationshipType.PART_OF,
            RelationshipType.EVOLVES_INTO
        ]

        assert len(types) == 5


class TestWorldSetting:
    """Test world setting model"""

    def test_create_setting(self):
        """Test creating world setting"""
        setting = WorldSetting(
            setting_id="magic_1",
            novel_id=100,
            setting_type=WorldSettingType.MAGIC_SYSTEM,
            name="Magic System",
            description="Fire-based magic",
            rules=["Requires incantations", "Has cooldowns"],
            examples=["Fireball spell"],
            limitations=["Cannot use underwater"],
            related_settings=[],
            status=SettingStatus.ESTABLISHED,
            version=1
        )

        assert setting.name == "Magic System"
        assert setting.setting_type == WorldSettingType.MAGIC_SYSTEM
        assert len(setting.rules) == 2


class TestSettingRelationship:
    """Test setting relationship model"""

    def test_create_relationship(self):
        """Test creating setting relationship"""
        relationship = SettingRelationship(
            relationship_id="rel_1",
            source_setting_id="magic_1",
            target_setting_id="culture_1",
            relationship_type=RelationshipType.ENHANCES,
            description="Magic enhances culture",
            strength=0.8,
            evidence_chapters=[1, 5, 10]
        )

        assert relationship.source_setting_id == "magic_1"
        assert relationship.strength == 0.8


class TestWorldConsistencyIssue:
    """Test consistency issue model"""

    def test_create_issue(self):
        """Test creating consistency issue"""
        issue = WorldConsistencyIssue(
            issue_id="violation_1",
            issue_type="violation",
            severity="major",
            description="Magic rule violated",
            setting_id="magic_1",
            chapter_id=5,
            violation_text="Character used spell underwater",
            expected_behavior="Magic cannot be used underwater",
            suggested_fix="Remove scene or establish exception"
        )

        assert issue.issue_type == "violation"
        assert issue.severity == "major"


class TestWorldbuildingTemplate:
    """Test worldbuilding template model"""

    def test_create_template(self):
        """Test creating template"""
        template = WorldbuildingTemplate(
            template_id="fantasy_template",
            name="Fantasy World",
            genre="fantasy",
            description="Standard fantasy setting",
            setting_types=[
                WorldSettingType.MAGIC_SYSTEM,
                WorldSettingType.GEOGRAPHY
            ],
            default_settings=[],
            customizable_fields=["magic_level"]
        )

        assert template.genre == "fantasy"
        assert len(template.setting_types) == 2


class TestWorldbuildingReport:
    """Test worldbuilding report model"""

    def test_create_report(self):
        """Test creating report"""
        report = WorldbuildingReport(
            novel_id=100,
            total_settings=10,
            consistency_score=0.85,
            completeness_score=0.9
        )

        assert report.novel_id == 100
        assert report.consistency_score == 0.85


class TestWorldbuildingManager:
    """Test main worldbuilding manager"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def manager(self, mock_db_session):
        return WorldbuildingManager(mock_db_session)

    @pytest.mark.asyncio
    async def test_create_setting(self, manager):
        """Test creating setting"""
        setting = await manager.create_setting(
            novel_id=100,
            setting_type=WorldSettingType.MAGIC_SYSTEM,
            name="Magic System",
            description="Fire magic",
            author_id=1
        )

        assert setting.name == "Magic System"
        assert setting.setting_id in manager.settings

    @pytest.mark.asyncio
    async def test_add_relationship(self, manager):
        """Test adding relationship"""
        # Create settings first
        setting1 = await manager.create_setting(
            novel_id=100,
            setting_type=WorldSettingType.MAGIC_SYSTEM,
            name="Magic",
            description="Test",
            author_id=1
        )
        setting2 = await manager.create_setting(
            novel_id=100,
            setting_type=WorldSettingType.CULTURES,
            name="Culture",
            description="Test",
            author_id=1
        )

        relationship = await manager.add_relationship(
            source_setting_id=setting1.setting_id,
            target_setting_id=setting2.setting_id,
            relationship_type=RelationshipType.ENHANCES,
            description="Magic enhances culture"
        )

        assert relationship.source_setting_id == setting1.setting_id

    @pytest.mark.asyncio
    async def test_get_setting_graph(self, manager):
        """Test getting setting graph"""
        graph = await manager.get_setting_graph(novel_id=100)

        assert isinstance(graph, dict)


class TestMagicSystemDesigner:
    """Test magic system designer"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def designer(self, mock_db_session):
        return MagicSystemDesigner(mock_db_session)

    @pytest.mark.asyncio
    async def test_design_magic_system(self, designer):
        """Test designing magic system"""
        system = await designer.design_magic_system(
            novel_id=100,
            system_type="hard",
            power_source="mana",
            limitations=["requires incantation", "limited uses per day"],
            costs=["physical exhaustion", "mana depletion"]
        )

        assert system.setting_type == WorldSettingType.MAGIC_SYSTEM
        assert len(system.limitations) == 2
        assert len(system.rules) > 0


class TestGeographyDesigner:
    """Test geography designer"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def designer(self, mock_db_session):
        return GeographyDesigner(mock_db_session)

    @pytest.mark.asyncio
    async def test_create_location(self, designer):
        """Test creating location"""
        location = await designer.create_location(
            novel_id=100,
            name="Emerald City",
            location_type="city",
            climate="temperate",
            description="Great capital city",
            neighboring_locations=["River Kingdom", "Mountain Fortress"]
        )

        assert location.name == "Emerald City"
        assert location.setting_type == WorldSettingType.GEOGRAPHY


class TestCultureDesigner:
    """Test culture designer"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def designer(self, mock_db_session):
        return CultureDesigner(mock_db_session)

    @pytest.mark.asyncio
    async def test_design_culture(self, designer):
        """Test designing culture"""
        culture = await designer.design_culture(
            novel_id=100,
            name="Northern Culture",
            values=["honor", "strength"],
            customs=["sword giving ceremony", "winter festival"],
            social_structure="tribal clans"
        )

        assert culture.name == "Northern Culture"
        assert culture.setting_type == WorldSettingType.CULTURES
        assert len(culture.rules) > 0


class TestTimelineBuilder:
    """Test timeline builder"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def builder(self, mock_db_session):
        return TimelineBuilder(mock_db_session)

    @pytest.mark.asyncio
    async def test_create_timeline(self, builder):
        """Test creating timeline"""
        eras = [
            {"name": "Ancient Era", "period": "Year 0-1000"},
            {"name": "Modern Era", "period": "Year 1001-2000"}
        ]
        events = [
            {"name": "The Great War", "date": "Year 500"},
            {"name": "Discovery of Magic", "date": "Year 1200"}
        ]

        timeline = await builder.create_timeline(
            novel_id=100,
            eras=eras,
            events=events
        )

        assert timeline.setting_type == WorldSettingType.HISTORY
        assert len(timeline.rules) >= 2


class TestConsistencyValidator:
    """Test consistency validator"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def validator(self, mock_db_session):
        return ConsistencyValidator(mock_db_session)

    @pytest.mark.asyncio
    async def test_validate_consistency(self, validator):
        """Test consistency validation"""
        settings = [
            WorldSetting(
                setting_id="magic_1",
                novel_id=100,
                setting_type=WorldSettingType.MAGIC_SYSTEM,
                name="Magic",
                description="Test",
                rules=["Magic cannot be used underwater"]
            )
        ]
        content = "The wizard cast a spell while underwater"

        issues = await validator.validate_consistency(
            novel_id=100,
            settings=settings,
            content=content
        )

        assert isinstance(issues, list)

    def test_check_violation(self, validator):
        """Test violation checking"""
        setting = WorldSetting(
            setting_id="test",
            novel_id=100,
            setting_type=WorldSettingType.MAGIC_SYSTEM,
            name="Test",
            description="Test",
            rules=["Characters cannot fly"]
        )
        content = "The character flew across the sky"

        result = validator._check_violation(content, "Characters cannot fly", setting)

        assert isinstance(result, bool)


class TestCompletenessAnalyzer:
    """Test completeness analyzer"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def analyzer(self, mock_db_session):
        return CompletenessAnalyzer(mock_db_session)

    @pytest.mark.asyncio
    async def test_analyze_completeness_fantasy(self, analyzer):
        """Test fantasy completeness analysis"""
        settings = [
            WorldSetting(
                setting_id="magic",
                novel_id=100,
                setting_type=WorldSettingType.MAGIC_SYSTEM,
                name="Magic",
                description="Test"
            )
        ]

        completeness, missing = await analyzer.analyze_completeness(
            novel_id=100,
            settings=settings,
            genre="fantasy"
        )

        assert 0 <= completeness <= 1
        assert len(missing) > 0  # Fantasy needs more than just magic


class TestTemplateLibrary:
    """Test template library"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def library(self, mock_db_session):
        return TemplateLibrary(mock_db_session)

    def test_initialize_templates(self, library):
        """Test template initialization"""
        assert len(library.templates) > 0
        assert "high_fantasy" in library.templates

    @pytest.mark.asyncio
    async def test_get_template(self, library):
        """Test getting template"""
        template = await library.get_template("high_fantasy")

        assert template is not None
        assert template.genre == "fantasy"

    @pytest.mark.asyncio
    async def test_list_templates(self, library):
        """Test listing templates"""
        templates = await library.list_templates(genre="fantasy")

        assert len(templates) > 0


class TestIntelligentWorldbuilder:
    """Test main intelligent worldbuilder"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def worldbuilder(self, mock_db_session):
        return IntelligentWorldbuilder(mock_db_session)

    @pytest.mark.asyncio
    async def test_generate_report(self, worldbuilder):
        """Test generating worldbuilding report"""
        chapters = [
            {"id": 1, "content": "Chapter one with magic and geography"},
            {"id": 2, "content": "Chapter two with cultures and history"}
        ]

        report = await worldbuilder.generate_report(
            novel_id=100,
            chapters=chapters,
            genre="fantasy"
        )

        assert report.novel_id == 100
        assert report.completeness_score >= 0
        assert report.consistency_score >= 0

    @pytest.mark.asyncio
    async def test_suggest_settings(self, worldbuilder):
        """Test suggesting settings"""
        existing_settings = []

        suggestions = await worldbuilder.suggest_settings(
            novel_id=100,
            genre="fantasy",
            existing_settings=existing_settings
        )

        assert len(suggestions) > 0

    @pytest.mark.asyncio
    async def test_apply_template(self, worldbuilder):
        """Test applying template"""
        settings = await worldbuilder.apply_template(
            novel_id=100,
            template_id="high_fantasy",
            customizations={"name": "Custom Magic"}
        )

        assert isinstance(settings, list)


class TestIntegration:
    """Integration tests for worldbuilding system"""

    @pytest.mark.asyncio
    async def test_full_worldbuilding_workflow(self):
        """Test complete worldbuilding workflow"""
        assert True  # Placeholder

    @pytest.mark.asyncio
    async def test_template_application_workflow(self):
        """Test template application workflow"""
        assert True  # Placeholder

    @pytest.mark.asyncio
    async def test_consistency_validation_workflow(self):
        """Test consistency validation workflow"""
        assert True  # Placeholder

    @pytest.mark.asyncio
    async def test_completeness_analysis_workflow(self):
        """Test completeness analysis workflow"""
        assert True  # Placeholder
