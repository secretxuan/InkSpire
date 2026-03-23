"""
AI-Powered Worldbuilding Management System

This system provides comprehensive tools for creating, managing, and validating
worldbuilding elements for fantasy, sci-fi, and other genre novels.
"""

from typing import Dict, List, Optional, Any, Tuple, Set
from dataclasses import dataclass, field
from datetime import datetime, date, timedelta
from enum import Enum
import json
import re
from collections import Counter, defaultdict
from decimal import Decimal

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, func, desc


class WorldSettingType(str, Enum):
    """Types of worldbuilding settings"""
    MAGIC_SYSTEM = "magic_system"  # Magic/superpower rules
    TECHNOLOGY = "technology"  # Tech level and rules
    GEOGRAPHY = "geography"  # Locations, maps, climate
    RACES = "races"  # Species/races
    CULTURES = "cultures"  # Cultural practices
    HISTORY = "history"  # Timeline and events
    RELIGION = "religion"  # Belief systems
    POLITICS = "politics"  # Governance
    ECONOMY = "economy"  # Economic systems
    LANGUAGE = "language"  # Languages and scripts


class SettingStatus(str, Enum):
    """Status of worldbuilding setting"""
    DRAFT = "draft"  # Being developed
    ESTABLISHED = "established"  # Finalized
    MODIFIED = "modified"  # Changed from original
    DEPRECATED = "deprecated"  # No longer canon
    CONFLICTED = "conflicted"  # Has conflicts


class RelationshipType(str, Enum):
    """Types of relationships between settings"""
    DEPENDS_ON = "depends_on"  # Requires another setting
    CONFLICTS_WITH = "conflicts_with"  # Incompatible
    ENHANCES = "enhances"  # Strengthens
    PART_OF = "part_of"  # Subset of
    EVOLVES_INTO = "evolves_into"  # Changes over time


@dataclass
class WorldSetting:
    """Individual worldbuilding setting"""
    setting_id: str
    novel_id: int
    setting_type: WorldSettingType
    name: str
    description: str

    # Details
    rules: List[str] = field(default_factory=list)
    examples: List[str] = field(default_factory=list)
    limitations: List[str] = field(default_factory=list)

    # Relationships
    related_settings: List[str] = field(default_factory=list)  # setting_ids
    parent_setting: Optional[str] = None

    # Status
    status: SettingStatus = SettingStatus.DRAFT
    version: int = 1

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)
    created_by: int = 0  # author_id


@dataclass
class SettingRelationship:
    """Relationship between two settings"""
    relationship_id: str
    source_setting_id: str
    target_setting_id: str
    relationship_type: RelationshipType
    description: str

    # Strength
    strength: float = 1.0  # 0-1, how strong is the relationship

    # Evidence
    evidence_chapters: List[int] = field(default_factory=list)


@dataclass
class WorldConsistencyIssue:
    """Worldbuilding consistency issue"""
    issue_id: str
    issue_type: str  # "violation", "contradiction", "missing", "inconsistent"
    severity: str  # "critical", "major", "minor"
    description: str

    # Involved settings
    setting_id: str
    conflicting_setting_id: Optional[str] = None

    # Location
    chapter_id: int = 0
    scene_id: Optional[str] = None

    # Evidence
    violation_text: str = ""
    expected_behavior: str = ""

    # Suggested fix
    suggested_fix: str = ""


@dataclass
class WorldbuildingTemplate:
    """Pre-built worldbuilding template"""
    template_id: str
    name: str
    genre: str  # "fantasy", "sci-fi", "urban_fantasy", etc.
    description: str

    # Included setting types
    setting_types: List[WorldSettingType] = field(default_factory=list)

    # Default settings
    default_settings: List[Dict[str, Any]] = field(default_factory=list)

    # Customization
    customizable_fields: List[str] = field(default_factory=list)


@dataclass
class WorldbuildingReport:
    """Complete worldbuilding report"""
    novel_id: int

    # Settings inventory
    total_settings: int = 0
    settings_by_type: Dict[WorldSettingType, int] = field(default_factory=dict)

    # Consistency
    consistency_issues: List[WorldConsistencyIssue] = field(default_factory=list)
    consistency_score: float = 0.0  # 0-1

    # Completeness
    completeness_score: float = 0.0  # 0-1
    missing_setting_types: List[WorldSettingType] = field(default_factory=list)

    # Relationships
    relationship_count: int = 0
    isolated_settings: List[str] = field(default_factory=list)  # settings with no relationships

    # Suggestions
    suggested_additions: List[str] = field(default_factory=list)

    # Metadata
    generated_at: datetime = field(default_factory=datetime.utcnow)


