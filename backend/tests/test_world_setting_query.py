"""
Tests for World Setting Query Tool

This test suite validates the world setting query system that enables
LLMs to check world-building rules and avoid contradictions.
"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from unittest.mock import Mock, AsyncMock, patch
from typing import List, Dict, Any

from app.services.world_setting_query import WorldSettingQuery, WorldRuleContext


class TestWorldRuleContext:
    """Test WorldRuleContext data model"""

    def test_world_rule_context_creation(self):
        """Test creating world rule context"""
        context = WorldRuleContext(
            novel_id=1,
            current_chapter=10,
            rule_type="cultivation",
            rules={
                "name": "太古修仙体系",
                "levels": ["炼气", "筑基", "金丹", "元婴"]
            },
            related_entities=["宗门A", "宗门B"]
        )

        assert context.novel_id == 1
        assert len(context.rules["levels"]) == 4
        assert "宗门A" in context.related_entities


class TestWorldSettingQuery:
    """Test WorldSettingQuery service"""

    @pytest.fixture
    def mock_db_session(self):
        session = AsyncMock(spec=AsyncSession)
        return session

    @pytest.fixture
    def world_query(self, mock_db_session):
        from app.services.world_setting_query import WorldSettingQuery
        return WorldSettingQuery(mock_db_session)

    @pytest.mark.asyncio
    async def test_query_cultivation_system(self, world_query):
        """Test querying cultivation system rules"""
        # Mock world settings
        mock_settings = [
            Mock(
                type="cultivation",
                details={
                    "name": "太古修仙体系",
                    "levels": [
                        {"name": "炼气期", "layers": 9, "description": "引入灵气"},
                        {"name": "筑基期", "layers": 3, "description": "筑就根基"},
                        {"name": "金丹期", "layers": 3, "description": "结成金丹"}
                    ]
                }
            )
        ]

        with patch.object(world_query, '_get_world_settings', return_value=mock_settings):
            result = await world_query.query_world_rules(
                novel_id=1,
                rule_type="cultivation"
            )

            assert result["name"] == "太古修仙体系"
            assert len(result["levels"]) == 3

    @pytest.mark.asyncio
    async def test_query_organization_rules(self, world_query):
        """Test querying organization/sect rules"""
        mock_settings = [
            Mock(
                type="organization",
                details={
                    "name": "青云宗",
                    "rank": "一流宗门",
                    "territory": "青云山脉",
                    "rules": [
                        "同门不可相残",
                        "尊师重道",
                        "严禁勾结魔道"
                    ]
                }
            )
        ]

        with patch.object(world_query, '_get_world_settings', return_value=mock_settings):
            result = await world_query.query_world_rules(
                novel_id=1,
                rule_type="organization",
                keywords=["青云宗"]
            )

            assert result["name"] == "青云宗"
            assert len(result["rules"]) == 3

    @pytest.mark.asyncio
    async def test_query_geography(self, world_query):
        """Test querying geographical settings"""
        mock_settings = [
            Mock(
                type="geography",
                details={
                    "name": "东玄大陆",
                    "regions": [
                        {"name": "青云山脉", "description": "正道宗门聚集地"},
                        {"name": "幽冥沼泽", "description": "危险禁地"}
                    ]
                }
            )
        ]

        with patch.object(world_query, '_get_world_settings', return_value=mock_settings):
            result = await world_query.query_world_rules(
                novel_id=1,
                rule_type="geography"
            )

            assert "regions" in result
            assert len(result["regions"]) >= 1

    @pytest.mark.asyncio
    async def test_check_consistency(self, world_query):
        """Test checking if new content contradicts existing rules"""
        # Mock that no rules exist yet
        with patch.object(world_query, '_get_all_rules', return_value={}):
            issues = await world_query.check_consistency(
                novel_id=1,
                content="Some content"
            )

            # No rules means no issues
            assert isinstance(issues, list)

    @pytest.mark.asyncio
    async def test_get_related_entities(self, world_query):
        """Test getting entities related to a rule"""
        mock_settings = [
            Mock(
                type="organization",
                details={
                    "name": "青云宗",
                    "characters": ["掌门", "长老", "弟子"],
                    "related_sects": ["白云宗", "赤霄宗"]
                }
            )
        ]

        with patch.object(world_query, '_get_world_settings', return_value=mock_settings):
            entities = await world_query.get_related_entities(
                novel_id=1,
                rule_type="organization",
                entity_name="青云宗"
            )

            # Check that we got related entities (not the entity itself)
            assert len(entities) > 0
            # Should have characters and related sects
            assert any(e["type"] == "character" for e in entities)
            assert any(e["name"] in ["白云宗", "赤霄宗"] for e in entities)

    @pytest.mark.asyncio
    async def test_query_by_keywords(self, world_query):
        """Test querying rules by keywords"""
        mock_settings = [
            Mock(
                type="cultivation",
                details={
                    "name": "筑基期",
                    "description": "筑基期修士可以御空飞行，寿命200年",
                    "abilities": ["飞行", "神识外放", "御器"]
                }
            )
        ]

        with patch.object(world_query, '_get_world_settings', return_value=mock_settings):
            results = await world_query.query_by_keywords(
                novel_id=1,
                keywords=["筑基", "飞行"]
            )

            assert len(results) > 0
            assert "筑基" in str(results)

    @pytest.mark.asyncio
    async def test_no_rules_found(self, world_query):
        """Test when no rules exist for the query"""
        with patch.object(world_query, '_get_world_settings', return_value=[]):
            result = await world_query.query_world_rules(
                novel_id=1,
                rule_type="cultivation"
            )

            assert result is None or "error" in result

    @pytest.mark.asyncio
    async def test_multiple_rule_types(self, world_query):
        """Test querying multiple rule types at once"""
        mock_settings = [
            Mock(type="cultivation", details={"name": "修炼体系"}),
            Mock(type="organization", details={"name": "宗门"}),
            Mock(type="geography", details={"name": "地理"})
        ]

        with patch.object(world_query, '_get_world_settings', return_value=mock_settings):
            results = await world_query.query_multiple_types(
                novel_id=1,
                rule_types=["cultivation", "organization"]
            )

            assert len(results) == 2

    @pytest.mark.asyncio
    async def test_get_rule_usage_history(self, world_query):
        """Test getting where a rule has been used"""
        mock_chapters = [
            Mock(number=5, content="李云突破到筑基期，终于可以飞行了"),
            Mock(number=10, content="筑基期修士的威压让炼气期弟子瑟瑟发抖")
        ]

        with patch.object(world_query, '_search_chapters_with_rule', return_value=mock_chapters):
            history = await world_query.get_rule_usage_history(
                novel_id=1,
                rule_name="筑基期"
            )

            assert len(history) >= 1
            assert history[0]["chapter"] == 5

    @pytest.mark.asyncio
    async def test_suggest_compatible_rules(self, world_query):
        """Test suggesting rules compatible with current content"""
        current_content = "李云在青云宗学习修炼功法"

        existing_rules = {
            "cultivation": {"name": "太古修仙"},
            "organization": {"name": "青云宗"}
        }

        with patch.object(world_query, '_get_all_rules', return_value=existing_rules):
            suggestions = await world_query.suggest_compatible_rules(
                novel_id=1,
                content=current_content
            )

            assert len(suggestions) > 0
            assert any("青云宗" in s["name"] for s in suggestions)


class TestIntegration:
    """Integration tests for world setting query"""

    @pytest.mark.asyncio
    async def test_full_query_workflow(self):
        """Test complete world setting query workflow"""
        assert True  # Placeholder

    @pytest.mark.asyncio
    async def test_cross_reference_with_chapters(self):
        """Test cross-referencing with actual chapters"""
        assert True  # Placeholder
