"""Tests for Multi-Model Manager Service"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from unittest.mock import AsyncMock, MagicMock, Mock
from app.services.multi_model_manager import MultiModelManager
from app.models.llm_config import LLMProvider


@pytest.fixture
def db_session():
    """Create mock database session"""
    session = AsyncMock()
    return session


@pytest.fixture
def manager(db_session):
    """Create MultiModelManager instance"""
    mgr = MultiModelManager(db_session)
    # Mock the dependencies
    mgr.router = MagicMock()
    mgr.scorer = MagicMock()
    return mgr


class TestMultiModelManager:
    """Test MultiModelManager class"""

    def test_init(self, db_session):
        """Test initialization"""
        mgr = MultiModelManager(db_session)
        assert mgr.db == db_session
        assert mgr.router is not None
        assert mgr.scorer is not None
        assert mgr.providers == {}

    @pytest.mark.asyncio
    async def test_select_provider_with_user_preference(self, manager):
        """Test provider selection with user preference"""
        provider = await manager.select_provider(
            genre="fantasy",
            task_type="chapter_generation",
            user_preference="claude"
        )

        assert provider == LLMProvider.CLAUDE

    @pytest.mark.asyncio
    async def test_select_provider_by_genre(self, manager):
        """Test provider selection by genre"""
        # Mock router response (router methods are synchronous)
        manager.router.route_by_genre = Mock(return_value=LLMProvider.CLAUDE)
        manager.router.route_multi_factor = Mock(return_value=LLMProvider.CLAUDE)

        provider = await manager.select_provider(
            genre="fantasy",
            task_type="chapter_generation"
        )

        assert provider == LLMProvider.CLAUDE
        manager.router.route_by_genre.assert_called_once_with("fantasy")

    @pytest.mark.asyncio
    async def test_select_provider_invalid_user_preference(self, manager):
        """Test provider selection with invalid user preference"""
        # Mock router response (router methods are synchronous)
        manager.router.route_by_genre = Mock(return_value=LLMProvider.OPENAI)
        manager.router.route_multi_factor = Mock(return_value=LLMProvider.OPENAI)

        provider = await manager.select_provider(
            genre="fantasy",
            task_type="chapter_generation",
            user_preference="invalid_provider"
        )

        # Should fall back to router
        assert provider == LLMProvider.OPENAI

    @pytest.mark.asyncio
    async def test_hybrid_generate(self, manager):
        """Test hybrid generation with multiple models"""
        stages = ["outline", "draft", "polish"]

        # Mock select_provider
        manager.select_provider = AsyncMock(return_value=LLMProvider.CLAUDE)

        # Mock _generate_with_provider
        manager._generate_with_provider = AsyncMock(return_value="Generated content")

        result = await manager.hybrid_generate(
            genre="fantasy",
            prompt="Write a fantasy chapter",
            stages=stages
        )

        assert "full_content" in result
        assert len(result) == 4  # 3 stages + full_content
        assert result["outline"]["provider"] == "claude"

    @pytest.mark.asyncio
    async def test_ensemble_generate_weighted(self, manager):
        """Test ensemble generation with weighted voting"""
        providers = [LLMProvider.CLAUDE, LLMProvider.OPENAI]

        # Mock _generate_with_provider
        manager._generate_with_provider = AsyncMock(
            side_effect=["Content from Claude", "Content from OpenAI"]
        )

        # Mock scorer
        manager.scorer.score_all = MagicMock(
            side_effect=[
                {"overall": 0.8, "coherence": 0.7, "creativity": 0.9},
                {"overall": 0.7, "coherence": 0.8, "creativity": 0.6}
            ]
        )

        result = await manager.ensemble_generate(
            prompt="Test prompt",
            providers=providers,
            voting_strategy="weighted"
        )

        assert result["provider"] in ["claude", "openai"]
        assert "content" in result
        assert "scores" in result

    @pytest.mark.asyncio
    async def test_ensemble_generate_best(self, manager):
        """Test ensemble generation selecting best"""
        providers = [LLMProvider.CLAUDE, LLMProvider.DEEPSEEK]

        # Mock _generate_with_provider
        manager._generate_with_provider = AsyncMock(
            side_effect=["Content A", "Content B"]
        )

        # Mock scorer - Claude has higher score
        manager.scorer.score_all = MagicMock(
            side_effect=[
                {"overall": 0.9, "coherence": 0.8, "creativity": 0.9},
                {"overall": 0.7, "coherence": 0.6, "creativity": 0.8}
            ]
        )

        result = await manager.ensemble_generate(
            prompt="Test prompt",
            providers=providers,
            voting_strategy="best"
        )

        # Should select Claude (higher score)
        assert result["provider"] == "claude"
        assert result["scores"]["overall"] == 0.9

    @pytest.mark.asyncio
    async def test_ensemble_generate_all_fail(self, manager):
        """Test ensemble generation when all providers fail"""
        providers = [LLMProvider.CLAUDE, LLMProvider.OPENAI]

        # Mock all providers to fail
        manager._generate_with_provider = AsyncMock(
            side_effect=[Exception("Claude failed"), Exception("OpenAI failed")]
        )

        with pytest.raises(ValueError, match="No providers successfully generated"):
            await manager.ensemble_generate(
                prompt="Test prompt",
                providers=providers
            )

    @pytest.mark.asyncio
    async def test_ab_test_providers(self, manager):
        """Test A/B testing providers"""
        providers = [LLMProvider.CLAUDE, LLMProvider.OPENAI]

        # Mock generation
        manager._generate_with_provider = AsyncMock(
            side_effect=["Claude content here", "OpenAI content here"]
        )

        # Mock scorer
        manager.scorer.score_all = MagicMock(
            side_effect=[
                {"overall": 0.85, "coherence": 0.8, "creativity": 0.9},
                {"overall": 0.75, "coherence": 0.7, "creativity": 0.8}
            ]
        )

        import time
        start_times = [time.time() - 2.0, time.time() - 1.0]

        # Patch time.time to return consistent values
        def mock_time():
            if not hasattr(mock_time, 'call_count'):
                mock_time.call_count = 0
            mock_time.call_count += 1
            return start_times[min(mock_time.call_count - 1, len(start_times) - 1)]

        import time as time_module
        original_time = time_module.time
        time_module.time = mock_time

        try:
            result = await manager.ab_test_providers(
                prompt="Test prompt",
                providers=providers,
                metrics=["quality", "speed"]
            )

            assert "claude" in result
            assert "openai" in result
            assert result["claude"]["quality"] > 0
            assert result["claude"]["speed"] > 0
        finally:
            time_module.time = original_time

    @pytest.mark.asyncio
    async def test_optimize_selection(self, manager):
        """Test optimization based on historical data"""
        # Create mock historical tasks
        mock_tasks = []
        for i in range(10):
            task = MagicMock()
            task.selected_provider = MagicMock()
            task.selected_provider.value = "claude" if i % 3 == 0 else "openai"
            task.quality_score = 0.7 + (i * 0.02)
            task.user_edited = i % 4 == 0
            mock_tasks.append(task)

        result = await manager.optimize_selection(
            user_id=1,
            genre="fantasy",
            historical_tasks=mock_tasks
        )

        assert "genre" in result
        assert "recommendations" in result
        assert len(result["recommendations"]) <= 3

    @pytest.mark.asyncio
    async def test_optimize_selection_insufficient_data(self, manager):
        """Test optimization with insufficient historical data"""
        mock_tasks = []
        for i in range(3):
            task = MagicMock()
            task.selected_provider = MagicMock()
            task.selected_provider.value = "claude"
            task.quality_score = 0.8
            task.user_edited = False
            mock_tasks.append(task)

        result = await manager.optimize_selection(
            user_id=1,
            genre="fantasy",
            historical_tasks=mock_tasks
        )

        # Should not recommend with less than 5 data points
        assert len(result["recommendations"]) == 0

    @pytest.mark.asyncio
    async def test_get_provider_status(self, manager):
        """Test getting provider status"""
        # Mock router specialties
        manager.router.provider_specialties = {
            LLMProvider.CLAUDE: {
                "strengths": ["long_form", "creative"],
                "best_genres": ["fantasy", "sci_fi"]
            },
            LLMProvider.DEEPSEEK: {
                "strengths": ["technical", "precise"],
                "best_genres": ["technical", "hard_scifi"]
            },
            LLMProvider.OPENAI: {
                "strengths": ["versatile", "fast"],
                "best_genres": ["general", "romance"]
            }
        }

        status = await manager.get_provider_status()

        assert "claude" in status
        assert "deepseek" in status
        assert "openai" in status
        assert status["claude"]["active"] is True
        assert len(status["claude"]["strengths"]) > 0

    @pytest.mark.asyncio
    async def test_select_provider_with_requirements(self, manager):
        """Test provider selection with specific requirements"""
        from app.models.llm_config import ModelCapability

        requirements = [ModelCapability.LONG_CONTEXT, ModelCapability.WRITING]

        # Mock router (router methods are synchronous)
        manager.router.route_multi_factor = Mock(
            return_value=LLMProvider.CLAUDE
        )

        provider = await manager.select_provider(
            genre="fantasy",
            task_type="chapter_generation",
            requirements=requirements
        )

        assert provider == LLMProvider.CLAUDE
        manager.router.route_multi_factor.assert_called_once()

    @pytest.mark.asyncio
    async def test_hybrid_generate_different_stages(self, manager):
        """Test hybrid generation with different providers for each stage"""
        stages = ["outline", "content", "review"]

        # Mock different providers for different stages
        call_count = [0]
        async def mock_select_provider(*args, **kwargs):
            call_count[0] += 1
            providers = [LLMProvider.CLAUDE, LLMProvider.OPENAI, LLMProvider.DEEPSEEK]
            return providers[call_count[0] - 1]

        manager.select_provider = mock_select_provider
        manager._generate_with_provider = AsyncMock(return_value="Generated")

        result = await manager.hybrid_generate(
            genre="fantasy",
            prompt="Test prompt",
            stages=stages
        )

        assert "full_content" in result
        assert len(result) == 4  # 3 stages + full_content
        # Verify different providers were used
        assert call_count[0] == 3

    @pytest.mark.asyncio
    async def test_ab_test_with_provider_failure(self, manager):
        """Test A/B test when one provider fails"""
        providers = [LLMProvider.CLAUDE, LLMProvider.OPENAI]

        # Mock Claude to succeed, OpenAI to fail
        manager._generate_with_provider = AsyncMock(
            side_effect=["Success content", Exception("OpenAI failed")]
        )

        # Mock scorer - provide multiple return values
        manager.scorer.score_all = MagicMock(side_effect=[{"overall": 0.8}, {"overall": 0.7}])

        import time
        base_time = time.time()
        # Provide enough time values for both providers (start_time and elapsed_time for each)
        mock_time = MagicMock(side_effect=[base_time, base_time + 1.0, base_time + 1.5, base_time + 2.5])
        import time as time_module
        original_time = time_module.time
        time_module.time = mock_time

        try:
            result = await manager.ab_test_providers(
                prompt="Test prompt",
                providers=providers,
                metrics=["quality"]
            )

            assert "claude" in result
            assert "openai" in result
            assert "error" in result["openai"]
            assert result["claude"]["quality"] == 0.8
        finally:
            time_module.time = original_time

    @pytest.mark.asyncio
    async def test_optimize_selection_with_edit_rate(self, manager):
        """Test optimization considers edit rate"""
        mock_tasks = []
        for i in range(10):
            task = MagicMock()
            task.selected_provider = MagicMock()
            task.selected_provider.value = "claude"
            task.quality_score = 0.9  # High quality
            task.user_edited = i >= 7  # High edit rate for later tasks
            mock_tasks.append(task)

        result = await manager.optimize_selection(
            user_id=1,
            genre="fantasy",
            historical_tasks=mock_tasks
        )

        # High edit rate should lower optimized score
        assert any(r["optimized_score"] < 0.9 for r in result["recommendations"])

    @pytest.mark.asyncio
    async def test_get_provider_status_empty_specialties(self, manager):
        """Test provider status with no specialties defined"""
        manager.router.provider_specialties = {}

        status = await manager.get_provider_status()

        assert "claude" in status
        assert status["claude"]["strengths"] == []
        assert status["claude"]["best_genres"] == []

    @pytest.mark.asyncio
    async def test_ensemble_generate_single_provider(self, manager):
        """Test ensemble with only one provider"""
        providers = [LLMProvider.CLAUDE]

        manager._generate_with_provider = AsyncMock(return_value="Content")
        manager.scorer.score_all = MagicMock(return_value={"overall": 0.8})

        result = await manager.ensemble_generate(
            prompt="Test",
            providers=providers
        )

        assert result["provider"] == "claude"
        assert result["content"] == "Content"

    @pytest.mark.asyncio
    async def test_select_provider_fallback_to_genre(self, manager):
        """Test provider selection falls back to genre when no requirements"""
        manager.router.route_by_genre = Mock(return_value=LLMProvider.DEEPSEEK)
        manager.router.route_multi_factor = Mock(return_value=LLMProvider.DEEPSEEK)

        provider = await manager.select_provider(
            genre="technical",
            task_type="chapter_generation",
            requirements=[]
        )

        assert provider == LLMProvider.DEEPSEEK
        manager.router.route_by_genre.assert_called_once_with("technical")