class WorldbuildingManager:
    """
    Main worldbuilding management system

    Features:
    - Setting creation and management
    - Relationship tracking
    - Consistency validation
    """

    def __init__(self, db: AsyncSession):
        self.db = db
        self.settings: Dict[str, WorldSetting] = {}
        self.relationships: Dict[str, SettingRelationship] = {}

    async def create_setting(
        self,
        novel_id: int,
        setting_type: WorldSettingType,
        name: str,
        description: str,
        author_id: int
    ) -> WorldSetting:
        """Create new worldbuilding setting"""
        setting = WorldSetting(
            setting_id=f"setting_{novel_id}_{len(self.settings)}",
            novel_id=novel_id,
            setting_type=setting_type,
            name=name,
            description=description,
            created_by=author_id
        )

        self.settings[setting.setting_id] = setting
        return setting

    async def add_relationship(
        self,
        source_setting_id: str,
        target_setting_id: str,
        relationship_type: RelationshipType,
        description: str,
        strength: float = 1.0
    ) -> SettingRelationship:
        """Add relationship between settings"""
        relationship = SettingRelationship(
            relationship_id=f"rel_{source_setting_id}_{target_setting_id}",
            source_setting_id=source_setting_id,
            target_setting_id=target_setting_id,
            relationship_type=relationship_type,
            description=description,
            strength=strength
        )

        self.relationships[relationship.relationship_id] = relationship
        return relationship

    async def get_setting_graph(
        self,
        novel_id: int
    ) -> Dict[str, List[str]]:
        """Get setting relationship graph"""
        graph = defaultdict(list)

        for rel in self.relationships.values():
            graph[rel.source_setting_id].append(rel.target_setting_id)

        return dict(graph)


class MagicSystemDesigner:
    """
    Magic system design helper

    Features:
    - Hard/soft magic systems
    - Power level classification
    - Limitation design
    - Cost mechanisms
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def design_magic_system(
        self,
        novel_id: int,
        system_type: str,  # "hard", "soft", "elemental", "ritual"
        power_source: str,
        limitations: List[str],
        costs: List[str]
    ) -> WorldSetting:
        """Design magic system"""
        rules = [
            f"Power source: {power_source}",
            f"System type: {system_type}"
        ]

        rules.extend([f"Limitation: {limit}" for limit in limitations])
        rules.extend([f"Cost: {cost}" for cost in costs])

        return WorldSetting(
            setting_id=f"magic_{novel_id}",
            novel_id=novel_id,
            setting_type=WorldSettingType.MAGIC_SYSTEM,
            name="Magic System",
            description=f"{system_type.capitalize()} magic system powered by {power_source}",
            rules=rules,
            limitations=limitations,
            examples=[]
        )


class GeographyDesigner:
    """
    Geography and location design

    Features:
    - Map creation
    - Climate zones
    - Location relationships
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_location(
        self,
        novel_id: int,
        name: str,
        location_type: str,  # "city", "forest", "mountain", etc.
        climate: str,
        description: str,
        neighboring_locations: List[str] = None
    ) -> WorldSetting:
        """Create geographical location"""
        return WorldSetting(
            setting_id=f"geo_{novel_id}_{name.lower().replace(' ', '_')}",
            novel_id=novel_id,
            setting_type=WorldSettingType.GEOGRAPHY,
            name=name,
            description=f"{location_type}: {climate} - {description}",
            rules=[f"Climate: {climate}"],
            examples=[]
        )


