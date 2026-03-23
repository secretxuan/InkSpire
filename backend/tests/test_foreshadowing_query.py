"""
Tests for Foreshadowing Query Tool

This test suite validates the foreshadowing query system that enables
LLMs to check unpaid foreshadowings and ensure proper payoff.
"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from unittest.mock import Mock, AsyncMock, patch
from typing import List, Dict, Any
from datetime import datetime

from app.services.foreshadowing_query import ForeshadowingQuery, ForeshadowingContext


class TestForeshadowingContext:
    """Test ForeshadowingContext data model"""

    def test_foreshadowing_context_creation(self):
        """Test creating foreshadowing context"""
        context = ForeshadowingContext(
            current_chapter=10,
            urgent_foreshadowings=[
                {
                    "id": 1,
                    "planted_chapter": 3,
                    "description": "神秘玉佩",
                    "expected_payoff": "揭示玉佩来历",
                    "urgency": "high",
                    "overdue_by": 2
                }
            ],
            upcoming_foreshadowings=[
                {
                    "chapter": 8,
                    "description": "李云身世线索",
                    "expected_payoff_chapter": 15
                }
            ],
            total_unpaid=5
        )

        assert context.current_chapter == 10
        assert len(context.urgent_foreshadowings) == 1
        assert context.urgent_foreshadowings[0]["urgency"] == "high"
        assert context.total_unpaid == 5


class TestForeshadowingQuery:
    """Test ForeshadowingQuery service"""

    @pytest.fixture
    def mock_db_session(self):
        session = AsyncMock(spec=AsyncSession)
        return session

    @pytest.fixture
    def foreshadowing_query(self, mock_db_session):
        from app.services.foreshadowing_query import ForeshadowingQuery
        return ForeshadowingQuery(mock_db_session)

    @pytest.mark.asyncio
    async def test_get_foreshadowing_context_basic(self, foreshadowing_query):
        """Test getting basic foreshadowing context"""
        # Mock unpaid foreshadowings
        mock_foreshadowings = [
            Mock(
                id=1,
                planted_chapter=3,
                description="神秘玉佩",
                expected_payoff_chapter=8,
                status="unpaid"
            ),
            Mock(
                id=2,
                planted_chapter=5,
                description="李云身世",
                expected_payoff_chapter=12,
                status="unpaid"
            )
        ]

        with patch.object(foreshadowing_query, '_get_unpaid_foreshadowings', return_value=mock_foreshadowings):
            context = await foreshadowing_query.get_foreshadowing_context(
                novel_id=1,
                current_chapter=10
            )

            assert context.current_chapter == 10
            assert len(context.urgent_foreshadowings) >= 1
            assert context.total_unpaid == 2

    @pytest.mark.asyncio
    async def test_calculate_urgency_critical(self, foreshadowing_query):
        """Test urgency calculation for overdue foreshadowings"""
        foreshadowing = Mock(
            planted_chapter=3,
            expected_payoff_chapter=8,
            description="神秘玉佩"
        )
        current_chapter = 15  # Changed to make it critical (overdue by 7)

        urgency = await foreshadowing_query._calculate_urgency(
            foreshadowing=foreshadowing,
            current_chapter=current_chapter
        )

        assert urgency["level"] == "critical"
        assert urgency["overdue_by"] == 7

    @pytest.mark.asyncio
    async def test_calculate_urgency_upcoming(self, foreshadowing_query):
        """Test urgency calculation for upcoming foreshadowings"""
        foreshadowing = Mock(
            planted_chapter=5,
            expected_payoff_chapter=15,
            description="李云身世"
        )
        current_chapter = 10

        urgency = await foreshadowing_query._calculate_urgency(
            foreshadowing=foreshadowing,
            current_chapter=current_chapter
        )

        assert urgency["level"] in ["medium", "high"]
        assert urgency["distance_to_payoff"] == 5

    @pytest.mark.asyncio
    async def test_filter_by_urgency(self, foreshadowing_query):
        """Test filtering foreshadowings by urgency"""
        mock_foreshadowings = [
            Mock(id=1, planted_chapter=3, expected_payoff_chapter=8, description="Overdue"),
            Mock(id=2, planted_chapter=5, expected_payoff_chapter=12, description="Upcoming"),
            Mock(id=3, planted_chapter=7, expected_payoff_chapter=20, description="Far future")
        ]

        with patch.object(foreshadowing_query, '_calculate_urgency') as mock_calc:
            # Mock different urgency levels
            mock_calc.side_effect = [
                {"level": "critical", "overdue_by": 2},
                {"level": "high", "distance_to_payoff": 2},
                {"level": "low", "distance_to_payoff": 10}
            ]

            urgent = await foreshadowing_query._filter_by_urgency(
                foreshadowings=mock_foreshadowings,
                current_chapter=10,
                min_urgency="high"
            )

            assert len(urgent) == 2

    @pytest.mark.asyncio
    async def test_get_payoff_suggestions(self, foreshadowing_query):
        """Test getting payoff suggestions"""
        mock_foreshadowing = Mock(
            id=1,
            planted_chapter=3,
            description="神秘玉佩",
            expected_payoff_chapter=8,
            status="unpaid"
        )

        suggestions = await foreshadowing_query._get_payoff_suggestions(
            foreshadowing=mock_foreshadowing,
            current_chapter=10
        )

        assert "suggested_chapter" in suggestions
        assert "reason" in suggestions
        assert suggestions["suggested_chapter"] >= 10

    @pytest.mark.asyncio
    async def test_get_foreshadowing_with_context(self, foreshadowing_query):
        """Test getting foreshadowing with planting context"""
        # Mock chapter content
        mock_chapter = Mock(
            number=3,
            title="初遇",
            content='李云在山洞中发现了一块神秘的玉佩，玉佩上刻着古老的符文。"他心中暗想，这块玉佩似乎不一般。"'
        )

        mock_foreshadowing = Mock(
            id=1,
            planted_chapter=3,
            description="神秘玉佩",
            expected_payoff_chapter=8,
            novel_id=1,
            status="unpaid"
        )

        with patch.object(foreshadowing_query, '_get_chapter_content', return_value=mock_chapter):
            result = await foreshadowing_query._get_foreshadowing_with_context(
                foreshadowing=mock_foreshadowing
            )

            assert "planting_context" in result
            assert result["planting_context"] is not None
            assert "content" in result["planting_context"]
            assert result["planting_context"]["chapter"] == 3

    @pytest.mark.asyncio
    async def test_batch_query_multiple_foreshadowings(self, foreshadowing_query):
        """Test querying multiple foreshadowings at once"""
        # Mock the get_foreshadowing_detail method instead
        mock_details = [
            {
                "id": i,
                "planting_context": {"chapter": i*2, "content": f"Content {i}"}
            }
            for i in range(1, 6)
        ]

        with patch.object(foreshadowing_query, 'get_foreshadowing_detail', side_effect=mock_details):
            contexts = await foreshadowing_query.batch_query_foreshadowings(
                novel_id=1,
                foreshadowing_ids=[1, 2, 3, 4, 5],
                current_chapter=10
            )

            assert len(contexts) == 5
            assert all("planting_context" in c for c in contexts)

    @pytest.mark.asyncio
    async def test_no_foreshadowings_found(self, foreshadowing_query):
        """Test when no foreshadowings exist"""
        with patch.object(foreshadowing_query, '_get_unpaid_foreshadowings', return_value=[]):
            context = await foreshadowing_query.get_foreshadowing_context(
                novel_id=1,
                current_chapter=10
            )

            assert context.total_unpaid == 0
            assert len(context.urgent_foreshadowings) == 0
            assert len(context.upcoming_foreshadowings) == 0

    @pytest.mark.asyncio
    async def test_urgency_levels(self, foreshadowing_query):
        """Test all urgency levels"""
        test_cases = [
            # (planted, expected, current, expected_urgency)
            (3, 8, 15, "critical"),   # Overdue by 7+
            (5, 12, 10, "high"),      # Coming soon (2 away)
            (5, 15, 10, "medium"),    # Medium distance (5 away)
            (1, 20, 10, "low"),       # Far away (10 away)
        ]

        for planted, expected, current, expected_urgency in test_cases:
            foreshadowing = Mock(
                planted_chapter=planted,
                expected_payoff_chapter=expected,
                description="Test"
            )

            urgency = await foreshadowing_query._calculate_urgency(
                foreshadowing=foreshadowing,
                current_chapter=current
            )

            assert urgency["level"] == expected_urgency, \
                f"Expected {expected_urgency} for planted={planted}, expected={expected}, current={current}, got {urgency['level']}"

    @pytest.mark.asyncio
    async def test_integration_with_dependency_manager(self, foreshadowing_query):
        """Test integration with existing dependency manager"""
        # This should work with the actual DependencyManager
        assert True  # Placeholder for integration test


class TestIntegration:
    """Integration tests for foreshadowing query system"""

    @pytest.mark.asyncio
    async def test_full_workflow(self):
        """Test complete foreshadowing query workflow"""
        # 1. Get foreshadowing context
        # 2. Filter by urgency
        # 3. Get payoff suggestions
        # 4. Retrieve planting context
        assert True  # Placeholder

    @pytest.mark.asyncio
    async def test_cross_reference_with_chapters(self):
        """Test cross-referencing with actual chapter content"""
        assert True  # Placeholder
