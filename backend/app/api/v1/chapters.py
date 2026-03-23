from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List

from app.db.session import get_db
from app.models.user import User
from app.models.novel import Novel
from app.models.chapter import Chapter
from app.schemas.novel import ChapterResponse, ChapterUpdate
from app.core.security import get_current_active_user
from app.utils.text_utils import calculate_mixed_word_count

router = APIRouter()


@router.get("/", response_model=List[ChapterResponse])
async def list_chapters(
    novel_id: int,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """List all chapters for a novel"""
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

    # Get chapters
    result = await db.execute(
        select(Chapter)
        .where(Chapter.novel_id == novel_id)
        .order_by(Chapter.chapter_number)
    )
    chapters = result.scalars().all()
    return chapters


@router.get("/{chapter_number}", response_model=ChapterResponse)
async def get_chapter(
    novel_id: int,
    chapter_number: int,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Get a specific chapter"""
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

    # Get chapter (order by id to handle potential duplicates)
    result = await db.execute(
        select(Chapter)
        .where(Chapter.novel_id == novel_id)
        .where(Chapter.chapter_number == chapter_number)
        .order_by(Chapter.id)
        .limit(1)
    )
    chapter = result.scalar_one_or_none()

    if not chapter:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chapter not found"
        )

    return chapter


@router.put("/{chapter_number}", response_model=ChapterResponse)
async def update_chapter(
    novel_id: int,
    chapter_number: int,
    chapter_update: ChapterUpdate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Update a chapter (manual editing)"""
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

    # Get chapter (order by id to handle potential duplicates)
    result = await db.execute(
        select(Chapter)
        .where(Chapter.novel_id == novel_id)
        .where(Chapter.chapter_number == chapter_number)
        .order_by(Chapter.id)
        .limit(1)
    )
    chapter = result.scalar_one_or_none()

    if not chapter:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chapter not found"
        )

    # Update fields
    if chapter_update.title is not None:
        chapter.title = chapter_update.title

    if chapter_update.content is not None:
        chapter.content = chapter_update.content
        chapter.word_count = calculate_mixed_word_count(chapter_update.content)
        chapter.version += 1  # Increment version for edits

    await db.commit()
    await db.refresh(chapter)
    return chapter


@router.post("/{chapter_number}/regenerate")
async def regenerate_chapter(
    novel_id: int,
    chapter_number: int,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Regenerate a chapter (creates new version)"""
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

    # Get chapter (order by id to handle potential duplicates)
    result = await db.execute(
        select(Chapter)
        .where(Chapter.novel_id == novel_id)
        .where(Chapter.chapter_number == chapter_number)
        .order_by(Chapter.id)
        .limit(1)
    )
    chapter = result.scalar_one_or_none()

    if not chapter:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chapter not found"
        )

    # Reset chapter status for regeneration
    chapter.status = "pending"
    chapter.version += 1

    await db.commit()

    return {"message": "Chapter ready for regeneration", "chapter_number": chapter_number, "version": chapter.version}
