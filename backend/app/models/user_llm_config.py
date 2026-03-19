"""
User LLM Configuration Model

Stores user's custom LLM provider configuration for OpenAI-compatible APIs
"""
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.db.base import Base


class UserLLMConfig(Base):
    """User's custom LLM configuration"""
    __tablename__ = "user_llm_configs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, unique=True, index=True)
    provider_name = Column(String(100), nullable=True)  # e.g., "OpenAI", "DeepSeek", "LocalLLM"
    base_url = Column(String(500), nullable=True)  # Custom API base URL
    api_key = Column(String(500), nullable=True)  # API key for the service
    model_name = Column(String(200), nullable=True)  # Model name, e.g., "gpt-4o", "deepseek-chat"
    is_active = Column(Integer, default=0)  # 0 = not active, 1 = active
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    # Relationship
    user = relationship("User", backref="llm_config")

    def __repr__(self):
        return f"<UserLLMConfig(user_id={self.user_id}, provider={self.provider_name}, model={self.model_name})>"
