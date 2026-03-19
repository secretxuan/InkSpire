"""
User LLM Configuration API Routes

Endpoints for managing user's custom LLM provider configuration
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import Optional

from app.db.session import get_db
from app.models.user import User
from app.models.user_llm_config import UserLLMConfig
from app.schemas.user_llm_config import (
    UserLLMConfigCreate,
    UserLLMConfigUpdate,
    UserLLMConfigResponse
)
from app.core.security import get_current_active_user
from app.services.llm.factory import LLMFactory

router = APIRouter()


@router.post("/llm-config", response_model=UserLLMConfigResponse)
async def create_llm_config(
    config_data: UserLLMConfigCreate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Create or update user LLM configuration"""
    # Check if config already exists
    result = await db.execute(
        select(UserLLMConfig).where(UserLLMConfig.user_id == current_user.id)
    )
    existing_config = result.scalar_one_or_none()

    if existing_config:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="LLM configuration already exists. Use PUT to update."
        )

    # Create new config
    config = UserLLMConfig(
        user_id=current_user.id,
        provider_name=config_data.provider_name,
        base_url=config_data.base_url,
        api_key=config_data.api_key,
        model_name=config_data.model_name,
        is_active=1
    )
    db.add(config)
    await db.commit()
    await db.refresh(config)

    # Clear LLM cache to force reload
    LLMFactory.clear_cache()

    return config


@router.put("/llm-config", response_model=UserLLMConfigResponse)
async def update_llm_config(
    config_data: UserLLMConfigUpdate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Update user LLM configuration"""
    # Get existing config
    result = await db.execute(
        select(UserLLMConfig).where(UserLLMConfig.user_id == current_user.id)
    )
    config = result.scalar_one_or_none()

    if not config:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="LLM configuration not found. Create one first."
        )

    # Update fields
    if config_data.provider_name is not None:
        config.provider_name = config_data.provider_name
    if config_data.base_url is not None:
        config.base_url = config_data.base_url
    if config_data.api_key is not None:
        config.api_key = config_data.api_key
    if config_data.model_name is not None:
        config.model_name = config_data.model_name
    if config_data.is_active is not None:
        config.is_active = config_data.is_active

    await db.commit()
    await db.refresh(config)

    # Clear LLM cache
    LLMFactory.clear_cache()

    return config


@router.get("/llm-config", response_model=UserLLMConfigResponse)
async def get_llm_config(
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Get user LLM configuration"""
    result = await db.execute(
        select(UserLLMConfig).where(UserLLMConfig.user_id == current_user.id)
    )
    config = result.scalar_one_or_none()

    if not config:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="LLM configuration not found"
        )

    return config


@router.delete("/llm-config")
async def delete_llm_config(
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Delete user LLM configuration"""
    result = await db.execute(
        select(UserLLMConfig).where(UserLLMConfig.user_id == current_user.id)
    )
    config = result.scalar_one_or_none()

    if not config:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="LLM configuration not found"
        )

    await db.delete(config)
    await db.commit()

    # Clear LLM cache
    LLMFactory.clear_cache()

    return {"message": "LLM configuration deleted successfully"}
