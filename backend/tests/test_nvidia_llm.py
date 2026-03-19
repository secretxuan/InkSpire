"""Test NVIDIA LLM integration"""
import pytest
import sys
import os
import asyncio

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from app.services.llm import NvidiaLLM, GenerationConfig
from app.config import settings


@pytest.mark.asyncio
async def test_nvidia_llm_init():
    """Test NVIDIA LLM initialization"""
    if not settings.NVIDIA_API_KEY:
        pytest.skip("NVIDIA_API_KEY not set")

    llm = NvidiaLLM(api_key=settings.NVIDIA_API_KEY)
    assert llm.provider_name == "nvidia"
    assert llm.api_key == settings.NVIDIA_API_KEY
    print("✓ NVIDIA LLM initialized successfully")


@pytest.mark.asyncio
async def test_nvidia_llm_generate():
    """Test basic text generation with NVIDIA"""
    if not settings.NVIDIA_API_KEY:
        pytest.skip("NVIDIA_API_KEY not set")

    llm = NvidiaLLM(api_key=settings.NVIDIA_API_KEY)

    config = GenerationConfig(
        model=settings.DEFAULT_LLM_MODEL,
        temperature=0.7,
        max_tokens=100,
    )

    try:
        response = await llm.generate(
            prompt="Write a single sentence about AI.",
            config=config,
            system_prompt="You are a helpful assistant."
        )

        assert response.content is not None
        assert len(response.content) > 0
        assert response.model is not None
        print(f"✓ Generated text: {response.content[:100]}...")
        print(f"✓ Model: {response.model}")
        print(f"✓ Tokens used: {response.tokens_used}")

    except Exception as e:
        pytest.fail(f"Generation failed: {str(e)}")


@pytest.mark.asyncio
async def test_nvidia_llm_stream():
    """Test streaming generation with NVIDIA"""
    if not settings.NVIDIA_API_KEY:
        pytest.skip("NVIDIA_API_KEY not set")

    llm = NvidiaLLM(api_key=settings.NVIDIA_API_KEY)

    config = GenerationConfig(
        model=settings.DEFAULT_LLM_MODEL,
        temperature=0.7,
        max_tokens=50,
    )

    try:
        chunks = []
        async for chunk in llm.stream_generate(
            prompt="Say hello in one sentence.",
            config=config,
        ):
            chunks.append(chunk)
            print(chunk, end="", flush=True)

        full_text = "".join(chunks)
        print()  # New line
        assert len(full_text) > 0
        print(f"✓ Streamed {len(chunks)} chunks, total {len(full_text)} characters")

    except Exception as e:
        pytest.fail(f"Streaming failed: {str(e)}")


@pytest.mark.asyncio
async def test_qwen_model():
    """Test specific Qwen model"""
    if not settings.NVIDIA_API_KEY:
        pytest.skip("NVIDIA_API_KEY not set")

    llm = NvidiaLLM(api_key=settings.NVIDIA_API_KEY)

    config = GenerationConfig(
        model="qwen/qwen3.5-122b-a10b",
        temperature=0.7,
        max_tokens=50,
    )

    try:
        response = await llm.generate(
            prompt="用中文说你好",
            config=config,
        )

        assert response.content is not None
        print(f"✓ Qwen model response: {response.content[:100]}")

    except Exception as e:
        pytest.fail(f"Qwen model test failed: {str(e)}")