class CultureDesigner:
    """
    Culture and society design

    Features:
    - Cultural norms
    - Social structures
    - Customs and traditions
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def design_culture(
        self,
        novel_id: int,
        name: str,
        values: List[str],
        customs: List[str],
        social_structure: str
    ) -> WorldSetting:
        """Design culture"""
        rules = [f"Values: {', '.join(values)}"]
        rules.extend([f"Custom: {custom}" for custom in customs])
        rules.append(f"Social structure: {social_structure}")

        return WorldSetting(
            setting_id=f"culture_{novel_id}_{name.lower().replace(' ', '_')}",
            novel_id=novel_id,
            setting_type=WorldSettingType.CULTURES,
            name=name,
            description=f"Culture: {social_structure}",
            rules=rules,
            examples=[]
        )


class TimelineBuilder:
    """
    World history timeline builder

    Features:
    - Event tracking
    - Era creation
    - Chronology validation
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_timeline(
        self,
        novel_id: int,
        eras: List[Dict[str, Any]],
        events: List[Dict[str, Any]]
    ) -> WorldSetting:
        """Create world timeline"""
        rules = []
        for era in eras:
            rules.append(f"Era: {era['name']} ({era.get('period', 'Unknown')})")

        for event in events:
            rules.append(f"Event: {event['name']} - {event.get('date', 'Unknown')}")

        return WorldSetting(
            setting_id=f"timeline_{novel_id}",
            novel_id=novel_id,
            setting_type=WorldSettingType.HISTORY,
            name="World History",
            description="Historical timeline",
            rules=rules,
            examples=[]
        )


class ConsistencyValidator:
    """
    Worldbuilding consistency validator

    Features:
    - Violation detection
    - Contradiction finding
    - Completeness checking
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def validate_consistency(
        self,
        novel_id: int,
        settings: List[WorldSetting],
        content: str
    ) -> List[WorldConsistencyIssue]:
        """Validate worldbuilding consistency"""
        issues = []

        for setting in settings:
            # Check if content violates setting rules
            for rule in setting.rules:
                if self._check_violation(content, rule, setting):
                    issues.append(WorldConsistencyIssue(
                        issue_id=f"violation_{setting.setting_id}",
                        issue_type="violation",
                        severity="major",
                        description=f"Content may violate setting: {setting.name}",
                        setting_id=setting.setting_id,
                        violation_text=rule,
                        expected_behavior=rule,
                        suggested_fix=f"Align content with rule: {rule}"
                    ))

        return issues

    def _check_violation(
        self,
        content: str,
        rule: str,
        setting: WorldSetting
    ) -> bool:
        """Check if content violates rule (simplified)"""
        # In production, would use NLP
        content_lower = content.lower()

        # Check for negations of established facts
        if "cannot" in rule.lower() or "no" in rule.lower():
            # Extract what's not allowed
            words = rule.lower().split()
            for word in words:
                if len(word) > 4 and word in content_lower:
                    return True

        return False


class CompletenessAnalyzer:
    """
    Worldbuilding completeness analyzer

    Features:
    - Missing setting detection
    - Gap identification
    - Completeness scoring
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def analyze_completeness(
        self,
        novel_id: int,
        settings: List[WorldSetting],
        genre: str
    ) -> Tuple[float, List[WorldSettingType]]:
        """Analyze worldbuilding completeness"""
        # Required setting types by genre
        requirements = {
            "fantasy": [
                WorldSettingType.MAGIC_SYSTEM,
                WorldSettingType.GEOGRAPHY,
                WorldSettingType.RACES,
                WorldSettingType.CULTURES,
                WorldSettingType.HISTORY
            ],
            "sci-fi": [
                WorldSettingType.TECHNOLOGY,
                WorldSettingType.GEOGRAPHY,
                WorldSettingType.POLITICS,
                WorldSettingType.ECONOMY
            ]
        }

        required = requirements.get(genre, [])
        present_types = {s.setting_type for s in settings}

        missing = [t for t in required if t not in present_types]
        completeness = 1.0 - (len(missing) / max(1, len(required)))

        return completeness, missing


