"""
Search endpoints for novels and chapters
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, or_, and_
from typing import List, Optional

from app.db.session import get_db
from app.models.user import User
from app.models.novel import Novel
from app.models.chapter import Chapter
from app.core.security import get_current_active_user
from app.schemas.novel import NovelResponse, ChapterResponse

router = APIRouter()


@router.get("/novels", response_model=List[NovelResponse])
async def search_novels(
    q: str = Query(..., min_length=2, description="Search query"),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
    skip: int = 0,
    limit: int = 20
):
    """Search novels by title and content"""
    # Build search query
    search_pattern = f"%{q}%"

    result = await db.execute(
        select(Novel)
        .where(
            and_(
                Novel.user_id == current_user.id,
                or_(
                    Novel.title.ilike(search_pattern),
                    Novel.original_idea.ilike(search_pattern)
                )
            )
        )
        .order_by(Novel.updated_at.desc())
        .offset(skip)
        .limit(limit)
    )
    novels = result.scalars().all()
    return novels


@router.get("/chapters", response_model=List[ChapterResponse])
async def search_chapters(
    q: str = Query(..., min_length=2, description="Search query"),
    novel_id: Optional[int] = Query(None, description="Filter by novel ID"),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
    skip: int = 0,
    limit: int = 20
):
    """Search chapters by title and content"""
    # Build search query
    search_pattern = f"%{q}%"

    # Base query with novel ownership check
    query = select(Chapter).join(Novel).where(
        and_(
            Novel.user_id == current_user.id,
            or_(
                Chapter.title.ilike(search_pattern),
                Chapter.content.ilike(search_pattern)
            )
        )
    )

    # Add novel filter if specified
    if novel_id:
        query = query.where(Chapter.novel_id == novel_id)

    query = query.order_by(Chapter.updated_at.desc()).offset(skip).limit(limit)

    result = await db.execute(query)
    chapters = result.scalars().all()
    return chapters
