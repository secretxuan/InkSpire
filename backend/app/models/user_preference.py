"""
User Preference and Learning Models

This module defines the data models for tracking user edits,
learning writing styles, and personalizing the generation experience.
"""

from sqlalchemy import Column, Integer, String, Text, ForeignKey, DateTime, Enum, JSON, Index, Float, Boolean
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.db.base import Base
import enum


class EditType(enum.Enum):
    """Types of user edits"""
    WORDING = "wording"           # 措辞修改
    DESCRIPTION = "description"   # 描写增删
    STRUCTURE = "structure"       #结构调整
    DIALOGUE = "dialogue"         #对话修改
    PACING = "pacing"            #节奏调整
    LOGIC = "logic"              #逻辑修改
    CONTENT = "content"          #内容增删
    OTHER = "other"              #其他


class UserEdit(Base):
    """
    User Edit model

    Tracks every edit made by users to learn their preferences:
    - Original vs edited text
    - Type of edit
    - Timing and context
    """
    __tablename__ = "user_edits"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    novel_id = Column(Integer, ForeignKey("novels.id", ondelete="CASCADE"), nullable=False, index=True)
    chapter_id = Column(Integer, ForeignKey("chapters.id", ondelete="CASCADE"), nullable=False, index=True)

    # Edit Content
    original_text = Column(Text, nullable=False)  # 原文
    edited_text = Column(Text, nullable=False)    # 修改后
    edit_type = Column(Enum(EditType), nullable=False)  # 编辑类型

    # Edit Metadata
    position_in_chapter = Column(Integer, nullable=True)  # 在章节中的位置
    text_length_original = Column(Integer, nullable=True)
    text_length_edited = Column(Integer, nullable=True)

    # Analysis
    change_magnitude = Column(Float, default=0.0)  # 变化程度 0-1
    quality_improvement = Column(Float, nullable=True)  # 质量提升评分

    # Timestamp
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    # Performance indexes
    __table_args__ = (
        Index('ix_user_edit_user_novel', 'user_id', 'novel_id'),
        Index('ix_user_edit_chapter', 'chapter_id'),
    )

    def __repr__(self):
        return f"<UserEdit(id={self.id}, type={self.edit_type.value}, user={self.user_id})>"


class WritingStyle(Base):
    """
    Writing Style model

    Stores learned writing style profiles for users:
    - Sentence structure preferences
    - Description density
    - Dialogue style
    - Pacing preferences
    """
    __tablename__ = "writing_styles"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, unique=True, index=True)

    # Style Profile
    style_name = Column(String(100), nullable=True)  # Auto-generated style name
    characteristics = Column(JSON, nullable=True)
    # Example:
    # {
    #   "sentence_length": "long",
    #   "description_density": "high",
    #   "dialogue_ratio": "medium",
    #   "pacing": "slow",
    #   "vocabulary_level": "advanced"
    # }

    # Learning Metadata
    sample_size = Column(Integer, default=0)  # Based on how many edits
    confidence_score = Column(Float, default=0.0)  # 置信度 0-1
    last_updated = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    # Style Metrics
    avg_sentence_length = Column(Float, nullable=True)
    description_density = Column(Float, nullable=True)  # 0-1
    dialogue_ratio = Column(Float, nullable=True)  # 0-1
    vocabulary_richness = Column(Float, nullable=True)  # 0-1

    # Genre-specific styles
    genre_styles = Column(JSON, nullable=True)
    # Example:
    # {
    #   "fantasy": {
    #     "cultivation_description": "detailed",
    #     "battle_style": "elaborate"
    #   },
    #   "romance": {
    #     "emotional_depth": "high",
    #     "intimacy_level": "moderate"
    #   }
    # }

    def __repr__(self):
        return f"<WritingStyle(id={self.id}, user={self.user_id}, confidence={self.confidence_score})>"


class UserPreference(Base):
    """
    User Preference model

    Stores explicit and learned user preferences:
    - Generation settings
    - Style preferences
    - Quality thresholds
    """
    __tablename__ = "user_preferences"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, unique=True, index=True)

    # Content Preferences
    preferred_description_level = Column(String(50), default="medium")  # low, medium, high
    preferred_pacing = Column(String(50), default="medium")  # slow, medium, fast
    preferred_dialogue_style = Column(String(50), default="natural")  # formal, natural, colloquial

    # Quality Settings
    min_quality_score = Column(Float, default=0.6)  # 最低质量接受度
    max_ai_content_ratio = Column(Float, default=0.8)  # AI内容最大比例

    # Learning Settings
    enable_style_learning = Column(Boolean, default=True)
    learning_rate = Column(Float, default=0.1)  # 学习速率

    # Feedback
    satisfaction_rating = Column(Integer, nullable=True)  # 1-5满意度评分
    last_feedback = Column(Text, nullable=True)

    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    def __repr__(self):
        return f"<UserPreference(id={self.id}, user={self.user_id})>"


class EditPattern(Base):
    """
    Edit Pattern model

    Stores detected patterns in user edits:
    - Common changes
    - Preferred phrasing
    - Style tendencies
    """
    __tablename__ = "edit_patterns"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)

    # Pattern Information
    pattern_type = Column(String(100), nullable=False, index=True)  # wording, description, dialogue, etc.
    description = Column(Text, nullable=False)  # Pattern description

    # Pattern Statistics
    frequency = Column(Integer, default=0)  # 出现频率
    confidence = Column(Float, default=0.0)  # 置信度 0-1
    consistency = Column(Float, default=0.0)  # 一致性 0-1

    # Pattern Examples
    examples = Column(JSON, nullable=True)  # Example edits
    # Example:
    # [
    #   {"original": "...", "edited": "..."},
    #   {"original": "...", "edited": "..."}
    # ]

    # Suggestions
    suggestion = Column(Text, nullable=True)  # 生成的建议

    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    def __repr__(self):
        return f"<EditPattern(id={self.id}, type={self.pattern_type}, frequency={self.frequency})>"


class GenerationQuality(Base):
    """
    Generation Quality model

    Tracks quality of AI-generated content and user satisfaction:
    - Acceptance rate
    - Edit frequency
    - Quality scores
    """
    __tablename__ = "generation_quality"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    novel_id = Column(Integer, ForeignKey("novels.id", ondelete="CASCADE"), nullable=False, index=True)
    chapter_id = Column(Integer, ForeignKey("chapters.id", ondelete="CASCADE"), nullable=False, index=True)

    # Quality Metrics
    ai_content_ratio = Column(Float, nullable=True)  # AI生成内容占比
    edit_count = Column(Integer, default=0)  # 编辑次数
    edit_intensity = Column(Float, default=0.0)  # 编辑强度

    # User Feedback
    user_rating = Column(Integer, nullable=True)  # 1-5评分
    accepted = Column(Boolean, nullable=True)  # 是否接受

    # Automated Quality Scores
    grammar_score = Column(Float, nullable=True)
    coherence_score = Column(Float, nullable=True)
    creativity_score = Column(Float, nullable=True)
    overall_score = Column(Float, nullable=True)

    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    def __repr__(self):
        return f"<GenerationQuality(id={self.id}, score={self.overall_score})>"


# Import Boolean type
from sqlalchemy import Boolean
