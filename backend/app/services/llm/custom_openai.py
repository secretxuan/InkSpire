"""
Custom OpenAI-Compatible LLM Implementation

This implementation allows users to use any OpenAI-compatible API
by providing custom base_url, api_key, and model_name.
"""
import asyncio
from typing import AsyncGenerator, Optional
from openai import AsyncOpenAI

from app.services.llm.base import BaseLLM, GenerationConfig, LLMResponse


class CustomOpenAILLM(BaseLLM):
    """Custom OpenAI-Compatible LLM implementation"""

    DEFAULT_MODEL = "gpt-4o"

    MODEL_TOKEN_LIMITS = {
        "gpt-4o": 128000,
        "gpt-4o-mini": 128000,
        "gpt-4-turbo": 128000,
        "gpt-3.5-turbo": 16385,
        "deepseek-chat": 128000,
        "deepseek-coder": 128000,
        "qwen-plus": 128000,
        "qwen-turbo": 128000,
    }

    def __init__(
        self,
        api_key: str,
        base_url: Optional[str] = None,
        model_name: Optional[str] = None
    ):
        """
        Initialize custom OpenAI-compatible LLM

        Args:
            api_key: API key for the service
            base_url: Custom base URL (e.g., "https://api.deepseek.com/v1")
            model_name: Model name to use
        """
        super().__init__(api_key)

        # Use custom base_url if provided, otherwise use default OpenAI
        client_kwargs = {"api_key": api_key}
        if base_url:
            client_kwargs["base_url"] = base_url

        self.client = AsyncOpenAI(**client_kwargs)
        self.model_name = model_name or self.DEFAULT_MODEL
        self.base_url = base_url

    async def generate(
        self,
        prompt: str,
        config: Optional[GenerationConfig] = None,
        system_prompt: Optional[str] = None
    ) -> LLMResponse:
        """Generate text using custom OpenAI-compatible API"""
        if config is None:
            config = GenerationConfig(model=self.model_name)
        else:
            # Override model if not specified in config
            if not config.model or config.model == self.DEFAULT_MODEL:
                config.model = self.model_name

        # Build messages
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})

        try:
            # Make API call
            response = await self.client.chat.completions.create(
                model=config.model,
                messages=messages,
                max_tokens=config.max_tokens,
                temperature=config.temperature,
                top_p=config.top_p,
            )

            # Extract response content
            content = response.choices[0].message.content or ""
            tokens_used = response.usage.total_tokens if response.usage else 0

            return LLMResponse(
                content=content,
                tokens_used=tokens_used,
                model=config.model,
            )

        except Exception as e:
            raise Exception(f"Custom LLM API error: {str(e)}")

    async def stream_generate(
        self,
        prompt: str,
        config: Optional[GenerationConfig] = None,
        system_prompt: Optional[str] = None
    ) -> AsyncGenerator[str, None]:
        """Stream text generation using custom OpenAI-compatible API"""
        if config is None:
            config = GenerationConfig(model=self.model_name)
        else:
            if not config.model or config.model == self.DEFAULT_MODEL:
                config.model = self.model_name

        # Build messages
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})

        try:
            # Make streaming API call
            stream = await self.client.chat.completions.create(
                model=config.model,
                messages=messages,
                max_tokens=config.max_tokens,
                temperature=config.temperature,
                top_p=config.top_p,
                stream=True,
            )

            # Yield chunks as they arrive
            async for chunk in stream:
                if chunk.choices and chunk.choices[0].delta.content:
                    yield chunk.choices[0].delta.content

        except Exception as e:
            raise Exception(f"Custom LLM streaming error: {str(e)}")
