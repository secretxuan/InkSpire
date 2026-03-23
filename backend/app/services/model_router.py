"""
Model Router Service

This module provides intelligent routing to select the best LLM provider
for specific generation tasks based on genre, task type, and capabilities.
"""

from typing import Optional, List, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
import logging

from app.models.llm_config import LLMProvider, ModelCapability


logger = logging.getLogger(__name__)


class ModelRouter:
    """
    Intelligent model routing service

    Routes generation requests to the most suitable LLM provider based on:
    - Novel genre
    - Task type
    - Required capabilities
    - Performance history
    - Cost considerations
    """

    def __init__(self, db: AsyncSession):
        """
        Initialize ModelRouter

        Args:
            db: Database session
        """
        self.db = db

        # Define provider specialties based on research
        self.provider_specialties = {
            LLMProvider.CLAUDE: {
                "strengths": ["writing", "emotion", "dialogue", "creativity"],
                "best_genres": ["romance", "literary_fiction", "drama"],
                "capabilities": [
                    ModelCapability.WRITING,
                    ModelCapability.EMOTION,
                    ModelCapability.DIALOGUE,
                    ModelCapability.DESCRIPTION
                ],
                "quality_scores": {
                    "writing": 0.9,
                    "emotion": 0.95,
                    "chinese": 0.8
                }
            },
            LLMProvider.DEEPSEEK: {
                "strengths": ["reasoning", "chinese_context", "logic", "world_building"],
                "best_genres": ["fantasy", "wuxia", "xianxia", "history"],
                "capabilities": [
                    ModelCapability.LOGIC,
                    ModelCapability.CHINESE,
                    ModelCapability.WORLD_BUILDING,
                    ModelCapability.LONG_CONTEXT
                ],
                "quality_scores": {
                    "logic": 0.9,
                    "chinese": 0.95,
                    "world_building": 0.85
                }
            },
            LLMProvider.OPENAI: {
                "strengths": ["versatile", "knowledge", "logic", "creativity"],
                "best_genres": ["scifi", "thriller", "mystery", "adventure"],
                "capabilities": [
                    ModelCapability.LOGIC,
                    ModelCapability.WORLD_BUILDING,
                    ModelCapability.WRITING,
                    ModelCapability.LONG_CONTEXT
                ],
                "quality_scores": {
                    "logic": 0.9,
                    "writing": 0.8,
                    "creativity": 0.85
                }
            }
        }

    def route_by_genre(self, genre: str) -> LLMProvider:
        """
        Route based on novel genre

        Args:
            genre: Novel genre

        Returns:
            Recommended provider
        """
        genre_lower = genre.lower()

        # Genre mapping to best provider
        genre_routing = {
            "romance": LLMProvider.CLAUDE,       # 情感细腻
            "言情": LLMProvider.CLAUDE,
            "fantasy": LLMProvider.DEEPSEEK,     # 东方玄幻
            "玄幻": LLMProvider.DEEPSEEK,
            "xianxia": LLMProvider.DEEPSEEK,     # 仙侠修真
            "wuxia": LLMProvider.DEEPSEEK,       # 武侠
            "武侠": LLMProvider.DEEPSEEK,
            "scifi": LLMProvider.OPENAI,        # 科幻需要逻辑
            "科幻": LLMProvider.OPENAI,
            "thriller": LLMProvider.OPENAI,     # 惊悚需要逻辑
            "悬疑": LLMProvider.OPENAI,
            "mystery": LLMProvider.OPENAI,
            "literary_fiction": LLMProvider.CLAUDE,  # 文学性
        }

        return genre_routing.get(genre_lower, LLMProvider.DEEPSEEK)

    def route_by_task_type(self, task_type: str) -> LLMProvider:
        """
        Route based on task type

        Args:
            task_type: Type of task (outline, dialogue, description, etc.)

        Returns:
            Recommended provider
        """
        task_routing = {
            "outline": LLMProvider.DEEPSEEK,      # 大纲需要逻辑推理
            "dialogue": LLMProvider.CLAUDE,         # 对话需要情感
            "description": LLMProvider.CLAUDE,     # 描写需要文笔
            "emotion": LLMProvider.CLAUDE,         # 情感表达
            "action_scene": LLMProvider.OPENAI,    # 动作场景
            "world_building": LLMProvider.DEEPSEEK, # 世界观构建
            "character_creation": LLMProvider.CLAUDE  # 角色塑造
        }

        return task_routing.get(task_type.lower(), LLMProvider.DEEPSEEK)

    def route_by_capability(self, capability: ModelCapability) -> LLMProvider:
        """
        Route based on required capability

        Args:
            capability: Required capability

        Returns:
            Best provider for this capability
        """
        capability_routing = {
            ModelCapability.EMOTION: LLMProvider.CLAUDE,
            ModelCapability.DIALOGUE: LLMProvider.CLAUDE,
            ModelCapability.CHINESE: LLMProvider.DEEPSEEK,
            ModelCapability.LOGIC: LLMProvider.DEEPSEEK,
            ModelCapability.WORLD_BUILDING: LLMProvider.DEEPSEEK,
            ModelCapability.WRITING: LLMProvider.CLAUDE,
            ModelCapability.DESCRIPTION: LLMProvider.CLAUDE
        }

        return capability_routing.get(capability, LLMProvider.DEEPSEEK)

    def route_multi_factor(
        self,
        genre: str,
        task_type: str,
        required_capabilities: List[ModelCapability],
        cost_budget: Optional[float] = None
    ) -> LLMProvider:
        """
        Multi-factor routing decision

        Args:
            genre: Novel genre
            task_type: Task type
            required_capabilities: Required capabilities
            cost_budget: Optional cost constraint

        Returns:
            Selected provider
        """
        scores = {}

        # Score each provider
        for provider in [LLMProvider.CLAUDE, LLMProvider.DEEPSEEK, LLMProvider.OPENAI]:
            score = 0.0

            # Genre match (40% weight)
            if provider == self.route_by_genre(genre):
                score += 40

            # Task type match (30% weight)
            if provider == self.route_by_task_type(task_type):
                score += 30

            # Capability match (30% weight)
            for cap in required_capabilities:
                if cap in self.provider_specialties[provider]["capabilities"]:
                    score += 30 / len(required_capabilities)

            scores[provider] = score

        # Select highest score
        return max(scores, key=scores.get)

    def get_routing_reason(
        self,
        provider: LLMProvider,
        genre: str,
        task_type: str
    ) -> str:
        """
        Get explanation for routing decision

        Args:
            provider: Selected provider
            genre: Novel genre
            task_type: Task type

        Returns:
            Explanation string
        """
        reasons = []

        if provider == self.route_by_genre(genre):
            reasons.append(f"最适合{genre}题材")

        if provider == self.route_by_task_type(task_type):
            reasons.append(f"擅长{task_type}任务")

        # Add provider-specific reasoning
        provider_reasons = {
            LLMProvider.CLAUDE: "文笔细腻、情感表达出色",
            LLMProvider.DEEPSEEK: "逻辑推理强、中文语境理解好",
            LLMProvider.OPENAI: "综合能力强、知识库丰富"
        }

        reasons.append(provider_reasons.get(provider, ""))

        return "，".join(reasons)
