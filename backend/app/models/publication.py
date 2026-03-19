from sqlalchemy import Column, Integer, String, Text, ForeignKey, DateTime, Boolean
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.db.base import Base


class Publication(Base):
    __tablename__ = "publications"

    id = Column(Integer, primary_key=True, index=True)
    novel_id = Column(Integer, ForeignKey("novels.id", ondelete="CASCADE"), nullable=False, unique=True, index=True)
    published_title = Column(String(500), nullable=False)
    description = Column(Text, nullable=True)
    cover_image_url = Column(String(1000), nullable=True)
    view_count = Column(Integer, default=0)
    like_count = Column(Integer, default=0)
    is_published = Column(Boolean, default=False)
    published_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    # Relationships
    novel = relationship("Novel", back_populates="publication")
    comments = relationship("Comment", back_populates="publication", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Publication(id={self.id}, novel_id={self.novel_id}, published_title={self.published_title}, view_count={self.view_count})>"
