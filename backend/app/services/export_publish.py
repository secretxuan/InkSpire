"""
Content Export and Publishing System

This system provides comprehensive export and publishing capabilities
for distributing novels in multiple formats.
"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from io import BytesIO
import urllib.parse

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_


class ExportFormat(str, Enum):
    """Supported export formats"""
    PDF = "pdf"
    EPUB = "epub"
    DOCX = "docx"
    TXT = "txt"
    HTML = "html"
    MARKDOWN = "md"


@dataclass
class ExportResult:
    """Result of export operation"""
    format: ExportFormat
    content: Optional[bytes]
    file_size: int
    success: bool
    error: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Publication:
    """Published novel"""
    id: int
    novel_id: int
    user_id: int
    title: str
    description: Optional[str]
    status: str  # draft, published, archived
    created_at: datetime
    published_at: Optional[datetime] = None
    seo_metadata: Dict[str, Any] = field(default_factory=dict)
    platforms: Dict[str, str] = field(default_factory=dict)  # platform -> URL

    def publish(self):
        """Publish the publication"""
        self.status = "published"
        self.published_at = datetime.utcnow()

    def archive(self):
        """Archive the publication"""
        self.status = "archived"


class PDFExporter:
    """Export to PDF format"""

    def generate(
        self,
        title: str,
        author: str,
        chapters: List[Dict[str, str]],
        options: Dict[str, Any]
    ) -> bytes:
        """
        Generate PDF content

        Args:
            title: Novel title
            author: Author name
            chapters: List of chapters
            options: Export options

        Returns:
            PDF content as bytes
        """
        # In real system, use reportlab or similar
        # For now, return simple PDF-like content

        content_parts = [
            f"Title: {title}\n",
            f"Author: {author}\n",
            f"\nGenerated: {datetime.utcnow().strftime('%Y-%m-%d')}\n",
            "\n" + "="*50 + "\n\n"
        ]

        for i, chapter in enumerate(chapters, 1):
            content_parts.append(f"Chapter {i}: {chapter['title']}\n\n")
            content_parts.append(chapter['content'])
            content_parts.append("\n\n" + "-" * 30 + "\n\n")

        content = "".join(content_parts)

        # In real system, convert to actual PDF
        # For now, return as bytes
        return content.encode('utf-8')


class EPUBExporter:
    """Export to EPUB format"""

    def generate(
        self,
        title: str,
        author: str,
        chapters: List[Dict[str, str]],
        options: Dict[str, Any]
    ) -> bytes:
        """
        Generate EPUB content

        Args:
            title: Novel title
            author: Author name
            chapters: List of chapters
            options: Export options

        Returns:
            EPUB content as bytes
        """
        # In real system, use ebooklib or similar
        # For now, return EPUB-like structure

        content_parts = [
            "EPUB",  # Magic number
            f"Title: {title}",
            f"Author: {author}",
            f"Chapters: {len(chapters)}",
            "---",
        ]

        for i, chapter in enumerate(chapters, 1):
            content_parts.append(f"Chapter {i}: {chapter['title']}")
            content_parts.append(chapter['content'])

        content = "\n".join(content_parts)

        return content.encode('utf-8')


class DOCXExporter:
    """Export to DOCX format"""

    def generate(
        self,
        title: str,
        author: str,
        chapters: List[Dict[str, str]],
        options: Dict[str, Any]
    ) -> bytes:
        """
        Generate DOCX content

        Args:
            title: Novel title
            author: Author name
            chapters: List of chapters
            options: Export options

        Returns:
            DOCX content as bytes
        """
        # In real system, use python-docx
        # For now, return DOCX-like content

        content_parts = [
            f"# {title}",
            f"By {author}",
            f"\nGenerated: {datetime.utcnow().strftime('%Y-%m-%d')}\n",
            "\n"
        ]

        for i, chapter in enumerate(chapters, 1):
            content_parts.append(f"## {chapter['title']}\n\n")
            content_parts.append(chapter['content'])
            content_parts.append("\n\n")

        content = "".join(content_parts)

        return content.encode('utf-8')


class ExportEngine:
    """
    Main export engine

    Features:
    - Multi-format export (PDF, EPUB, DOCX, TXT, HTML, Markdown)
    - Format-specific optimization
    - Custom export options
    - Batch export support
    """

    def __init__(self):
        self.pdf_exporter = PDFExporter()
        self.epub_exporter = EPUBExporter()
        self.docx_exporter = DOCXExporter()

    def export(
        self,
        novel_data: Dict[str, Any],
        format: ExportFormat,
        options: Optional[Dict[str, Any]] = None
    ) -> ExportResult:
        """
        Export novel to specified format

        Args:
            novel_data: Novel data (title, author, chapters)
            format: Target format
            options: Export options

        Returns:
            Export result
        """
        try:
            title = novel_data.get("title", "Untitled")
            author = novel_data.get("author", "Unknown")
            chapters = novel_data.get("chapters", [])

            if not chapters:
                return ExportResult(
                    format=format,
                    content=None,
                    file_size=0,
                    success=False,
                    error="No chapters to export"
                )

            # Route to appropriate exporter
            if format == ExportFormat.PDF:
                content = self.pdf_exporter.generate(title, author, chapters, options or {})
            elif format == ExportFormat.EPUB:
                content = self.epub_exporter.generate(title, author, chapters, options or {})
            elif format == ExportFormat.DOCX:
                content = self.docx_exporter.generate(title, author, chapters, options or {})
            elif format == ExportFormat.TXT:
                content = self._export_txt(title, author, chapters)
            elif format == ExportFormat.HTML:
                content = self._export_html(title, author, chapters)
            elif format == ExportFormat.MARKDOWN:
                content = self._export_markdown(title, author, chapters)
            else:
                return ExportResult(
                    format=format,
                    content=None,
                    file_size=0,
                    success=False,
                    error=f"Unsupported format: {format}"
                )

            return ExportResult(
                format=format,
                content=content,
                file_size=len(content),
                success=True,
                metadata=self._generate_metadata(format, novel_data)
            )

        except Exception as e:
            return ExportResult(
                format=format,
                content=None,
                file_size=0,
                success=False,
                error=str(e)
            )

    def _export_txt(
        self,
        title: str,
        author: str,
        chapters: List[Dict[str, str]]
    ) -> bytes:
        """Export as plain text"""
        lines = [
            title,
            f"by {author}",
            "=" * len(title),
            ""
        ]

        for i, chapter in enumerate(chapters, 1):
            lines.append(f"\nChapter {i}: {chapter['title']}")
            lines.append("-" * 40)
            lines.append(chapter['content'])

        return "\n".join(lines).encode('utf-8')

    def _export_html(
        self,
        title: str,
        author: str,
        chapters: List[Dict[str, str]]
    ) -> bytes:
        """Export as HTML"""
        html = f"""<!DOCTYPE html>
