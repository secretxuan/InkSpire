from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from typing import Any, Dict, List, Optional
from datetime import datetime
from pydantic import BaseModel, Field

from app.db.session import get_db
from app.models.user import User
from app.models.novel import Novel
from app.models.outline import Outline
from app.models.chapter import Chapter
from app.models.character import Character, CharacterRelationship, CharacterRole
from app.models.chapter_dependency import (
    ChapterDependency,
    DependencyType,
    Foreshadowing,
    ForeshadowingStatus,
)
from app.models.world_setting import WorldSetting, Timeline, SettingType
from app.schemas.novel import NovelCreate, NovelUpdate, NovelResponse, OutlineResponse, OutlineUpdate
from app.core.security import get_current_active_user

router = APIRouter()


class WorldSettingCreateRequest(BaseModel):
    name: str = Field(min_length=1, max_length=300)
    type: SettingType
    description: Optional[str] = None
    details: Optional[Dict[str, Any]] = None
    parent_setting_id: Optional[int] = None
    first_mentioned_chapter: Optional[int] = None
    related_chapters: Optional[List[int]] = None
    consistency_rules: Optional[Dict[str, Any]] = None
    notes: Optional[str] = None


class CharacterCreateRequest(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    role: CharacterRole = CharacterRole.SUPPORTING
    age: Optional[int] = None
    gender: Optional[str] = None
    appearance: Optional[str] = None
    personality: Optional[List[str]] = None
    background: Optional[str] = None
    occupation: Optional[str] = None
    motivation: Optional[str] = None
    goal: Optional[str] = None
    fear: Optional[str] = None
    first_appearance_chapter: Optional[int] = None
    notes: Optional[str] = None


class CharacterRelationshipCreateRequest(BaseModel):
    character_id: int
    related_character_id: int
    relationship_type: str = Field(min_length=1, max_length=100)
    description: Optional[str] = None
    intensity: int = Field(default=5, ge=1, le=10)
    status: str = Field(default="active", min_length=1, max_length=50)
    relationship_start_chapter: Optional[int] = None
    relationship_end_chapter: Optional[int] = None
    key_moments: Optional[List[str]] = None
    current_state: Optional[str] = None


class ChapterDependencyCreateRequest(BaseModel):
    from_chapter: int = Field(ge=1)
    to_chapter: int = Field(ge=1)
    dependency_type: DependencyType
    description: str = Field(min_length=1)
    strength: int = Field(default=5, ge=1, le=10)
    related_characters: Optional[List[str]] = None
    related_settings: Optional[List[str]] = None
    keywords: Optional[List[str]] = None
    notes: Optional[str] = None


class ResolveDependencyRequest(BaseModel):
    resolved_at_chapter: int = Field(ge=1)


class ForeshadowingCreateRequest(BaseModel):
    planted_chapter: int = Field(ge=1)
    description: str = Field(min_length=1)
    hint_type: Optional[str] = None
    importance: int = Field(default=5, ge=1, le=10)
    expected_payoff_chapter: Optional[int] = Field(default=None, ge=1)
    payoff_hint: Optional[str] = None
    related_characters: Optional[List[str]] = None
    related_objects: Optional[List[str]] = None
    is_critical: bool = False
    notes: Optional[str] = None


class ForeshadowingPayoffRequest(BaseModel):
    payoff_chapter: int = Field(ge=1)
    payoff_description: Optional[str] = None


async def _get_owned_novel(novel_id: int, user_id: int, db: AsyncSession) -> Novel:
    result = await db.execute(
        select(Novel)
        .where(Novel.id == novel_id)
        .where(Novel.user_id == user_id)
    )
    novel = result.scalar_one_or_none()
    if not novel:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Novel not found"
        )
    return novel


def _manual_meta() -> Dict[str, Any]:
    ts = datetime.utcnow().isoformat()
    return {
        "source": "manual",
        "decision_status": "accepted",
        "decision_created_at": ts,
        "decision_updated_at": ts,
    }


def _extract_decision_fields(meta: Optional[Dict[str, Any]]) -> Dict[str, Optional[str]]:
    meta = meta or {}
    return {
        "source": str(meta.get("source", "manual")),
        "decision_status": str(meta.get("decision_status", "accepted")),
        "decision_created_at": meta.get("decision_created_at"),
        "decision_updated_at": meta.get("decision_updated_at"),
    }


