from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from typing import List, Optional

from app.db.session import get_db
from app.models.user import User
from app.models.novel import Novel
from app.models.outline import Outline
from app.schemas.novel import NovelCreate, NovelUpdate, NovelResponse, OutlineResponse
from app.core.security import get_current_active_user

router = APIRouter()


@router.post("/", response_model=NovelResponse, status_code=status.HTTP_201_CREATED)
async def create_novel(
    novel: NovelCreate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Create a new novel"""
    db_novel = Novel(
        user_id=current_user.id,
        title=novel.title,
        genre=novel.genre.value if novel.genre else None,
        original_idea=novel.original_idea,
    )
    db.add(db_novel)
    await db.commit()
    await db.refresh(db_novel)
    return db_novel


@router.get("/", response_model=List[NovelResponse])
async def list_novels(
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
    skip: int = 0,
    limit: int = 50
):
    """List user's novels"""
    result = await db.execute(
        select(Novel)
        .where(Novel.user_id == current_user.id)
        .order_by(Novel.created_at.desc())
        .offset(skip)
        .limit(limit)
    )
    novels = result.scalars().all()
    return novels


@router.get("/{novel_id}", response_model=NovelResponse)
async def get_novel(
    novel_id: int,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Get novel details"""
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

    return novel


@router.put("/{novel_id}", response_model=NovelResponse)
async def update_novel(
    novel_id: int,
    novel_update: NovelUpdate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Update novel"""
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

    # Update fields
    if novel_update.title is not None:
        novel.title = novel_update.title
    if novel_update.genre is not None:
        novel.genre = novel_update.genre.value

    await db.commit()
    await db.refresh(novel)
    return novel


@router.delete("/{novel_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_novel(
    novel_id: int,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Delete novel"""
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

    await db.delete(novel)
    await db.commit()
    return None


@router.get("/{novel_id}/outline", response_model=OutlineResponse)
async def get_novel_outline(
    novel_id: int,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Get novel outline"""
    # Verify novel ownership and load outline
    result = await db.execute(
        select(Novel)
        .options(selectinload(Novel.outline))
        .where(Novel.id == novel_id)
        .where(Novel.user_id == current_user.id)
    )
    novel = result.scalar_one_or_none()

    if not novel:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Novel not found"
        )

    if not novel.outline:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Outline not found"
        )

    return novel.outline
