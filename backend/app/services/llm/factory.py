from typing import Optional
import os

from app.services.llm.base import BaseLLM
from app.services.llm.claude import ClaudeLLM
from app.services.llm.openai import OpenAILLM
from app.services.llm.nvidia import NvidiaLLM
from app.services.llm.mock import MockLLM
from app.services.llm.custom_openai import CustomOpenAILLM


class LLMFactory:
    """Factory for creating LLM instances"""

    _instances: dict[str, BaseLLM] = {}

    @classmethod
    def create_llm(
        cls,
        provider: str,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        model_name: Optional[str] = None
    ) -> BaseLLM:
        """
        Create an LLM instance for the specified provider

        Args:
            provider: The LLM provider ('claude', 'openai', 'nvidia', 'custom')
            api_key: Optional API key (if not provided, will use environment variable)
            base_url: Optional custom base URL for OpenAI-compatible APIs
            model_name: Optional model name

        Returns:
            BaseLLM instance

        Raises:
            ValueError: If provider is not supported
        """
        provider = provider.lower()

        # Don't cache custom instances since they vary per user
        cache_key = f"{provider}_{base_url}_{model_name}"
        if provider != "custom" and cache_key in cls._instances:
            return cls._instances[cache_key]

        # Get API key from parameter or environment
        if api_key is None:
            if provider == "claude":
                api_key = os.getenv("ANTHROPIC_API_KEY")
            elif provider == "openai":
                api_key = os.getenv("OPENAI_API_KEY")
            elif provider == "nvidia":
                api_key = os.getenv("NVIDIA_API_KEY")
            elif provider == "mock":
                # Mock doesn't need an API key
                api_key = "mock"
            else:
                raise ValueError(f"Unsupported LLM provider: {provider}")

        if not api_key and provider != "mock":
            raise ValueError(f"API key not provided for {provider}")

        # Create instance based on provider
        if provider == "claude":
            instance = ClaudeLLM(api_key=api_key)
        elif provider == "openai":
            instance = OpenAILLM(api_key=api_key)
        elif provider == "nvidia":
            instance = NvidiaLLM(api_key=api_key)
        elif provider == "mock":
            instance = MockLLM(api_key=api_key)
        elif provider == "custom":
            # Custom OpenAI-compatible implementation
            instance = CustomOpenAILLM(
                api_key=api_key,
                base_url=base_url,
                model_name=model_name
            )
        else:
            raise ValueError(f"Unsupported LLM provider: {provider}")

        # Cache instance (except custom ones)
        if provider != "custom":
            cls._instances[cache_key] = instance
        return instance

    @classmethod
    def get_available_providers(cls) -> list[str]:
        """Get list of available LLM providers"""
        return ["claude", "openai", "nvidia", "mock"]

    @classmethod
    def clear_cache(cls):
        """Clear cached instances"""
        cls._instances.clear()


def get_llm(provider: Optional[str] = None, model: Optional[str] = None) -> BaseLLM:
    """
    Convenience function to get an LLM instance

    Args:
        provider: The LLM provider (default: from env or 'nvidia')
        model: Optional model name

    Returns:
        BaseLLM instance
    """
    if provider is None:
        provider = os.getenv("DEFAULT_LLM_PROVIDER", "nvidia")
    return LLMFactory.create_llm(provider)
