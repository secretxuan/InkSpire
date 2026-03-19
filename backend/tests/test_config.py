"""Test configuration"""
import pytest
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from app.config import settings


def test_settings_loaded():
    """Test that settings are loaded correctly"""
    assert settings.DATABASE_URL is not None
    assert settings.REDIS_URL is not None
    assert settings.SECRET_KEY is not None
    assert settings.DEFAULT_LLM_PROVIDER == "nvidia"


def test_nvidia_api_key():
    """Test that NVIDIA API key is configured"""
    # Check if API key is set (not the placeholder)
    if settings.NVIDIA_API_KEY:
        assert settings.NVIDIA_API_KEY.startswith("nvapi-")
        print(f"✓ NVIDIA API key configured: {settings.NVIDIA_API_KEY[:20]}...")
    else:
        pytest.skip("NVIDIA_API_KEY not set in environment")


def test_default_llm_config():
    """Test default LLM configuration"""
    assert settings.DEFAULT_LLM_PROVIDER in ["nvidia", "claude", "openai"]
    assert settings.DEFAULT_LLM_MODEL is not None
    print(f"✓ Default LLM: {settings.DEFAULT_LLM_PROVIDER}/{settings.DEFAULT_LLM_MODEL}")
