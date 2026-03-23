"""
World Setting Query Service

This module provides a query interface for LLMs to check world-building
rules and settings to avoid contradictions during novel generation.

Key features:
- Query cultivation systems, organizations, geography
- Check consistency with existing rules
- Get related entities
- Suggest compatible rules
- Track rule usage history
"""

from typing import Optional, List, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
import logging
from dataclasses import dataclass, field
from datetime import datetime

from app.models.world_setting import WorldSetting, SettingType
from app.models.chapter import Chapter


logger = logging.getLogger(__name__)


def _chapter_no(chapter: Chapter) -> int:
    chapter_number = getattr(chapter, "chapter_number", None)
    if isinstance(chapter_number, int):
        return chapter_number
    legacy_number = getattr(chapter, "number", None)
    if isinstance(legacy_number, int):
        return legacy_number
    return 0


@dataclass
class WorldRuleContext:
    """Complete world rule context"""
    novel_id: int
    current_chapter: int
    rule_type: str
    rules: Dict[str, Any]
    related_entities: List[str] = field(default_factory=list)
    usage_history: List[Dict[str, Any]] = field(default_factory=list)
    consistency_issues: List[Dict[str, Any]] = field(default_factory=list)


class WorldSettingQuery:
    """
    World setting query service for LLMs

    Enables querying world-building settings:
    - Cultivation systems
    - Organizations/sects
    - Geography
    - Magic systems
    - Items/artifacts
    """

    def __init__(self, db: AsyncSession):
        """
        Initialize WorldSettingQuery

        Args:
            db: Database session
        """
        self.db = db

    async def query_world_rules(
        self,
        novel_id: int,
        rule_type: str,
        keywords: Optional[List[str]] = None
    ) -> Optional[Dict[str, Any]]:
        """
        Query world rules by type

        Args:
            novel_id: The novel ID
            rule_type: Type of rule (cultivation, organization, geography, etc.)
            keywords: Optional keywords to filter

        Returns:
            Rule details or None
        """
        # Get world settings
        settings = await self._get_world_settings(
            novel_id=novel_id,
            setting_type=rule_type
        )

        if not settings:
            return None

        # Filter by keywords if provided
        if keywords:
            settings = await self._filter_by_keywords(settings, keywords)

        if not settings:
            return None

        # Return first matching setting
        return settings[0].details

    async def query_multiple_types(
        self,
        novel_id: int,
        rule_types: List[str]
    ) -> List[Dict[str, Any]]:
        """
        Query multiple rule types at once

        Args:
            novel_id: The novel ID
            rule_types: List of rule types to query

        Returns:
            List of rule details
        """
        results = []

        for rule_type in rule_types:
            result = await self.query_world_rules(
                novel_id=novel_id,
                rule_type=rule_type
            )
            if result:
                results.append(result)

        return results

    async def query_by_keywords(
        self,
        novel_id: int,
        keywords: List[str],
        rule_type: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Query rules by keywords across all types

        Args:
            novel_id: The novel ID
            keywords: Keywords to search for
            rule_type: Optional rule type filter

        Returns:
            List of matching rules
        """
        # Get all settings or filtered by type
        settings = await self._get_world_settings(
            novel_id=novel_id,
            setting_type=rule_type
        )

        if not settings:
            return []

        # Filter by keywords
        filtered = await self._filter_by_keywords(settings, keywords)

        return [s.details for s in filtered]

    async def check_consistency(
        self,
        novel_id: int,
        content: str,
        strict_mode: bool = False
    ) -> List[Dict[str, Any]]:
        """
        Check if content contradicts existing world rules

        Args:
            novel_id: The novel ID
            content: Content to check
            strict_mode: If True, report all issues; if False, only critical

        Returns:
            List of consistency issues
        """
        issues = []

        # Get all existing rules
        all_rules = await self._get_all_rules(novel_id)

        # Check for contradictions
        for rule_type, settings_list in all_rules.items():
            for settings in settings_list:
                rule_issues = await self._check_rule_consistency(
                    rule_type=rule_type,
                    rules=settings,
                    content=content
                )
                issues.extend(rule_issues)

        return issues

    async def get_related_entities(
        self,
        novel_id: int,
        rule_type: str,
        entity_name: str
    ) -> List[Dict[str, Any]]:
        """
        Get entities related to a specific rule

        Args:
            novel_id: The novel ID
            rule_type: Type of rule
            entity_name: Name of the entity

        Returns:
            List of related entities
        """
        settings = await self._get_world_settings(
            novel_id=novel_id,
            setting_type=rule_type
        )

        related = []

        for setting in settings:
            details = setting.details

            # Check if this setting matches the entity
            if details.get("name") == entity_name:
                # Extract related entities
                if "characters" in details:
                    related.extend([
                        {"type": "character", "name": c}
                        for c in details["characters"]
                    ])

                if "related_sects" in details:
                    related.extend([
                        {"type": "organization", "name": s}
                        for s in details["related_sects"]
                    ])

                if "regions" in details:
                    for region in details["regions"]:
                        related.append({
                            "type": "geography",
                            "name": region.get("name"),
                            "description": region.get("description")
                        })

        return related

    async def get_rule_usage_history(
        self,
        novel_id: int,
        rule_name: str
    ) -> List[Dict[str, Any]]:
        """
        Get where a rule has been used in the novel

        Args:
            novel_id: The novel ID
            rule_name: Name of the rule

        Returns:
            List of chapters where the rule was used
        """
        chapters = await self._search_chapters_with_rule(
            novel_id=novel_id,
            rule_name=rule_name
        )

        return [
            {
                "chapter": _chapter_no(ch),
                "title": ch.title,
                "snippet": ch.content[:200] + "..." if len(ch.content) > 200 else ch.content
            }
            for ch in chapters
        ]

    async def suggest_compatible_rules(
        self,
        novel_id: int,
        content: str,
        max_suggestions: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Suggest world rules compatible with current content

        Args:
            novel_id: The novel ID
            content: Current content
            max_suggestions: Maximum number of suggestions

        Returns:
            List of suggested rules
        """
        # Get all rules
        all_rules = await self._get_all_rules(novel_id)

        suggestions = []

        # Analyze content for keywords
        content_lower = content.lower()

        for rule_type, rules in all_rules.items():
            rule_list = rules if isinstance(rules, list) else [rules]

            for rule in rule_list:
                if not isinstance(rule, dict):
                    continue

                rule_name = rule.get("name", "")
                if not rule_name:
                    continue

                # Check if content mentions this rule
                if rule_name.lower() in content_lower:
                    suggestions.append({
                        "type": rule_type,
                        "name": rule_name,
                        "confidence": "high",
                        "reason": f"内容中提到了{rule_name}"
                    })

                # Check for related keywords
                if "keywords" in rule and isinstance(rule["keywords"], list):
                    for keyword in rule["keywords"]:
                        if isinstance(keyword, str) and keyword.lower() in content_lower:
                            suggestions.append({
                                "type": rule_type,
                                "name": rule_name,
                                "confidence": "medium",
                                "reason": f"内容中提到了相关概念：{keyword}"
                            })
                            break

        return suggestions[:max_suggestions]

    async def _get_world_settings(
        self,
        novel_id: int,
        setting_type: Optional[str] = None
    ) -> List[WorldSetting]:
        """Get world settings from database"""
        query = select(WorldSetting).where(WorldSetting.novel_id == novel_id)

        if setting_type:
            # Convert string to SettingType enum
            try:
                type_enum = SettingType(setting_type)
                query = query.where(WorldSetting.type == type_enum)
            except ValueError:
                logger.warning(f"Invalid setting type: {setting_type}")
                return []

        result = await self.db.execute(query)
        return result.scalars().all()

    async def _get_all_rules(self, novel_id: int) -> Dict[str, List[Dict[str, Any]]]:
        """Get all world rules organized by type"""
        settings = await self._get_world_settings(novel_id=novel_id)

        all_rules = {}

        for setting in settings:
            rule_type = setting.type.value if hasattr(setting.type, 'value') else str(setting.type)

            if rule_type not in all_rules:
                all_rules[rule_type] = []

            all_rules[rule_type].append(setting.details)

        return all_rules

    async def _filter_by_keywords(
        self,
        settings: List[WorldSetting],
        keywords: List[str]
    ) -> List[WorldSetting]:
        """Filter settings by keywords"""
        filtered = []

        for setting in settings:
            details_str = str(setting.details).lower()

            # Check if any keyword matches
            if any(kw.lower() in details_str for kw in keywords):
                filtered.append(setting)

        return filtered

    async def _check_rule_consistency(
        self,
        rule_type: str,
        rules: Dict[str, Any],
        content: str
    ) -> List[Dict[str, Any]]:
        """Check if content contradicts specific rules"""
        issues = []

        # Cultivation system checks
        if rule_type == "cultivation":
            issues.extend(await self._check_cultivation_consistency(rules, content))

        # Organization rules
        elif rule_type == "organization":
            issues.extend(await self._check_organization_consistency(rules, content))

        return issues

    async def _check_cultivation_consistency(
        self,
        rules: Dict[str, Any],
        content: str
    ) -> List[Dict[str, Any]]:
        """Check cultivation-related consistency"""
        issues = []

        # Check for cultivation level contradictions
        if "levels" in rules:
            levels = [level["name"] for level in rules.get("levels", [])]

            # Check if content mentions impossible actions
            for i, level in enumerate(levels):
                next_levels = levels[i+1:i+3]  # Next 1-2 levels

                for higher_level in next_levels:
                    # Pattern: "炼气期却能做筑基期的事"
                    # Check if lower level can do higher level abilities
                    if level in content and higher_level in content:
                        # Simple check: if both levels mentioned, look for contradiction indicators
                        contradiction_keywords = ["碾压", "秒杀", "击败", "轻易", "轻松"]
                        if any(kw in content for kw in contradiction_keywords):
                            issues.append({
                                "type": "cultivation_contradiction",
                                "severity": "high",
                                "description": f"内容中{level}修士展现了{higher_level}才能有的能力",
                                "suggestion": f"修改内容或调整境界设定"
                            })

        return issues

    async def _check_organization_consistency(
        self,
        rules: Dict[str, Any],
        content: str
    ) -> List[Dict[str, Any]]:
        """Check organization-related consistency"""
        issues = []

        if "rules" in rules:
            org_rules = rules["rules"]
            org_name = rules.get("name", "")

            # Check if content violates organizational rules
            for rule in org_rules:
                # Simple pattern matching
                if "不可相残" in rule and ("同门相残" in content or "自相残杀" in content):
                    issues.append({
                        "type": "organization_violation",
                        "severity": "medium",
                        "description": f"违反了{org_name}的规则：{rule}",
                        "suggestion": "修改情节或调整设定"
                    })

        return issues

    async def _search_chapters_with_rule(
        self,
        novel_id: int,
        rule_name: str
    ) -> List[Chapter]:
        """Search chapters that mention a specific rule"""
        query = select(Chapter).where(
            and_(
                Chapter.novel_id == novel_id,
                Chapter.content.contains(rule_name)
            )
        )

        result = await self.db.execute(query)
        return result.scalars().all()
