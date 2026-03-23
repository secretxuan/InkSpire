"""
Tests for Multi-format Export and Publication System

Round 179: 多格式导出发布系统
"""

import pytest
from datetime import datetime
from app.services.export_manager import (
    ExportManager,
    ExportFormat,
    ExportStatus,
    ExportTemplate,
    ExportOptions,
    ExportJob,
    ExportResult
)


class TestExportFormat:
    """Test ExportFormat enum"""

    def test_all_formats(self):
        """Test all formats are defined"""
        assert ExportFormat.PDF == "pdf"
        assert ExportFormat.EPUB == "epub"
        assert ExportFormat.DOCX == "docx"
        assert ExportFormat.TXT == "txt"
        assert ExportFormat.HTML == "html"
        assert ExportFormat.MARKDOWN == "md"


class TestExportStatus:
    """Test ExportStatus enum"""

    def test_all_statuses(self):
        """Test all statuses are defined"""
        assert ExportStatus.PENDING == "pending"
        assert ExportStatus.PROCESSING == "processing"
        assert ExportStatus.COMPLETED == "completed"
        assert ExportStatus.FAILED == "failed"


class TestExportTemplate:
    """Test ExportTemplate enum"""

    def test_all_templates(self):
        """Test all templates are defined"""
        assert ExportTemplate.MODERN == "modern"
        assert ExportTemplate.CLASSIC == "classic"
        assert ExportTemplate.MINIMAL == "minimal"
        assert ExportTemplate.EBOOK == "ebook"
        assert ExportTemplate.PRINT == "print"


class TestExportOptions:
    """Test ExportOptions dataclass"""

    def test_create_export_options(self):
        """Test creating export options"""
        options = ExportOptions(
            format=ExportFormat.PDF
        )

        assert options.format == ExportFormat.PDF
        assert options.include_cover is True
        assert options.include_toc is True
        assert options.font_size == 12

    def test_create_export_options_custom(self):
        """Test creating export options with custom values"""
        options = ExportOptions(
            format=ExportFormat.EPUB,
            font_size=14,
            template=ExportTemplate.EBOOK
        )

        assert options.format == ExportFormat.EPUB
        assert options.font_size == 14
        assert options.template == ExportTemplate.EBOOK


class TestExportJob:
    """Test ExportJob dataclass"""

    def test_create_export_job(self):
        """Test creating export job"""
        job = ExportJob(
            job_id="test_job",
            novel_id=1,
            user_id=1,
            format=ExportFormat.PDF
        )

        assert job.job_id == "test_job"
        assert job.novel_id == 1
        assert job.format == ExportFormat.PDF
        assert job.status == ExportStatus.PENDING
        assert job.progress == 0.0


class TestExportResult:
    """Test ExportResult dataclass"""

    def test_create_export_result_success(self):
        """Test creating successful export result"""
        result = ExportResult(
            success=True,
            file_path="/path/to/file.pdf",
            file_data=b"test data",
            format=ExportFormat.PDF
        )

        assert result.success is True
        assert result.file_path == "/path/to/file.pdf"
        assert result.file_data == b"test data"

    def test_create_export_result_failure(self):
        """Test creating failed export result"""
        result = ExportResult(
            success=False,
            error_message="Export failed"
        )

        assert result.success is False
        assert result.error_message == "Export failed"
        assert result.file_path is None


