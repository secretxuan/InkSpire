import pytest
from unittest.mock import AsyncMock

from app.core.novel_generator import NovelGenerator, GenerationConflictError
from app.models.chapter import ChapterStatus
from app.utils.text_utils import calculate_mixed_word_count


class _Result:
    def __init__(self, chapter):
        self._chapter = chapter

    def scalar_one_or_none(self):
        return self._chapter


class _ChapterStub:
    def __init__(self, status, content=None):
        self.status = status
        self.content = content
        self.title = "t"
        self.summary = "s"
        self.word_count = 10


def test_calculate_mixed_word_count_handles_cn_and_en():
    text = "你好 world，这是 test 文本123"
    # Chinese characters: 6 -> 你好这是文本
    # English words: 2 -> world, test
    assert calculate_mixed_word_count(text) == 8


def test_calculate_mixed_word_count_empty():
    assert calculate_mixed_word_count("") == 0


@pytest.mark.asyncio
async def test_get_or_create_generation_chapter_conflict_when_generating():
    db = AsyncMock()
    db.execute = AsyncMock(return_value=_Result(_ChapterStub(ChapterStatus.generating)))

    generator = NovelGenerator(db)

    with pytest.raises(GenerationConflictError):
        await generator._get_or_create_generation_chapter(novel_id=1, chapter_number=2)


@pytest.mark.asyncio
async def test_get_or_create_generation_chapter_resets_failed_to_generating():
    chapter = _ChapterStub(ChapterStatus.failed, content="old")
    db = AsyncMock()
    db.execute = AsyncMock(return_value=_Result(chapter))
    db.commit = AsyncMock()
    db.refresh = AsyncMock()

    generator = NovelGenerator(db)
    result = await generator._get_or_create_generation_chapter(novel_id=1, chapter_number=3)

    assert result is chapter
    assert chapter.status == ChapterStatus.generating
    assert chapter.content is None
    assert chapter.title is None
    assert chapter.summary is None
    assert chapter.word_count == 0
