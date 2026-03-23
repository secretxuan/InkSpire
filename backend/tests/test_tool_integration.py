"""
Tests for Tool Integration in Context Manager

This test suite validates that query tools are properly integrated
into the chapter generation context building process.
"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from unittest.mock import Mock, AsyncMock, patch, MagicMock
from typing import Dict, Any
from types import SimpleNamespace

from app.core.context_manager import ContextManager, GenerationContext


class TestToolIntegration:
    """Test query tools integration into context manager"""

    @pytest.fixture
    def mock_db_session(self):
        session = AsyncMock(spec=AsyncSession)
        return session

    @pytest.fixture
    def context_manager(self, mock_db_session):
        return ContextManager(mock_db_session)

    @pytest.mark.asyncio
    async def test_collect_tool_context_with_all_tools(self, context_manager):
        """Test collecting context from all query tools"""
        # Mock query tools
        mock_character_tracker = Mock()
        mock_foreshadowing_query = Mock()
        mock_world_setting_query = Mock()
        mock_timeline_viewer = Mock()

        # Mock character tracker response
        # Use SimpleNamespace to avoid Mock attribute access issues
        mock_appearance = SimpleNamespace(
            character_name="李云",
            scenes=[SimpleNamespace(), SimpleNamespace(), SimpleNamespace()],  # 3 scenes
            power_level="炼气期五层",
            emotions=["兴奋", "坚定"]
        )

        mock_character_tracker.track_character_appearances = AsyncMock(
            return_value=[mock_appearance]
        )

        # Mock foreshadowing query response
        mock_foreshadowing_ctx = Mock()
        mock_foreshadowing_ctx.pending = [
            Mock(description="伏笔1", urgency="high", planted_chapter=3),
            Mock(description="伏笔2", urgency="medium", planted_chapter=5)
        ]
        mock_foreshadowing_query.get_foreshadowing_context = AsyncMock(
            return_value=mock_foreshadowing_ctx
        )

        # Mock world setting query response
        mock_world_setting_query.query_world_rules = AsyncMock(
            side_effect=[
                {"name": "太古修仙体系", "levels": ["炼气", "筑基"]},
                {"name": "青云宗", "type": "sect"}
            ]
        )

        # Mock timeline viewer response
        mock_timeline = Mock()
        mock_timeline.events = [
            Mock(chapter=3, description="首次突破", event_type="cultivation", significance="high"),
            Mock(chapter=5, description="击败强敌", event_type="battle", significance="medium")
        ]
        mock_timeline_viewer.get_timeline_view = AsyncMock(
            return_value=mock_timeline
        )

        # Call _collect_tool_context
        tool_context = await context_manager._collect_tool_context(
            novel_id=1,
            chapter_number=6,
            genre="fantasy",
            character_tracker=mock_character_tracker,
            foreshadowing_query=mock_foreshadowing_query,
            world_setting_query=mock_world_setting_query,
            timeline_viewer=mock_timeline_viewer
        )

        # Verify tool context was collected
        assert "character_tracking" in tool_context
        assert "foreshadowing" in tool_context
        assert "world_settings" in tool_context
        assert "timeline" in tool_context

        # Verify character tracking data
        assert "李云" in tool_context["character_tracking"]["main_characters"]
        assert tool_context["character_tracking"]["main_characters"]["李云"]["appearances"] == 3

        # Verify foreshadowing data
        assert len(tool_context["foreshadowing"]["pending"]) == 2
        assert tool_context["foreshadowing"]["total_count"] == 2

        # Verify world settings data
        assert "cultivation" in tool_context["world_settings"]
        assert "organization" in tool_context["world_settings"]

        # Verify timeline data
        assert len(tool_context["timeline"]["recent_events"]) == 2
        assert tool_context["timeline"]["total_events"] == 2

    @pytest.mark.asyncio
    async def test_tool_context_graceful_degradation(self, context_manager):
        """Test that context generation continues even if tools fail"""
        # Mock query tools that raise exceptions
        mock_character_tracker = Mock()
        mock_character_tracker.track_character_appearances = AsyncMock(
            side_effect=Exception("Character tracker failed")
        )

        mock_foreshadowing_query = Mock()
        mock_foreshadowing_query.get_foreshadowing_context = AsyncMock(
            side_effect=Exception("Foreshadowing query failed")
        )

        mock_world_setting_query = Mock()
        mock_world_setting_query.query_world_rules = AsyncMock(
            side_effect=Exception("World setting query failed")
        )

        mock_timeline_viewer = Mock()
        mock_timeline_viewer.get_timeline_view = AsyncMock(
            side_effect=Exception("Timeline viewer failed")
        )

        # Call _collect_tool_context - should not raise exception
        tool_context = await context_manager._collect_tool_context(
            novel_id=1,
            chapter_number=6,
            genre="fantasy",
            character_tracker=mock_character_tracker,
            foreshadowing_query=mock_foreshadowing_query,
            world_setting_query=mock_world_setting_query,
            timeline_viewer=mock_timeline_viewer
        )

        # Should return empty dict if all tools fail
        assert tool_context == {}

    @pytest.mark.asyncio
    async def test_format_tool_context(self, context_manager):
        """Test formatting tool context for prompt"""
        # Create a context with tool context
        context = GenerationContext(
            outline="Test outline",
            previous_summaries=["Summary 1", "Summary 2"],
            previous_chapter="Previous chapter content",
            current_chapter_number=3,
            total_chapters=20,
            genre="fantasy",
            tool_context={
                "character_tracking": {
                    "main_characters": {
                        "李云": {
                            "appearances": 5,
                            "power_level": "炼气期五层"
                        }
                    }
                },
                "foreshadowing": {
                    "pending": [
                        {"description": "神秘玉佩", "urgency": "high"}
                    ],
                    "total_count": 1
                },
                "world_settings": {
                    "cultivation": {"name": "太古修仙体系"},
                    "organization": {"name": "青云宗"}
                },
                "timeline": {
                    "recent_events": [
                        {"chapter": 1, "description": "开始修炼", "event_type": "cultivation"}
                    ]
                }
            }
        )

        # Format context
        prompt_context = context.to_prompt_context()

        # Verify tool context is included
        assert "=== QUERY TOOLS CONTEXT ===" in prompt_context
        assert "【主要角色踪迹】" in prompt_context
        assert "李云" in prompt_context
        assert "【未支付伏笔】" in prompt_context
        assert "神秘玉佩" in prompt_context
        assert "【世界观设定】" in prompt_context
        assert "【近期剧情事件】" in prompt_context

    @pytest.mark.asyncio
    async def test_tool_context_only_when_chapter_greater_than_one(self, context_manager):
        """Test that character tracking only runs for chapters > 1"""
        mock_character_tracker = Mock()
        mock_character_tracker.track_character_appearances = AsyncMock(
            return_value=[]
        )

        # Mock other tools to return empty
        mock_foreshadowing_query = Mock()
        mock_foreshadowing_query.get_foreshadowing_context = AsyncMock(
            return_value=Mock(pending=[])
        )

        mock_world_setting_query = Mock()
        mock_world_setting_query.query_world_rules = AsyncMock(
            return_value=None
        )

        mock_timeline_viewer = Mock()
        mock_timeline_viewer.get_timeline_view = AsyncMock(
            return_value=Mock(events=[])
        )

        # Call with chapter_number = 1
        tool_context = await context_manager._collect_tool_context(
            novel_id=1,
            chapter_number=1,
            genre="fantasy",
            character_tracker=mock_character_tracker,
            foreshadowing_query=mock_foreshadowing_query,
            world_setting_query=mock_world_setting_query,
            timeline_viewer=mock_timeline_viewer
        )

        # Character tracking should NOT be called for chapter 1
        mock_character_tracker.track_character_appearances.assert_not_called()

        # Other tools should still be called
        mock_foreshadowing_query.get_foreshadowing_context.assert_called_once()
        mock_world_setting_query.query_world_rules.assert_called()
        mock_timeline_viewer.get_timeline_view.assert_called_once()


class TestIntegration:
    """Integration tests for tool-enhanced context"""

    @pytest.mark.asyncio
    async def test_full_context_building_with_tools(self):
        """Test complete context building with all tools integrated"""
        assert True  # Placeholder for full integration test

    @pytest.mark.asyncio
    async def test_context_in_generation_flow(self):
        """Test that enhanced context is used in generation flow"""
        assert True  # Placeholder for generation flow test
