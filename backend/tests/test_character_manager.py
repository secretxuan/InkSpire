"""Tests for Character Manager Service"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from unittest.mock import AsyncMock, MagicMock
from app.services.character_manager import CharacterManager
from app.models.character import CharacterRole


@pytest.fixture
def db_session():
    """Create mock database session"""
    session = AsyncMock()
    session.execute = AsyncMock()
    session.commit = AsyncMock()
    session.refresh = AsyncMock()
    session.add = MagicMock()
    return session


@pytest.fixture
def manager(db_session):
    """Create CharacterManager instance"""
    return CharacterManager(db_session)


class TestCharacterManager:
    """Test CharacterManager class"""

    def test_init(self, db_session):
        """Test initialization"""
        mgr = CharacterManager(db_session)
        assert mgr.db == db_session

    @pytest.mark.asyncio
    async def test_create_character_duplicate_name(self, manager, db_session):
        """Test creating character with duplicate name raises error"""
        # Mock existing character
        mock_existing_char = MagicMock()
        mock_result = MagicMock()
        mock_result.scalar_one_or_none.return_value = mock_existing_char
        db_session.execute.return_value = mock_result

        with pytest.raises(ValueError, match="already exists"):
            await manager.create_character(
                novel_id=1,
                name="张三"
            )


    @pytest.mark.asyncio
    async def test_validate_consistency_age_vs_cultivation(self, manager):
        """Test validation catches age-cultivation mismatch"""
        character_data = {
            "age": 15,
            "cultivation_level": "金丹期"
        }

        issues = await manager.validate_consistency(
            novel_id=1,
            character_data=character_data
        )

        assert len(issues) > 0
        assert any("年龄不符" in issue for issue in issues)

    @pytest.mark.asyncio
    async def test_validate_consistency_valid_age_cultivation(self, manager):
        """Test validation passes for valid age-cultivation combination"""
        character_data = {
            "age": 60,
            "cultivation_level": "金丹期"
        }

        issues = await manager.validate_consistency(
            novel_id=1,
            character_data=character_data
        )

        # Should have no age-related issues
        age_issues = [issue for issue in issues if "年龄不符" in issue]
        assert len(age_issues) == 0

    @pytest.mark.asyncio
    async def test_validate_consistency_rapid_advancement(self, manager):
        """Test validation catches too rapid cultivation advancement"""
        character_data = {
            "age": 20,
            "cultivation_level": "炼气一层",
            "timeline": {
                "chapter_1": "元婴期"
            }
        }

        issues = await manager.validate_consistency(
            novel_id=1,
            character_data=character_data
        )

        assert len(issues) > 0
        assert any("突破过快" in issue for issue in issues)

    @pytest.mark.asyncio
    async def test_validate_consistency_no_issues(self, manager):
        """Test validation passes with no issues"""
        character_data = {
            "age": 35,
            "cultivation_level": "筑基期",
            "timeline": {
                "chapter_1": "炼气一层",
                "chapter_10": "筑基期"
            }
        }

        issues = await manager.validate_consistency(
            novel_id=1,
            character_data=character_data
        )

        assert len(issues) == 0

    @pytest.mark.asyncio
    async def test_export_character_cards(self, manager, db_session):
        """Test exporting character cards"""
        # Mock characters
        mock_char1 = MagicMock()
        mock_char1.id = 1
        mock_char1.name = "张三"
        mock_char1.age = 25
        mock_char1.gender = "男"
        mock_char1.appearance = "英俊"
        mock_char1.personality = ["勇敢"]
        mock_char1.background = "孤儿"
        mock_char1.motivation = "复仇"
        mock_char1.role = CharacterRole.PROTAGONIST
        mock_char1.cultivation_level = "筑基期"
        mock_char1.first_appearance_chapter = 1

        mock_char2 = MagicMock()
        mock_char2.id = 2
        mock_char2.name = "李四"
        mock_char2.age = 30
        mock_char2.gender = "女"
        mock_char2.appearance = None
        mock_char2.personality = []
        mock_char2.background = None
        mock_char2.motivation = None
        mock_char2.role = CharacterRole.SUPPORTING
        mock_char2.cultivation_level = None
        mock_char2.first_appearance_chapter = 5

        mock_result = MagicMock()
        mock_result.scalars.return_value.all.return_value = [mock_char1, mock_char2]
        db_session.execute.return_value = mock_result

        cards = await manager.export_character_cards(novel_id=1)

        assert len(cards) == 2
        assert cards[0]["name"] == "张三"
        assert cards[1]["name"] == "李四"
        assert cards[0]["role"] == "protagonist"
        assert cards[1]["role"] == "supporting"

    @pytest.mark.asyncio
    async def test_get_characters_by_role(self, manager, db_session):
        """Test getting characters by role"""
        mock_char1 = MagicMock()
        mock_char1.id = 1
        mock_char1.name = "张三"
        mock_char1.role = CharacterRole.PROTAGONIST

        mock_char2 = MagicMock()
        mock_char2.id = 2
        mock_char2.name = "主角二号"
        mock_char2.role = CharacterRole.PROTAGONIST

        mock_result = MagicMock()
        mock_result.scalars.return_value.all.return_value = [mock_char1, mock_char2]
        db_session.execute.return_value = mock_result

        characters = await manager.get_characters_by_role(
            novel_id=1,
            role=CharacterRole.PROTAGONIST
        )

        assert len(characters) == 2
        assert all(c.role == CharacterRole.PROTAGONIST for c in characters)

    @pytest.mark.asyncio
    async def test_update_character_arc_status(self, manager, db_session):
        """Test updating character arc status"""
        mock_character = MagicMock()
        mock_character.id = 1
        mock_character.name = "张三"

        mock_result = MagicMock()
        mock_result.scalar_one_or_none.return_value = mock_character
        db_session.execute.return_value = mock_result

        updated = await manager.update_character_arc_status(
            character_id=1,
            arc_status="mid_climax"
        )

        assert updated is not None
        assert updated.character_arc_status == "mid_climax"
        db_session.commit.assert_called_once()

    @pytest.mark.asyncio
    async def test_update_character_arc_status_not_found(self, manager, db_session):
        """Test updating arc status for non-existent character"""
        mock_result = MagicMock()
        mock_result.scalar_one_or_none.return_value = None
        db_session.execute.return_value = mock_result

        updated = await manager.update_character_arc_status(
            character_id=999,
            arc_status="completed"
        )

        assert updated is None

    @pytest.mark.asyncio
    async def test_validate_consistency_multiple_cultivation_levels(self, manager):
        """Test validation for various cultivation levels"""
        test_cases = [
            {"age": 5, "cultivation": "炼气一层", "should_fail": True},   # Changed to True
            {"age": 15, "cultivation": "筑基期", "should_fail": True},
            {"age": 55, "cultivation": "金丹期", "should_fail": False},
            {"age": 90, "cultivation": "元婴期", "should_fail": True},
            {"age": 250, "cultivation": "化神期", "should_fail": False},
        ]

        for case in test_cases:
            character_data = {
                "age": case["age"],
                "cultivation_level": case["cultivation"]
            }

            issues = await manager.validate_consistency(
                novel_id=1,
                character_data=character_data
            )

            has_age_issue = any("年龄不符" in issue for issue in issues)

            if case["should_fail"]:
                assert has_age_issue, f"Expected age issue for {case}"
            else:
                assert not has_age_issue, f"Unexpected age issue for {case}"

    @pytest.mark.asyncio
    async def test_export_empty_character_cards(self, manager, db_session):
        """Test exporting character cards when no characters exist"""
        mock_result = MagicMock()
        mock_result.scalars.return_value.all.return_value = []
        db_session.execute.return_value = mock_result

        cards = await manager.export_character_cards(novel_id=1)

        assert len(cards) == 0

    @pytest.mark.asyncio
    async def test_validate_consistency_no_cultivation(self, manager):
        """Test validation with no cultivation level"""
        character_data = {
            "age": 25
        }

        issues = await manager.validate_consistency(
            novel_id=1,
            character_data=character_data
        )

        # Should have no issues without cultivation level
        assert len(issues) == 0

    @pytest.mark.asyncio
    async def test_validate_consistency_unknown_cultivation(self, manager):
        """Test validation with unknown cultivation level"""
        character_data = {
            "age": 25,
            "cultivation_level": "未知境界"
        }

        issues = await manager.validate_consistency(
            novel_id=1,
            character_data=character_data
        )

        # Unknown cultivation should not trigger age validation
        age_issues = [issue for issue in issues if "年龄不符" in issue]
        assert len(age_issues) == 0

    @pytest.mark.asyncio
    async def test_validate_consistency_empty_timeline(self, manager):
        """Test validation with empty timeline"""
        character_data = {
            "age": 35,
            "cultivation_level": "筑基期",
            "timeline": {}
        }

        issues = await manager.validate_consistency(
            novel_id=1,
            character_data=character_data
        )

        # Should have no issues with empty timeline
        assert len(issues) == 0

    @pytest.mark.asyncio
    async def test_validate_consistency_later_chapter_high_level(self, manager):
        """Test validation allows high levels in later chapters"""
        character_data = {
            "age": 200,
            "cultivation_level": "元婴期",
            "timeline": {
                "chapter_1": "炼气一层",
                "chapter_50": "元婴期"
            }
        }

        issues = await manager.validate_consistency(
            novel_id=1,
            character_data=character_data
        )

        # High level in later chapter should be fine
        rapid_advancement_issues = [issue for issue in issues if "突破过快" in issue]
        assert len(rapid_advancement_issues) == 0

    @pytest.mark.asyncio
    async def test_export_character_cards_includes_all_fields(self, manager, db_session):
        """Test exporting character cards includes all relevant fields"""
        mock_char = MagicMock()
        mock_char.id = 1
        mock_char.name = "测试角色"
        mock_char.age = 30
        mock_char.gender = "男"
        mock_char.appearance = "测试外貌"
        mock_char.personality = ["勇敢", "善良"]
        mock_char.background = "测试背景"
        mock_char.motivation = "测试动机"
        mock_char.role = CharacterRole.PROTAGONIST
        mock_char.cultivation_level = "筑基期"
        mock_char.first_appearance_chapter = 1

        mock_result = MagicMock()
        mock_result.scalars.return_value.all.return_value = [mock_char]
        db_session.execute.return_value = mock_result

        cards = await manager.export_character_cards(novel_id=1)

        assert len(cards) == 1
        card = cards[0]
        assert card["id"] == 1
        assert card["name"] == "测试角色"
        assert card["age"] == 30
        assert card["gender"] == "男"
        assert card["appearance"] == "测试外貌"
        assert card["personality"] == ["勇敢", "善良"]
        assert card["background"] == "测试背景"
        assert card["motivation"] == "测试动机"
        assert card["role"] == "protagonist"
        assert card["cultivation_level"] == "筑基期"
        assert card["first_appearance"] == 1

    @pytest.mark.asyncio
    async def test_get_characters_by_role_empty(self, manager, db_session):
        """Test getting characters by role when none exist"""
        mock_result = MagicMock()
        mock_result.scalars.return_value.all.return_value = []
        db_session.execute.return_value = mock_result

        characters = await manager.get_characters_by_role(
            novel_id=1,
            role=CharacterRole.ANTAGONIST
        )

        assert len(characters) == 0
