"""Tests for Export System"""
import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from unittest.mock import AsyncMock
from app.services.export_system import ExportSystem, ExportJob, ExportFormat

class TestExportFormat:
    def test_all_formats(self):
        assert ExportFormat.PDF == "pdf"
        assert ExportFormat.EPUB == "epub"
        assert ExportFormat.DOCX == "docx"
        assert ExportFormat.TXT == "txt"
        assert ExportFormat.HTML == "html"
        assert ExportFormat.MARKDOWN == "markdown"

@pytest.mark.asyncio
async def test_create_export_job():
    system = ExportSystem(AsyncMock())
    job = await system.create_export_job("novel_1", ExportFormat.PDF)
    assert job.novel_id == "novel_1"
    assert job.format == ExportFormat.PDF

@pytest.mark.asyncio
async def test_generate_export():
    system = ExportSystem(AsyncMock())
    path = await system.generate_export("export_1")
    assert path is None

@pytest.mark.asyncio
async def test_get_export_progress():
    system = ExportSystem(AsyncMock())
    progress = await system.get_export_progress("export_1")
    assert "status" in progress

@pytest.mark.asyncio
async def test_customize_formatting():
    system = ExportSystem(AsyncMock())
    result = await system.customize_formatting("export_1", {"font_size": 14})
    assert result is True
