"""
World Setting Models

This module defines the data models for managing world-building settings
in novels, ensuring consistency across the story world.
"""

from sqlalchemy import Column, Integer, String, Text, ForeignKey, DateTime, Enum, JSON, Index, Boolean
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.db.base import Base
import enum


class SettingType(enum.Enum):
    """Types of world settings"""
    CULTIVATION = "cultivation"  # 修炼体系
    ORGANIZATION = "organization"  # 组织/势力
    GEOGRAPHY = "geography"  # 地理环境
    MAGIC_SYSTEM = "magic_system"  # 魔法体系
    TECHNOLOGY = "technology"  # 科技水平
    CULTURE = "culture"  # 文化习俗
    HISTORY = "history"  # 历史背景
    ECONOMY = "economy"  # 经济体系
    RELIGION = "religion"  # 宗教信仰
    POLITICS = "politics"  # 政治体系
    OTHER = "other"  # 其他


class WorldSetting(Base):
    """
    World Setting model for managing story world elements

    Stores comprehensive world-building information including:
    - Cultivation/Magic systems
    - Organizations and factions
    - Geography and locations
    - Cultural and historical details
    - Technology and economy
    """
    __tablename__ = "world_settings"

    id = Column(Integer, primary_key=True, index=True)
    novel_id = Column(Integer, ForeignKey("novels.id", ondelete="CASCADE"), nullable=False, index=True)

    # Basic Information
    name = Column(String(300), nullable=False, index=True)
    type = Column(Enum(SettingType), nullable=False, index=True)
    description = Column(Text, nullable=True)  # 描述

    # Detailed Settings (JSON for flexibility)
    details = Column(JSON, nullable=True)
    # Examples:
    # For CULTIVATION: {"realms": [...], "breakthrough_rules": "..."}
    # For ORGANIZATION: {"members": 10000, "leader": "...", "location": "..."}

    # Hierarchical Structure
    parent_setting_id = Column(Integer, ForeignKey("world_settings.id"), nullable=True)
    level = Column(Integer, default=0)  # 层级深度

    # References
    first_mentioned_chapter = Column(Integer, nullable=True)  # 首次提及章节
    related_chapters = Column(JSON, nullable=True)  # 相关章节列表

    # Consistency Tracking
    consistency_rules = Column(JSON, nullable=True)  # 一致性规则
    conflicts = Column(JSON, nullable=True)  # 与其他设定的冲突

    # Metadata
    notes = Column(Text, nullable=True)  # 作者备注
    setting_metadata = Column(JSON, nullable=True)  # 额外数据
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    # Self-referential relationship for hierarchical settings
    parent_setting = relationship("WorldSetting", remote_side=[id], foreign_keys=[parent_setting_id])

    # Performance indexes
    __table_args__ = (
        Index('ix_setting_novel_type', 'novel_id', 'type'),
        Index('ix_setting_parent', 'parent_setting_id'),
    )

    def __repr__(self):
        return f"<WorldSetting(id={self.id}, name='{self.name}', type={self.type.value})>"


class Timeline(Base):
    """
    Timeline model for tracking story events

    Helps maintain chronological consistency and track
    the sequence of events across chapters.
    """
    __tablename__ = "timelines"

    id = Column(Integer, primary_key=True, index=True)
    novel_id = Column(Integer, ForeignKey("novels.id", ondelete="CASCADE"), nullable=False, index=True)

    # Event Information
    event_name = Column(String(300), nullable=False)
    event_type = Column(String(100), nullable=True)  # battle, discovery, meeting, etc.
    description = Column(Text, nullable=True)

    # Chronological Information
    story_time = Column(String(200), nullable=True)  # 故事内时间（如："元和三年春"）
    chronological_order = Column(Integer, nullable=True)  # 时间顺序

    # Location & Characters
    location = Column(String(300), nullable=True)
    involved_characters = Column(JSON, nullable=True)  # 涉及角色ID列表

    # Chapter References
    chapter_id = Column(Integer, ForeignKey("chapters.id"), nullable=True)
    chapter_number = Column(Integer, nullable=True)

    # Impact & Consequences
    impact_level = Column(Integer, default=5)  # 影响程度 1-10
    consequences = Column(JSON, nullable=True)  # 后续影响
    foreshadowing = Column(JSON, nullable=True)  # 伏笔信息

    # Metadata
    event_metadata = Column(JSON, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    # Performance indexes
    __table_args__ = (
        Index('ix_timeline_novel_chrono', 'novel_id', 'chronological_order'),
        Index('ix_timeline_chapter', 'chapter_id'),
    )

    def __repr__(self):
        return f"<Timeline(id={self.id}, event='{self.event_name}', order={self.chronological_order})>"


class LoreEntry(Base):
    """
    Lore Entry model for tracking story facts and canon information

    Maintains a database of established facts about the story world
    to prevent contradictions and maintain consistency.
    """
    __tablename__ = "lore_entries"

    id = Column(Integer, primary_key=True, index=True)
    novel_id = Column(Integer, ForeignKey("novels.id", ondelete="CASCADE"), nullable=False, index=True)

    # Fact Information
    category = Column(String(100), nullable=False, index=True)  # character, location, magic, etc.
    fact = Column(String(500), nullable=False)  # 事实描述
    details = Column(Text, nullable=True)  # 详细说明

    # Source & Validation
    source_chapter = Column(Integer, nullable=True)  # 来源章节
    is_confirmed = Column(Boolean, default=True)  # 是否确认为正史
    confidence_level = Column(Integer, default=10)  # 确信度 1-10

    # Related Information
    related_facts = Column(JSON, nullable=True)  # 相关事实ID列表
    tags = Column(JSON, nullable=True)  # 标签列表

    # Contradictions
    contradictions = Column(JSON, nullable=True)  # 与其他事实的矛盾

    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    # Performance indexes
    __table_args__ = (
        Index('ix_lore_novel_category', 'novel_id', 'category'),
        Index('ix_lore_fact', 'fact'),
    )

    def __repr__(self):
        return f"<LoreEntry(id={self.id}, category='{self.category}', fact='{self.fact[:50]}...')>"


# Import Boolean type
from sqlalchemy import Boolean
