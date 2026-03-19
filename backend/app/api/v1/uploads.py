"""
File upload endpoints for novel covers and user avatars
"""

from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import Optional
import os
import uuid
from pathlib import Path

from app.db.session import get_db
from app.models.user import User
from app.models.novel import Novel
from app.core.security import get_current_active_user

router = APIRouter()

# Allowed file extensions
ALLOWED_IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".gif", ".webp"}
MAX_FILE_SIZE = 5 * 1024 * 1024  # 5MB

# Upload directories
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

NOVEL_COVER_DIR = UPLOAD_DIR / "novel_covers"
USER_AVATAR_DIR = UPLOAD_DIR / "user_avatars"

NOVEL_COVER_DIR.mkdir(exist_ok=True)
USER_AVATAR_DIR.mkdir(exist_ok=True)


def validate_image_file(file: UploadFile) -> None:
    """Validate uploaded image file"""
    if not file.filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No filename provided"
        )

    # Check file extension
    file_ext = Path(file.filename).suffix.lower()
    if file_ext not in ALLOWED_IMAGE_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid file type. Allowed: {', '.join(ALLOWED_IMAGE_EXTENSIONS)}"
        )

    # Check file size
    file.file.seek(0, 2)  # Seek to end
    file_size = file.file.tell()
    file.file.seek(0)  # Reset to beginning

    if file_size > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File too large. Maximum size: {MAX_FILE_SIZE / (1024*1024)}MB"
        )


@router.post("/novel-cover/{novel_id}")
async def upload_novel_cover(
    novel_id: int,
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Upload a cover image for a novel"""
    # Verify novel ownership
    result = await db.execute(
        select(Novel)
        .where(Novel.id == novel_id)
        .where(Novel.user_id == current_user.id)
    )
    novel = result.scalar_one_or_none()

    if not novel:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Novel not found"
        )

    # Validate file
    validate_image_file(file)

    # Generate unique filename
    file_ext = Path(file.filename).suffix.lower()
    unique_filename = f"{uuid.uuid4()}{file_ext}"
    file_path = NOVEL_COVER_DIR / unique_filename

    # Save file
    try:
        contents = await file.read()
        with open(file_path, "wb") as f:
            f.write(contents)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to save file: {str(e)}"
        )

    # Update novel with cover path
    novel.cover_image_path = str(file_path)
    await db.commit()

    return {
        "message": "Cover uploaded successfully",
        "cover_url": f"/uploads/novel_covers/{unique_filename}"
    }


@router.post("/user-avatar")
async def upload_user_avatar(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Upload an avatar image for the current user"""
    # Validate file
    validate_image_file(file)

    # Generate unique filename
    file_ext = Path(file.filename).suffix.lower()
    unique_filename = f"{uuid.uuid4()}{file_ext}"
    file_path = USER_AVATAR_DIR / unique_filename

    # Save file
    try:
        contents = await file.read()
        with open(file_path, "wb") as f:
            f.write(contents)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to save file: {str(e)}"
        )

    # Delete old avatar if exists
    if current_user.avatar_path:
        old_avatar_path = Path(current_user.avatar_path)
        if old_avatar_path.exists():
            try:
                old_avatar_path.unlink()
            except Exception:
                pass  # Ignore errors when deleting old file

    # Update user with avatar path
    current_user.avatar_path = str(file_path)
    await db.commit()

    return {
        "message": "Avatar uploaded successfully",
        "avatar_url": f"/uploads/user_avatars/{unique_filename}"
    }


@router.delete("/user-avatar")
async def delete_user_avatar(
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Delete current user's avatar"""
    if not current_user.avatar_path:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No avatar found"
        )

    # Delete file
    avatar_path = Path(current_user.avatar_path)
    if avatar_path.exists():
        try:
            avatar_path.unlink()
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to delete file: {str(e)}"
            )

    # Update user
    current_user.avatar_path = None
    await db.commit()

    return {"message": "Avatar deleted successfully"}
