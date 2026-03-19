import asyncio
from typing import AsyncGenerator, Optional
from openai import AsyncOpenAI

from app.services.llm.base import BaseLLM, GenerationConfig, LLMResponse


class OpenAILLM(BaseLLM):
    """OpenAI GPT LLM implementation"""

    # Default models
    DEFAULT_MODEL = "gpt-4o"

    # Model token limits
    MODEL_TOKEN_LIMITS = {
        "gpt-4o": 128000,
        "gpt-4o-mini": 128000,
        "gpt-4-turbo": 128000,
        "gpt-4": 8192,
        "gpt-3.5-turbo": 16385,
    }

    def __init__(self, api_key: str):
        super().__init__(api_key)
        self.client = AsyncOpenAI(api_key=api_key)

    async def generate(
        self,
        prompt: str,
        config: Optional[GenerationConfig] = None,
        system_prompt: Optional[str] = None
    ) -> LLMResponse:
        """Generate text using OpenAI API"""
        if config is None:
            config = GenerationConfig(model=self.DEFAULT_MODEL)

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
                stop=config.stop_sequences,
            )

            # Extract response data
            content = response.choices[0].message.content
            tokens_used = response.usage.total_tokens

            return LLMResponse(
                content=content,
                model=response.model,
                tokens_used=tokens_used,
                finish_reason=response.choices[0].finish_reason,
                metadata={
                    "prompt_tokens": response.usage.prompt_tokens,
                    "completion_tokens": response.usage.completion_tokens,
                }
            )

        except Exception as e:
            raise Exception(f"Error generating with OpenAI: {str(e)}")

    async def stream_generate(
        self,
        prompt: str,
        config: Optional[GenerationConfig] = None,
        system_prompt: Optional[str] = None
    ) -> AsyncGenerator[str, None]:
        """Generate streaming text using OpenAI API"""
        if config is None:
            config = GenerationConfig(model=self.DEFAULT_MODEL)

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
                stop=config.stop_sequences,
                stream=True,
            )

            async for chunk in stream:
                if chunk.choices and chunk.choices[0].delta.content:
                    yield chunk.choices[0].delta.content

        except Exception as e:
            raise Exception(f"Error streaming with OpenAI: {str(e)}")

    def count_tokens(self, text: str) -> int:
        """
        Count tokens using OpenAI's tokenizer
        Approximation: ~4 characters per token for English text
        For production, use tiktoken library
        """
        # Rough approximation: GPT models use ~4 chars per token on average
        return len(text) // 4

    @property
    def provider_name(self) -> str:
        return "openai"

    def get_max_tokens(self, model: str) -> int:
        """Get the maximum tokens for a model"""
        return self.MODEL_TOKEN_LIMITS.get(model, 4096)
