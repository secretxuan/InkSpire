"""
Writing Example Model

Stores excellent writing excerpts as reference examples for AI novel generation.
"""

from sqlalchemy import Column, Integer, String, Text, Float, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship
from datetime import datetime

from app.db.base import Base


class WritingExample(Base):
    """
    Writing example stored for reference during novel generation

    Attributes:
        id: Unique identifier
        genre: Genre (fantasy, romance, scifi, wuxia, mystery, urban)
        scene_type: Type of scene (battle, dialogue, cultivation, etc.)
        content: The example text content
        techniques: List of writing techniques used
        quality_score: Human-rated quality (1-5)
        source_novel_id: Original novel this came from
        source_chapter: Chapter number
        tags: Optional tags for categorization
        usage_count: How many times this example has been referenced
        created_at: When added to library
        updated_at: Last modification time
    """

    __tablename__ = "writing_examples"

    id = Column(Integer, primary_key=True, index=True)
    genre = Column(String(50), nullable=False, index=True)
    scene_type = Column(String(50), nullable=False, index=True)
    content = Column(Text, nullable=False)

    # Store techniques as JSON array
    techniques = Column(JSON, default=list)

    quality_score = Column(Float, default=0.0, index=True)
    source_novel_id = Column(Integer, ForeignKey("novels.id"), nullable=True)
    source_chapter = Column(Integer, nullable=True)

    # Store tags as JSON array
    tags = Column(JSON, default=list)

    usage_count = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    source_novel = relationship("Novel", back_populates="writing_examples")
