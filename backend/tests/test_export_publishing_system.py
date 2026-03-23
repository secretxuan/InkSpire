"""Tests for Export and Publishing System"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from unittest.mock import AsyncMock
from app.services.export_publishing_system import (
    ExportFormat,
    PublishingPlatform,
    PublishStatus,
    ExportConfig,
    ExportJob,
    CoverImage,
    CopyrightPage,
    PublishingProfile,
    PublishingJob,
    PublishingAnalytics,
    ExportPublishingSystem
)
from datetime import datetime


class TestExportFormat:
    def test_all_formats(self):
        assert ExportFormat.EPUB == "epub"
        assert ExportFormat.PDF == "pdf"
        assert ExportFormat.MOBI == "mobi"
        assert ExportFormat.DOCX == "docx"
        assert ExportFormat.TXT == "txt"
        assert ExportFormat.HTML == "html"
        assert ExportFormat.RTF == "rtf"


class TestPublishingPlatform:
    def test_all_platforms(self):
        assert PublishingPlatform.AMAZON_KDP == "amazon_kdp"
        assert PublishingPlatform.QIDIAN == "qidian"
        assert PublishingPlatform.JJWXC == "jjwxc"
        assert PublishingPlatform.ZONGHENG == "zongheng"
        assert PublishingPlatform.FANQIE == "fanqie"
        assert PublishingPlatform.WEBNOVEL == "webnovel"
        assert PublishingPlatform.WATTPAD == "wattpad"
        assert PublishingPlatform.ROYALROAD == "royalroad"
        assert PublishingPlatform.DREME == "dreme"
        assert PublishingPlatform.SELF_PUBLISHED == "self_published"


class TestPublishStatus:
    def test_all_statuses(self):
        assert PublishStatus.DRAFT == "draft"
        assert PublishStatus.REVIEWING == "reviewing"
        assert PublishStatus.APPROVED == "approved"
        assert PublishStatus.REJECTED == "rejected"
        assert PublishStatus.PUBLISHED == "published"
        assert PublishStatus.UNPUBLISHED == "unpublished"


class TestExportConfig:
    def test_create_config(self):
        config = ExportConfig(
            config_id="config_1",
            novel_id="novel_1",
            format=ExportFormat.PDF
        )
        assert config.novel_id == "novel_1"
        assert config.format == ExportFormat.PDF
        assert config.include_cover is True


class TestExportJob:
    def test_create_job(self):
        job = ExportJob(
            job_id="export_1",
            novel_id="novel_1",
            config_id="config_1",
            format=ExportFormat.EPUB
        )
        assert job.novel_id == "novel_1"
        assert job.status == "processing"


class TestCoverImage:
    def test_create_cover(self):
        cover = CoverImage(
            cover_id="cover_1",
            novel_id="novel_1"
        )
        assert cover.novel_id == "novel_1"
        assert cover.custom_design is False


class TestCopyrightPage:
    def test_create_copyright(self):
        copyright_page = CopyrightPage(
            page_id="copyright_1",
            novel_id="novel_1"
        )
        assert copyright_page.novel_id == "novel_1"
        assert copyright_page.all_rights_reserved is True


class TestPublishingProfile:
    def test_create_profile(self):
        profile = PublishingProfile(
            profile_id="profile_1",
            user_id="user_1",
            platform=PublishingPlatform.AMAZON_KDP
        )
        assert profile.user_id == "user_1"
        assert profile.platform == PublishingPlatform.AMAZON_KDP


class TestPublishingJob:
    def test_create_publishing_job(self):
        job = PublishingJob(
            job_id="publish_1",
            novel_id="novel_1",
            profile_id="profile_1",
            platform=PublishingPlatform.QIDIAN
        )
        assert job.novel_id == "novel_1"
        assert job.status == PublishStatus.DRAFT


class TestPublishingAnalytics:
    def test_create_analytics(self):
        analytics = PublishingAnalytics(
            analytics_id="analytics_1",
            novel_id="novel_1",
            platform=PublishingPlatform.AMAZON_KDP
        )
        assert analytics.novel_id == "novel_1"
        assert analytics.total_sales == 0


# Async tests for system methods

@pytest.mark.asyncio
async def test_create_export_config():
    system = ExportPublishingSystem(AsyncMock())
    config = await system.create_export_config(
        "novel_1",
        ExportFormat.PDF,
        "Author Name",
        "Novel Title"
    )
    assert config.novel_id == "novel_1"
    assert config.format == ExportFormat.PDF


@pytest.mark.asyncio
async def test_export_novel():
    system = ExportPublishingSystem(AsyncMock())
    config = ExportConfig(
        config_id="config_1",
        novel_id="novel_1",
        format=ExportFormat.EPUB
    )
    job = await system.export_novel("novel_1", config)
    assert job.novel_id == "novel_1"
    assert job.format == ExportFormat.EPUB


@pytest.mark.asyncio
async def test_get_export_status():
    system = ExportPublishingSystem(AsyncMock())
    job = await system.get_export_status("export_1")
    assert job.job_id == "export_1"


@pytest.mark.asyncio
async def test_generate_cover():
    system = ExportPublishingSystem(AsyncMock())
    cover = await system.generate_cover("novel_1", "Title", "Author", "minimalist")
    assert cover.novel_id == "novel_1"
    assert cover.title == "Title"


@pytest.mark.asyncio
async def test_create_copyright_page():
    system = ExportPublishingSystem(AsyncMock())
    page = await system.create_copyright_page("novel_1", "Author", "Title", "Publisher")
    assert page.novel_id == "novel_1"
    assert page.author_name == "Author"


@pytest.mark.asyncio
async def test_generate_toc():
    system = ExportPublishingSystem(AsyncMock())
    toc = await system.generate_toc("novel_1")
    assert isinstance(toc, list)


@pytest.mark.asyncio
async def test_create_publishing_profile():
    system = ExportPublishingSystem(AsyncMock())
    profile = await system.create_publishing_profile(
        "user_1",
        PublishingPlatform.AMAZON_KDP,
        "api_key_123",
        "secret_456"
    )
    assert profile.user_id == "user_1"
    assert profile.platform == PublishingPlatform.AMAZON_KDP


@pytest.mark.asyncio
async def test_publish_to_platform():
    system = ExportPublishingSystem(AsyncMock())
    job = await system.publish_to_platform(
        "novel_1",
        "profile_1",
        PublishingPlatform.QIDIAN,
        ExportFormat.EPUB,
        {"title": "My Novel"}
    )
    assert job.novel_id == "novel_1"
    assert job.platform == PublishingPlatform.QIDIAN


@pytest.mark.asyncio
async def test_get_publishing_status():
    system = ExportPublishingSystem(AsyncMock())
    job = await system.get_publishing_status("publish_1")
    assert job.job_id == "publish_1"


@pytest.mark.asyncio
async def test_update_published_novel():
    system = ExportPublishingSystem(AsyncMock())
    job = await system.update_published_novel("publish_1", {"title": "Updated Title"})
    assert job.job_id == "publish_1"


@pytest.mark.asyncio
async def test_unpublish_novel():
    system = ExportPublishingSystem(AsyncMock())
    result = await system.unpublish_novel("publish_1")
    assert result is True


@pytest.mark.asyncio
async def test_get_publishing_analytics():
    system = ExportPublishingSystem(AsyncMock())
    analytics = await system.get_publishing_analytics(
        "novel_1",
        PublishingPlatform.AMAZON_KDP,
        datetime(2025, 1, 1),
        datetime(2025, 1, 31)
    )
    assert analytics.novel_id == "novel_1"


@pytest.mark.asyncio
async def test_validate_for_platform():
    system = ExportPublishingSystem(AsyncMock())
    valid, issues = await system.validate_for_platform("novel_1", PublishingPlatform.QIDIAN)
    assert valid is True
    assert isinstance(issues, list)


@pytest.mark.asyncio
async def test_get_platform_requirements():
    system = ExportPublishingSystem(AsyncMock())
    reqs = await system.get_platform_requirements(PublishingPlatform.AMAZON_KDP)
    assert isinstance(reqs, dict)


@pytest.mark.asyncio
async def test_format_for_platform():
    system = ExportPublishingSystem(AsyncMock())
    config = await system.format_for_platform("novel_1", PublishingPlatform.JJWXC)
    assert config.novel_id == "novel_1"


@pytest.mark.asyncio
async def test_bulk_publish():
    system = ExportPublishingSystem(AsyncMock())
    jobs = await system.bulk_publish(
        "novel_1",
        [PublishingPlatform.AMAZON_KDP, PublishingPlatform.QIDIAN],
        {"title": "My Novel"}
    )
    assert isinstance(jobs, list)


@pytest.mark.asyncio
async def test_get_published_works():
    system = ExportPublishingSystem(AsyncMock())
    works = await system.get_published_works("user_1")
    assert isinstance(works, list)


@pytest.mark.asyncio
async def test_sync_platform_data():
    system = ExportPublishingSystem(AsyncMock())
    result = await system.sync_platform_data("profile_1")
    assert result is True


@pytest.mark.asyncio
async def test_calculate_royalties():
    system = ExportPublishingSystem(AsyncMock())
    royalties = await system.calculate_royalties("novel_1", PublishingPlatform.AMAZON_KDP)
    assert isinstance(royalties, dict)
    assert "total_earnings" in royalties


@pytest.mark.asyncio
async def test_generate_isbn():
    system = ExportPublishingSystem(AsyncMock())
    isbn = await system.generate_isbn("novel_1", "Publisher")
    assert isinstance(isbn, str)


@pytest.mark.asyncio
async def test_preview_export():
    system = ExportPublishingSystem(AsyncMock())
    config = ExportConfig(
        config_id="config_1",
        novel_id="novel_1",
        format=ExportFormat.PDF
    )
    preview = await system.preview_export("novel_1", config)
    assert isinstance(preview, str)


@pytest.mark.asyncio
async def test_create_marketing_materials():
    system = ExportPublishingSystem(AsyncMock())
    materials = await system.create_marketing_materials("novel_1")
    assert isinstance(materials, dict)


@pytest.mark.asyncio
async def test_schedule_publication():
    system = ExportPublishingSystem(AsyncMock())
    result = await system.schedule_publication("publish_1", datetime(2025, 6, 1))
    assert result is True


@pytest.mark.asyncio
async def test_get_platform_categories():
    system = ExportPublishingSystem(AsyncMock())
    categories = await system.get_platform_categories(PublishingPlatform.QIDIAN)
    assert isinstance(categories, list)


@pytest.mark.asyncio
async def test_optimize_for_platform():
    system = ExportPublishingSystem(AsyncMock())
    suggestions = await system.optimize_for_platform("novel_1", PublishingPlatform.FANQIE)
    assert isinstance(suggestions, list)


@pytest.mark.asyncio
async def test_track_sales():
    system = ExportPublishingSystem(AsyncMock())
    sales = await system.track_sales("novel_1", 30)
    assert isinstance(sales, list)


@pytest.mark.asyncio
async def test_generate_sales_report():
    system = ExportPublishingSystem(AsyncMock())
    report = await system.generate_sales_report(
        "user_1",
        datetime(2025, 1, 1),
        datetime(2025, 1, 31)
    )
    assert isinstance(report, dict)


@pytest.mark.asyncio
async def test_get_pricing_suggestions():
    system = ExportPublishingSystem(AsyncMock())
    suggestions = await system.get_pricing_suggestions("novel_1", PublishingPlatform.AMAZON_KDP)
    assert isinstance(suggestions, dict)


@pytest.mark.asyncio
async def test_check_plagiarism_before_publish():
    system = ExportPublishingSystem(AsyncMock())
    clean, issues = await system.check_plagiarism_before_publish("novel_1")
    assert clean is True
    assert isinstance(issues, list)


@pytest.mark.asyncio
async def test_create_series_bundle():
    system = ExportPublishingSystem(AsyncMock())
    job = await system.create_series_bundle("series_1", ExportFormat.EPUB)
    assert job.format == ExportFormat.EPUB


@pytest.mark.asyncio
async def test_get_audience_analytics():
    system = ExportPublishingSystem(AsyncMock())
    analytics = await system.get_audience_analytics("novel_1", PublishingPlatform.WATTPAD)
    assert isinstance(analytics, dict)
