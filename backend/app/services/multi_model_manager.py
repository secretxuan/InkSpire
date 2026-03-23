"""
Multi-Model Manager Service

This module orchestrates multiple LLM providers for optimal generation:
- Intelligent routing
- Hybrid generation
- Ensemble methods
- A/B testing
"""

from typing import Optional, List, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
import logging
import time

from app.models.llm_config import LLMProvider, ModelCapability, ProviderConfig, LLMGenerationTask
from app.services.model_router import ModelRouter
from app.services.quality_scorer import QualityScorer


logger = logging.getLogger(__name__)


class MultiModelManager:
    """
    Multi-model collaboration manager

    Orchestrates multiple LLM providers:
    - Intelligent routing based on task requirements
    - Hybrid generation using multiple models
    - Ensemble methods for quality improvement
    - A/B testing for optimization
    """

    def __init__(self, db: AsyncSession):
        """
        Initialize MultiModelManager

        Args:
            db: Database session
        """
        self.db = db
        self.router = ModelRouter(db)
        self.scorer = QualityScorer()

        # Provider clients (would be actual LLM service instances)
        self.providers = {}

    async def select_provider(
        self,
        genre: str,
        task_type: str,
        requirements: Optional[List[ModelCapability]] = None,
        user_preference: Optional[str] = None
    ) -> LLMProvider:
        """
        Select best provider for a generation task

        Args:
            genre: Novel genre
            task_type: Type of task
            requirements: Required capabilities
            user_preference: User's preferred provider (optional)

        Returns:
            Selected provider
        """
        # Use user preference if specified
        if user_preference:
            try:
                return LLMProvider(user_preference.lower())
            except ValueError:
                pass  # Invalid provider, ignore

        # Use intelligent routing
        requirements = requirements or []

        if requirements:
            return self.router.route_multi_factor(
                genre=genre,
                task_type=task_type,
                required_capabilities=requirements
            )
        else:
            # Simple routing by genre
            return self.router.route_by_genre(genre)

    async def hybrid_generate(
        self,
        genre: str,
        prompt: str,
        stages: List[str],
        user_id: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Generate content using multiple models for different stages

        Args:
            genre: Novel genre
            prompt: Generation prompt
            stages: List of generation stages
            user_id: Optional user ID

        Returns:
            Generated content from hybrid approach
        """
        results = {}
        full_content = []

        for stage in stages:
            # Select best provider for this stage
            provider = await self.select_provider(
                genre=genre,
                task_type=stage
            )

            # Generate with selected provider
            stage_content = await self._generate_with_provider(
                provider=provider,
                prompt=f"{prompt}\n\n当前阶段：{stage}",
                stage=stage
            )

            results[stage] = {
                "provider": provider.value,
                "content": stage_content
            }

            full_content.append(stage_content)

        results["full_content"] = "\n".join(full_content)

        return results

    async def ensemble_generate(
        self,
        prompt: str,
        providers: List[LLMProvider],
        voting_strategy: str = "weighted",
        user_id: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Generate using ensemble of multiple providers

        Args:
            prompt: Generation prompt
            providers: List of providers to use
            voting_strategy: How to combine results
            user_id: Optional user ID

        Returns:
            Ensemble-generated content
        """
        generations = []

        # Generate with each provider
        for provider in providers:
            try:
                content = await self._generate_with_provider(
                    provider=provider,
                    prompt=prompt
                )
                generations.append({
                    "provider": provider.value,
                    "content": content
                })
            except Exception as e:
                logger.error(f"Error generating with {provider.value}: {e}")

        if not generations:
            raise ValueError("No providers successfully generated content")

        # Score each generation
        scored_generations = []
        for gen in generations:
            scores = self.scorer.score_all(gen["content"])
            scored_generations.append({
                **gen,
                "scores": scores
            })

        # Select best based on strategy
        if voting_strategy == "weighted":
            # Weight by quality scores
            total_score = sum(g["scores"]["overall"] for g in scored_generations)
            if total_score > 0:
                # Weighted selection
                import random
                weights = [g["scores"]["overall"] / total_score for g in scored_generations]
                selected = random.choices(scored_generations, weights=weights)[0]
                return selected
        elif voting_strategy == "best":
            # Return highest scored
            best = max(scored_generations, key=lambda x: x["scores"]["overall"])
            return best
        else:
            # Return first
            return scored_generations[0]

    async def ab_test_providers(
        self,
        prompt: str,
        providers: List[LLMProvider],
        metrics: List[str] = ["quality", "speed"],
        user_id: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        A/B test different providers for the same task

        Args:
            prompt: Test prompt
            providers: Providers to test
            metrics: Metrics to measure
            user_id: Optional user ID

        Returns:
            A/B test results
        """
        results = {}

        for provider in providers:
            start_time = time.time()

            try:
                content = await self._generate_with_provider(
                    provider=provider,
                    prompt=prompt
                )

                elapsed_time = time.time() - start_time

                # Score quality
                scores = self.scorer.score_all(content)

                results[provider.value] = {
                    "quality": scores["overall"],
                    "speed": elapsed_time,
                    "length": len(content),
                    "scores": scores
                }
            except Exception as e:
                logger.error(f"Error testing {provider.value}: {e}")
                results[provider.value] = {
                    "error": str(e)
                }

        return results

    async def optimize_selection(
        self,
        user_id: int,
        genre: str,
        historical_tasks: List[LLMGenerationTask]
    ) -> Dict[str, Any]:
        """
        Analyze historical performance to optimize provider selection

        Args:
            user_id: The user ID
            genre: Novel genre
            historical_tasks: List of past generation tasks

        Returns:
            Optimization recommendations
        """
        # Analyze which provider performed best
        provider_stats = {}

        for task in historical_tasks:
            provider = task.selected_provider.value
            if provider not in provider_stats:
                provider_stats[provider] = {
                    "total": 0,
                    "quality_sum": 0.0,
                    "user_edited_count": 0
                }

            stats = provider_stats[provider]
            stats["total"] += 1

            if task.quality_score:
                stats["quality_sum"] += task.quality_score

            if task.user_edited:
                stats["user_edited_count"] += 1

        # Calculate averages
        recommendations = []
        for provider, stats in provider_stats.items():
            if stats["total"] >= 5:  # Only recommend if sufficient data
                avg_quality = stats["quality_sum"] / stats["total"]
                edit_rate = stats["user_edited_count"] / stats["total"]

                score = avg_quality * (1 - edit_rate)  # Quality adjusted by edit rate

                recommendations.append({
                    "provider": provider,
                    "avg_quality": avg_quality,
                    "edit_rate": edit_rate,
                    "optimized_score": score,
                    "sample_size": stats["total"]
                })

        # Sort by optimized score
        recommendations.sort(key=lambda x: x["optimized_score"], reverse=True)

        return {
            "genre": genre,
            "recommendations": recommendations[:3],  # Top 3
            "analysis_date": time.time()
        }

    async def _generate_with_provider(
        self,
        provider: LLMProvider,
        prompt: str,
        **kwargs
    ) -> str:
        """
        Generate content with a specific provider

        Args:
            provider: LLM provider to use
            prompt: Generation prompt

        Returns:
            Generated content
        """
        # This would call the actual LLM service
        # For now, return mock content
        logger.info(f"Generating with {provider.value}")

        # Simulate generation
        return f"[Generated by {provider.value}] {prompt[:100]}..."

    async def get_provider_status(self) -> Dict[str, Any]:
        """
        Get status of all configured providers

        Returns:
            Provider status information
        """
        providers = [LLMProvider.CLAUDE, LLMProvider.DEEPSEEK, LLMProvider.OPENAI]

        status = {}
        for provider in providers:
            specialties = self.router.provider_specialties.get(provider, {})
            status[provider.value] = {
                "active": True,  # Would check actual status
                "strengths": specialties.get("strengths", []),
                "best_genres": specialties.get("best_genres", [])
            }

        return status
