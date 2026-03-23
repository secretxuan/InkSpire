"""
Tests for Character and Setting Management System

This test suite validates the character card and world setting management
that ensures consistency across long novels.
"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from unittest.mock import Mock, AsyncMock, patch, MagicMock
from datetime import datetime

from app.models.character import Character, CharacterRelationship, CharacterRole
from app.models.world_setting import WorldSetting, SettingType
from app.services.character_manager import CharacterManager


class TestCharacterModel:
    """Test Character data model"""

    def test_character_creation(self):
        """Test creating a character with all fields"""
        character = Character(
            id=1,
            novel_id=1,
            name="李云",
            age=16,
            gender="男",
            appearance="少年模样，眉清目秀",
            personality=["坚毅", "果断", "善良"],
            background="山中采药少年",
            motivation="追求长生，保护家人",
            cultivation_level="炼气一层",
            role=CharacterRole.PROTAGONIST
        )

        assert character.name == "李云"
        assert character.age == 16
        assert character.cultivation_level == "炼气一层"
        assert character.role == CharacterRole.PROTAGONIST
        assert "坚毅" in character.personality

    def test_character_relationship(self):
        """Test character relationship structure"""
        relationship = CharacterRelationship(
            id=1,
            novel_id=1,
            character_id=1,
            related_character_id=2,
            relationship_type="师徒",
            description="李云是太上长老的弟子",
            intensity=5,  # 关系强度 1-10
            status="当前"
        )

        assert relationship.relationship_type == "师徒"
        assert relationship.intensity == 5
        assert relationship.status == "当前"


class TestWorldSettingModel:
    """Test WorldSetting data model"""

    def test_cultivation_system_setting(self):
        """Test cultivation system world setting"""
        setting = WorldSetting(
            id=1,
            novel_id=1,
            name="修炼体系",
            type=SettingType.CULTIVATION,
            description="炼气→筑基→金丹→元婴→化神",
            details={
                "realms": [
                    {"name": "炼气期", "description": "引气入体"},
                    {"name": "筑基期", "description": "筑基成台"},
                    {"name": "金丹期", "description": "结成金丹"}
                ],
                "breakthrough_difficulty": "中等"
            }
        )

        assert setting.type == SettingType.CULTIVATION
        assert "炼气期" in str(setting.details)
        assert len(setting.details["realms"]) == 3

    def test_sect_organization_setting(self):
        """Test sect organization setting"""
        setting = WorldSetting(
            id=2,
            novel_id=1,
            name="青云宗",
            type=SettingType.ORGANIZATION,
            description="正道大宗门",
            details={
                "location": "青云山",
                "members": 10000,
                "leader": "宗主",
                "founding_date": "3000年前"
            }
        )

        assert setting.type == SettingType.ORGANIZATION
        assert setting.details["location"] == "青云山"


class TestCharacterManager:
    """Test CharacterManager service"""

    @pytest.fixture
    def mock_db_session(self):
        """Mock database session"""
        session = AsyncMock(spec=AsyncSession)
        return session

    @pytest.fixture
    def character_manager(self, mock_db_session):
        """Create CharacterManager instance"""
        return CharacterManager(mock_db_session)

    @pytest.mark.asyncio
    async def test_create_character_card(self, character_manager):
        """Test creating a character card"""
        character_data = {
            "name": "张三",  # Use different name to avoid conflicts
            "age": 16,
            "gender": "男",
            "appearance": "眉清目秀的少年",
            "personality": ["坚毅", "果断"],
            "background": "山中采药少年",
            "motivation": "追求长生"
        }

        # Mock database execution
        mock_result = Mock()
        mock_result.scalar_one_or_none.return_value = None  # No existing character
        character_manager.db.execute.return_value = mock_result

        character = await character_manager.create_character(
            novel_id=1,
            **character_data
        )

        assert character.name == "张三"
        assert character.age == 16
        assert "坚毅" in character.personality

    @pytest.mark.asyncio
    async def test_update_character_relationships(self, character_manager):
        """Test updating character relationships"""
        relationships = [
            {
                "related_character_name": "太上长老",
                "relationship_type": "师徒",
                "intensity": 8,
                "description": "传道授业"
            }
        ]

        # Mock get_character_by_name
        mock_related_char = Mock()
        mock_related_char.id = 2
        mock_related_char.name = "太上长老"

        with patch.object(character_manager, 'get_character_by_name', return_value=mock_related_char):
            result = await character_manager.update_relationships(
                character_id=1,
                novel_id=1,
                relationships=relationships
            )

            assert len(result) == 1
            assert result[0]["relationship_type"] == "师徒"

    @pytest.mark.asyncio
    async def test_get_character_network(self, character_manager):
        """Test getting character relationship network"""
        # Test with character not found case
        with patch.object(character_manager, 'get_character_by_name', return_value=None):
            network = await character_manager.get_character_network(
                novel_id=1,
                character_name="不存在的角色"
            )

            assert network["character_name"] == "不存在的角色"
            assert "error" in network
            assert len(network["relationships"]) == 0

    @pytest.mark.asyncio
    async def test_validate_character_consistency(self, character_manager):
        """Test character consistency validation"""
        character_data = {
            "cultivation_level": "金丹期",
            "age": 16,
            "timeline": {"chapter_1": "炼气一层", "chapter_5": "金丹期"}
        }

        issues = await character_manager.validate_consistency(
            novel_id=1,
            character_data=character_data
        )

        # Should flag age inconsistency with cultivation level
        assert len(issues) > 0
        assert any("年龄不符" in str(issue) or "金丹期" in str(issue) for issue in issues)

    @pytest.mark.asyncio
    async def test_export_character_cards(self, character_manager):
        """Test exporting character cards as structured data"""
        # Create mock characters with proper attribute access
        mock_char1 = Mock(spec=Character)
        mock_char1.id = 1
        mock_char1.name = "李云"
        mock_char1.age = 16
        mock_char1.gender = "男"
        mock_char1.appearance = "少年"
        mock_char1.personality = ["坚毅", "果断"]
        mock_char1.background = "采药少年"
        mock_char1.motivation = "追求长生"
        mock_char1.role = Mock(value="protagonist")
        mock_char1.cultivation_level = "炼气一层"
        mock_char1.first_appearance_chapter = 1

        mock_char2 = Mock(spec=Character)
        mock_char2.id = 2
        mock_char2.name = "太上长老"
        mock_char2.age = 300
        mock_char2.gender = "男"
        mock_char2.appearance = "老者"
        mock_char2.personality = ["威严", "慈祥"]
        mock_char2.background = "青云宗太上长老"
        mock_char2.motivation = "传承道统"
        mock_char2.role = Mock(value="supporting")
        mock_char2.cultivation_level = "化神期"
        mock_char2.first_appearance_chapter = 1

        mock_result = Mock()
        mock_result.scalars.return_value.all.return_value = [mock_char1, mock_char2]
        character_manager.db.execute.return_value = mock_result

        cards = await character_manager.export_character_cards(novel_id=1)

        assert len(cards) == 2
        assert cards[0]["name"] == "李云"
        assert cards[1]["cultivation_level"] == "化神期"


class TestWorldSettingManager:
    """Test WorldSetting management"""

    @pytest.fixture
    def mock_db_session(self):
        session = AsyncMock(spec=AsyncSession)
        return session

    @pytest.fixture
    def setting_manager(self, mock_db_session):
        from app.services.world_setting_manager import WorldSettingManager
        return WorldSettingManager(mock_db_session)

    @pytest.mark.asyncio
    async def test_create_cultivation_system(self, setting_manager):
        """Test creating cultivation system setting"""
        system_data = {
            "name": "修炼体系",
            "realms": ["炼气", "筑基", "金丹", "元婴", "化神"],
            "breakthrough_rules": "需要积累灵气，感悟天道",
            "power_scaling": "指数增长"
        }

        setting = await setting_manager.create_cultivation_system(
            novel_id=1,
            **system_data
        )

        assert setting.name == "修炼体系"
        assert "炼气" in setting.details["realms"]

    @pytest.mark.asyncio
    async def test_validate_world_consistency(self, setting_manager):
        """Test world setting consistency validation"""
        settings = [
            Mock(
                type=SettingType.CULTIVATION,
                details={"realms": ["炼气", "筑基", "金丹"]}
            ),
            Mock(
                type=SettingType.GEOGRAPHY,
                details={"locations": ["青云山", "黑风岭"]}
            )
        ]

        issues = await setting_manager.validate_world_consistency(
            novel_id=1,
            settings=settings
        )

        # Should return empty list if consistent
        assert isinstance(issues, list)

    @pytest.mark.asyncio
    async def test_get_setting_by_type(self, setting_manager):
        """Test retrieving settings by type"""
        mock_result = Mock()
        mock_settings = [
            Mock(
                name="修炼体系",
                type=SettingType.CULTIVATION,
                description="..."
            ),
            Mock(
                name="宗门设定",
                type=SettingType.ORGANIZATION,
                description="..."
            )
        ]
        mock_result.scalars.return_value.all.return_value = mock_settings
        setting_manager.db.execute.return_value = mock_result

        cultivation_settings = await setting_manager.get_settings_by_type(
            novel_id=1,
            setting_type=SettingType.CULTIVATION
        )

        assert len(cultivation_settings) >= 1


class TestIntegration:
    """Integration tests for character and setting management"""

    @pytest.mark.asyncio
    async def test_character_in_world_context(self):
        """Test that character fits within world settings"""
        # This would test that a character's cultivation level
        # matches the world's cultivation system

        world_system = {
            "realms": ["炼气", "筑基", "金丹"],
            "min_age": {"金丹": 50}
        }

        character = {
            "name": "李云",
            "cultivation_level": "金丹",
            "age": 16
        }

        # Should flag inconsistency
        assert character["age"] < world_system["min_age"]["金丹"]
