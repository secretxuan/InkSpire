"""
NVIDIA NIM API LLM implementation

NVIDIA provides free API access to various LLM models through their NIM service.
API endpoint: https://integrate.api.nvidia.com/v1
Compatible with OpenAI API format.
"""

from typing import AsyncGenerator, Optional
import httpx
from app.services.llm.base import BaseLLM, GenerationConfig, LLMResponse


class NvidiaLLM(BaseLLM):
    """NVIDIA NIM API LLM implementation (OpenAI-compatible)"""

    # Default models available on NVIDIA NIM
    DEFAULT_MODEL = "qwen/qwen3.5-122b-a10b"

    # Model token limits
    MODEL_TOKEN_LIMITS = {
        "qwen/qwen3.5-122b-a10b": 32768,
        "qwen/qwen3.5-72b-a10b": 32768,
        "meta/llama3-70b-instruct": 8192,
        "meta/llama3-8b-instruct": 8192,
        "mistralai/mistral-large": 32768,
        "mistralai/mixtral-8x7b-instruct-v0.1": 32768,
        "google/gemma-7b": 8192,
    }

    # API endpoint
    API_BASE = "https://integrate.api.nvidia.com/v1"

    def __init__(self, api_key: str):
        super().__init__(api_key)
        self.client = httpx.AsyncClient(
            base_url=self.API_BASE,
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            timeout=120.0,
        )

    async def generate(
        self,
        prompt: str,
        config: Optional[GenerationConfig] = None,
        system_prompt: Optional[str] = None
    ) -> LLMResponse:
        """Generate text using NVIDIA NIM API"""
        if config is None:
            config = GenerationConfig(model=self.DEFAULT_MODEL)

        # Build messages
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})

        try:
            # Make API call (OpenAI-compatible format)
            response = await self.client.post(
                "/chat/completions",
                json={
                    "model": config.model,
                    "messages": messages,
                    "temperature": config.temperature,
                    "top_p": config.top_p,
                    "max_tokens": config.max_tokens,
                    "stream": False,
                }
            )

            response.raise_for_status()
            data = response.json()

            # Extract response data
            content = data["choices"][0]["message"]["content"]
            tokens_used = data.get("usage", {}).get("total_tokens", 0)

            return LLMResponse(
                content=content,
                model=data.get("model", config.model),
                tokens_used=tokens_used,
                finish_reason=data["choices"][0].get("finish_reason"),
                metadata={
                    "prompt_tokens": data.get("usage", {}).get("prompt_tokens", 0),
                    "completion_tokens": data.get("usage", {}).get("completion_tokens", 0),
                }
            )

        except httpx.HTTPStatusError as e:
            raise Exception(f"NVIDIA API error: {e.response.status_code} - {e.response.text}")
        except Exception as e:
            raise Exception(f"Error generating with NVIDIA: {str(e)}")

    async def stream_generate(
        self,
        prompt: str,
        config: Optional[GenerationConfig] = None,
        system_prompt: Optional[str] = None
    ) -> AsyncGenerator[str, None]:
        """Generate streaming text using NVIDIA NIM API"""
        if config is None:
            config = GenerationConfig(model=self.DEFAULT_MODEL)

        # Build messages
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})

        try:
            # Make streaming API call
            async with self.client.stream(
                "POST",
                "/chat/completions",
                json={
                    "model": config.model,
                    "messages": messages,
                    "temperature": config.temperature,
                    "top_p": config.top_p,
                    "max_tokens": config.max_tokens,
                    "stream": True,
                },
                timeout=None,
            ) as response:
                response.raise_for_status()

                async for line in response.aiter_lines():
                    if line.strip() and line.startswith("data: "):
                        data_str = line[6:]  # Remove "data: " prefix

                        if data_str.strip() == "[DONE]":
                            break

                        try:
                            import json
                            data = json.loads(data_str)

                            if "choices" in data and len(data["choices"]) > 0:
                                delta = data["choices"][0].get("delta", {})
                                content = delta.get("content")

                                if content:
                                    yield content

                        except json.JSONDecodeError:
                            continue

        except httpx.HTTPStatusError as e:
            raise Exception(f"NVIDIA API streaming error: {e.response.status_code} - {e.response.text}")
        except Exception as e:
            raise Exception(f"Error streaming with NVIDIA: {str(e)}")

    def count_tokens(self, text: str) -> int:
        """
        Count tokens (rough approximation)
        """
        # Rough approximation: ~4 chars per token
        return len(text) // 4

    @property
    def provider_name(self) -> str:
        return "nvidia"

    def get_max_tokens(self, model: str) -> int:
        """Get the maximum tokens for a model"""
        return self.MODEL_TOKEN_LIMITS.get(model, 8192)
