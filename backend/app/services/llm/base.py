from abc import ABC, abstractmethod
from typing import AsyncGenerator, Optional, Dict, Any
from pydantic import BaseModel


class GenerationConfig(BaseModel):
    """Configuration for LLM generation"""
    model: str
    temperature: float = 0.7
    max_tokens: int = 4096
    top_p: float = 0.9
    top_k: Optional[int] = None
    stop_sequences: Optional[list[str]] = None
    stream: bool = False


class LLMResponse(BaseModel):
    """Response from LLM generation"""
    content: str
    model: str
    tokens_used: int = 0
    finish_reason: Optional[str] = None
    metadata: Dict[str, Any] = {}


class BaseLLM(ABC):
    """Abstract base class for LLM providers"""

    def __init__(self, api_key: str):
        self.api_key = api_key

    @abstractmethod
    async def generate(
        self,
        prompt: str,
        config: Optional[GenerationConfig] = None,
        system_prompt: Optional[str] = None
    ) -> LLMResponse:
        """
        Generate text from the LLM (non-streaming)

        Args:
            prompt: The user prompt
            config: Generation configuration
            system_prompt: Optional system prompt

        Returns:
            LLMResponse with generated content and metadata
        """
        pass

    @abstractmethod
    async def stream_generate(
        self,
        prompt: str,
        config: Optional[GenerationConfig] = None,
        system_prompt: Optional[str] = None
    ) -> AsyncGenerator[str, None]:
        """
        Generate text from the LLM (streaming)

        Args:
            prompt: The user prompt
            config: Generation configuration
            system_prompt: Optional system prompt

        Yields:
            Text chunks as they are generated
        """
        pass

    @abstractmethod
    def count_tokens(self, text: str) -> int:
        """
        Count the number of tokens in text

        Args:
            text: The text to count tokens for

        Returns:
            Number of tokens
        """
        pass

    @property
    @abstractmethod
    def provider_name(self) -> str:
        """Return the provider name (e.g., 'claude', 'openai')"""
        pass
