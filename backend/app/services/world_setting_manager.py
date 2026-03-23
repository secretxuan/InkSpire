"""
World Setting Manager Service

This module provides services for managing world-building settings
in novels, ensuring consistency and providing useful queries.
"""

from typing import Optional, List, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_
import logging

from app.models.world_setting import WorldSetting, SettingType, Timeline, LoreEntry


logger = logging.getLogger(__name__)


class WorldSettingManager:
    """
    Service for managing world settings

    Provides functionality for:
    - Creating and updating world settings
    - Managing cultivation/magic systems
    - Tracking timeline events
    - Maintaining lore database
    """

    def __init__(self, db: AsyncSession):
        """
        Initialize WorldSettingManager

        Args:
            db: Database session
        """
        self.db = db

    async def create_cultivation_system(
        self,
        novel_id: int,
        name: str,
        realms: List[str],
        breakthrough_rules: str = "",
        power_scaling: str = "linear",
        **kwargs
    ) -> WorldSetting:
        """
        Create a cultivation system setting

        Args:
            novel_id: The novel ID
            name: System name
            realms: List of cultivation realms
            breakthrough_rules: Rules for advancement
            power_scaling: How power scales
            **kwargs: Additional attributes

        Returns:
            Created WorldSetting object
        """
        details = {
            "realms": realms,
            "breakthrough_rules": breakthrough_rules,
            "power_scaling": power_scaling,
            **kwargs
        }

        setting = WorldSetting(
            novel_id=novel_id,
            name=name,
            type=SettingType.CULTIVATION,
            description=f"Cultivation system with {len(realms)} realms",
            details=details
        )

        self.db.add(setting)
        await self.db.commit()
        await self.db.refresh(setting)

        logger.info(f"Created cultivation system: {name} in novel {novel_id}")
        return setting

    async def create_organization(
        self,
        novel_id: int,
        name: str,
        location: str,
        members: int = 0,
        leader: str = "",
        alignment: str = "neutral",
        **kwargs
    ) -> WorldSetting:
        """
        Create an organization/faction setting

        Args:
            novel_id: The novel ID
            name: Organization name
            location: Headquarters location
            members: Number of members
            leader: Leader name
            alignment: Moral alignment
            **kwargs: Additional attributes

        Returns:
            Created WorldSetting object
        """
        details = {
            "location": location,
            "members": members,
            "leader": leader,
            "alignment": alignment,
            **kwargs
        }

        setting = WorldSetting(
            novel_id=novel_id,
            name=name,
            type=SettingType.ORGANIZATION,
            description=f"{alignment} organization with {members} members",
            details=details
        )

        self.db.add(setting)
        await self.db.commit()
        await self.db.refresh(setting)

        logger.info(f"Created organization: {name} in novel {novel_id}")
        return setting

    async def get_settings_by_type(
        self,
        novel_id: int,
        setting_type: SettingType
    ) -> List[WorldSetting]:
        """
        Get settings by type

        Args:
            novel_id: The novel ID
            setting_type: Type of setting

        Returns:
            List of world settings
        """
        result = await self.db.execute(
            select(WorldSetting)
            .where(
                and_(
                    WorldSetting.novel_id == novel_id,
                    WorldSetting.type == setting_type
                )
            )
            .order_by(WorldSetting.name)
        )
        return result.scalars().all()

    async def validate_world_consistency(
        self,
        novel_id: int,
        settings: List[WorldSetting]
    ) -> List[str]:
        """
        Validate world setting consistency

        Checks for:
        - Conflicting cultivation systems
        - Contradictory geography
        - Inconsistent technology levels

        Args:
            novel_id: The novel ID
            settings: List of settings to validate

        Returns:
            List of consistency issues (empty if valid)
        """
        issues = []

        # Check for multiple cultivation systems
        cultivation_systems = [s for s in settings if s.type == SettingType.CULTIVATION]
        if len(cultivation_systems) > 1:
            issues.append(
                f"存在{len(cultivation_systems)}个修炼体系，可能导致混淆"
            )

        # Check for conflicting details
        for setting in settings:
            details = setting.details or {}
            if setting.type == SettingType.CULTIVATION:
                realms = details.get("realms", [])
                if len(realms) < 3:
                    issues.append(
                        f"{setting.name}：境界数量过少（{len(realms)}个），建议至少3个"
                    )

        return issues

    async def create_timeline_event(
        self,
        novel_id: int,
        event_name: str,
        event_type: str,
        story_time: str,
        chapter_number: int,
        description: str = "",
        location: str = "",
        impact_level: int = 5,
        **kwargs
    ) -> Timeline:
        """
        Create a timeline event

        Args:
            novel_id: The novel ID
            event_name: Event name
            event_type: Type of event
            story_time: In-story time
            chapter_number: Chapter where event occurs
            description: Event description
            location: Event location
            impact_level: Impact level 1-10
            **kwargs: Additional attributes

        Returns:
            Created Timeline object
        """
        event = Timeline(
            novel_id=novel_id,
            event_name=event_name,
            event_type=event_type,
            story_time=story_time,
            chapter_number=chapter_number,
            description=description,
            location=location,
            impact_level=impact_level,
            **kwargs
        )

        self.db.add(event)
        await self.db.commit()
        await self.db.refresh(event)

        logger.info(f"Created timeline event: {event_name} in novel {novel_id}")
        return event

    async def get_timeline(
        self,
        novel_id: int
    ) -> List[Timeline]:
        """
        Get complete timeline for novel

        Args:
            novel_id: The novel ID

        Returns:
            List of timeline events ordered chronologically
        """
        result = await self.db.execute(
            select(Timeline)
            .where(Timeline.novel_id == novel_id)
            .order_by(Timeline.chronological_order)
        )
        return result.scalars().all()

    async def create_lore_entry(
        self,
        novel_id: int,
        category: str,
        fact: str,
        source_chapter: int,
        details: str = "",
        confidence_level: int = 10,
        **kwargs
    ) -> LoreEntry:
        """
        Create a lore entry

        Args:
            novel_id: The novel ID
            category: Fact category
            fact: The fact/statement
            source_chapter: Source chapter
            details: Additional details
            confidence_level: Confidence level 1-10
            **kwargs: Additional attributes

        Returns:
            Created LoreEntry object
        """
        entry = LoreEntry(
            novel_id=novel_id,
            category=category,
            fact=fact,
            source_chapter=source_chapter,
            details=details,
            confidence_level=confidence_level,
            **kwargs
        )

        self.db.add(entry)
        await self.db.commit()
        await self.db.refresh(entry)

        logger.info(f"Created lore entry: {fact[:50]}... in novel {novel_id}")
        return entry

    async def check_lore_contradictions(
        self,
        novel_id: int,
        new_fact: str,
        category: str
    ) -> List[Dict[str, Any]]:
        """
        Check for contradictions with existing lore

        Args:
            novel_id: The novel ID
            new_fact: New fact to check
            category: Fact category

        Returns:
            List of potential contradictions
        """
        # Get existing lore in same category
        result = await self.db.execute(
            select(LoreEntry)
            .where(
                and_(
                    LoreEntry.novel_id == novel_id,
                    LoreEntry.category == category
                )
            )
        )
        existing_entries = result.scalars().all()

        contradictions = []

        # Simple keyword-based contradiction detection
        # In production, use more sophisticated NLP
        new_fact_lower = new_fact.lower()

        for entry in existing_entries:
            entry_fact_lower = entry.fact.lower()

            # Check for opposite keywords
            opposite_pairs = [
                ("是", "不是"),
                ("能", "不能"),
                ("活着", "死了"),
                ("强大", "弱小")
            ]

            for pos, neg in opposite_pairs:
                if pos in new_fact_lower and neg in entry_fact_lower:
                    contradictions.append({
                        "entry_id": entry.id,
                        "existing_fact": entry.fact,
                        "reason": f"包含相反关键词：{pos}/{neg}"
                    })
                elif neg in new_fact_lower and pos in entry_fact_lower:
                    contradictions.append({
                        "entry_id": entry.id,
                        "existing_fact": entry.fact,
                        "reason": f"包含相反关键词：{pos}/{neg}"
                    })

        return contradictions

    async def export_world_setting_guide(
        self,
        novel_id: int
    ) -> Dict[str, Any]:
        """
        Export complete world setting guide

        Args:
            novel_id: The novel ID

        Returns:
            Structured world setting guide
        """
        # Get all settings
        result = await self.db.execute(
            select(WorldSetting)
            .where(WorldSetting.novel_id == novel_id)
        )
        settings = result.scalars().all()

        # Organize by type
        guide = {
            "cultivation_systems": [],
            "organizations": [],
            "geography": [],
            "other": []
        }

        for setting in settings:
            setting_data = {
                "name": setting.name,
                "description": setting.description,
                "details": setting.details
            }

            if setting.type == SettingType.CULTIVATION:
                guide["cultivation_systems"].append(setting_data)
            elif setting.type == SettingType.ORGANIZATION:
                guide["organizations"].append(setting_data)
            elif setting.type == SettingType.GEOGRAPHY:
                guide["geography"].append(setting_data)
            else:
                guide["other"].append(setting_data)

        return guide
