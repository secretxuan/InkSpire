"""
Export endpoints for novels in various formats (PDF, EPUB, TXT)
"""

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import Response, StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import Optional
import io

from app.db.session import get_db
from app.models.user import User
from app.models.novel import Novel
from app.models.chapter import Chapter
from app.core.security import get_current_active_user

router = APIRouter()


async def get_novel_with_chapters(
    novel_id: int,
    user: User,
    db: AsyncSession
) -> tuple[Novel, list[Chapter]]:
    """Get novel with all chapters, verifying ownership"""
    # Get novel
    result = await db.execute(
        select(Novel)
        .where(Novel.id == novel_id)
        .where(Novel.user_id == user.id)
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
        .where(Chapter.status == "completed")
        .order_by(Chapter.chapter_number)
    )
    chapters = result.scalars().all()

    return novel, chapters


def format_txt(novel: Novel, chapters: list[Chapter]) -> str:
    """Format novel as plain text"""
    lines = [
        novel.title or "Untitled",
        "=" * len(novel.title or "Untitled"),
        "",
        f"Genre: {novel.genre or 'N/A'}",
        f"Total Chapters: {len(chapters)}",
        "",
        "=" * 50,
        "",
    ]

    for chapter in chapters:
        lines.extend([
            f"Chapter {chapter.chapter_number}: {chapter.title or ''}",
            "-" * 50,
            chapter.content or "",
            "",
            "=" * 50,
            "",
        ])

    return "\n".join(lines)


def format_html(novel: Novel, chapters: list[Chapter]) -> str:
    """Format novel as HTML"""
    html_parts = [
        "<!DOCTYPE html>",
        "<html>",
        "<head>",
        f"<title>{novel.title or 'Untitled'}</title>",
        "<meta charset='utf-8'>",
        "<style>",
        "body { font-family: Georgia, serif; max-width: 800px; margin: 0 auto; padding: 20px; line-height: 1.6; }",
        "h1 { text-align: center; }",
        ".meta { text-align: center; color: #666; margin-bottom: 40px; }",
        ".chapter { page-break-before: always; }",
        ".chapter-title { font-size: 1.5em; font-weight: bold; margin-top: 40px; }",
        "</style>",
        "</head>",
        "<body>",
        f"<h1>{novel.title or 'Untitled'}</h1>",
        f"<div class='meta'>",
        f"<p>Genre: {novel.genre or 'N/A'}</p>",
        f"<p>Total Chapters: {len(chapters)}</p>",
        f"</div>",
    ]

    for chapter in chapters:
        html_parts.extend([
            f"<div class='chapter'>",
            f"<h2 class='chapter-title'>Chapter {chapter.chapter_number}: {chapter.title or ''}</h2>",
            f"<div>{(chapter.content or '').replace(chr(10), '<br>')}</div>",
            f"</div>",
        ])

    html_parts.extend(["</body>", "</html>"])
    return "\n".join(html_parts)


@router.get("/{novel_id}/txt")
async def export_novel_txt(
    novel_id: int,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Export novel as plain text file"""
    novel, chapters = await get_novel_with_chapters(novel_id, current_user, db)

    if not chapters:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No completed chapters to export"
        )

    content = format_txt(novel, chapters)

    return Response(
        content=content,
        media_type="text/plain",
        headers={
            "Content-Disposition": f'attachment; filename="{(novel.title or "untitled")}.txt"'
        }
    )


@router.get("/{novel_id}/html")
async def export_novel_html(
    novel_id: int,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Export novel as HTML file"""
    novel, chapters = await get_novel_with_chapters(novel_id, current_user, db)

    if not chapters:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No completed chapters to export"
        )

    content = format_html(novel, chapters)

    return Response(
        content=content,
        media_type="text/html",
        headers={
            "Content-Disposition": f'attachment; filename="{(novel.title or "untitled")}.html"'
        }
    )


@router.get("/{novel_id}/markdown")
async def export_novel_markdown(
    novel_id: int,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Export novel as Markdown file"""
    novel, chapters = await get_novel_with_chapters(novel_id, current_user, db)

    if not chapters:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No completed chapters to export"
        )

    lines = [
        f"# {novel.title or 'Untitled'}",
        "",
        f"**Genre:** {novel.genre or 'N/A'}",
        f"**Total Chapters:** {len(chapters)}",
        "",
        "---",
        "",
    ]

    for chapter in chapters:
        lines.extend([
            f"## Chapter {chapter.chapter_number}: {chapter.title or ''}",
            "",
            chapter.content or "",
            "",
            "---",
            "",
        ])

    content = "\n".join(lines)

    return Response(
        content=content,
        media_type="text/markdown",
        headers={
            "Content-Disposition": f'attachment; filename="{(novel.title or "untitled")}.md"'
        }
    )
