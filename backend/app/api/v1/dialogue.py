from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List, Optional
from pydantic import BaseModel

from app.db.session import get_db
from app.models.user import User
from app.models.novel import Novel
from app.models.outline import Outline
from app.core.dialogue_manager import DialogueManager
from app.core.security import get_current_active_user

router = APIRouter()


class DialogueStartResponse(BaseModel):
    questions: List[str]


class DialogueMessage(BaseModel):
    question: str
    answer: str


class DialogueResponse(BaseModel):
    follow_up_question: Optional[str] = None
    dialogue_complete: bool = False


class DialogueEndResponse(BaseModel):
    brief_outline: str
    message: str


class ConfirmOutlineRequest(BaseModel):
    target_chapters: Optional[int] = None


@router.post("/start", response_model=DialogueStartResponse)
async def start_dialogue(
    novel_id: int,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Start clarification dialogue for a novel"""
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

    # Idempotency and final consistency guard: do not regenerate outline if it already exists.
    outline_result = await db.execute(
        select(Outline).where(Outline.novel_id == novel_id)
    )
    existing_outline = outline_result.scalar_one_or_none()
    if existing_outline:
        return {
            "message": "Detailed outline already exists",
            "outline_id": existing_outline.id,
            "outline_generated": True,
        }

    # Start dialogue
    manager = DialogueManager(db)
    try:
        questions = await manager.start_dialogue(novel_id)
        return {"questions": questions}
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to start dialogue: {str(e)}"
        )


@router.post("/message", response_model=DialogueResponse)
async def send_dialogue_message(
    novel_id: int,
    message: DialogueMessage,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Send a message in the dialogue"""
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

    # Process response
    manager = DialogueManager(db)
    try:
        follow_up = await manager.process_response(
            novel_id=novel_id,
            question=message.question,
            answer=message.answer
        )

        if follow_up is None:
            return {
                "follow_up_question": None,
                "dialogue_complete": True
            }
        else:
            return {
                "follow_up_question": follow_up,
                "dialogue_complete": False
            }

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to process message: {str(e)}"
        )


@router.post("/end", response_model=DialogueEndResponse)
async def end_dialogue(
    novel_id: int,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """End dialogue and generate brief outline for user confirmation"""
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

    # End dialogue and generate brief outline
    manager = DialogueManager(db)
    try:
        brief_outline = await manager.end_dialogue(novel_id)
        return {
            "brief_outline": brief_outline,
            "message": "Brief outline generated. Please confirm before generating detailed outline."
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to end dialogue: {str(e)}"
        )


@router.post("/confirm")
async def confirm_outline(
    novel_id: int,
    payload: Optional[ConfirmOutlineRequest] = None,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Confirm brief outline and trigger detailed outline generation"""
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

    # Update status to trigger outline generation
    from app.models.novel import NovelStatus
    novel.status = NovelStatus.outlining
    await db.commit()

    # Trigger outline generation
    from app.core.novel_generator import NovelGenerator
    generator = NovelGenerator(db)

    try:
        # Get user responses
        import json
        user_responses = json.loads(novel.user_responses) if novel.user_responses else {}
        if payload and payload.target_chapters is not None:
            user_responses["__target_chapters"] = payload.target_chapters
            novel.user_responses = json.dumps(user_responses)
            await db.commit()

        # Generate outline
        outline_content = await generator.generate_outline(
            novel_id=novel_id,
            user_responses=user_responses,
            target_chapters=payload.target_chapters if payload else None,
        )

        outline_result = await db.execute(
            select(Outline).where(Outline.novel_id == novel_id)
        )
        outline = outline_result.scalar_one_or_none()

        return {
            "message": "Detailed outline generated successfully",
            "outline_id": outline.id if outline else None,
            "outline_generated": bool(outline_content)
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate outline: {str(e)}"
        )


@router.get("/summary")
async def get_dialogue_summary(
    novel_id: int,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Get dialogue summary"""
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

    # Get summary
    manager = DialogueManager(db)
    try:
        summary = await manager.get_dialogue_summary(novel_id)
        return summary
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get dialogue summary: {str(e)}"
        )
