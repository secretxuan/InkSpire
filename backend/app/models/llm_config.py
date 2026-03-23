"""
Multi-Model Configuration System

This module defines the data models for managing multiple LLM providers
and intelligent routing for optimal novel generation.
"""

from sqlalchemy import Column, Integer, String, Text, ForeignKey, DateTime, Enum, JSON, Index, Float, Boolean
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.db.base import Base
import enum


class LLMProvider(enum.Enum):
    """LLM Provider enumeration"""
    CLAUDE = "claude"
    OPENAI = "openai"  # GPT-4
    DEEPSEEK = "deepseek"
    QWEN = "qwén"  # Tongyi Qwen
    LLAMA = "llama"  # Meta Llama


class ModelCapability(enum.Enum):
    """Model capability types"""
    WRITING = "writing"           # 写作能力
    EMOTION = "emotion"           # 情感表达
    LOGIC = "logic"               # 逻辑推理
    CHINESE = "chinese"           # 中文理解
    DIALOGUE = "dialogue"          # 对话能力
    DESCRIPTION = "description"    # 描写能力
    WORLD_BUILDING = "world_building"  # 世界观构建
    LONG_CONTEXT = "long_context"    # 长文本处理


class ProviderConfig(Base):
    """
    Provider Configuration model

    Stores configuration for each LLM provider:
    - API credentials
    - Model capabilities
    - Cost information
    - Performance metrics
    """
    __tablename__ = "provider_configs"

    id = Column(Integer, primary_key=True, index=True)
    provider = Column(Enum(LLMProvider), nullable=False, unique=True, index=True)

    # API Configuration
    model_name = Column(String(200), nullable=False)  # e.g., "claude-3-5-sonnet-20241022"
    api_key = Column(String(500), nullable=False)
    api_base = Column(String(500), nullable=True)
    organization = Column(String(200), nullable=True)

    # Capabilities
    capabilities = Column(JSON, nullable=True)  # List of ModelCapability values
    # Example: ["writing", "emotion", "chinese"]

    # Strengths and Specialties
    strengths = Column(JSON, nullable=True)  # List of strength descriptions
    # Example: ["emotional_writing", "character_development"]

    # Performance Metrics
    max_tokens = Column(Integer, nullable=True)
    cost_per_1k_tokens = Column(Float, nullable=False)  # USD
    avg_response_time = Column(Float, nullable=True)  # seconds
    uptime_percentage = Column(Float, default=99.9)

    # Quality Scores (based on historical performance)
    writing_quality_score = Column(Float, default=0.5)  # 0-1
    coherence_score = Column(Float, default=0.5)
    creativity_score = Column(Float, default=0.5)

    # Genre Performance
    genre_performance = Column(JSON, nullable=True)
    # Example:
    # {
    #   "fantasy": 0.8,
    #   "romance": 0.6,
    #   "scifi": 0.7
    # }

    # Status
    is_active = Column(Boolean, default=True)
    is_default = Column(Boolean, default=False)
    priority = Column(Integer, default=5)  # 1-10, higher = preferred

    # Rate Limiting
    rate_limit_rpm = Column(Integer, nullable=True)  # Requests per minute
    rate_limit_tpm = Column(Integer, nullable=True)  # Tokens per minute

    # Metadata
    notes = Column(Text, nullable=True)
    config_metadata = Column(JSON, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    def __repr__(self):
        return f"<ProviderConfig(id={self.id}, provider={self.provider.value}, model={self.model_name})>"


class LLMGenerationTask(Base):
    """
    LLM Generation Task model

    Tracks generation tasks and which provider was used:
    - Task metadata
    - Selected provider
    - Performance metrics
    - Quality scores
    """
    __tablename__ = "llm_generation_tasks"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    novel_id = Column(Integer, ForeignKey("novels.id", ondelete="CASCADE"), nullable=False, index=True)

    # Task Information
    task_type = Column(String(100), nullable=False)  # outline, chapter, edit, etc.
    genre = Column(String(50), nullable=True)

    # Provider Selection
    selected_provider = Column(Enum(LLMProvider), nullable=False, index=True)
    routing_strategy = Column(String(100), nullable=True)  # How provider was selected
    routing_reason = Column(Text, nullable=True)  # Why this provider was chosen

    # Generation Metadata
    prompt = Column(Text, nullable=False)
    prompt_tokens = Column(Integer, nullable=True)

    # Performance Metrics
    response_time = Column(Float, nullable=True)  # seconds
    tokens_generated = Column(Integer, nullable=True)
    cost = Column(Float, nullable=True)  # USD

    # Quality Metrics
    quality_score = Column(Float, nullable=True)  # 0-1 overall
    user_satisfaction = Column(Integer, nullable=True)  # 1-5 rating
    user_edited = Column(Boolean, default=False)  # Whether user edited the output

    # A/B Testing
    is_ab_test = Column(Boolean, default=False)
    ab_test_group = Column(String(50), nullable=True)  # A or B

    # Metadata
    task_metadata = Column(JSON, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    # Performance indexes
    __table_args__ = (
        Index('ix_gen_task_user_novel', 'user_id', 'novel_id'),
        Index('ix_gen_task_provider', 'selected_provider'),
    )

    def __repr__(self):
        return f"<GenerationTask(id={self.id}, provider={self.selected_provider.value}, score={self.quality_score})>"


class ModelPerformance(Base):
    """
    Model Performance tracking

    Tracks performance metrics for each provider over time:
    - Average quality scores
    - Cost efficiency
    - Speed metrics
    - User preferences
    """
    __tablename__ = "model_performance"

    id = Column(Integer, primary_key=True, index=True)
    provider = Column(Enum(LLMProvider), nullable=False, index=True)

    # Performance Metrics
    total_generations = Column(Integer, default=0)
    avg_quality_score = Column(Float, default=0.0)
    avg_cost_per_generation = Column(Float, default=0.0)
    avg_response_time = Column(Float, default=0.0)

    # User Feedback
    user_satisfaction_avg = Column(Float, nullable=True)
    user_acceptance_rate = Column(Float, default=1.0)  # Users who don't edit

    # Genre-Specific Performance
    genre_performance = Column(JSON, nullable=True)
    # Example:
    # {
    #   "fantasy": {"avg_quality": 0.8, "generations": 100},
    #   "romance": {"avg_quality": 0.7, "generations": 50}
    # }

    # Capability Scores
    capability_scores = Column(JSON, nullable=True)
    # Example:
    # {
    #   "writing": 0.85,
    #   "emotion": 0.90,
    #   "logic": 0.75
    # }

    # Cost Efficiency
    cost_per_quality_point = Column(Float, nullable=True)  # Lower is better

    # Metadata
    last_updated = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    def __repr__(self):
        return f"<ModelPerformance(provider={self.provider.value}, avg_quality={self.avg_quality_score})>"
