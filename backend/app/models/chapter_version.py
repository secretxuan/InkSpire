"""
Chapter Version Model

Stores all versions of chapter content for version control and rollback.
"""

from sqlalchemy import Column, Integer, String, Text, ForeignKey, DateTime, Enum as SQLEnum
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.db.base import Base
import enum


class ChangeType(str, enum.Enum):
    """Type of change"""
    WORDING = "wording"
    INSERTION = "insertion"
    DELETION = "deletion"
    RESTRUCTURING = "restructuring"
    GRAMMAR = "grammar"
    STYLE = "style"
    CONTENT = "content"
    MERGE = "merge"


class ChangeSignificance(str, enum.Enum):
    """Significance of change"""
    TRIVIAL = "trivial"
    MINOR = "minor"
    MODERATE = "moderate"
    MAJOR = "major"
    SIGNIFICANT = "significant"


class ChapterVersion(Base):
    """
    Chapter Version model

    Tracks all versions of a chapter with metadata for:
    - Version control and rollback
    - Change tracking and diff generation
    - Branch management
    - Edit pattern analysis
    """
    __tablename__ = "chapter_versions"

    id = Column(Integer, primary_key=True, index=True)
    chapter_id = Column(Integer, ForeignKey("chapters.id", ondelete="CASCADE"), nullable=False, index=True)
    version_number = Column(Integer, nullable=False)

    # Content
    content = Column(Text, nullable=False)

    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    created_by = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    edit_summary = Column(Text, nullable=True)

    # Version control
    parent_version_id = Column(Integer, ForeignKey("chapter_versions.id", ondelete="SET NULL"), nullable=True)
    branch_name = Column(String(100), default="main", nullable=False)

    # Change analysis
    change_type = Column(SQLEnum(ChangeType), default=ChangeType.CONTENT, nullable=False)
    significance = Column(SQLEnum(ChangeSignificance), default=ChangeSignificance.MODERATE, nullable=False)
    word_count = Column(Integer, default=0, nullable=False)

    # Relationships
    chapter = relationship("Chapter", back_populates="versions")
    parent_version = relationship("ChapterVersion", remote_side=[id], foreign_keys=[parent_version_id])
    child_versions = relationship("ChapterVersion", foreign_keys=[parent_version_id])

    def __repr__(self):
        return f"<ChapterVersion(id={self.id}, chapter={self.chapter_id}, version={self.version_number}, branch={self.branch_name})>"
