"""User LLM Configuration Schemas"""
from pydantic import BaseModel, Field
from datetime import datetime


class UserLLMConfigCreate(BaseModel):
    """Schema for creating user LLM configuration"""
    provider_name: str = Field(..., min_length=1, max_length=100, description="Provider name (e.g., 'OpenAI', 'DeepSeek', 'LocalLLM')")
    base_url: str = Field(..., min_length=1, max_length=500, description="API base URL (e.g., 'https://api.openai.com/v1')")
    api_key: str = Field(..., min_length=1, max_length=500, description="API key")
    model_name: str = Field(..., min_length=1, max_length=200, description="Model name (e.g., 'gpt-4o', 'deepseek-chat')")


class UserLLMConfigUpdate(BaseModel):
    """Schema for updating user LLM configuration"""
    provider_name: str = Field(None, min_length=1, max_length=100)
    base_url: str = Field(None, min_length=1, max_length=500)
    api_key: str = Field(None, min_length=1, max_length=500)
    model_name: str = Field(None, min_length=1, max_length=200)
    is_active: int = Field(None, ge=0, le=1)


class UserLLMConfigResponse(BaseModel):
    """Schema for user LLM configuration response"""
    id: int
    user_id: int
    provider_name: str
    base_url: str
    api_key: str
    model_name: str
    is_active: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
