"""Copyright and Licensing Management System"""

from typing import Dict, List, Optional
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import random
from sqlalchemy.ext.asyncio import AsyncSession


class LicenseType(str, Enum):
    ALL_RIGHTS_RESERVED = "all_rights_reserved"
    CREATIVE_COMMONS_BY = "cc_by"
    CREATIVE_COMMONS_BY_SA = "cc_by_sa"
    CREATIVE_COMMONS_BY_NC = "cc_by_nc"
    CREATIVE_COMMONS_BY_NC_SA = "cc_by_nc_sa"
    PUBLIC_DOMAIN = "public_domain"


@dataclass
class CopyrightInfo:
    """Copyright information for a novel"""
    copyright_id: str
    novel_id: str
    
    # Owner
    author_id: str
    author_name: str = ""
    
    # Rights
    license_type: LicenseType = LicenseType.ALL_RIGHTS_RESERVED
    copyright_year: int = 2025
    
    # Permissions
    allow_derivatives: bool = False
    allow_commercial_use: bool = False
    require_attribution: bool = True
    
    # Metadata
    registered: bool = False
    registration_number: str = ""
    
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class License:
    """A license template"""
    license_id: str
    license_type: LicenseType
    name: str
    description: str = ""
    legal_text: str = ""
    can_be_used_commercially: bool = False
    can_be_modified: bool = False
    require_attribution: bool = True


class CopyrightSystem:
    """Copyright and licensing management system"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def register_copyright(self, novel_id: str, author_id: str, license_type: LicenseType) -> CopyrightInfo:
        return CopyrightInfo(copyright_id=f"copy_{random.randint(1000, 9999)}", novel_id=novel_id, author_id=author_id, license_type=license_type)

    async def generate_license_text(self, novel_id: str) -> str:
        return ""

    async def check_compatibility(self, license1: LicenseType, license2: LicenseType) -> bool:
        return True

    async def get_license_info(self, license_type: LicenseType) -> License:
        return License(license_id="lic_1", license_type=license_type, name=license_type.value)

    async def update_license(self, novel_id: str, new_license: LicenseType) -> bool:
        return True
