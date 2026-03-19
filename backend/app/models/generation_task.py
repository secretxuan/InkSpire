from sqlalchemy import Column, Integer, String, Text, ForeignKey, DateTime, Enum, JSON
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.db.base import Base
import enum


class TaskType(enum.Enum):
    outline = "outline"
    chapter = "chapter"
    summary = "summary"


class TaskStatus(enum.Enum):
    pending = "pending"
    processing = "processing"
    completed = "completed"
    failed = "failed"


class GenerationTask(Base):
    __tablename__ = "generation_tasks"

    id = Column(Integer, primary_key=True, index=True)
    novel_id = Column(Integer, ForeignKey("novels.id", ondelete="CASCADE"), nullable=False, index=True)
    chapter_id = Column(Integer, ForeignKey("chapters.id", ondelete="SET NULL"), nullable=True)
    task_type = Column(Enum(TaskType), nullable=False)
    status = Column(Enum(TaskStatus), default=TaskStatus.pending, nullable=False)
    llm_provider = Column(String(50), nullable=True)  # claude, openai, etc.
    llm_model = Column(String(100), nullable=True)  # claude-3-opus-20240229, gpt-4, etc.
    tokens_used = Column(Integer, default=0)
    error_message = Column(Text, nullable=True)
    task_metadata = Column(JSON, nullable=True)  # Additional task-specific data
    started_at = Column(DateTime(timezone=True), nullable=True)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    # Relationships
    novel = relationship("Novel", back_populates="generation_tasks")
    chapter = relationship("Chapter")

    def __repr__(self):
        return f"<GenerationTask(id={self.id}, task_type={self.task_type}, status={self.status}, llm_provider={self.llm_provider})>"
