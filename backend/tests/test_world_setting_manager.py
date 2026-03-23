"""Tests for World Setting Manager Service"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from unittest.mock import AsyncMock, MagicMock
from app.services.world_setting_manager import WorldSettingManager
from app.models.world_setting import SettingType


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
    """Create WorldSettingManager instance"""
    return WorldSettingManager(db_session)


class TestWorldSettingManager:
    """Test WorldSettingManager class"""

    def test_init(self, db_session):
        """Test initialization"""
        mgr = WorldSettingManager(db_session)
        assert mgr.db == db_session

    @pytest.mark.asyncio
    async def test_validate_world_consistency_no_issues(self, manager):
        """Test validation with no consistency issues"""
        # Create mock settings
        mock_setting_1 = MagicMock()
        mock_setting_1.type = SettingType.CULTIVATION
        mock_setting_1.details = {"realms": ["炼气", "筑基", "金丹", "元婴"]}

        mock_setting_2 = MagicMock()
        mock_setting_2.type = SettingType.ORGANIZATION
        mock_setting_2.details = {}

        issues = await manager.validate_world_consistency(1, [mock_setting_1, mock_setting_2])

        assert len(issues) == 0

    @pytest.mark.asyncio
    async def test_validate_world_consistency_multiple_cultivation(self, manager):
        """Test validation with multiple cultivation systems"""
        # Create mock settings with multiple cultivation systems
        mock_setting_1 = MagicMock()
        mock_setting_1.type = SettingType.CULTIVATION
        mock_setting_1.name = "体系A"
        mock_setting_1.details = {"realms": ["炼气", "筑基"]}

        mock_setting_2 = MagicMock()
        mock_setting_2.type = SettingType.CULTIVATION
        mock_setting_2.name = "体系B"
        mock_setting_2.details = {"realms": ["一级", "二级"]}

        issues = await manager.validate_world_consistency(1, [mock_setting_1, mock_setting_2])

        assert len(issues) > 0
        # Check that the issue message mentions multiple cultivation systems
        assert any("修炼体系" in str(issue) for issue in issues)

    @pytest.mark.asyncio
    async def test_validate_world_consistency_insufficient_realms(self, manager):
        """Test validation with insufficient cultivation realms"""
        mock_setting = MagicMock()
        mock_setting.type = SettingType.CULTIVATION
        mock_setting.name = "测试体系"
        mock_setting.details = {"realms": ["炼气"]}  # Only 1 realm

        issues = await manager.validate_world_consistency(1, [mock_setting])

        assert len(issues) > 0
        assert any("境界数量过少" in issue for issue in issues)

    @pytest.mark.asyncio
    async def test_export_world_setting_guide(self, manager, db_session):
        """Test exporting world setting guide"""
        # Create mock settings
        mock_cultivation = MagicMock()
        mock_cultivation.type = SettingType.CULTIVATION
        mock_cultivation.name = "太古修仙"
        mock_cultivation.description = "Ancient cultivation system"
        mock_cultivation.details = {"realms": ["炼气", "筑基", "金丹"]}

        mock_org = MagicMock()
        mock_org.type = SettingType.ORGANIZATION
        mock_org.name = "青云宗"
        mock_org.description = "Azure Cloud Sect"
        mock_org.details = {"members": 500}

        mock_result = MagicMock()
        mock_result.scalars.return_value.all.return_value = [mock_cultivation, mock_org]
        db_session.execute.return_value = mock_result

        guide = await manager.export_world_setting_guide(1)

        assert "cultivation_systems" in guide
        assert "organizations" in guide
        assert len(guide["cultivation_systems"]) == 1
        assert len(guide["organizations"]) == 1
        assert guide["cultivation_systems"][0]["name"] == "太古修仙"

    @pytest.mark.asyncio
    async def test_validate_mixed_settings(self, manager):
        """Test validation with mixed setting types"""
        mock_cultivation = MagicMock()
        mock_cultivation.type = SettingType.CULTIVATION
        mock_cultivation.name = "修仙体系"
        mock_cultivation.details = {"realms": ["炼气", "筑基", "金丹", "元婴", "化神"]}

        mock_org = MagicMock()
        mock_org.type = SettingType.ORGANIZATION
        mock_org.name = "宗门"
        mock_org.details = {"members": 500, "alignment": "neutral"}

        mock_geo = MagicMock()
        mock_geo.type = SettingType.GEOGRAPHY
        mock_geo.name = "大陆"
        mock_geo.details = {"area": "unknown"}

        issues = await manager.validate_world_consistency(
            1,
            [mock_cultivation, mock_org, mock_geo]
        )

        # Should have no issues with proper cultivation realms
        assert not any("境界数量过少" in issue for issue in issues)

    @pytest.mark.asyncio
    async def test_export_empty_world_setting_guide(self, manager, db_session):
        """Test exporting guide with no settings"""
        mock_result = MagicMock()
        mock_result.scalars.return_value.all.return_value = []
        db_session.execute.return_value = mock_result

        guide = await manager.export_world_setting_guide(1)

        assert guide["cultivation_systems"] == []
        assert guide["organizations"] == []
        assert guide["geography"] == []
        assert guide["other"] == []

    @pytest.mark.asyncio
    async def test_validate_world_consistency_empty_settings(self, manager):
        """Test validation with empty settings list"""
        issues = await manager.validate_world_consistency(1, [])
        assert len(issues) == 0

    @pytest.mark.asyncio
    async def test_export_guide_with_multiple_settings_same_type(self, manager, db_session):
        """Test exporting guide with multiple settings of same type"""
        mock_org1 = MagicMock()
        mock_org1.type = SettingType.ORGANIZATION
        mock_org1.name = "青云宗"
        mock_org1.description = "Good sect"
        mock_org1.details = {"alignment": "good"}

        mock_org2 = MagicMock()
        mock_org2.type = SettingType.ORGANIZATION
        mock_org2.name = "魔教"
        mock_org2.description = "Evil sect"
        mock_org2.details = {"alignment": "evil"}

        mock_result = MagicMock()
        mock_result.scalars.return_value.all.return_value = [mock_org1, mock_org2]
        db_session.execute.return_value = mock_result

        guide = await manager.export_world_setting_guide(1)

        assert len(guide["organizations"]) == 2
        assert guide["organizations"][0]["name"] == "青云宗"
        assert guide["organizations"][1]["name"] == "魔教"

    @pytest.mark.asyncio
    async def test_validate_with_proper_cultivation_realms(self, manager):
        """Test validation passes with proper cultivation realms"""
        mock_settings = []
        for i in range(3):
            mock_setting = MagicMock()
            mock_setting.type = SettingType.ORGANIZATION
            mock_setting.name = f"组织{i}"
            mock_setting.details = {}
            mock_settings.append(mock_setting)

        issues = await manager.validate_world_consistency(1, mock_settings)
        assert len(issues) == 0
