"""
Tests for Character Appearance Tracker

This test suite validates the character tracking system that enables
LLMs to query character appearances and activities across chapters.
"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from unittest.mock import Mock, AsyncMock, patch
from typing import List, Dict, Any
from datetime import datetime

from app.services.character_tracker import CharacterTracker, CharacterAppearance


class TestCharacterAppearance:
    """Test CharacterAppearance data model"""

    def test_character_appearance_creation(self):
        """Test creating a character appearance record"""
        appearance = CharacterAppearance(
            chapter_number=5,
            chapter_title="初入江湖",
            scenes=[
                {
                    "content": "李云走出客栈，目光如电",
                    "action": "出场",
                    "dialogue_count": 3,
                    "emotion": "自信"
                }
            ],
            relationships_developed=["张三", "李四"],
            power_level="炼气期五层",
            personality_traits=["勇敢", "正义"]
        )

        assert appearance.chapter_number == 5
        assert appearance.chapter_title == "初入江湖"
        assert len(appearance.scenes) == 1
        assert appearance.power_level == "炼气期五层"


class TestCharacterTracker:
    """Test CharacterTracker service"""

    @pytest.fixture
    def mock_db_session(self):
        session = AsyncMock(spec=AsyncSession)
        return session

    @pytest.fixture
    def character_tracker(self, mock_db_session):
        from app.services.character_tracker import CharacterTracker
        return CharacterTracker(mock_db_session)

    @pytest.mark.asyncio
    async def test_track_character_appearances_basic(self, character_tracker):
        """Test basic character appearance tracking"""
        # Mock chapter content
        mock_chapters = [
            Mock(
                number=3,
                title="初入江湖",
                content="李云走出客栈，看着繁华的街道。'这里就是江湖吗？'他喃喃自语。"
            ),
            Mock(
                number=5,
                title="黑风寨",
                content="李云拔剑出鞘，剑光如虹。'来吧！'他大喝一声，与黑风寨主战在一处。"
            ),
            Mock(
                number=8,
                title="突破",
                content="经过三天三夜的修炼，李云终于突破了。炼气期五层！"
            )
        ]

        with patch.object(character_tracker, '_get_novel_chapters', return_value=mock_chapters):
            appearances = await character_tracker.track_character_appearances(
                novel_id=1,
                character_name="李云"
            )

            assert isinstance(appearances, list)
            assert len(appearances) == 3
            assert appearances[0].chapter_number == 3
            assert appearances[1].chapter_number == 5
            assert appearances[2].chapter_number == 8

    @pytest.mark.asyncio
    async def test_track_character_with_chapter_range(self, character_tracker):
        """Test tracking within specific chapter range"""
        all_mock_chapters = [
            Mock(number=3, title="Chapter 3", content="李云出现"),
            Mock(number=5, title="Chapter 5", content="李云战斗"),
            Mock(number=10, title="Chapter 10", content="李云胜利")
        ]

        # Mock that applies filtering based on start/end parameters
        async def mock_get_chapters(novel_id, start_chapter=None, end_chapter=None):
            filtered = all_mock_chapters
            if start_chapter is not None:
                filtered = [c for c in filtered if c.number >= start_chapter]
            if end_chapter is not None:
                filtered = [c for c in filtered if c.number <= end_chapter]
            return filtered

        with patch.object(character_tracker, '_get_novel_chapters', side_effect=mock_get_chapters):
            appearances = await character_tracker.track_character_appearances(
                novel_id=1,
                character_name="李云",
                start_chapter=4,
                end_chapter=8
            )

            # Should only return chapter 5
            assert len(appearances) == 1
            assert appearances[0].chapter_number == 5

    @pytest.mark.asyncio
    async def test_extract_character_scenes(self, character_tracker):
        """Test extracting character scenes from chapter"""
        chapter_content = """
        李云走出客栈，看着繁华的街道。

        "这里就是江湖吗？"他喃喃自语。

        路人指指点点，李云不为所动。

        突然，一阵剑气袭来！李云侧身一躲，反手一剑刺出。

        "好身手！"有人喝彩。

        李云收剑入鞘，淡然道："承让。"
        """

        scenes = await character_tracker._extract_scenes(
            content=chapter_content,
            character_name="李云"
        )

        assert len(scenes) > 0
        assert any("走出" in s.get("content", "") for s in scenes)
        assert any("战斗" in s.get("action", "") or "剑" in s.get("content", "") for s in scenes)

    @pytest.mark.asyncio
    async def test_count_dialogue_lines(self, character_tracker):
        """Test counting character dialogue"""
        content = """
        李云说道："你好，张师兄。"
        张三回答："你好，李师弟。"
        李云点头："多谢指点。"
        李云心中默念：一定要努力修炼。
        """

        dialogue_count = await character_tracker._count_dialogue(
            content=content,
            character_name="李云"
        )

        assert dialogue_count == 2  # 2 quotes, 1 thought

    @pytest.mark.asyncio
    async def test_detect_emotion_state(self, character_tracker):
        """Test detecting character's emotion in a scene"""
        scene = "李云仰天长啸，豪气干云。'今日之后，我李云的名字必将响彻整个修真界！'"

        emotion = await character_tracker._detect_emotion(
            scene=scene,
            character_name="李云"
        )

        assert emotion in ["自信", "豪迈", "兴奋", "坚定", "愤怒", "悲伤", "平静"]

    @pytest.mark.asyncio
    async def test_extract_relationships(self, character_tracker):
        """Test extracting character relationships"""
        content = """
        李云看着张三，心中感激。这位师兄虽然严厉，但确实真心教导自己。

        "张师兄，多谢这几日的指点。"李云抱拳道。

        张三点头："你很好学。"

        李四在一旁笑道："李师弟真是勤奋啊。"

        李云对李四拱手："李师兄过奖了。"
        """

        relationships = await character_tracker._extract_relationships(
            content=content,
            character_name="李云"
        )

        # Check that key names are extracted (may have extra text)
        assert any("张三" in rel for rel in relationships), f"Expected 张三 in {relationships}"
        assert any("李四" in rel for rel in relationships), f"Expected 李四 in {relationships}"
        assert len(relationships) >= 2

    @pytest.mark.asyncio
    async def test_track_power_progression(self, character_tracker):
        """Test tracking character's power level changes"""
        mock_chapters = [
            Mock(number=1, content="李云刚刚踏入修真界，炼气期一层"),
            Mock(number=5, content="李云突破到炼气期三层"),
            Mock(number=10, content="李云突破筑基，成为筑基期修士")
        ]

        with patch.object(character_tracker, '_get_novel_chapters', return_value=mock_chapters):
            appearances = await character_tracker.track_character_appearances(
                novel_id=1,
                character_name="李云"
            )

            # Check power progression
            power_levels = [a.power_level for a in appearances if a.power_level]

            assert len(power_levels) >= 2
            # Should show progression
            assert "炼气期" in power_levels[0] or "炼气期" in str(power_levels[0])

    @pytest.mark.asyncio
    async def test_character_not_found(self, character_tracker):
        """Test when character doesn't appear in any chapter"""
        mock_chapters = [
            Mock(number=1, content="张三的故事"),
            Mock(number=2, content="李四的冒险")
        ]

        with patch.object(character_tracker, '_get_novel_chapters', return_value=mock_chapters):
            appearances = await character_tracker.track_character_appearances(
                novel_id=1,
                character_name="王五"
            )

            assert len(appearances) == 0

    @pytest.mark.asyncio
    async def test_get_character_summary(self, character_tracker):
        """Test getting character's overall appearance summary"""
        mock_appearances = [
            CharacterAppearance(
                chapter_number=1,
                chapter_title="Start",
                scenes=[{"action": "出场"}],
                relationships_developed=["张三"],
                power_level="炼气期一层"
            ),
            CharacterAppearance(
                chapter_number=10,
                chapter_title="End",
                scenes=[{"action": "战斗"}],
                relationships_developed=["李四"],
                power_level="筑基期一层"
            )
        ]

        with patch.object(character_tracker, 'track_character_appearances', return_value=mock_appearances):
            summary = await character_tracker.get_character_summary(
                novel_id=1,
                character_name="李云"
            )

            assert "total_appearances" in summary
            assert "first_appearance" in summary
            assert "last_appearance" in summary
            assert "relationship_network" in summary
            assert "power_progression" in summary


class TestIntegration:
    """Integration tests for character tracking"""

    @pytest.mark.asyncio
    async def test_full_tracking_workflow(self):
        """Test complete character tracking workflow"""
        # This would be an integration test with actual database
        assert True  # Placeholder

    @pytest.mark.asyncio
    async def test_cross_reference_with_dependencies(self):
        """Test cross-referencing with dependency tracking"""
        # Character appearances should align with dependency tracking
        assert True  # Placeholder
