"""Tests for Copyright System"""
import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from unittest.mock import AsyncMock
from app.services.copyright_system import CopyrightInfo, License, LicenseType, CopyrightSystem

class TestLicenseType:
    def test_all_types(self):
        assert LicenseType.ALL_RIGHTS_RESERVED == "all_rights_reserved"
        assert LicenseType.CREATIVE_COMMONS_BY == "cc_by"
        assert LicenseType.CREATIVE_COMMONS_BY_SA == "cc_by_sa"
        assert LicenseType.PUBLIC_DOMAIN == "public_domain"

@pytest.mark.asyncio
async def test_register_copyright():
    system = CopyrightSystem(AsyncMock())
    copyright = await system.register_copyright("novel_1", "user_1", LicenseType.ALL_RIGHTS_RESERVED)
    assert copyright.novel_id == "novel_1"
    assert copyright.license_type == LicenseType.ALL_RIGHTS_RESERVED

@pytest.mark.asyncio
async def test_generate_license_text():
    system = CopyrightSystem(AsyncMock())
    text = await system.generate_license_text("novel_1")
    assert isinstance(text, str)

@pytest.mark.asyncio
async def test_check_compatibility():
    system = CopyrightSystem(AsyncMock())
    compatible = await system.check_compatibility(LicenseType.CREATIVE_COMMONS_BY, LicenseType.CREATIVE_COMMONS_BY_SA)
    assert compatible is True

@pytest.mark.asyncio
async def test_get_license_info():
    system = CopyrightSystem(AsyncMock())
    info = await system.get_license_info(LicenseType.CREATIVE_COMMONS_BY)
    assert info.license_type == LicenseType.CREATIVE_COMMONS_BY

@pytest.mark.asyncio
async def test_update_license():
    system = CopyrightSystem(AsyncMock())
    result = await system.update_license("novel_1", LicenseType.CREATIVE_COMMONS_BY_NC)
    assert result is True
