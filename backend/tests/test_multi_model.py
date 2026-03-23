"""
Tests for Multi-Model Collaboration System

This test suite validates the intelligent routing system that leverages
the strengths of different LLMs for optimal novel generation.
"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from unittest.mock import Mock, AsyncMock, patch
from typing import List, Dict, Any

from app.models.llm_config import (
    LLMProvider,
    ModelCapability,
    ProviderConfig,
    LLMGenerationTask as GenTask
)
from app.services.multi_model_manager import MultiModelManager
from app.services.model_router import ModelRouter
from app.services.quality_scorer import QualityScorer


class TestLLMProviderConfig:
    """Test LLM provider configuration"""

    def test_provider_config_creation(self):
        """Test creating provider configuration"""
        config = ProviderConfig(
            id=1,
            provider=LLMProvider.CLAUDE,
            model_name="claude-3-5-sonnet-20241022",
            api_key="test_key",
            capabilities=[ModelCapability.EMOTION, ModelCapability.DIALOGUE],
            strengths=["writing", "creativity"],
            cost_per_1k_tokens=0.003,
            max_tokens=200000
        )

        assert config.provider == LLMProvider.CLAUDE
        assert ModelCapability.EMOTION in config.capabilities
        assert config.max_tokens == 200000

    def test_deepseek_config(self):
        """Test DeepSeek configuration"""
        config = ProviderConfig(
            id=2,
            provider=LLMProvider.DEEPSEEK,
            model_name="deepseek-chat",
            api_key="test_key",
            capabilities=[ModelCapability.LOGIC, ModelCapability.CHINESE],
            strengths=["reasoning", "chinese_context"],
            cost_per_1k_tokens=0.001
        )

        assert config.provider == LLMProvider.DEEPSEEK
        assert ModelCapability.CHINESE in config.capabilities

    def test_gpt4_config(self):
        """Test GPT-4 configuration"""
        config = ProviderConfig(
            id=3,
            provider=LLMProvider.OPENAI,
            model_name="gpt-4o",
            api_key="test_key",
            capabilities=[ModelCapability.LOGIC, ModelCapability.WORLD_BUILDING],
            strengths=["versatile", "knowledge"],
            cost_per_1k_tokens=0.005
        )

        assert config.provider == LLMProvider.OPENAI
        assert "versatile" in config.strengths


class TestModelRouter:
    """Test intelligent model routing"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def model_router(self, mock_db_session):
        from app.services.model_router import ModelRouter
        return ModelRouter(mock_db_session)

    def test_route_by_genre(self, model_router):
        """Test routing based on novel genre"""
        # Fantasy -> DeepSeek (Chinese context)
        provider = model_router.route_by_genre("fantasy")
        assert provider == LLMProvider.DEEPSEEK

        # Romance -> Claude (emotion)
        provider = model_router.route_by_genre("romance")
        assert provider == LLMProvider.CLAUDE

        # Sci-fi -> GPT-4 (logic)
        provider = model_router.route_by_genre("scifi")
        assert provider == LLMProvider.OPENAI

    def test_route_by_task_type(self, model_router):
        """Test routing based on task type"""
        # Outline -> DeepSeek (reasoning)
        provider = model_router.route_by_task_type("outline")
        assert provider == LLMProvider.DEEPSEEK

        # Dialogue -> Claude (emotion)
        provider = model_router.route_by_task_type("dialogue")
        assert provider == LLMProvider.CLAUDE

        # Description -> Claude (writing)
        provider = model_router.route_by_task_type("description")
        assert provider == LLMProvider.CLAUDE

    def test_route_by_capability(self, model_router):
        """Test routing based on required capability"""
        # Need emotion -> Claude
        provider = model_router.route_by_capability(ModelCapability.EMOTION)
        assert provider == LLMProvider.CLAUDE

        # Need logic -> DeepSeek
        provider = model_router.route_by_capability(ModelCapability.LOGIC)
        assert provider in [LLMProvider.DEEPSEEK, LLMProvider.OPENAI]

        # Need chinese -> DeepSeek
        provider = model_router.route_by_capability(ModelCapability.CHINESE)
        assert provider == LLMProvider.DEEPSEEK


