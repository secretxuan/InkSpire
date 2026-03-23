from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional
from enum import Enum


class Genre(str, Enum):
    fantasy = "fantasy"
    sci_fi = "sci_fi"
    mystery = "mystery"
    romance = "romance"
    thriller = "thriller"
    horror = "horror"
    historical_fiction = "historical_fiction"
    literary_fiction = "literary_fiction"
    young_adult = "young_adult"
    adventure = "adventure"
    general_fiction = "general_fiction"


class NovelBase(BaseModel):
    title: Optional[str] = None
    genre: Optional[Genre] = None
    original_idea: str = Field(..., min_length=10, max_length=5000)


class NovelCreate(NovelBase):
    pass


class NovelUpdate(BaseModel):
    title: Optional[str] = None
    genre: Optional[Genre] = None


class NovelResponse(NovelBase):
    id: int
    user_id: int
    status: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class OutlineCreate(BaseModel):
    user_responses: Optional[dict] = None
    llm_provider: Optional[str] = None  # Will use DEFAULT_LLM_PROVIDER if not specified
    force: bool = False
    target_chapters: Optional[int] = Field(default=None, ge=1, le=500)


class OutlineUpdate(BaseModel):
    content: str = Field(..., min_length=10)
    total_chapters: Optional[int] = Field(default=None, ge=1, le=500)


class OutlineResponse(BaseModel):
    id: int
    novel_id: int
    content: str
    total_chapters: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ChapterCreate(BaseModel):
    chapter_number: int = Field(..., ge=1)
    additional_instructions: Optional[str] = None
    target_word_count: int = Field(3000, ge=500, le=10000)
    llm_provider: Optional[str] = None  # Will use DEFAULT_LLM_PROVIDER if not specified


class ChapterUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None


class ChapterResponse(BaseModel):
    id: int
    novel_id: int
    chapter_number: int
    title: Optional[str]
    content: Optional[str]
    summary: Optional[str]
    word_count: int
    status: str
    version: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class GenerationRequest(BaseModel):
    llm_provider: Optional[str] = None  # Will use DEFAULT_LLM_PROVIDER if not specified
    target_word_count: int = Field(3000, ge=500, le=10000)
    additional_instructions: Optional[str] = None


class TaskResponse(BaseModel):
    id: int
    novel_id: int
    chapter_id: Optional[int]
    task_type: str
    status: str
    llm_provider: Optional[str]
    llm_model: Optional[str]
    tokens_used: int
    error_message: Optional[str]
    started_at: Optional[datetime]
    completed_at: Optional[datetime]
    created_at: datetime

    class Config:
        from_attributes = True