<html>
<head>
    <title>{title}</title>
    <meta charset="UTF-8">
    <style>
        body {{ font-family: Georgia, serif; line-height: 1.6; max-width: 800px; margin: 0 auto; padding: 20px; }}
        h1 {{ text-align: center; }}
        .chapter {{ margin-top: 40px; }}
        .chapter-title {{ font-size: 1.5em; font-weight: bold; }}
    </style>
</head>
<body>
    <h1>{title}</h1>
    <p style="text-align: center;">by {author}</p>
"""

        for i, chapter in enumerate(chapters, 1):
            html += f"""
    <div class="chapter">
        <h2 class="chapter-title">Chapter {i}: {chapter['title']}</h2>
        <p>{chapter['content']}</p>
    </div>
"""

        html += "\n</body>\n</html>"
        return html.encode('utf-8')

    def _export_markdown(
        self,
        title: str,
        author: str,
        chapters: List[Dict[str, str]]
    ) -> bytes:
        """Export as Markdown"""
        lines = [
            f"# {title}",
            f"*by {author}*",
            ""
        ]

        for i, chapter in enumerate(chapters, 1):
            lines.append(f"\n## Chapter {i}: {chapter['title']}\n")
            lines.append(chapter['content'])

        return "\n".join(lines).encode('utf-8')

    def _generate_metadata(
        self,
        format: ExportFormat,
        novel_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Generate metadata for export"""
        metadata = {
            "exported_at": datetime.utcnow().isoformat(),
            "format": format.value,
            "chapter_count": len(novel_data.get("chapters", []))
        }

        if format == ExportFormat.PDF:
            metadata["type"] = "ebook"
        elif format == ExportFormat.EPUB:
            metadata["type"] = "ebook"
            metadata["reader_compatibility"] = ["Kindle", "iBooks", "Google Play"]

        return metadata


