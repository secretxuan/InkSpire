from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Enum
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.db.base import Base
import enum


class NovelStatus(enum.Enum):
    idea = "idea"
    dialogue = "dialogue"
    outlining = "outlining"
    writing = "writing"
    completed = "completed"
    published = "published"


class Novel(Base):
    __tablename__ = "novels"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String(500), nullable=True)
    genre = Column(String(100), nullable=True)
    original_idea = Column(Text, nullable=False)
    user_responses = Column(Text, nullable=True)  # JSON string of dialogue responses
    status = Column(Enum(NovelStatus), default=NovelStatus.idea, nullable=False)
    language = Column(String(10), default="en", nullable=False)  # 'en' or 'zh'
    cover_image_path = Column(String(500), nullable=True)  # Path to novel cover image
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    # Relationships
    user = relationship("User", backref="novels")
    outline = relationship("Outline", back_populates="novel", uselist=False, cascade="all, delete-orphan")
    chapters = relationship("Chapter", back_populates="novel", cascade="all, delete-orphan")
    generation_tasks = relationship("GenerationTask", back_populates="novel", cascade="all, delete-orphan")
    publication = relationship("Publication", back_populates="novel", uselist=False, cascade="all, delete-orphan")
    writing_examples = relationship("WritingExample", back_populates="source_novel")

    def __repr__(self):
        return f"<Novel(id={self.id}, title={self.title}, genre={self.genre}, status={self.status})>"
