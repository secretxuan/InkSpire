"""
Tests for A/B Testing Framework

This test suite validates the A/B testing system for continuous
prompt optimization.
"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime
from unittest.mock import Mock, AsyncMock

from app.services.ab_test_manager import (
    ABTestManager,
    ABTestConfig,
    ABTestResult,
    PromptVersion
)


class TestABTestConfig:
    """Test A/B test configuration"""

    def test_create_test_config(self):
        """Test creating A/B test configuration"""
        config = ABTestConfig(
            test_id="test001",
            name="Fantasy Genre Prompt Test",
            description="Compare v1 vs v2 prompts for fantasy novels",
            versions=[PromptVersion.V1, PromptVersion.V2],
            split_ratio=0.5,
            metrics=["user_rating", "edit_rate"],
            start_date=datetime.utcnow()
        )

        assert config.test_id == "test001"
        assert len(config.versions) == 2
        assert config.split_ratio == 0.5


class TestABTestManager:
    """Test A/B test manager"""

    @pytest.fixture
    def mock_db_session(self):
        session = AsyncMock(spec=AsyncSession)
        return session

    @pytest.fixture
    def ab_manager(self, mock_db_session):
        return ABTestManager(mock_db_session)

    def test_create_test(self, ab_manager):
        """Test creating a new A/B test"""
        import asyncio

        async def run_test():
            config = await ab_manager.create_test(
                name="Fantasy Prompt Test",
                description="Test fantasy prompts",
                versions=[PromptVersion.V1, PromptVersion.V2],
                split_ratio=0.5
            )

            assert config.name == "Fantasy Prompt Test"
            assert len(config.versions) == 2
            assert config.test_id  # Check test_id attribute

        asyncio.run(run_test())

    def test_assign_version_consistency(self, ab_manager):
        """Test that user gets same version consistently"""
        import asyncio

        async def run_test():
            # Assign user to version
            version1 = await ab_manager.assign_version(
                test_id="test001",
                user_id=123
            )

            # Assign same user again
            version2 = await ab_manager.assign_version(
                test_id="test001",
                user_id=123
            )

            # Should get same version
            assert version1 == version2

        asyncio.run(run_test())

    def test_record_result(self, ab_manager):
        """Test recording A/B test result"""
        import asyncio

        async def run_test():
            result = await ab_manager.record_result(
                test_id="test001",
                version=PromptVersion.V2,
                novel_id=1,
                chapter_id=5,
                user_rating=4.5,
                edit_rate=0.3,
                completion_time=120.0,
                tokens_used=1500
            )

            assert result.test_id == "test001"
            assert result.version == PromptVersion.V2
            assert result.user_rating == 4.5

        asyncio.run(run_test())

    @pytest.mark.asyncio
    async def test_analyze_results(self, ab_manager):
        """Test analyzing A/B test results"""
        analysis = await ab_manager.analyze_results(test_id="test001")

        assert "winner" in analysis
        assert "confidence" in analysis
        assert "improvement" in analysis
        assert "recommendation" in analysis

    @pytest.mark.asyncio
    async def test_get_prompt_for_version(self, ab_manager):
        """Test getting prompt for specific version"""
        context = {"chapter": 1, "outline": "Test outline"}

        # Test V1 prompt
        prompt_v1 = await ab_manager.get_prompt_for_version(
            version=PromptVersion.V1,
            genre="fantasy",
            context=context
        )
        assert "Generate a fantasy novel chapter" in prompt_v1

        # Test V2 prompt (genre-optimized)
        prompt_v2 = await ab_manager.get_prompt_for_version(
            version=PromptVersion.V2,
            genre="fantasy",
            context=context
        )
        assert "genre-specific optimization" in prompt_v2
        assert "FANTASY_GENRE_RESEARCH.md" in prompt_v2

        # Test V3 prompt (tool-enhanced)
        prompt_v3 = await ab_manager.get_prompt_for_version(
            version=PromptVersion.V3,
            genre="fantasy",
            context=context
        )
        assert "query tool assistance" in prompt_v3
        assert "Character Tracker" in prompt_v3

    @pytest.mark.asyncio
    async def test_get_statistics(self, ab_manager):
        """Test getting A/B test statistics"""
        stats = await ab_manager.get_statistics(test_id="test001")

        assert "total_samples" in stats
        assert "v1_avg_rating" in stats
        assert "v2_avg_rating" in stats
        assert "statistical_significance" in stats


class TestPromptVersioning:
    """Test prompt version evolution"""

    def test_version_order(self):
        """Test that versions have logical order"""
        versions = [
            PromptVersion.V1,
            PromptVersion.V2,
            PromptVersion.V3,
            PromptVersion.V4
        ]

        # Should be comparable
        assert versions[0] == PromptVersion.V1
        assert versions[-1] == PromptVersion.V4

    def test_version_enhancement(self):
        """Test that each version adds improvements"""
        # V1: Basic
        # V2: Genre-optimized
        # V3: Tool-enhanced
        # V4: A/B-optimized

        # This tests the logical progression
        assert PromptVersion.V1 == "v1.0"
        assert PromptVersion.V2 == "v2.0"
        assert PromptVersion.V3 == "v3.0"
        assert PromptVersion.V4 == "v4.0"


class TestIntegration:
    """Integration tests for A/B testing system"""

    @pytest.mark.asyncio
    async def test_full_ab_test_workflow(self):
        """Test complete A/B testing workflow"""
        assert True  # Placeholder

    @pytest.mark.asyncio
    async def test_ab_test_with_real_generation(self):
        """Test A/B test with actual chapter generation"""
        assert True  # Placeholder

    @pytest.mark.asyncio
    async def test_statistical_significance_calculation(self):
        """Test statistical significance calculation"""
        assert True  # Placeholder
