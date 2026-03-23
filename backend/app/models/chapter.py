from sqlalchemy import Column, Integer, String, Text, ForeignKey, DateTime, Enum, JSON, Index, UniqueConstraint
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.db.base import Base
import enum


class ChapterStatus(enum.Enum):
    pending = "pending"
    generating = "generating"
    completed = "completed"
    failed = "failed"


class Chapter(Base):
    __tablename__ = "chapters"

    id = Column(Integer, primary_key=True, index=True)
    novel_id = Column(Integer, ForeignKey("novels.id", ondelete="CASCADE"), nullable=False, index=True)
    chapter_number = Column(Integer, nullable=False)
    title = Column(String(500), nullable=True)
    content = Column(Text, nullable=True)
    summary = Column(Text, nullable=True)  # CORE INNOVATION: Chapter summary for context building
    word_count = Column(Integer, default=0)
    status = Column(Enum(ChapterStatus), default=ChapterStatus.pending, nullable=False)
    version = Column(Integer, default=1)  # For version control
    chapter_metadata = Column(JSON, nullable=True)  # Additional chapter-specific data
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    # Relationships
    novel = relationship("Novel", back_populates="chapters")
    versions = relationship("ChapterVersion", back_populates="chapter", cascade="all, delete-orphan")

    # Performance indexes
    __table_args__ = (
        Index('ix_chapter_novel_number', 'novel_id', 'chapter_number'),
        UniqueConstraint('novel_id', 'chapter_number', name='uq_chapter_novel_number'),
    )

    def __repr__(self):
        return f"<Chapter(id={self.id}, novel_id={self.novel_id}, chapter_number={self.chapter_number}, word_count={self.word_count})>"