class CoverGenerator:
    """
    AI-powered cover generation

    Features:
    - Generate cover image prompts
    - Call image generation APIs
    - Style customization
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def generate_prompt(
        self,
        title: str,
        genre: str,
        style: str = "painterly"
    ) -> str:
        """
        Generate cover image prompt

        Args:
            title: Novel title
            genre: Genre
            style: Art style

        Returns:
            Image generation prompt
        """
        genre_keywords = {
            "fantasy": ["dragon", "magic", "castle", "sword", "wizard"],
            "romance": ["couple", "heart", "flowers", "sunset", "embrace"],
            "scifi": ["spaceship", "robot", "city", "stars", "technology"],
            "mystery": ["shadow", "detective", "clues", "fog", "suspense"]
        }

        keywords = genre_keywords.get(genre.lower(), ["book", "story"])

        prompt = f"A {style} book cover for '{title}', {genre} genre, featuring "
        prompt += ", ".join(keywords[:3])
        prompt += ", professional typography, cinematic lighting"

        return prompt

    async def generate(
        self,
        title: str,
        genre: str,
        style: str = "painterly"
    ) -> bytes:
        """
        Generate cover image

        Args:
            title: Novel title
            genre: Genre
            style: Art style

        Returns:
            Image data
        """
        # Generate prompt
        prompt = await self.generate_prompt(title, genre, style)

        # Call image API (in real system)
        image_data = await self._call_image_api(prompt)

        return image_data

    async def _call_image_api(self, prompt: str) -> bytes:
        """Call image generation API"""
        # In real system, call DALL-E, Midjourney, or similar
        # For now, return mock data
        return b"MOCK_IMAGE_DATA"


class PublishingPlatform:
    """
    Publishing platform management

    Features:
    - Create publications
    - Publish to web platform
    - SEO optimization
    - Analytics integration
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_publication(
        self,
        novel_id: int,
        user_id: int,
        title: str,
        description: Optional[str] = None
    ) -> Publication:
        """
        Create a new publication

        Args:
            novel_id: Novel ID
            user_id: User ID
            title: Publication title
            description: Description

        Returns:
            Created publication
        """
        publication = Publication(
            id=0,  # Will be set by DB
            novel_id=novel_id,
            user_id=user_id,
            title=title,
            description=description,
            status="draft",
            created_at=datetime.utcnow()
        )

        # Save to database
        saved = await self._save_publication(publication)

        return saved

    async def publish(
        self,
        publication_id: int,
        platforms: List[str]
    ) -> Dict[str, str]:
        """
        Publish to platforms

        Args:
            publication_id: Publication ID
            platforms: List of platforms

        Returns:
            Dictionary of platform -> URL
        """
        urls = {}

        if "web" in platforms:
            url = await self._create_web_reader(publication_id)
            urls["web"] = url

        return urls

    async def _create_web_reader(self, publication_id: int) -> str:
        """Create web-based reader"""
        # In real system, create web page
        base_url = "https://read.example.com"
        return f"{base_url}/novel/{publication_id}"

    async def generate_seo(
        self,
        title: str,
        genre: str,
        description: str
    ) -> Dict[str, str]:
        """
        Generate SEO metadata

        Args:
            title: Novel title
            genre: Genre
            description: Description

        Returns:
            SEO metadata
        """
        keywords = [
            title,
            genre,
            "novel",
            "fiction",
            "book"
        ]

        metadata = {
            "title": title,
            "description": description[:160] if description else "",
            "keywords": ", ".join(keywords),
            "og:type": "book",
            "og:title": title,
            "og:description": description,
            "twitter:card": "summary"
        }

        return metadata

    async def _save_publication(self, publication: Publication) -> Publication:
        """Save publication to database"""
        # In real system, save to database
        return publication


class ShareManager:
    """
    Social sharing management

    Features:
    - Generate share links
    - Create social media posts
    - Generate QR codes
    """

    def generate_link(
        self,
        novel_id: int,
        platform: str = "web"
    ) -> str:
        """
        Generate shareable link

        Args:
            novel_id: Novel ID
            platform: Platform

        Returns:
            Shareable URL
        """
        base_url = "https://example.com"
        return f"{base_url}/novel/{novel_id}"

    def generate_social_post(
        self,
        novel_id: int,
        title: str,
        platform: str,
        description: str
    ) -> str:
        """
        Generate social media post

        Args:
            novel_id: Novel ID
            title: Novel title
            platform: Platform (twitter, facebook, etc.)
            description: Description

        Returns:
            Social media post content
        """
        url = self.generate_link(novel_id)

        if platform == "twitter":
            post = f"Just published: {title}\n\n{description}\n\nRead here: {url}"
            # Truncate to Twitter limit
            if len(post) > 280:
                post = post[:277] + "..."
        elif platform == "facebook":
            post = f"📚 {title}\n\n{description}\n\n{url}"
        else:
            post = f"{title}\n\n{description}\n\n{url}"

        return post

    def generate_qr_code(self, url: str) -> bytes:
        """
        Generate QR code for URL

        Args:
            url: URL to encode

        Returns:
            QR code image data
        """
        # In real system, use qrcode library
        # For now, return mock data
        return f"QR_CODE_FOR:{url}".encode('utf-8')
