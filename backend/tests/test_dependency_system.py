"""
Tests for Chapter Dependency and Foreshadowing System

This test suite validates the chapter dependency tracking system that
ensures foreshadowing is properly planted and paid off.
"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from unittest.mock import Mock, AsyncMock, patch
from datetime import datetime
from typing import List, Dict, Any

from app.models.chapter_dependency import (
    ChapterDependency,
    Foreshadowing,
    DependencyType,
    ForeshadowingStatus
)
from app.services.dependency_manager import DependencyManager


class TestChapterDependencyModel:
    """Test ChapterDependency data model"""

    def test_dependency_creation(self):
        """Test creating a chapter dependency"""
        dependency = ChapterDependency(
            id=1,
            novel_id=1,
            from_chapter=1,
            to_chapter=5,
            dependency_type=DependencyType.FORESHADOW,
            description="第1章埋下的玉佩伏笔，第5章揭示其来历",
            strength=8  # 依赖强度 1-10
        )

        assert dependency.from_chapter == 1
        assert dependency.to_chapter == 5
        assert dependency.dependency_type == DependencyType.FORESHADOW
        assert dependency.strength == 8

    def test_character_continuity_dependency(self):
        """Test character continuity dependency"""
        dependency = ChapterDependency(
            id=2,
            novel_id=1,
            from_chapter=3,
            to_chapter=10,
            dependency_type=DependencyType.CHARACTER_ARC,
            description="主角从炼气一层突破到金丹期的成长过程",
            related_characters=["李云"]
        )

        assert dependency.dependency_type == DependencyType.CHARACTER_ARC
        assert "李云" in dependency.related_characters


class TestForeshadowingModel:
    """Test Foreshadowing data model"""

    def test_foreshadowing_creation(self):
        """Test creating a foreshadowing entry"""
        foreshadowing = Foreshadowing(
            id=1,
            novel_id=1,
            planted_chapter=1,
            description="神秘玉佩的不寻常之处",
            hint_type="object",
            importance=9,  # 重要程度 1-10
            expected_payoff_chapter=15,
            status=ForeshadowingStatus.UNPAID
        )

        assert foreshadowing.planted_chapter == 1
        assert foreshadowing.expected_payoff_chapter == 15
        assert foreshadowing.status == ForeshadowingStatus.UNPAID
        assert foreshadowing.importance == 9

    def test_foreshadowing_payoff(self):
        """Test marking foreshadowing as paid off"""
        foreshadowing = Foreshadowing(
            id=1,
            novel_id=1,
            planted_chapter=1,
            description="太上长老的真实身份",
            status=ForeshadowingStatus.PAID,
            payoff_chapter=20,
            payoff_description="揭示太上长老其实是前代宗主"
        )

        assert foreshadowing.status == ForeshadowingStatus.PAID
        assert foreshadowing.payoff_chapter == 20


class TestDependencyManager:
    """Test DependencyManager service"""

    @pytest.fixture
    def mock_db_session(self):
        session = AsyncMock(spec=AsyncSession)
        return session

    @pytest.fixture
    def dependency_manager(self, mock_db_session):
        from app.services.dependency_manager import DependencyManager
        return DependencyManager(mock_db_session)

    @pytest.mark.asyncio
    async def test_create_dependency(self, dependency_manager):
        """Test creating a chapter dependency"""
        dependency = await dependency_manager.create_dependency(
            novel_id=1,
            from_chapter=1,
            to_chapter=5,
            dependency_type=DependencyType.FORESHADOW,
            description="玉佩伏笔",
            strength=8
        )

        assert dependency.from_chapter == 1
        assert dependency.to_chapter == 5
        assert dependency.dependency_type == DependencyType.FORESHADOW

    @pytest.mark.asyncio
    async def test_plant_foreshadowing(self, dependency_manager):
        """Test planting a foreshadowing"""
        foreshadowing = await dependency_manager.plant_foreshadowing(
            novel_id=1,
            chapter_number=3,
            description="神秘洞府的异常波动",
            hint_type="location",
            importance=7,
            expected_chapter=15
        )

        assert foreshadowing.planted_chapter == 3
        assert foreshadowing.importance == 7
        assert foreshadowing.status == ForeshadowingStatus.UNPAID

    @pytest.mark.asyncio
    async def test_get_unpaid_foreshadowings(self, dependency_manager):
        """Test getting all unpaid foreshadowings"""
        # Mock query to return unpaid foreshadowings
        mock_result = Mock()
        mock_foreshadowings = [
            Mock(
                id=1,
                planted_chapter=1,
                description="神秘玉佩",
                importance=9,
                expected_payoff_chapter=15,
                status="unpaid"
            ),
            Mock(
                id=2,
                planted_chapter=5,
                description="太上长老的异常",
                importance=8,
                expected_payoff_chapter=12,
                status="unpaid"
            )
        ]
        mock_result.scalars.return_value.all.return_value = mock_foreshadowings
        dependency_manager.db.execute.return_value = mock_result

        unpaid = await dependency_manager.get_unpaid_foreshadowings(novel_id=1, current_chapter=10)

        assert len(unpaid) == 2
        assert unpaid[0]["importance"] == 9

    @pytest.mark.asyncio
    async def test_get_chapter_dependencies(self, dependency_manager):
        """Test getting dependencies for a specific chapter"""
        # Mock empty result
        mock_result = Mock()
        mock_result.scalars.return_value.all.return_value = []
        dependency_manager.db.execute.return_value = mock_result

        dependencies = await dependency_manager.get_chapter_dependencies(
            novel_id=1,
            chapter_number=5
        )

        assert isinstance(dependencies, list)

    @pytest.mark.asyncio
    async def test_validate_plot_consistency(self, dependency_manager):
        """Test plot consistency validation"""
        # Mock empty unpaid foreshadowings
        with patch.object(dependency_manager, 'get_unpaid_foreshadowings', return_value=[]):
            with patch.object(dependency_manager, 'detect_orphan_foreshadowings', return_value=[]):
                issues = await dependency_manager.validate_plot_consistency(
                    novel_id=1,
                    current_chapter=10,
                    chapter_content="..."
                )

                # Should return list of issues (empty if none)
                assert isinstance(issues, list)

    @pytest.mark.asyncio
    async def test_mark_foreshadowing_paid(self, dependency_manager):
        """Test marking foreshadowing as paid off"""
        mock_foreshadowing = Mock()
        mock_foreshadowing.id = 1
        mock_foreshadowing.status = ForeshadowingStatus.UNPAID

        with patch.object(dependency_manager, '_get_foreshadowing_by_id', return_value=mock_foreshadowing):
            result = await dependency_manager.mark_foreshadowing_paid(
                foreshadowing_id=1,
                payoff_chapter=15,
                payoff_description="揭示玉佩是传承信物"
            )

            assert result["foreshadowing_id"] == 1
            assert result["payoff_chapter"] == 15

    @pytest.mark.asyncio
    async def test_export_dependency_graph(self, dependency_manager):
        """Test exporting dependency graph"""
        # Mock empty dependencies and chapter count
        mock_scalars = Mock()
        mock_scalars.all.return_value = []

        mock_deps_result = Mock()
        mock_deps_result.scalars.return_value = mock_scalars

        mock_chapter_result = Mock()
        mock_chapter_result.scalar.return_value = 10

        call_count = [0]
        async def mock_execute(stmt):
            call_count[0] += 1
            if call_count[0] == 1:
                return mock_deps_result
            else:
                return mock_chapter_result

        dependency_manager.db.execute = mock_execute

        graph = await dependency_manager.export_dependency_graph(novel_id=1)

        assert "nodes" in graph
        assert "edges" in graph
        assert isinstance(graph["nodes"], list)
        assert len(graph["nodes"]) == 10  # Chapter 1-10


class TestDependencyAnalysis:
    """Test dependency analysis features"""

    @pytest.fixture
    def mock_db_session(self):
        session = AsyncMock(spec=AsyncSession)
        return session

    @pytest.fixture
    def dependency_manager(self, mock_db_session):
        from app.services.dependency_manager import DependencyManager
        return DependencyManager(mock_db_session)

    @pytest.mark.asyncio
    async def test_detect_orphan_foreshadowings(self, dependency_manager):
        """Test detecting foreshadowings that were never paid off"""
        # Mock returns foreshadowings past their expected chapter
        mock_result = Mock()
        mock_foreshadowings = [
            Mock(
                id=1,
                planted_chapter=5,
                description="重要伏笔",
                expected_payoff_chapter=10,
                status="unpaid"
            )
        ]
        mock_result.scalars.return_value.all.return_value = mock_foreshadowings
        dependency_manager.db.execute.return_value = mock_result

        orphans = await dependency_manager.detect_orphan_foreshadowings(
            novel_id=1,
            current_chapter=15  # Past expected payoff
        )

        assert len(orphans) >= 1

    @pytest.mark.asyncio
    async def test_suggest_payoff_chapters(self, dependency_manager):
        """Test suggesting chapters for paying off foreshadowings"""
        # Mock foreshadowing without dependencies
        mock_foreshadowing = Mock()
        mock_foreshadowing.planted_chapter = 3

        # Mock empty dependencies result
        mock_scalars = Mock()
        mock_scalars.all.return_value = []
        mock_deps_result = Mock()
        mock_deps_result.scalars.return_value = mock_scalars

        # Setup db.execute mock
        async def mock_execute(stmt):
            return mock_deps_result

        dependency_manager.db.execute = mock_execute

        with patch.object(dependency_manager, '_get_foreshadowing_by_id', return_value=mock_foreshadowing):
            suggestions = await dependency_manager.suggest_payoff_chapters(
                novel_id=1,
                foreshadowing_id=1,
                current_chapter=8
            )

            # Should suggest future chapters
            assert isinstance(suggestions, list)
            assert len(suggestions) > 0

    @pytest.mark.asyncio
    async def test_get_plot_timeline(self, dependency_manager):
        """Test getting plot timeline with foreshadowings"""
        # Mock empty foreshadowings
        mock_result = Mock()
        mock_result.scalars.return_value.all.return_value = []
        mock_result.order_by.return_value = mock_result
        dependency_manager.db.execute.return_value = mock_result

        timeline = await dependency_manager.get_plot_timeline(
            novel_id=1,
            start_chapter=1,
            end_chapter=10
        )

        # Should return structured timeline
        assert "chapters" in timeline
        assert len(timeline["chapters"]) == 10


class TestIntegration:
    """Integration tests for dependency system"""

    @pytest.mark.asyncio
    async def test_full_foreshadowing_lifecycle(self):
        """Test complete lifecycle: plant -> track -> payoff"""
        # This would test the complete workflow
        # 1. Plant foreshadowing in chapter 3
        # 2. Track it through chapters 4-9
        # 3. Pay it off in chapter 10
        assert True  # Placeholder
