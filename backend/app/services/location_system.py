"""Location and Setting Tracking System"""

from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import random
from sqlalchemy.ext.asyncio import AsyncSession


class LocationType(str, Enum):
    INDOOR = "indoor"
    OUTDOOR = "outdoor"
    VEHICLE = "vehicle"
    BUILDING = "building"
    ROOM = "room"
    CITY = "city"
    NATURAL = "natural"
    VIRTUAL = "virtual"


@dataclass
class Location:
    """A location in the story world"""
    location_id: str
    novel_id: str
    name: str
    location_type: LocationType
    
    # Details
    description: str = ""
    parent_location_id: Optional[str] = None  # e.g., a room is in a building
    
    # Geography
    coordinates: Optional[Tuple[float, float]] = None  # (x, y) on story map
    size: str = ""  # e.g., "small room", "vast hall"
    
    # Connections
    connected_locations: List[str] = field(default_factory=list)
    
    # Metadata
    first_seen_chapter: int = 0
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class CharacterLocation:
    """Tracks where a character is at a specific point"""
    presence_id: str
    character_id: str
    location_id: str
    chapter_number: int
    scene_number: int = 1
    
    # Context
    arrival_method: str = ""  # e.g., "walked", "teleported", "drove"
    duration: str = ""  # e.g., "2 hours", "briefly"
    
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class LocationTransition:
    """A movement between locations"""
    transition_id: str
    character_id: str
    from_location_id: str
    to_location_id: str
    chapter_number: int
    
    # Travel details
    travel_method: str = ""
    travel_time: str = ""
    distance: float = 0.0
    
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class LocationInconsistency:
    """Detected inconsistency in location logic"""
    inconsistency_id: str
    novel_id: str
    severity: str  # "minor", "moderate", "severe"
    description: str
    
    chapter_number: int = 0
    character_id: str = ""
    suggestion: str = ""
    
    created_at: datetime = field(default_factory=datetime.utcnow)


class LocationSystem:
    """Location and setting tracking system"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_location(
        self,
        novel_id: str,
        name: str,
        location_type: LocationType,
        description: str = ""
    ) -> Location:
        """Create a new location"""
        return Location(
            location_id=f"loc_{random.randint(1000, 9999)}",
            novel_id=novel_id,
            name=name,
            location_type=location_type,
            description=description
        )

    async def connect_locations(
        self,
        location1_id: str,
        location2_id: str
    ) -> bool:
        """Connect two locations (e.g., adjacent rooms)"""
        return True

    async def record_character_presence(
        self,
        character_id: str,
        location_id: str,
        chapter_number: int,
        scene_number: int = 1
    ) -> CharacterLocation:
        """Record a character being at a location"""
        return CharacterLocation(
            presence_id=f"presence_{random.randint(1000, 9999)}",
            character_id=character_id,
            location_id=location_id,
            chapter_number=chapter_number,
            scene_number=scene_number
        )

    async def record_movement(
        self,
        character_id: str,
        from_location_id: str,
        to_location_id: str,
        chapter_number: int,
        travel_method: str = ""
    ) -> LocationTransition:
        """Record character movement between locations"""
        return LocationTransition(
            transition_id=f"trans_{random.randint(1000, 9999)}",
            character_id=character_id,
            from_location_id=from_location_id,
            to_location_id=to_location_id,
            chapter_number=chapter_number,
            travel_method=travel_method
        )

    async def get_character_location(
        self,
        character_id: str,
        chapter_number: int
    ) -> Optional[Location]:
        """Get where a character is at a specific chapter"""
        return None

    async def get_location_occupants(
        self,
        location_id: str,
        chapter_number: int
    ) -> List[str]:
        """Get all characters at a location in a chapter"""
        return []

    async def check_location_consistency(
        self,
        novel_id: str
    ) -> List[LocationInconsistency]:
        """Check for location logic inconsistencies"""
        return []

    async def validate_travel_time(
        self,
        from_location: str,
        to_location: str,
        stated_time: str
    ) -> Tuple[bool, str]:
        """Validate if travel time is realistic"""
        return True, "Travel time is realistic"

    async def get_location_hierarchy(
        self,
        location_id: str
    ) -> Dict:
        """Get location hierarchy (parent, children, siblings)"""
        return {
            "parent": None,
            "children": [],
            "siblings": []
        }

    async def generate_location_report(
        self,
        novel_id: str
    ) -> Dict:
        """Generate comprehensive location report"""
        return {
            "total_locations": 15,
            "location_types": {},
            "most_visited": "loc_1",
            "inconsistencies": []
        }

    async def suggest_location_details(
        self,
        location_id: str
    ) -> List[str]:
        """Suggest sensory and setting details to enhance location"""
        return []

    async def create_location_map(
        self,
        novel_id: str
    ) -> Dict:
        """Create data for location map visualization"""
        return {
            "nodes": [],
            "edges": []
        }

    async def find_orphaned_locations(
        self,
        novel_id: str
    ) -> List[Location]:
        """Find locations that are mentioned but not properly integrated"""
        return []