def _update_decision_meta(meta: Optional[Dict[str, Any]], status: str, reviewer_id: int) -> Dict[str, Any]:
    now = datetime.utcnow().isoformat()
    next_meta = dict(meta or {})
    next_meta["decision_status"] = status
    next_meta["decision_updated_at"] = now
    next_meta["decision_reviewed_by"] = reviewer_id
    return next_meta


def _importance_score(meta: Optional[Dict[str, Any]]) -> int:
    meta = meta or {}
    raw = meta.get("importance_score", 0)
    try:
        score = int(raw)
    except (TypeError, ValueError):
        score = 0
    return max(0, min(10, score))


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


@router.get("/{novel_id}/outline", response_model=OutlineResponse)
async def get_novel_outline(
    novel_id: int,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Get novel outline"""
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


@router.put("/{novel_id}/outline", response_model=OutlineResponse)
async def update_novel_outline(
    novel_id: int,
    payload: OutlineUpdate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Update novel outline content manually."""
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

    import re

    def infer_total_chapters(content: str) -> int:
        en_matches = [int(v) for v in re.findall(r"[Cc]hapter\s+(\d+)", content)]
        zh_matches = [int(v) for v in re.findall(r"第\s*(\d+)\s*章", content)]
        explicit = [int(v) for v in re.findall(r"(\d+)\s*[Cc]hapters?", content)]
        all_matches = en_matches + zh_matches
        if all_matches:
            return max(all_matches)
        if explicit:
            return explicit[0]
        return novel.outline.total_chapters or 20

    novel.outline.content = payload.content.strip()
    novel.outline.total_chapters = payload.total_chapters or infer_total_chapters(payload.content)

    await db.commit()
    await db.refresh(novel.outline)

    return novel.outline


@router.get("/{novel_id}/characters/{character_name}/appearances")
async def get_character_appearances(
    novel_id: int,
    character_name: str,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Get chapter appearances for a character name via full-text match on chapter content."""
    await _get_owned_novel(novel_id, current_user.id, db)

    result = await db.execute(
        select(Chapter)
        .where(Chapter.novel_id == novel_id)
        .where(Chapter.content.is_not(None))
        .order_by(Chapter.chapter_number)
    )
    chapters = result.scalars().all()

    appearances = []
    for chapter in chapters:
        if character_name not in (chapter.content or ""):
            continue
        snippet = chapter.content
        idx = snippet.find(character_name)
        start = max(0, idx - 40)
        end = min(len(snippet), idx + len(character_name) + 80)
        appearances.append({
            "chapter_number": chapter.chapter_number,
            "chapter_title": chapter.title,
            "snippet": snippet[start:end],
            "status": chapter.status.value if hasattr(chapter.status, "value") else str(chapter.status),
        })

    return {
        "character_name": character_name,
        "total_appearances": len(appearances),
        "appearances": appearances,
    }


@router.get("/{novel_id}/foreshadowings/unpaid")
async def get_unpaid_foreshadowings(
    novel_id: int,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Get unpaid foreshadowings for the novel."""
    await _get_owned_novel(novel_id, current_user.id, db)

    result = await db.execute(
        select(Foreshadowing)
        .where(Foreshadowing.novel_id == novel_id)
        .where(Foreshadowing.status == ForeshadowingStatus.UNPAID)
        .order_by(Foreshadowing.expected_payoff_chapter)
    )
    items = result.scalars().all()

    return {
        "total": len(items),
        "items": [
            {
                "id": item.id,
                "planted_chapter": item.planted_chapter,
                "description": item.description,
                "expected_payoff_chapter": item.expected_payoff_chapter,
                "importance": item.importance,
                "status": item.status.value if hasattr(item.status, "value") else str(item.status),
                "is_critical": item.is_critical,
                **_extract_decision_fields(item.foreshadowing_metadata),
            }
            for item in items
        ]
    }


@router.get("/{novel_id}/world-settings")
async def get_world_settings(
    novel_id: int,
    setting_type: Optional[SettingType] = None,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Get world settings with optional type filter."""
    await _get_owned_novel(novel_id, current_user.id, db)

    query = (
        select(WorldSetting)
        .where(WorldSetting.novel_id == novel_id)
        .order_by(WorldSetting.id)
    )
    if setting_type:
        query = query.where(WorldSetting.type == setting_type)

    result = await db.execute(query)
    items = result.scalars().all()

    return {
        "total": len(items),
        "items": [
            {
                "id": item.id,
                "name": item.name,
                "type": item.type.value if hasattr(item.type, "value") else str(item.type),
                "description": item.description,
                "details": item.details,
                "first_mentioned_chapter": item.first_mentioned_chapter,
                **_extract_decision_fields(item.setting_metadata),
            }
            for item in items
        ]
    }


@router.post("/{novel_id}/world-settings", status_code=status.HTTP_201_CREATED)
async def create_world_setting(
    novel_id: int,
    payload: WorldSettingCreateRequest,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Create a world setting for the novel."""
    await _get_owned_novel(novel_id, current_user.id, db)

    if payload.parent_setting_id is not None:
        parent_result = await db.execute(
            select(WorldSetting)
            .where(WorldSetting.id == payload.parent_setting_id)
            .where(WorldSetting.novel_id == novel_id)
        )
        parent = parent_result.scalar_one_or_none()
        if not parent:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="parent_setting_id does not belong to this novel"
            )
        level = (parent.level or 0) + 1
    else:
        level = 0

    item = WorldSetting(
        novel_id=novel_id,
        name=payload.name,
        type=payload.type,
        description=payload.description,
        details=payload.details,
        parent_setting_id=payload.parent_setting_id,
        level=level,
        first_mentioned_chapter=payload.first_mentioned_chapter,
        related_chapters=payload.related_chapters,
        consistency_rules=payload.consistency_rules,
        notes=payload.notes,
        setting_metadata=_manual_meta(),
    )
    db.add(item)
    await db.commit()
    await db.refresh(item)

    return {
        "id": item.id,
        "name": item.name,
        "type": item.type.value if hasattr(item.type, "value") else str(item.type),
        "description": item.description,
        "details": item.details,
        "parent_setting_id": item.parent_setting_id,
        "level": item.level,
    }


@router.get("/{novel_id}/characters")
async def get_characters(
    novel_id: int,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """List characters in a novel."""
    await _get_owned_novel(novel_id, current_user.id, db)
    result = await db.execute(
        select(Character)
        .where(Character.novel_id == novel_id)
        .order_by(Character.id)
    )
    items = result.scalars().all()
    items = sorted(
        items,
        key=lambda item: (
            _importance_score(item.character_metadata),
            -(item.first_appearance_chapter or 10**9),
            -item.id,
        ),
        reverse=True,
    )
    return {
        "total": len(items),
        "items": [
            {
                "id": item.id,
                "name": item.name,
                "role": item.role.value if hasattr(item.role, "value") else str(item.role),
                "first_appearance_chapter": item.first_appearance_chapter,
                "character_arc_status": item.character_arc_status,
                "importance_score": _importance_score(item.character_metadata),
                **_extract_decision_fields(item.character_metadata),
            }
            for item in items
        ]
    }


@router.post("/{novel_id}/characters", status_code=status.HTTP_201_CREATED)
async def create_character(
    novel_id: int,
    payload: CharacterCreateRequest,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Create or update a character by name in the novel."""
    await _get_owned_novel(novel_id, current_user.id, db)
    existing_result = await db.execute(
        select(Character)
        .where(Character.novel_id == novel_id)
        .where(Character.name == payload.name)
    )
    item = existing_result.scalar_one_or_none()

    if item is None:
        item = Character(novel_id=novel_id, name=payload.name)
        db.add(item)
    item.character_metadata = _manual_meta()

    item.role = payload.role
    item.age = payload.age
    item.gender = payload.gender
    item.appearance = payload.appearance
    item.personality = payload.personality
    item.background = payload.background
    item.occupation = payload.occupation
    item.motivation = payload.motivation
    item.goal = payload.goal
    item.fear = payload.fear
    item.first_appearance_chapter = payload.first_appearance_chapter
    item.notes = payload.notes

    await db.commit()
    await db.refresh(item)
    return {
        "id": item.id,
        "name": item.name,
        "role": item.role.value if hasattr(item.role, "value") else str(item.role),
        "first_appearance_chapter": item.first_appearance_chapter,
    }


@router.get("/{novel_id}/character-relationships")
async def get_character_relationships(
    novel_id: int,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """List character relationships in a novel."""
    await _get_owned_novel(novel_id, current_user.id, db)
    result = await db.execute(
        select(CharacterRelationship)
        .options(
            selectinload(CharacterRelationship.character),
            selectinload(CharacterRelationship.related_character),
        )
        .where(CharacterRelationship.novel_id == novel_id)
        .order_by(CharacterRelationship.intensity.desc(), CharacterRelationship.id.desc())
    )
    items = result.scalars().all()
    return {
        "total": len(items),
        "items": [
            {
                "id": item.id,
                "character_id": item.character_id,
                "character_name": item.character.name if item.character else None,
                "related_character_id": item.related_character_id,
                "related_character_name": item.related_character.name if item.related_character else None,
                "relationship_type": item.relationship_type,
                "intensity": item.intensity,
                "status": item.status,
                "start_chapter": item.relationship_start_chapter,
                "end_chapter": item.relationship_end_chapter,
            }
            for item in items
        ]
    }


@router.post("/{novel_id}/character-relationships", status_code=status.HTTP_201_CREATED)
async def create_character_relationship(
    novel_id: int,
    payload: CharacterRelationshipCreateRequest,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Create a relationship between two characters in the novel."""
    await _get_owned_novel(novel_id, current_user.id, db)

    chars_result = await db.execute(
        select(Character)
        .where(Character.novel_id == novel_id)
        .where(Character.id.in_([payload.character_id, payload.related_character_id]))
    )
    chars = chars_result.scalars().all()
    if len(chars) != 2:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="character_id and related_character_id must belong to this novel"
        )

    rel = CharacterRelationship(
        novel_id=novel_id,
        character_id=payload.character_id,
        related_character_id=payload.related_character_id,
        relationship_type=payload.relationship_type,
        description=payload.description,
        intensity=payload.intensity,
        status=payload.status,
        relationship_start_chapter=payload.relationship_start_chapter,
        relationship_end_chapter=payload.relationship_end_chapter,
        key_moments=payload.key_moments,
        current_state=payload.current_state,
    )
    db.add(rel)
    await db.commit()
    await db.refresh(rel)
    return {
        "id": rel.id,
        "character_id": rel.character_id,
        "related_character_id": rel.related_character_id,
        "relationship_type": rel.relationship_type,
        "intensity": rel.intensity,
        "status": rel.status,
    }


@router.get("/{novel_id}/chapter-dependencies")
async def get_chapter_dependencies(
    novel_id: int,
    chapter_number: Optional[int] = None,
    unresolved_only: bool = False,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """List chapter dependencies in a novel."""
    await _get_owned_novel(novel_id, current_user.id, db)
    query = select(ChapterDependency).where(ChapterDependency.novel_id == novel_id)

    if chapter_number is not None:
        query = query.where(ChapterDependency.to_chapter == chapter_number)
    if unresolved_only:
        query = query.where(ChapterDependency.is_resolved.is_(False))

    result = await db.execute(query.order_by(ChapterDependency.to_chapter, ChapterDependency.from_chapter))
    items = result.scalars().all()
    return {
        "total": len(items),
        "items": [
            {
                "id": item.id,
                "from_chapter": item.from_chapter,
                "to_chapter": item.to_chapter,
                "dependency_type": item.dependency_type.value if hasattr(item.dependency_type, "value") else str(item.dependency_type),
                "description": item.description,
                "strength": item.strength,
                "is_resolved": item.is_resolved,
                "resolved_at_chapter": item.resolved_at_chapter,
                **_extract_decision_fields(item.dependency_metadata),
            }
            for item in items
        ]
    }


@router.post("/{novel_id}/chapter-dependencies", status_code=status.HTTP_201_CREATED)
async def create_chapter_dependency(
    novel_id: int,
    payload: ChapterDependencyCreateRequest,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Create chapter dependency."""
    await _get_owned_novel(novel_id, current_user.id, db)
    item = ChapterDependency(
        novel_id=novel_id,
        from_chapter=payload.from_chapter,
        to_chapter=payload.to_chapter,
        dependency_type=payload.dependency_type,
        description=payload.description,
        strength=payload.strength,
        related_characters=payload.related_characters,
        related_settings=payload.related_settings,
        keywords=payload.keywords,
        notes=payload.notes,
        dependency_metadata=_manual_meta(),
    )
    db.add(item)
    await db.commit()
    await db.refresh(item)
    return {
        "id": item.id,
        "from_chapter": item.from_chapter,
        "to_chapter": item.to_chapter,
        "dependency_type": item.dependency_type.value if hasattr(item.dependency_type, "value") else str(item.dependency_type),
        "is_resolved": item.is_resolved,
    }


@router.patch("/{novel_id}/chapter-dependencies/{dependency_id}/resolve")
async def resolve_chapter_dependency(
    novel_id: int,
    dependency_id: int,
    payload: ResolveDependencyRequest,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Mark dependency as resolved."""
    await _get_owned_novel(novel_id, current_user.id, db)
    result = await db.execute(
        select(ChapterDependency)
        .where(ChapterDependency.id == dependency_id)
        .where(ChapterDependency.novel_id == novel_id)
    )
    item = result.scalar_one_or_none()
    if not item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Dependency not found")

    item.is_resolved = True
    item.resolved_at_chapter = payload.resolved_at_chapter
    await db.commit()
    await db.refresh(item)
    return {
        "id": item.id,
        "is_resolved": item.is_resolved,
        "resolved_at_chapter": item.resolved_at_chapter,
    }


@router.post("/{novel_id}/foreshadowings", status_code=status.HTTP_201_CREATED)
async def create_foreshadowing(
    novel_id: int,
    payload: ForeshadowingCreateRequest,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Create a foreshadowing item."""
    await _get_owned_novel(novel_id, current_user.id, db)
    item = Foreshadowing(
        novel_id=novel_id,
        planted_chapter=payload.planted_chapter,
        description=payload.description,
        hint_type=payload.hint_type,
        importance=payload.importance,
        expected_payoff_chapter=payload.expected_payoff_chapter,
        payoff_hint=payload.payoff_hint,
        status=ForeshadowingStatus.UNPAID,
        related_characters=payload.related_characters,
        related_objects=payload.related_objects,
        is_critical=payload.is_critical,
        notes=payload.notes,
        foreshadowing_metadata=_manual_meta(),
    )
    db.add(item)
    await db.commit()
    await db.refresh(item)
    return {
        "id": item.id,
        "planted_chapter": item.planted_chapter,
        "expected_payoff_chapter": item.expected_payoff_chapter,
        "status": item.status.value if hasattr(item.status, "value") else str(item.status),
    }


@router.patch("/{novel_id}/foreshadowings/{foreshadowing_id}/payoff")
async def mark_foreshadowing_payoff(
    novel_id: int,
    foreshadowing_id: int,
    payload: ForeshadowingPayoffRequest,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Mark a foreshadowing as paid off."""
    await _get_owned_novel(novel_id, current_user.id, db)
    result = await db.execute(
        select(Foreshadowing)
        .where(Foreshadowing.id == foreshadowing_id)
        .where(Foreshadowing.novel_id == novel_id)
    )
    item = result.scalar_one_or_none()
    if not item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Foreshadowing not found")

    item.status = ForeshadowingStatus.PAID
    item.payoff_chapter = payload.payoff_chapter
    item.payoff_description = payload.payoff_description
    await db.commit()
    await db.refresh(item)
    return {
        "id": item.id,
        "status": item.status.value if hasattr(item.status, "value") else str(item.status),
        "payoff_chapter": item.payoff_chapter,
    }


@router.get("/{novel_id}/timeline")
async def get_timeline(
    novel_id: int,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Get timeline events for the novel."""
    await _get_owned_novel(novel_id, current_user.id, db)

    result = await db.execute(
        select(Timeline)
        .where(Timeline.novel_id == novel_id)
        .order_by(Timeline.chronological_order, Timeline.chapter_number)
    )
    items = result.scalars().all()

    return {
        "total": len(items),
        "items": [
            {
                "id": item.id,
                "event_name": item.event_name,
                "event_type": item.event_type,
                "description": item.description,
                "story_time": item.story_time,
                "chronological_order": item.chronological_order,
                "chapter_number": item.chapter_number,
                "impact_level": item.impact_level,
            }
            for item in items
        ]
    }


@router.get("/{novel_id}/story-manager/decisions")
async def get_story_manager_decisions(
    novel_id: int,
    chapter_number: int,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Get model-applied story manager decisions for a chapter."""
    await _get_owned_novel(novel_id, current_user.id, db)

    characters_result = await db.execute(
        select(Character)
        .where(Character.novel_id == novel_id)
        .where(Character.first_appearance_chapter == chapter_number)
        .order_by(Character.id.desc())
        .limit(20)
    )
    characters = characters_result.scalars().all()

    settings_result = await db.execute(
        select(WorldSetting)
        .where(WorldSetting.novel_id == novel_id)
        .where(WorldSetting.first_mentioned_chapter == chapter_number)
        .order_by(WorldSetting.id.desc())
        .limit(20)
    )
    settings = settings_result.scalars().all()

    foreshadowings_result = await db.execute(
        select(Foreshadowing)
        .where(Foreshadowing.novel_id == novel_id)
        .where(Foreshadowing.planted_chapter == chapter_number)
        .order_by(Foreshadowing.id.desc())
        .limit(20)
    )
    foreshadowings = foreshadowings_result.scalars().all()

    dependencies_result = await db.execute(
        select(ChapterDependency)
        .where(ChapterDependency.novel_id == novel_id)
        .where(ChapterDependency.from_chapter == chapter_number)
        .order_by(ChapterDependency.id.desc())
        .limit(20)
    )
    dependencies = dependencies_result.scalars().all()

    return {
        "chapter_number": chapter_number,
        "characters": [
            {
                "id": c.id,
                "name": c.name,
                "role": c.role.value if hasattr(c.role, "value") else str(c.role),
                **_extract_decision_fields(c.character_metadata),
            }
            for c in characters
        ],
        "world_settings": [
            {
                "id": s.id,
                "name": s.name,
                "type": s.type.value if hasattr(s.type, "value") else str(s.type),
                "description": s.description,
                **_extract_decision_fields(s.setting_metadata),
            }
            for s in settings
        ],
        "foreshadowings": [
            {
                "id": f.id,
                "description": f.description,
                "expected_payoff_chapter": f.expected_payoff_chapter,
                "importance": f.importance,
                **_extract_decision_fields(f.foreshadowing_metadata),
            }
            for f in foreshadowings
        ],
        "dependencies": [
            {
                "id": d.id,
                "to_chapter": d.to_chapter,
                "dependency_type": d.dependency_type.value if hasattr(d.dependency_type, "value") else str(d.dependency_type),
                "description": d.description,
                **_extract_decision_fields(d.dependency_metadata),
            }
            for d in dependencies
        ],
    }


@router.get("/{novel_id}/story-manager/decision-logs")
async def get_story_manager_decision_logs(
    novel_id: int,
    chapter_number: Optional[int] = None,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Get timeline-style logs for AI/manual story-manager decisions."""
    await _get_owned_novel(novel_id, current_user.id, db)

    logs: List[Dict[str, Any]] = []

    char_query = select(Character).where(Character.novel_id == novel_id)
    if chapter_number is not None:
        char_query = char_query.where(Character.first_appearance_chapter == chapter_number)
    chars = (await db.execute(char_query.order_by(Character.id.desc()).limit(100))).scalars().all()
    for c in chars:
        fields = _extract_decision_fields(c.character_metadata)
        logs.append({
            "entity_type": "character",
            "entity_id": c.id,
            "title": c.name,
            "chapter_number": c.first_appearance_chapter,
            **fields,
        })

    setting_query = select(WorldSetting).where(WorldSetting.novel_id == novel_id)
    if chapter_number is not None:
        setting_query = setting_query.where(WorldSetting.first_mentioned_chapter == chapter_number)
    settings = (await db.execute(setting_query.order_by(WorldSetting.id.desc()).limit(100))).scalars().all()
    for s in settings:
        fields = _extract_decision_fields(s.setting_metadata)
        logs.append({
            "entity_type": "world_setting",
            "entity_id": s.id,
            "title": s.name,
            "chapter_number": s.first_mentioned_chapter,
            **fields,
        })

    fs_query = select(Foreshadowing).where(Foreshadowing.novel_id == novel_id)
    if chapter_number is not None:
        fs_query = fs_query.where(Foreshadowing.planted_chapter == chapter_number)
    fss = (await db.execute(fs_query.order_by(Foreshadowing.id.desc()).limit(100))).scalars().all()
    for f in fss:
        fields = _extract_decision_fields(f.foreshadowing_metadata)
        logs.append({
            "entity_type": "foreshadowing",
            "entity_id": f.id,
            "title": f.description[:80],
            "chapter_number": f.planted_chapter,
            **fields,
        })

    dep_query = select(ChapterDependency).where(ChapterDependency.novel_id == novel_id)
    if chapter_number is not None:
        dep_query = dep_query.where(ChapterDependency.from_chapter == chapter_number)
    deps = (await db.execute(dep_query.order_by(ChapterDependency.id.desc()).limit(100))).scalars().all()
    for d in deps:
        fields = _extract_decision_fields(d.dependency_metadata)
        logs.append({
            "entity_type": "dependency",
            "entity_id": d.id,
            "title": d.description[:80],
            "chapter_number": d.from_chapter,
            **fields,
        })

    logs.sort(key=lambda x: (x.get("decision_updated_at") or "", x.get("entity_id", 0)), reverse=True)
    return {"total": len(logs), "items": logs}


async def _load_story_entity(db: AsyncSession, entity_type: str, entity_id: int, novel_id: int):
    if entity_type == "character":
        result = await db.execute(select(Character).where(Character.id == entity_id).where(Character.novel_id == novel_id))
        return result.scalar_one_or_none(), "character_metadata"
    if entity_type == "world_setting":
        result = await db.execute(select(WorldSetting).where(WorldSetting.id == entity_id).where(WorldSetting.novel_id == novel_id))
        return result.scalar_one_or_none(), "setting_metadata"
    if entity_type == "foreshadowing":
        result = await db.execute(select(Foreshadowing).where(Foreshadowing.id == entity_id).where(Foreshadowing.novel_id == novel_id))
        return result.scalar_one_or_none(), "foreshadowing_metadata"
    if entity_type == "dependency":
        result = await db.execute(select(ChapterDependency).where(ChapterDependency.id == entity_id).where(ChapterDependency.novel_id == novel_id))
        return result.scalar_one_or_none(), "dependency_metadata"
    return None, ""


@router.post("/{novel_id}/story-manager/decisions/{entity_type}/{entity_id}/accept")
async def accept_story_manager_decision(
    novel_id: int,
    entity_type: str,
    entity_id: int,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    await _get_owned_novel(novel_id, current_user.id, db)
    entity, meta_field = await _load_story_entity(db, entity_type, entity_id, novel_id)
    if not entity:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Decision target not found")

    meta = getattr(entity, meta_field) or {}
    setattr(entity, meta_field, _update_decision_meta(meta, "accepted", current_user.id))
    await db.commit()
    return {"entity_type": entity_type, "entity_id": entity_id, "decision_status": "accepted"}


@router.post("/{novel_id}/story-manager/decisions/{entity_type}/{entity_id}/reject")
async def reject_story_manager_decision(
    novel_id: int,
    entity_type: str,
    entity_id: int,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    await _get_owned_novel(novel_id, current_user.id, db)
    entity, meta_field = await _load_story_entity(db, entity_type, entity_id, novel_id)
    if not entity:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Decision target not found")

    meta = getattr(entity, meta_field) or {}
    source = str(meta.get("source", "manual"))

    if source == "ai":
        await db.delete(entity)
    else:
        setattr(entity, meta_field, _update_decision_meta(meta, "rejected", current_user.id))

    await db.commit()
    return {"entity_type": entity_type, "entity_id": entity_id, "decision_status": "rejected"}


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