class TestExportManager:
    """Test ExportManager"""

    @pytest.fixture
    def manager(self):
        return ExportManager()

    @pytest.fixture
    def sample_chapters(self):
        """Sample chapters for testing"""
        return [
            {
                "number": 1,
                "title": "第一章：开始",
                "content": "这是第一章的内容。主角开始了他的冒险旅程。"
            },
            {
                "number": 2,
                "title": "第二章：探索",
                "content": "这是第二章的内容。主角探索了神秘的地方。"
            }
        ]

    def test_init(self, manager):
        """Test initialization"""
        assert manager.export_jobs == {}
        assert manager.export_templates is not None
        assert len(manager.export_templates) == 5

    def test_create_export_job(self, manager):
        """Test creating export job"""
        job = manager.create_export_job(
            novel_id=1,
            user_id=1,
            format=ExportFormat.PDF,
            total_chapters=10
        )

        assert job.novel_id == 1
        assert job.user_id == 1
        assert job.format == ExportFormat.PDF
        assert job.total_chapters == 10
        assert job.job_id in manager.export_jobs

    def test_export_txt(self, manager, sample_chapters):
        """Test exporting to TXT"""
        options = ExportOptions(format=ExportFormat.TXT, include_toc=True)

        result = manager.export_novel(
            title="测试小说",
            author="测试作者",
            chapters=sample_chapters,
            options=options
        )

        assert result.success is True
        assert result.format == ExportFormat.TXT
        assert result.file_data is not None
        assert "测试小说" in result.file_data.decode('utf-8')
        assert "TABLE OF CONTENTS" in result.file_data.decode('utf-8')

    def test_export_html(self, manager, sample_chapters):
        """Test exporting to HTML"""
        options = ExportOptions(format=ExportFormat.HTML)

        result = manager.export_novel(
            title="测试小说",
            author="测试作者",
            chapters=sample_chapters,
            options=options
        )

        assert result.success is True
        assert result.format == ExportFormat.HTML
        html_content = result.file_data.decode('utf-8')
        assert "<!DOCTYPE html>" in html_content
        assert "测试小说" in html_content
        assert "测试作者" in html_content

    def test_export_markdown(self, manager, sample_chapters):
        """Test exporting to Markdown"""
        options = ExportOptions(format=ExportFormat.MARKDOWN)

        result = manager.export_novel(
            title="测试小说",
            author="测试作者",
            chapters=sample_chapters,
            options=options
        )

        assert result.success is True
        assert result.format == ExportFormat.MARKDOWN
        md_content = result.file_data.decode('utf-8')
        assert "# 测试小说" in md_content
        assert "## 第一章：开始" in md_content

    def test_export_pdf(self, manager, sample_chapters):
        """Test exporting to PDF"""
        options = ExportOptions(format=ExportFormat.PDF)

        result = manager.export_novel(
            title="测试小说",
            author="测试作者",
            chapters=sample_chapters,
            options=options
        )

        assert result.success is True
        assert result.format == ExportFormat.PDF
        assert result.file_data is not None

    def test_export_epub(self, manager, sample_chapters):
        """Test exporting to EPUB"""
        options = ExportOptions(format=ExportFormat.EPUB)

        result = manager.export_novel(
            title="测试小说",
            author="测试作者",
            chapters=sample_chapters,
            options=options
        )

        assert result.success is True
        assert result.format == ExportFormat.EPUB
        assert result.file_data is not None

    def test_export_docx(self, manager, sample_chapters):
        """Test exporting to DOCX"""
        options = ExportOptions(format=ExportFormat.DOCX)

        result = manager.export_novel(
            title="测试小说",
            author="测试作者",
            chapters=sample_chapters,
            options=options
        )

        assert result.success is True
        assert result.format == ExportFormat.DOCX
        assert result.file_data is not None

    def test_export_with_template(self, manager, sample_chapters):
        """Test exporting with specific template"""
        options = ExportOptions(
            format=ExportFormat.HTML,
            template=ExportTemplate.CLASSIC
        )

        result = manager.export_novel(
            title="测试小说",
            author="测试作者",
            chapters=sample_chapters,
            options=options
        )

        assert result.success is True
        # Should use classic template styles
        html_content = result.file_data.decode('utf-8')
        assert "Garamond" in html_content

    def test_export_without_toc(self, manager, sample_chapters):
        """Test exporting without table of contents"""
        options = ExportOptions(
            format=ExportFormat.TXT,
            include_toc=False
        )

        result = manager.export_novel(
            title="测试小说",
            author="测试作者",
            chapters=sample_chapters,
            options=options
        )

        assert result.success is True
        content = result.file_data.decode('utf-8')
        assert "TABLE OF CONTENTS" not in content

    def test_export_with_custom_font_size(self, manager, sample_chapters):
        """Test exporting with custom font size"""
        options = ExportOptions(
            format=ExportFormat.HTML,
            font_size=14
        )

        result = manager.export_novel(
            title="测试小说",
            author="测试作者",
            chapters=sample_chapters,
            options=options
        )

        assert result.success is True
        html_content = result.file_data.decode('utf-8')
        assert "14pt" in html_content

    def test_get_export_job(self, manager):
        """Test getting export job"""
        job = manager.create_export_job(1, 1, ExportFormat.PDF)

        retrieved_job = manager.get_export_job(job.job_id)

        assert retrieved_job is not None
        assert retrieved_job.job_id == job.job_id

    def test_get_export_job_not_found(self, manager):
        """Test getting non-existent export job"""
        job = manager.get_export_job("nonexistent")
        assert job is None

    def test_update_job_progress(self, manager):
        """Test updating job progress"""
        job = manager.create_export_job(1, 1, ExportFormat.PDF)

        success = manager.update_job_progress(job.job_id, 0.5, 5)

        assert success is True
        updated_job = manager.get_export_job(job.job_id)
        assert updated_job.progress == 0.5
        assert updated_job.current_chapter == 5

    def test_update_job_progress_clamping(self, manager):
        """Test that progress is clamped between 0 and 1"""
        job = manager.create_export_job(1, 1, ExportFormat.PDF)

        manager.update_job_progress(job.job_id, 1.5)
        assert manager.get_export_job(job.job_id).progress == 1.0

        manager.update_job_progress(job.job_id, -0.5)
        assert manager.get_export_job(job.job_id).progress == 0.0

    def test_complete_job_success(self, manager):
        """Test completing job successfully"""
        job = manager.create_export_job(1, 1, ExportFormat.PDF)

        success = manager.complete_job(
            job.job_id,
            "/path/to/file.pdf",
            success=True
        )

        assert success is True
        updated_job = manager.get_export_job(job.job_id)
        assert updated_job.status == ExportStatus.COMPLETED
        assert updated_job.file_path == "/path/to/file.pdf"
        assert updated_job.progress == 1.0
        assert updated_job.completed_at is not None

    def test_complete_job_failure(self, manager):
        """Test completing job with failure"""
        job = manager.create_export_job(1, 1, ExportFormat.PDF)

        success = manager.complete_job(
            job.job_id,
            "/path/to/file.pdf",
            success=False,
            error_message="Export failed"
        )

        assert success is True
        updated_job = manager.get_export_job(job.job_id)
        assert updated_job.status == ExportStatus.FAILED
        assert updated_job.error_message == "Export failed"

    def test_get_user_export_jobs(self, manager):
        """Test getting user's export jobs"""
        # Create jobs for user 1
        manager.create_export_job(1, 1, ExportFormat.PDF)
        manager.create_export_job(2, 1, ExportFormat.EPUB)
        # Create job for user 2
        manager.create_export_job(3, 2, ExportFormat.TXT)

        user1_jobs = manager.get_user_export_jobs(1)

        assert len(user1_jobs) == 2
        assert all(job.user_id == 1 for job in user1_jobs)

    def test_get_user_export_jobs_filter_by_status(self, manager):
        """Test filtering user jobs by status"""
        job1 = manager.create_export_job(1, 1, ExportFormat.PDF)
        manager.complete_job(job1.job_id, "/path/file.pdf")

        job2 = manager.create_export_job(2, 1, ExportFormat.EPUB)

        completed_jobs = manager.get_user_export_jobs(1, ExportStatus.COMPLETED)
        pending_jobs = manager.get_user_export_jobs(1, ExportStatus.PENDING)

        assert len(completed_jobs) == 1
        assert len(pending_jobs) == 1

    def test_get_supported_formats(self, manager):
        """Test getting supported formats"""
        formats = manager.get_supported_formats()

        assert len(formats) == 6
        format_names = [f["format"] for f in formats]
        assert "pdf" in format_names
        assert "epub" in format_names
        assert "docx" in format_names
        assert "txt" in format_names
        assert "html" in format_names
        assert "md" in format_names

    def test_get_templates(self, manager):
        """Test getting export templates"""
        templates = manager.get_templates()

        assert len(templates) == 5
        template_names = [t["id"] for t in templates]
        assert "modern" in template_names
        assert "classic" in template_names
        assert "minimal" in template_names
        assert "ebook" in template_names
        assert "print" in template_names

    def test_validate_export_options_valid(self, manager):
        """Test validating valid export options"""
        options = ExportOptions(
            format=ExportFormat.PDF,
            font_size=12,
            line_height=1.6
        )

        errors = manager.validate_export_options(options)

        assert len(errors) == 0

    def test_validate_export_options_invalid_font_size(self, manager):
        """Test validating options with invalid font size"""
        options = ExportOptions(
            format=ExportFormat.PDF,
            font_size=30  # Too large
        )

        errors = manager.validate_export_options(options)

        assert len(errors) > 0
        assert any("font size" in e.lower() for e in errors)

    def test_validate_export_options_invalid_line_height(self, manager):
        """Test validating options with invalid line height"""
        options = ExportOptions(
            format=ExportFormat.PDF,
            line_height=0.5  # Too small
        )

        errors = manager.validate_export_options(options)

        assert len(errors) > 0
        assert any("line height" in e.lower() for e in errors)

    def test_estimate_file_size(self, manager, sample_chapters):
        """Test estimating file size"""
        size = manager.estimate_file_size(sample_chapters, ExportFormat.PDF)

        assert size > 0
        assert isinstance(size, int)

    def test_estimate_file_size_different_formats(self, manager, sample_chapters):
        """Test file size estimation varies by format"""
        txt_size = manager.estimate_file_size(sample_chapters, ExportFormat.TXT)
        pdf_size = manager.estimate_file_size(sample_chapters, ExportFormat.PDF)

        # PDF should be larger than TXT
        assert pdf_size > txt_size

    def test_create_export_batch(self, manager):
        """Test creating batch export jobs"""
        formats = [ExportFormat.PDF, ExportFormat.EPUB, ExportFormat.TXT]

        jobs = manager.create_export_batch(
            novel_id=1,
            user_id=1,
            formats=formats,
            total_chapters=10
        )

        assert len(jobs) == 3
        assert jobs[0].format == ExportFormat.PDF
        assert jobs[1].format == ExportFormat.EPUB
        assert jobs[2].format == ExportFormat.TXT
        assert all(job.total_chapters == 10 for job in jobs)


