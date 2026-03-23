from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from typing import Optional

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
from app.core.novel_generator import NovelGenerator, GenerationConflictError
from app.utils.streaming import stream_generation
import os

router = APIRouter()


def _is_mock_provider_blocked(provider: Optional[str]) -> bool:
    if not provider:
        return False
    allow_mock = os.getenv("ALLOW_MOCK_PROVIDER", "false").lower() in {"1", "true", "yes", "on"}
    return provider.lower() == "mock" and not allow_mock


def _raise_generation_http_error(exc: Exception, prefix: str) -> None:
    message = str(exc)
    lower = message.lower()

    if "timed out" in lower or "timeout" in lower:
        raise HTTPException(
            status_code=status.HTTP_504_GATEWAY_TIMEOUT,
            detail=f"{prefix}: Upstream LLM request timed out"
        )

    # Provider is misconfigured locally.
    if "api key not provided" in lower:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"{prefix}: LLM API key is not configured"
        )

    # Upstream provider auth failed (invalid key / forbidden).
    if "authorization failed" in lower or "forbidden" in lower or " 403 " in lower:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"{prefix}: Upstream LLM authorization failed"
        )

    # Upstream provider rate limits / quota.
    if "rate limit" in lower or "quota" in lower or " 429 " in lower:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"{prefix}: Upstream LLM rate limited"
        )

    raise HTTPException(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        detail=f"{prefix}: {message}"
    )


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

    # Default idempotent behavior; allow explicit override for regeneration.
    if novel.outline and not outline_data.force:
        return novel.outline

    # Generate outline
    generator = NovelGenerator(db)
    if _is_mock_provider_blocked(outline_data.llm_provider):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="llm_provider=mock is disabled in this environment"
        )

    try:
        outline_content = await generator.generate_outline(
            novel_id=novel_id,
            llm_provider=outline_data.llm_provider,
            user_responses=outline_data.user_responses,
            target_chapters=outline_data.target_chapters,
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

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        _raise_generation_http_error(e, "Failed to generate outline")


@router.post("/outline/stream")
async def generate_outline_stream(
    novel_id: int,
    outline_data: OutlineCreate,
    request: Request,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Generate a novel outline with SSE streaming."""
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

    if novel.outline and not outline_data.force:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Outline already exists for this novel"
        )

    generator = NovelGenerator(db)
    if _is_mock_provider_blocked(outline_data.llm_provider):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="llm_provider=mock is disabled in this environment"
        )

    try:
        stream = generator.generate_outline_stream(
            novel_id=novel_id,
            llm_provider=outline_data.llm_provider,
            user_responses=outline_data.user_responses,
            target_chapters=outline_data.target_chapters,
        )
        return await stream_generation(stream, request)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        _raise_generation_http_error(e, "Failed to stream outline")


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

    # Generate chapter
    generator = NovelGenerator(db)
    if _is_mock_provider_blocked(chapter_data.llm_provider):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="llm_provider=mock is disabled in this environment"
        )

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
        _raise_generation_http_error(e, "Failed to generate chapter")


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
    if _is_mock_provider_blocked(chapter_data.llm_provider):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="llm_provider=mock is disabled in this environment"
        )

    try:
        stream = generator.generate_chapter_stream(
            novel_id=novel_id,
            chapter_number=chapter_data.chapter_number,
            llm_provider=chapter_data.llm_provider,
            target_word_count=chapter_data.target_word_count,
            additional_instructions=chapter_data.additional_instructions,
        )

        return await stream_generation(stream, request)

    except GenerationConflictError as e:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(e)
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        _raise_generation_http_error(e, "Failed to stream chapter")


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