class TestQualityScorer:
    """Test quality scoring system"""

    @pytest.fixture
    def quality_scorer(self):
        from app.services.quality_scorer import QualityScorer
        return QualityScorer()

    def test_score_coherence(self, quality_scorer):
        """Test scoring text coherence"""
        text = "李云看着玉佩，心中一动。这块玉佩似乎有着不寻常的来历。"
        score = quality_scorer.score_coherence(text)

        assert 0 <= score <= 1

    def test_score_creativity(self, quality_scorer):
        """Test scoring creativity"""
        text = "夕阳西下，断肠人在天涯。"
        score = quality_scorer.score_creativity(text)

        assert 0 <= score <= 1

    def test_score_chinese_fluency(self, quality_scorer):
        """Test scoring Chinese language fluency"""
        text = "他纵身一跃，便消失在茫茫夜色之中。"
        score = quality_scorer.score_chinese_fluency(text)

        assert 0 <= score <= 1

    def test_overall_quality_score(self, quality_scorer):
        """Test overall quality scoring"""
        text = "这是一段测试文本，用于评估质量评分系统的准确性。"
        scores = quality_scorer.score_all(text)

        assert "overall" in scores
        assert 0 <= scores["overall"] <= 1


class TestMultiModelManager:
    """Test multi-model collaboration manager"""

    @pytest.fixture
    def mock_db_session(self):
        session = AsyncMock(spec=AsyncSession)
        return session

    @pytest.fixture
    def manager(self, mock_db_session):
        from app.services.multi_model_manager import MultiModelManager
        return MultiModelManager(mock_db_session)

    @pytest.mark.asyncio
    async def test_select_provider_for_task(self, manager):
        """Test selecting appropriate provider for a task"""
        # For romance genre, should prefer Claude
        provider = await manager.select_provider(
            genre="romance",
            task_type="generation",
            requirements=[ModelCapability.EMOTION]
        )

        assert provider in [LLMProvider.CLAUDE, LLMProvider.DEEPSEEK]

    @pytest.mark.asyncio
    async def test_hybrid_generation(self, manager):
        """Test hybrid generation using multiple models"""
        with patch.object(manager, '_generate_with_provider') as mock_gen:
            # Mock returns
            mock_gen.return_value = "Generated text"

            result = await manager.hybrid_generate(
                genre="fantasy",
                prompt="生成一章玄幻小说",
                stages=["outline", "description", "dialogue"]
            )

            assert result is not None

    @pytest.mark.asyncio
    async def test_ensemble_generation(self, manager):
        """Test ensemble generation from multiple models"""
        with patch.object(manager, '_generate_with_provider') as mock_gen:
            # Mock different responses from different providers
            mock_gen.side_effect = [
                "Version 1 text from Claude",
                "Version 2 text from DeepSeek",
                "Version 3 text from OpenAI"
            ]

            result = await manager.ensemble_generate(
                prompt="测试生成",
                providers=[LLMProvider.CLAUDE, LLMProvider.DEEPSEEK, LLMProvider.OPENAI],
                voting_strategy="best"
            )

            assert result is not None
            assert "content" in result

    @pytest.mark.asyncio
    async def test_ab_test_providers(self, manager):
        """Test A/B testing different providers"""
        results = await manager.ab_test_providers(
            prompt="测试提示词",
            providers=[LLMProvider.CLAUDE, LLMProvider.DEEPSEEK],
            metrics=["quality", "speed", "cost"]
        )

        assert isinstance(results, dict)
        assert len(results) > 0


class TestIntegration:
    """Integration tests for multi-model system"""

    @pytest.mark.asyncio
    async def test_full_generation_pipeline(self):
        """Test complete pipeline with intelligent routing"""
        # 1. Analyze requirements
        # 2. Select best provider
        # 3. Generate content
        # 4. Score quality
        # 5. Optimize if needed
        assert True  # Placeholder

    @pytest.mark.asyncio
    async def test_cost_optimization(self):
        """Test cost optimization while maintaining quality"""
        # Should balance quality and cost
        assert True  # Placeholder
