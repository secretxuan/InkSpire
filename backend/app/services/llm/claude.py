import asyncio
from typing import AsyncGenerator, Optional
import anthropic
from anthropic import AsyncAnthropic

from app.services.llm.base import BaseLLM, GenerationConfig, LLMResponse


class ClaudeLLM(BaseLLM):
    """Claude (Anthropic) LLM implementation"""

    # Default models
    DEFAULT_MODEL = "claude-3-5-sonnet-20241022"

    # Model token limits
    MODEL_TOKEN_LIMITS = {
        "claude-3-5-sonnet-20241022": 200000,
        "claude-3-5-haiku-20241022": 200000,
        "claude-3-opus-20240229": 200000,
        "claude-3-sonnet-20240229": 200000,
        "claude-3-haiku-20240307": 200000,
    }

    def __init__(self, api_key: str):
        super().__init__(api_key)
        self.client = AsyncAnthropic(api_key=api_key)

    async def generate(
        self,
        prompt: str,
        config: Optional[GenerationConfig] = None,
        system_prompt: Optional[str] = None
    ) -> LLMResponse:
        """Generate text using Claude API"""
        if config is None:
            config = GenerationConfig(model=self.DEFAULT_MODEL)

        # Build messages
        messages = [{"role": "user", "content": prompt}]

        try:
            # Make API call
            response = await self.client.messages.create(
                model=config.model,
                max_tokens=config.max_tokens,
                temperature=config.temperature,
                top_p=config.top_p,
                system=system_prompt or "",
                messages=messages,
            )

            # Extract response data
            content = response.content[0].text
            tokens_used = response.usage.input_tokens + response.usage.output_tokens

            return LLMResponse(
                content=content,
                model=response.model,
                tokens_used=tokens_used,
                finish_reason=response.stop_reason,
                metadata={
                    "input_tokens": response.usage.input_tokens,
                    "output_tokens": response.usage.output_tokens,
                }
            )

        except anthropic.APIError as e:
            raise Exception(f"Claude API error: {str(e)}")
        except Exception as e:
            raise Exception(f"Error generating with Claude: {str(e)}")

    async def stream_generate(
        self,
        prompt: str,
        config: Optional[GenerationConfig] = None,
        system_prompt: Optional[str] = None
    ) -> AsyncGenerator[str, None]:
        """Generate streaming text using Claude API"""
        if config is None:
            config = GenerationConfig(model=self.DEFAULT_MODEL)

        # Build messages
        messages = [{"role": "user", "content": prompt}]

        try:
            # Make streaming API call
            async with self.client.messages.stream(
                model=config.model,
                max_tokens=config.max_tokens,
                temperature=config.temperature,
                top_p=config.top_p,
                system=system_prompt or "",
                messages=messages,
            ) as stream:
                async for text in stream.text_stream:
                    yield text

        except anthropic.APIError as e:
            raise Exception(f"Claude API streaming error: {str(e)}")
        except Exception as e:
            raise Exception(f"Error streaming with Claude: {str(e)}")

    def count_tokens(self, text: str) -> int:
        """
        Count tokens using Claude's tokenizer
        Approximation: ~4 characters per token for English text
        For production, use Anthropic's token counting API
        """
        # Rough approximation: Claude uses ~4 chars per token on average
        return len(text) // 4

    @property
    def provider_name(self) -> str:
        return "claude"

    def get_max_tokens(self, model: str) -> int:
        """Get the maximum tokens for a model"""
        return self.MODEL_TOKEN_LIMITS.get(model, 200000)
