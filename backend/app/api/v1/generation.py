from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.db.session import get_db
from app.models.user import User
from app.models.novel import Novel
from app.models.chapter import Chapter
from app.models.generation_task import GenerationTask
from app.schemas.novel import (
    OutlineCreate,
    OutlineResponse,
    ChapterCreate,
    ChapterResponse,
    GenerationRequest,
    TaskResponse,
)
from app.core.security import get_current_active_user
from app.core.novel_generator import NovelGenerator
from app.utils.streaming import stream_generation

router = APIRouter()


@router.post("/outline", response_model=OutlineResponse)
async def generate_outline(
    novel_id: int,
    outline_data: OutlineCreate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Generate a novel outline"""
    # Verify novel ownership with eager loading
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

    # Check if outline already exists
    if novel.outline:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Outline already exists for this novel"
        )

    # Generate outline
    generator = NovelGenerator(db)
    try:
        outline_content = await generator.generate_outline(
            novel_id=novel_id,
            llm_provider=outline_data.llm_provider,
            user_responses=outline_data.user_responses,
        )

        # Get the created outline directly
        from app.models.outline import Outline
        result = await db.execute(
            select(Outline)
            .where(Outline.novel_id == novel_id)
        )
        outline = result.scalar_one_or_none()

        if not outline:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Outline was created but could not be retrieved"
            )

        return outline

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate outline: {str(e)}"
        )


@router.post("/chapter", response_model=ChapterResponse)
async def generate_chapter(
    novel_id: int,
    chapter_data: ChapterCreate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Generate a single chapter (non-streaming)"""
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

    # Check if outline exists
    if not novel.outline:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Novel must have an outline before generating chapters"
        )

    # Generate chapter
    generator = NovelGenerator(db)
    try:
        chapter_content = await generator.generate_chapter(
            novel_id=novel_id,
            chapter_number=chapter_data.chapter_number,
            llm_provider=chapter_data.llm_provider,
            target_word_count=chapter_data.target_word_count,
            additional_instructions=chapter_data.additional_instructions,
        )

        # Get the created chapter
        result = await db.execute(
            select(Chapter)
            .where(Chapter.novel_id == novel_id)
            .where(Chapter.chapter_number == chapter_data.chapter_number)
        )
        chapter = result.scalar_one_or_none()

        return chapter

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate chapter: {str(e)}"
        )


@router.post("/stream")
async def generate_chapter_stream(
    novel_id: int,
    chapter_data: ChapterCreate,
    request: Request,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Generate a chapter with SSE streaming"""
    # Verify novel ownership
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

    # Check if outline exists
    if not novel.outline:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Novel must have an outline before generating chapters"
        )

    # Stream generation
    import redis.asyncio as redis
    from app.config import settings

    redis_client = None
    if settings.REDIS_URL:
        try:
            redis_client = await redis.from_url(settings.REDIS_URL, encoding="utf-8", decode_responses=True)
        except Exception:
            pass  # Redis is optional

    generator = NovelGenerator(db, redis_client)

    try:
        stream = generator.generate_chapter_stream(
            novel_id=novel_id,
            chapter_number=chapter_data.chapter_number,
            llm_provider=chapter_data.llm_provider,
            target_word_count=chapter_data.target_word_count,
            additional_instructions=chapter_data.additional_instructions,
        )

        return await stream_generation(stream, request)

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to stream chapter: {str(e)}"
        )


@router.get("/tasks/{task_id}", response_model=TaskResponse)
async def get_task_status(
    task_id: int,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Get generation task status"""
    # Verify task belongs to user's novel
    result = await db.execute(
        select(GenerationTask, Novel)
        .join(Novel, GenerationTask.novel_id == Novel.id)
        .where(GenerationTask.id == task_id)
        .where(Novel.user_id == current_user.id)
    )
    row = result.first()

    if not row:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )

    task, _ = row
    return task
