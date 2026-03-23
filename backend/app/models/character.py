"""
Character and Relationship Models

This module defines the data models for managing characters and their
relationships in novels, ensuring consistency across long-form stories.
"""

from sqlalchemy import Column, Integer, String, Text, ForeignKey, DateTime, Enum, JSON, Index
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.db.base import Base
import enum


class CharacterRole(enum.Enum):
    """Character role types"""
    PROTAGONIST = "protagonist"  # 主角
    ANTAGONIST = "antagonist"    # 反派
    SUPPORTING = "supporting"    # 配角
    MINOR = "minor"             # 次要角色
    CAMEO = "cameo"             # 龙套


class Character(Base):
    """
    Character model for managing novel characters

    Stores comprehensive character information including:
    - Basic attributes (name, age, gender)
    - Appearance and personality
    - Background and motivation
    - Role-specific attributes (cultivation level, etc.)
    - Character arc tracking
    """
    __tablename__ = "characters"

    id = Column(Integer, primary_key=True, index=True)
    novel_id = Column(Integer, ForeignKey("novels.id", ondelete="CASCADE"), nullable=False, index=True)

    # Basic Information
    name = Column(String(200), nullable=False, index=True)
    age = Column(Integer, nullable=True)
    gender = Column(String(50), nullable=True)

    # Appearance & Personality
    appearance = Column(Text, nullable=True)  # 外貌描述
    personality = Column(JSON, nullable=True)  # 性格特征列表
    temperament = Column(String(200), nullable=True)  # 性格倾向（如：外向/内向）

    # Background
    background = Column(Text, nullable=True)  # 背景故事
    birthplace = Column(String(200), nullable=True)  # 出生地
    occupation = Column(String(200), nullable=True)  # 职业

    # Motivation & Goals
    motivation = Column(Text, nullable=True)  # 动机
    goal = Column(Text, nullable=True)  # 目标
    fear = Column(Text, nullable=True)  # 恐惧/弱点

    # Role-specific Attributes
    role = Column(Enum(CharacterRole), default=CharacterRole.SUPPORTING, nullable=False)

    # For fantasy/cultivation novels
    cultivation_level = Column(String(100), nullable=True)  # 修炼等级
    martial_arts = Column(JSON, nullable=True)  # 武功/技能列表
    special_abilities = Column(JSON, nullable=True)  # 特殊能力

    # For romance novels
    romantic_interests = Column(JSON, nullable=True)  # 感情对象列表

    # Character Arc Tracking
    first_appearance_chapter = Column(Integer, nullable=True)  # 首次出现章节
    character_arc_status = Column(String(100), nullable=True)  # 角色弧光状态（如：成长中/已完成）

    # Metadata
    notes = Column(Text, nullable=True)  # 作者备注
    character_metadata = Column(JSON, nullable=True)  # 额外角色数据
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    # Relationships
    relationships_as_source = relationship(
        "CharacterRelationship",
        foreign_keys="CharacterRelationship.character_id",
        back_populates="character",
        cascade="all, delete-orphan"
    )
    relationships_as_target = relationship(
        "CharacterRelationship",
        foreign_keys="CharacterRelationship.related_character_id",
        back_populates="related_character",
        cascade="all, delete-orphan"
    )

    # Performance indexes
    __table_args__ = (
        Index('ix_character_novel_name', 'novel_id', 'name'),
        Index('ix_character_role', 'novel_id', 'role'),
    )

    def __repr__(self):
        return f"<Character(id={self.id}, name='{self.name}', role={self.role.value})>"


class CharacterRelationship(Base):
    """
    Character Relationship model

    Tracks relationships between characters including:
    - Relationship type (family, romantic, professional, etc.)
    - Relationship intensity and status
    - Relationship evolution over time
    """
    __tablename__ = "character_relationships"

    id = Column(Integer, primary_key=True, index=True)
    novel_id = Column(Integer, ForeignKey("novels.id", ondelete="CASCADE"), nullable=False, index=True)

    character_id = Column(Integer, ForeignKey("characters.id", ondelete="CASCADE"), nullable=False, index=True)
    related_character_id = Column(Integer, ForeignKey("characters.id", ondelete="CASCADE"), nullable=False, index=True)

    # Relationship Details
    relationship_type = Column(String(100), nullable=False)  # 关系类型（师徒、父子、恋人等）
    description = Column(Text, nullable=True)  # 关系描述
    intensity = Column(Integer, default=5)  # 关系强度 1-10

    # Relationship Status
    status = Column(String(50), default="active")  # active, estranged, deceased, etc.
    relationship_start_chapter = Column(Integer, nullable=True)  # 关系开始章节
    relationship_end_chapter = Column(Integer, nullable=True)  # 关系结束章节

    # Relationship Evolution
    key_moments = Column(JSON, nullable=True)  # 关系关键时刻列表
    current_state = Column(Text, nullable=True)  # 当前关系状态

    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    # Relationships
    character = relationship("Character", foreign_keys=[character_id], back_populates="relationships_as_source")
    related_character = relationship("Character", foreign_keys=[related_character_id], back_populates="relationships_as_target")

    # Performance indexes
    __table_args__ = (
        Index('ix_relationship_chars', 'character_id', 'related_character_id'),
        Index('ix_relationship_type', 'novel_id', 'relationship_type'),
    )

    def __repr__(self):
        return f"<CharacterRelationship(id={self.id}, type='{self.relationship_type}', intensity={self.intensity})>"
