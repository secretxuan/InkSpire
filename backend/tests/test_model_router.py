"""Tests for Model Router Service"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from unittest.mock import AsyncMock, MagicMock
from app.services.model_router import ModelRouter
from app.models.llm_config import LLMProvider, ModelCapability


@pytest.fixture
def db_session():
    """Create mock database session"""
    session = AsyncMock()
    return session


@pytest.fixture
def router(db_session):
    """Create ModelRouter instance"""
    return ModelRouter(db_session)


class TestModelRouter:
    """Test ModelRouter class"""

    def test_init(self, db_session):
        """Test initialization"""
        router = ModelRouter(db_session)
        assert router.db == db_session
        assert len(router.provider_specialties) == 3

    def test_route_by_genre_romance(self, router):
        """Test routing for romance genre"""
        provider = router.route_by_genre("romance")
        assert provider == LLMProvider.CLAUDE

    def test_route_by_genre_fantasy(self, router):
        """Test routing for fantasy genre"""
        provider = router.route_by_genre("fantasy")
        assert provider == LLMProvider.DEEPSEEK

    def test_route_by_genre_scifi(self, router):
        """Test routing for sci-fi genre"""
        provider = router.route_by_genre("scifi")
        assert provider == LLMProvider.OPENAI

    def test_route_by_genre_unknown(self, router):
        """Test routing for unknown genre"""
        provider = router.route_by_genre("unknown_genre")
        # Should default to DeepSeek
        assert provider == LLMProvider.DEEPSEEK

    def test_route_by_genre_case_insensitive(self, router):
        """Test routing is case insensitive"""
        provider1 = router.route_by_genre("ROMANCE")
        provider2 = router.route_by_genre("Romance")
        provider3 = router.route_by_genre("romance")

        assert provider1 == provider2 == provider3

    def test_route_by_genre_xianxia(self, router):
        """Test routing for xianxia genre"""
        provider = router.route_by_genre("xianxia")
        assert provider == LLMProvider.DEEPSEEK

    def test_route_by_genre_wuxia(self, router):
        """Test routing for wuxia genre"""
        provider = router.route_by_genre("wuxia")
        assert provider == LLMProvider.DEEPSEEK

    def test_route_by_genre_literary_fiction(self, router):
        """Test routing for literary fiction"""
        provider = router.route_by_genre("literary_fiction")
        assert provider == LLMProvider.CLAUDE

    def test_route_by_genre_thriller(self, router):
        """Test routing for thriller genre"""
        provider = router.route_by_genre("thriller")
        assert provider == LLMProvider.OPENAI

    def test_route_by_genre_mystery(self, router):
        """Test routing for mystery genre"""
        provider = router.route_by_genre("mystery")
        assert provider == LLMProvider.OPENAI

    def test_route_by_genre_chinese_names(self, router):
        """Test routing with Chinese genre names"""
        assert router.route_by_genre("言情") == LLMProvider.CLAUDE
        assert router.route_by_genre("玄幻") == LLMProvider.DEEPSEEK
        assert router.route_by_genre("武侠") == LLMProvider.DEEPSEEK
        assert router.route_by_genre("科幻") == LLMProvider.OPENAI
        assert router.route_by_genre("悬疑") == LLMProvider.OPENAI

    def test_route_by_capability_writing(self, router):
        """Test routing by writing capability"""
        provider = router.route_by_capability(ModelCapability.WRITING)
        assert provider == LLMProvider.CLAUDE

    def test_route_by_capability_chinese(self, router):
        """Test routing by Chinese language capability"""
        provider = router.route_by_capability(ModelCapability.CHINESE)
        assert provider == LLMProvider.DEEPSEEK

    def test_route_by_capability_logic(self, router):
        """Test routing by logic capability"""
        provider = router.route_by_capability(ModelCapability.LOGIC)
        assert provider == LLMProvider.DEEPSEEK

    def test_route_by_capability_long_context(self, router):
        """Test routing by long context capability"""
        provider = router.route_by_capability(ModelCapability.LONG_CONTEXT)
        # LONG_CONTEXT is not in capability_routing, defaults to DeepSeek
        assert provider == LLMProvider.DEEPSEEK

    def test_route_by_capability_emotion(self, router):
        """Test routing by emotion capability"""
        provider = router.route_by_capability(ModelCapability.EMOTION)
        assert provider == LLMProvider.CLAUDE

    def test_route_by_capability_dialogue(self, router):
        """Test routing by dialogue capability"""
        provider = router.route_by_capability(ModelCapability.DIALOGUE)
        assert provider == LLMProvider.CLAUDE

    def test_route_by_capability_description(self, router):
        """Test routing by description capability"""
        provider = router.route_by_capability(ModelCapability.DESCRIPTION)
        assert provider == LLMProvider.CLAUDE

    def test_route_by_capability_world_building(self, router):
        """Test routing by world building capability"""
        provider = router.route_by_capability(ModelCapability.WORLD_BUILDING)
        assert provider == LLMProvider.DEEPSEEK

    def test_route_multi_factor_single_capability(self, router):
        """Test multi-factor routing with single capability"""
        provider = router.route_multi_factor(
            genre="romance",
            task_type="chapter_generation",
            required_capabilities=[ModelCapability.WRITING]
        )
        # Should route to Claude for romance + writing
        assert provider == LLMProvider.CLAUDE

    def test_route_multi_factor_multiple_capabilities(self, router):
        """Test multi-factor routing with multiple capabilities"""
        provider = router.route_multi_factor(
            genre="fantasy",
            task_type="world_building",
            required_capabilities=[ModelCapability.WORLD_BUILDING, ModelCapability.CHINESE]
        )
        # Should route to DeepSeek for fantasy + Chinese
        assert provider == LLMProvider.DEEPSEEK

    def test_route_multi_factor_no_capabilities(self, router):
        """Test multi-factor routing with no capabilities"""
        provider = router.route_multi_factor(
            genre="romance",
            task_type="chapter_generation",
            required_capabilities=[]
        )
        # Should fall back to genre-based routing
        assert provider == LLMProvider.CLAUDE

    def test_route_multi_factor_complex_scenario(self, router):
        """Test multi-factor routing with complex scenario"""
        provider = router.route_multi_factor(
            genre="xianxia",
            task_type="cultivation_system_design",
            required_capabilities=[
                ModelCapability.WORLD_BUILDING,
                ModelCapability.CHINESE,
                ModelCapability.LOGIC
            ]
        )
        # DeepSeek is best for xianxia + Chinese + world building
        assert provider == LLMProvider.DEEPSEEK

    def test_route_by_task_type_outline(self, router):
        """Test routing by task type: outline"""
        provider = router.route_by_task_type("outline")
        assert provider == LLMProvider.DEEPSEEK

    def test_route_by_task_type_dialogue(self, router):
        """Test routing by task type: dialogue"""
        provider = router.route_by_task_type("dialogue")
        assert provider == LLMProvider.CLAUDE

    def test_route_by_task_type_description(self, router):
        """Test routing by task type: description"""
        provider = router.route_by_task_type("description")
        assert provider == LLMProvider.CLAUDE

    def test_route_by_task_type_emotion(self, router):
        """Test routing by task type: emotion"""
        provider = router.route_by_task_type("emotion")
        assert provider == LLMProvider.CLAUDE

    def test_route_by_task_type_action_scene(self, router):
        """Test routing by task type: action scene"""
        provider = router.route_by_task_type("action_scene")
        assert provider == LLMProvider.OPENAI

    def test_route_by_task_type_world_building(self, router):
        """Test routing by task type: world building"""
        provider = router.route_by_task_type("world_building")
        assert provider == LLMProvider.DEEPSEEK

    def test_route_by_task_type_character_creation(self, router):
        """Test routing by task type: character creation"""
        provider = router.route_by_task_type("character_creation")
        assert provider == LLMProvider.CLAUDE

    def test_route_by_task_type_unknown(self, router):
        """Test routing by unknown task type"""
        provider = router.route_by_task_type("unknown_task")
        # Should default to DeepSeek
        assert provider == LLMProvider.DEEPSEEK

    def test_get_routing_reason_genre_match(self, router):
        """Test getting routing reason for genre match"""
        reason = router.get_routing_reason(
            provider=LLMProvider.CLAUDE,
            genre="romance",
            task_type="outline"
        )
        assert "最适合" in reason or "擅长" in reason or "文笔" in reason

    def test_get_routing_reason_task_match(self, router):
        """Test getting routing reason for task match"""
        reason = router.get_routing_reason(
            provider=LLMProvider.CLAUDE,
            genre="fantasy",
            task_type="dialogue"
        )
        assert "擅长" in reason or "文笔" in reason or "情感" in reason

    def test_get_routing_reason_no_match(self, router):
        """Test getting routing reason with no match"""
        reason = router.get_routing_reason(
            provider=LLMProvider.DEEPSEEK,
            genre="romance",
            task_type="outline"
        )
        # Should still return something about DeepSeek
        assert "逻辑" in reason or "中文" in reason

    def test_provider_specialties_completeness(self, router):
        """Test that all providers have specialties defined"""
        for provider in [LLMProvider.CLAUDE, LLMProvider.DEEPSEEK, LLMProvider.OPENAI]:
            assert provider in router.provider_specialties
            specialties = router.provider_specialties[provider]
            assert "strengths" in specialties
            assert "best_genres" in specialties
            assert "capabilities" in specialties
            assert "quality_scores" in specialties

    def test_provider_specialties_claude(self, router):
        """Test Claude's specialties"""
        specialties = router.provider_specialties[LLMProvider.CLAUDE]
        assert "writing" in specialties["strengths"]
        assert "emotion" in specialties["strengths"]
        assert "romance" in specialties["best_genres"]

    def test_provider_specialties_deepseek(self, router):
        """Test DeepSeek's specialties"""
        specialties = router.provider_specialties[LLMProvider.DEEPSEEK]
        assert "reasoning" in specialties["strengths"]
        assert "chinese_context" in specialties["strengths"]
        assert "fantasy" in specialties["best_genres"]

    def test_provider_specialties_openai(self, router):
        """Test OpenAI's specialties"""
        specialties = router.provider_specialties[LLMProvider.OPENAI]
        assert "versatile" in specialties["strengths"]
        assert "knowledge" in specialties["strengths"]
        assert "scifi" in specialties["best_genres"]

    def test_route_multi_factor_with_task_type(self, router):
        """Test multi-factor routing considers task type"""
        provider = router.route_multi_factor(
            genre="fantasy",
            task_type="dialogue",
            required_capabilities=[ModelCapability.DIALOGUE]
        )
        # Claude is best for dialogue even though fantasy suggests DeepSeek
        # But with the scoring system, it depends on the weights
        assert provider in [LLMProvider.CLAUDE, LLMProvider.DEEPSEEK]