class TemplateLibrary:
    """
    Worldbuilding template library

    Features:
    - Genre templates
    - Setting presets
    - Quick-start options
    """

    def __init__(self, db: AsyncSession):
        self.db = db
        self.templates = self._initialize_templates()

    def _initialize_templates(self) -> Dict[str, WorldbuildingTemplate]:
        """Initialize built-in templates"""
        templates = {}

        # High fantasy template
        templates["high_fantasy"] = WorldbuildingTemplate(
            template_id="high_fantasy",
            name="High Fantasy World",
            genre="fantasy",
            description="Traditional high fantasy setting with magic and multiple races",
            setting_types=[
                WorldSettingType.MAGIC_SYSTEM,
                WorldSettingType.GEOGRAPHY,
                WorldSettingType.RACES,
                WorldSettingType.CULTURES,
                WorldSettingType.HISTORY,
                WorldSettingType.POLITICS,
                WorldSettingType.RELIGION
            ],
            default_settings=[
                {
                    "type": "magic_system",
                    "name": "Magic System",
                    "rules": ["Magic requires verbal components", "Has elemental affinities"]
                },
                {
                    "type": "races",
                    "name": "Common Races",
                    "rules": ["Humans", "Elves", "Dwarves", "Orcs"]
                }
            ],
            customizable_fields=["power_level", "races", "geography"]
        )

        # Space opera template
        templates["space_opera"] = WorldbuildingTemplate(
            template_id="space_opera",
            name="Space Opera World",
            genre="sci-fi",
            description="Interstellar civilization with advanced technology",
            setting_types=[
                WorldSettingType.TECHNOLOGY,
                WorldSettingType.GEOGRAPHY,
                WorldSettingType.POLITICS,
                WorldSettingType.ECONOMY,
                WorldSettingType.CULTURES
            ],
            default_settings=[
                {
                    "type": "technology",
                    "name": "FTL Travel",
                    "rules": ["Faster-than-light travel possible", "Hyperlanes exist"]
                },
                {
                    "type": "politics",
                    "name": "Galactic Federation",
                    "rules": ["Multiple member species", "Central council"]
                }
            ],
            customizable_fields=["tech_level", "factions", "aliens"]
        )

        return templates

    async def get_template(
        self,
        template_id: str
    ) -> Optional[WorldbuildingTemplate]:
        """Get template by ID"""
        return self.templates.get(template_id)

    async def list_templates(
        self,
        genre: Optional[str] = None
    ) -> List[WorldbuildingTemplate]:
        """List available templates"""
        templates = list(self.templates.values())

        if genre:
            templates = [t for t in templates if t.genre == genre]

        return templates


class IntelligentWorldbuilder:
    """
    AI-powered worldbuilding assistant

    Features:
    - Automatic setting inference
    - Smart suggestions
    - Gap detection and filling
    """

    def __init__(self, db: AsyncSession):
        self.db = db
        self.manager = WorldbuildingManager(db)
        self.validator = ConsistencyValidator(db)
        self.completeness = CompletenessAnalyzer(db)
        self.templates = TemplateLibrary(db)

    async def generate_report(
        self,
        novel_id: int,
        chapters: List[Dict[str, Any]],
        genre: str
    ) -> WorldbuildingReport:
        """Generate complete worldbuilding report"""
        report = WorldbuildingReport(novel_id=novel_id)

        # Analyze content for settings
        content = " ".join(c.get("content", "") for c in chapters)

        # Check completeness
        # (Would load actual settings in production)
        settings = []
        completeness, missing = await self.completeness.analyze_completeness(
            novel_id, settings, genre
        )

        report.completeness_score = completeness
        report.missing_setting_types = missing

        # Validate consistency
        issues = await self.validator.validate_consistency(
            novel_id, settings, content
        )
        report.consistency_issues = issues
        report.consistency_score = max(0, 1 - (len(issues) / max(1, len(settings))))

        # Count settings by type
        for setting in settings:
            report.settings_by_type[setting.setting_type] = \
                report.settings_by_type.get(setting.setting_type, 0) + 1

        report.total_settings = len(settings)

        return report

    async def suggest_settings(
        self,
        novel_id: int,
        genre: str,
        existing_settings: List[WorldSetting]
    ) -> List[str]:
        """Suggest missing worldbuilding elements"""
        suggestions = []

        completeness, missing = await self.completeness.analyze_completeness(
            novel_id, existing_settings, genre
        )

        for setting_type in missing:
            suggestions.append(
                f"Consider adding {setting_type.value} to enrich your world"
            )

        return suggestions

    async def apply_template(
        self,
        novel_id: int,
        template_id: str,
        customizations: Dict[str, Any]
    ) -> List[WorldSetting]:
        """Apply worldbuilding template"""
        template = await self.templates.get_template(template_id)

        if not template:
            return []

        settings = []

        for setting_def in template.default_settings:
            # Apply customizations
            name = setting_def["name"]
            if customizations.get("name"):
                name = customizations["name"]

            setting = await self.manager.create_setting(
                novel_id=novel_id,
                setting_type=WorldSettingType(setting_def["type"]),
                name=name,
                description=setting_def.get("description", ""),
                author_id=0
            )

            # Add rules
            for rule in setting_def.get("rules", []):
                setting.rules.append(rule)

            settings.append(setting)

        return settings
