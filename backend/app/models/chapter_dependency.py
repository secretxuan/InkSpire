"""
Chapter Dependency and Foreshadowing Models

This module defines the data models for tracking dependencies between chapters,
ensuring foreshadowing is properly planted and paid off.
"""

from sqlalchemy import Column, Integer, String, Text, ForeignKey, DateTime, Enum, JSON, Index, Boolean
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.db.base import Base
import enum


class DependencyType(enum.Enum):
    """Types of chapter dependencies"""
    FORESHADOW = "foreshadow"           # 伏笔
    CHARACTER_ARC = "character_arc"     # 角色弧光
    PLOT_CONTINUITY = "plot_continuity" # 情节连贯性
    SETTING_REFERENCE = "setting"       # 设定引用
    CALLBACK = "callback"               # 呼应
    CONTINUATION = "continuation"       # 延续


class ForeshadowingStatus(enum.Enum):
    """Status of foreshadowing"""
    UNPAID = "unpaid"       # 未回收
    PARTIALLY_PAID = "partially_paid"  # 部分回收
    PAID = "paid"           # 已回收
    ABANDONED = "abandoned" # 已废弃


class ChapterDependency(Base):
    """
    Chapter Dependency model

    Tracks relationships and dependencies between chapters:
    - Foreshadowing planted in earlier chapters
    - Character development arcs
    - Plot continuity requirements
    - Setting references that must be maintained
    """
    __tablename__ = "chapter_dependencies"

    id = Column(Integer, primary_key=True, index=True)
    novel_id = Column(Integer, ForeignKey("novels.id", ondelete="CASCADE"), nullable=False, index=True)

    # Chapter References
    from_chapter = Column(Integer, nullable=False, index=True)  # Source chapter
    to_chapter = Column(Integer, nullable=False, index=True)    # Dependent chapter

    # Dependency Details
    dependency_type = Column(Enum(DependencyType), nullable=False)
    description = Column(Text, nullable=False)  # 依赖描述
    strength = Column(Integer, default=5)  # 依赖强度 1-10

    # Related Elements
    related_characters = Column(JSON, nullable=True)  # 涉及的角色列表
    related_settings = Column(JSON, nullable=True)   # 涉及的设定
    keywords = Column(JSON, nullable=True)           # 关键词标签

    # Status Tracking
    is_resolved = Column(Boolean, default=False)    # 是否已解决
    resolved_at_chapter = Column(Integer, nullable=True)  # 在哪章解决

    # Metadata
    notes = Column(Text, nullable=True)  # 作者备注
    dependency_metadata = Column(JSON, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    # Performance indexes
    __table_args__ = (
        Index('ix_dependency_from_to', 'from_chapter', 'to_chapter'),
        Index('ix_dependency_novel_type', 'novel_id', 'dependency_type'),
    )

    def __repr__(self):
        return f"<ChapterDependency(id={self.id}, {self.from_chapter}→{self.to_chapter}, type={self.dependency_type.value})>"


class Foreshadowing(Base):
    """
    Foreshadowing model

    Tracks individual foreshadowing elements:
    - When they were planted
    - What they hint at
    - When they should be paid off
    - Current status
    """
    __tablename__ = "foreshadowings"

    id = Column(Integer, primary_key=True, index=True)
    novel_id = Column(Integer, ForeignKey("novels.id", ondelete="CASCADE"), nullable=False, index=True)

    # Planting Information
    planted_chapter = Column(Integer, nullable=False, index=True)  # 埋设章节
    description = Column(Text, nullable=False)  # 伏笔描述

    # Classification
    hint_type = Column(String(100), nullable=True)  # object, character, event, dialogue, etc.
    importance = Column(Integer, default=5)  # 重要程度 1-10

    # Expected Payoff
    expected_payoff_chapter = Column(Integer, nullable=True)  # 预期回收章节
    payoff_hint = Column(Text, nullable=True)  # 回收提示（给作者的提醒）

    # Actual Payoff
    status = Column(Enum(ForeshadowingStatus), default=ForeshadowingStatus.UNPAID, nullable=False)
    payoff_chapter = Column(Integer, nullable=True, index=True)  # 实际回收章节
    payoff_description = Column(Text, nullable=True)  # 实际回收方式

    # Related Elements
    related_characters = Column(JSON, nullable=True)
    related_objects = Column(JSON, nullable=True)  # 相关物品/设定

    # Alerts
    is_critical = Column(Boolean, default=False)  # 是否为关键伏笔
    alert_sent = Column(Boolean, default=False)   # 是否已发送提醒

    # Metadata
    notes = Column(Text, nullable=True)
    foreshadowing_metadata = Column(JSON, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    # Performance indexes
    __table_args__ = (
        Index('ix_foreshadowing_planted', 'planted_chapter'),
        Index('ix_foreshadowing_status', 'status'),
        Index('ix_foreshadowing_expected', 'expected_payoff_chapter'),
    )

    def __repr__(self):
        return f"<Foreshadowing(id={self.id}, planted_ch={self.planted_chapter}, status={self.status.value})>"


class PlotHole(Base):
    """
    Plot Hole model

    Tracks and manages plot holes and inconsistencies:
    - Detection of contradictions
    - Missing explanations
    - Logic gaps
    - Unresolved threads
    """
    __tablename__ = "plot_holes"

    id = Column(Integer, primary_key=True, index=True)
    novel_id = Column(Integer, ForeignKey("novels.id", ondelete="CASCADE"), nullable=False, index=True)

    # Issue Information
    hole_type = Column(String(100), nullable=False)  # contradiction, missing_info, logic_gap, etc.
    severity = Column(Integer, default=5)  # 严重程度 1-10
    description = Column(Text, nullable=False)

    # Location
    detected_in_chapter = Column(Integer, nullable=True)
    related_chapters = Column(JSON, nullable=True)  # 相关章节列表

    # Status
    status = Column(String(50), default="open")  # open, acknowledged, fixed, ignored
    fix_suggestion = Column(Text, nullable=True)

    # Auto-detected vs Manual
    is_auto_detected = Column(Boolean, default=False)
    confidence_score = Column(Integer, nullable=True)  # 置信度 1-100

    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    def __repr__(self):
        return f"<PlotHole(id={self.id}, type='{self.hole_type}', severity={self.severity})>"


# Import Boolean type
from sqlalchemy import Boolean
