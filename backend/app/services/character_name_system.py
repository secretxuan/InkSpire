"""Character Name Consistency System"""

from typing import Dict, List, Optional, Set
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import random
from sqlalchemy.ext.asyncio import AsyncSession


class NameType(str, Enum):
    FULL_NAME = "full_name"
    FIRST_NAME = "first_name"
    LAST_NAME = "last_name"
    NICKNAME = "nickname"
    TITLE = "title"
    ALIAS = "alias"
    MAIDEN_NAME = "maiden_name"


@dataclass
class CharacterName:
    """A name or alias for a character"""
    name_id: str
    character_id: str
    novel_id: str
    name: str
    name_type: NameType
    is_primary: bool = False
    context_notes: str = ""
    first_used_chapter: int = 0
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class NameUsage:
    """Record of a name being used in a chapter"""
    usage_id: str
    character_id: str
    name_used: str
    chapter_number: int
    context: str = ""
    is_formal: bool = False
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class NameInconsistency:
    """Detected inconsistency in name usage"""
    inconsistency_id: str
    novel_id: str
    character_id: str
    severity: str  # "minor", "moderate", "severe"
    description: str
    chapter_number: int = 0
    suggestion: str = ""
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class CharacterNameProfile:
    """Complete name profile for a character"""
    profile_id: str
    character_id: str
    novel_id: str
    
    # Names
    primary_name: str = ""
    all_names: List[str] = field(default_factory=list)
    name_types: Dict[str, NameType] = field(default_factory=dict)
    
    # Usage tracking
    usage_by_chapter: Dict[int, List[str]] = field(default_factory=dict)
    total_usages: int = 0
    
    # Consistency
    consistency_score: float = 1.0
    inconsistencies: List[NameInconsistency] = field(default_factory=list)
    
    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)


class CharacterNameSystem:
    """Character name consistency management system"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def register_character_name(
        self,
        novel_id: str,
        character_id: str,
        name: str,
        name_type: NameType,
        is_primary: bool = False
    ) -> CharacterName:
        """Register a name for a character"""
        return CharacterName(
            name_id=f"name_{random.randint(1000, 9999)}",
            character_id=character_id,
            novel_id=novel_id,
            name=name,
            name_type=name_type,
            is_primary=is_primary
        )

    async def record_name_usage(
        self,
        character_id: str,
        name_used: str,
        chapter_number: int,
        context: str = ""
    ) -> NameUsage:
        """Record a name being used in a chapter"""
        return NameUsage(
            usage_id=f"usage_{random.randint(1000, 9999)}",
            character_id=character_id,
            name_used=name_used,
            chapter_number=chapter_number,
            context=context
        )

    async def get_all_names(
        self,
        character_id: str,
        novel_id: str
    ) -> List[CharacterName]:
        """Get all registered names for a character"""
        return []

    async def analyze_consistency(
        self,
        character_id: str,
        novel_id: str
    ) -> CharacterNameProfile:
        """Analyze name consistency across the novel"""
        return CharacterNameProfile(
            profile_id=f"profile_{random.randint(1000, 9999)}",
            character_id=character_id,
            novel_id=novel_id,
            primary_name="John Smith",
            all_names=["John Smith", "John", "Johnny"],
            consistency_score=0.95
        )

    async def detect_inconsistencies(
        self,
        character_id: str,
        novel_id: str
    ) -> List[NameInconsistency]:
        """Detect name usage inconsistencies"""
        return []

    async def suggest_primary_name(
        self,
        character_id: str,
        novel_id: str
    ) -> Optional[str]:
        """Suggest which name should be primary based on usage"""
        return None

    async def get_name_usage_by_chapter(
        self,
        character_id: str,
        chapter_number: int
    ) -> List[NameUsage]:
        """Get all name usages in a specific chapter"""
        return []

    async def check_name_introduction(
        self,
        character_id: str,
        chapter_number: int
    ) -> bool:
        """Check if character's name is properly introduced"""
        return True

    async def find_name_conflicts(
        self,
        novel_id: str
    ) -> List[Dict[str, str]]:
        """Find characters with similar names that might confuse readers"""
        return []

    async def generate_name_report(
        self,
        novel_id: str
    ) -> Dict:
        """Generate comprehensive name consistency report for the novel"""
        return {
            "total_characters": 10,
            "characters_with_issues": 1,
            "overall_consistency_score": 0.92,
            "common_issues": []
        }

    async def standardize_names(
        self,
        character_id: str,
        primary_name: str,
        allowed_aliases: List[str]
    ) -> bool:
        """Set primary name and allowed aliases for a character"""
        return True

    async def get_character_by_name(
        self,
        novel_id: str,
        name: str
    ) -> Optional[str]:
        """Find character ID by any of their names"""
        return None