class TestIntegration:
    """Integration tests for export manager"""

    def test_complete_export_workflow(self):
        """Test complete export workflow"""
        manager = ExportManager()

        # Create export job
        job = manager.create_export_job(
            novel_id=1,
            user_id=1,
            format=ExportFormat.PDF,
            total_chapters=2
        )

        # Update progress
        manager.update_job_progress(job.job_id, 0.5, 1)

        # Export novel
        chapters = [
            {"number": 1, "title": "Chapter 1", "content": "Content 1"},
            {"number": 2, "title": "Chapter 2", "content": "Content 2"}
        ]
        options = ExportOptions(format=ExportFormat.PDF)
        result = manager.export_novel(
            "Test Novel",
            "Test Author",
            chapters,
            options
        )

        # Complete job
        manager.complete_job(job.job_id, "/path/to/file.pdf")

        # Verify
        assert result.success is True
        final_job = manager.get_export_job(job.job_id)
        assert final_job.status == ExportStatus.COMPLETED
        assert final_job.progress == 1.0

    def test_multi_format_batch_export(self):
        """Test exporting to multiple formats at once"""
        manager = ExportManager()

        chapters = [
            {"number": 1, "title": "Chapter 1", "content": "Content"}
        ]

        formats = [ExportFormat.PDF, ExportFormat.EPUB, ExportFormat.TXT]
        results = []

        for format in formats:
            options = ExportOptions(format=format)
            result = manager.export_novel(
                "Test Novel",
                "Test Author",
                chapters,
                options
            )
            results.append(result)

        # All should succeed
        assert all(r.success for r in results)
        assert results[0].format == ExportFormat.PDF
        assert results[1].format == ExportFormat.EPUB
        assert results[2].format == ExportFormat.TXT

    def test_export_with_different_templates(self):
        """Test exporting with different templates"""
        manager = ExportManager()

        chapters = [{"number": 1, "title": "Chapter 1", "content": "Content"}]

        templates = [
            ExportTemplate.MODERN,
            ExportTemplate.CLASSIC,
            ExportTemplate.MINIMAL
        ]

        results = []
        for template in templates:
            options = ExportOptions(
                format=ExportFormat.HTML,
                template=template
            )
            result = manager.export_novel(
                "Test Novel",
                "Test Author",
                chapters,
                options
            )
            results.append(result)

        # All should succeed with different styling
        assert all(r.success for r in results)

        # Check that different templates produce different outputs
        modern_html = results[0].file_data.decode('utf-8')
        classic_html = results[1].file_data.decode('utf-8')
        minimal_html = results[2].file_data.decode('utf-8')

        # Each template should use different fonts
        assert "Georgia" in modern_html
        assert "Garamond" in classic_html
        assert "Arial" in minimal_html
