from sqlalchemy import Column, Integer, String, DateTime, Boolean, Text
from sqlalchemy.sql import func
from app.db.base import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    avatar_path = Column(String(500), nullable=True)  # Path to user avatar image
    bio = Column(Text, nullable=True)  # User biography
    reset_token = Column(String(255), nullable=True, index=True)  # Password reset token
    reset_token_expires = Column(DateTime(timezone=True), nullable=True)  # Reset token expiration
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    def __repr__(self):
        return f"<User(id={self.id}, username={self.username}, email={self.email}, is_active={self.is_active})>"
