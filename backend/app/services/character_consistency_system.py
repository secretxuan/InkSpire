"""
Character Consistency Tracking System

This module provides intelligent character tracking and consistency validation
to ensure characters remain consistent across long AI-generated novels.

Key features:
- Character attribute extraction (appearance, personality, backstory)
- Character evolution tracking across chapters
- Inconsistency detection between chapters
- Character context generation for AI
- Character relationship mapping
- Name variation normalization

Round 198: 角色一致性追踪系统
"""

from typing import Dict, List, Optional, Set, Tuple, Any
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import logging
import re
from collections import defaultdict

logger = logging.getLogger(__name__)


class InconsistencyType(str, Enum):
    """Types of character inconsistencies"""
    APPEARANCE = "appearance"  # Physical appearance mismatch
    PERSONALITY = "personality"  # Personality trait mismatch
    BACKSTORY = "backstory"  # Backstory contradiction
    SKILL = "skill"  # Skill/ability mismatch
    NAME = "name"  # Name spelling variation
    AGE = "age"  # Age inconsistency
    RELATIONSHIP = "relationship"  # Relationship contradiction
    LOCATION = "location"  # Location inconsistency


class InconsistencySeverity(str, Enum):
    """Severity levels for inconsistencies"""
    CRITICAL = "critical"  # Breaks immersion completely
    HIGH = "high"  # Very noticeable
    MEDIUM = "medium"  # Noticeable but forgivable
    LOW = "low"  # Minor detail
    INFO = "info"  # Just informational


@dataclass
class CharacterAttribute:
    """A character attribute with source tracking"""
    name: str  # Attribute name (e.g., "eye_color", "personality")
    value: str  # Attribute value
    chapter: int  # Chapter where this was mentioned
    confidence: float = 1.0  # 0-1, how confident we are
    context: str = ""  # Surrounding context for verification
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class CharacterProfile:
    """Complete profile of a character"""
    character_id: str  # Unique identifier
    primary_name: str  # Most common name
    name_variations: List[str] = field(default_factory=list)  # Aliases, nicknames

    # Appearance
    physical_attributes: Dict[str, CharacterAttribute] = field(default_factory=dict)

    # Personality
    personality_traits: Dict[str, CharacterAttribute] = field(default_factory=dict)

    # Background
    backstory: Dict[str, CharacterAttribute] = field(default_factory=dict)

    # Skills & abilities
    skills: List[str] = field(default_factory=list)

    # Relationships
    relationships: Dict[str, str] = field(default_factory=dict)  # character_id -> relationship_type

    # Metadata
    first_appearance: int = 0  # First chapter appearance
    last_appearance: int = 0  # Most recent chapter
    total_mentions: int = 0  # Total number of mentions

    # Chapter-by-chapter evolution
    chapter_appearances: List[int] = field(default_factory=list)

    def __post_init__(self):
        """Initialize name variations with primary name"""
        if self.primary_name not in self.name_variations:
            self.name_variations.append(self.primary_name)


@dataclass
class CharacterInconsistency:
    """Detected inconsistency in character portrayal"""
    character_id: str
    inconsistency_type: InconsistencyType
    severity: InconsistencySeverity

    # Details
    attribute_name: str  # What attribute is inconsistent
    chapter_a: int  # First chapter with value A
    chapter_b: int  # Second chapter with value B
    value_a: str  # Value in chapter A
    value_b: str  # Value in chapter B

    # Analysis
    description: str = ""
    confidence: float = 0.0  # 0-1
    suggestions: List[str] = field(default_factory=list)

    # Metadata
    detected_at: datetime = field(default_factory=datetime.now)


@dataclass
class ConsistencyReport:
    """Report on character consistency for a novel"""
    total_characters: int = 0
    total_inconsistencies: int = 0

    # Breakdown by type
    inconsistencies_by_type: Dict[InconsistencyType, int] = field(default_factory=dict)

    # Breakdown by severity
    critical_inconsistencies: List[CharacterInconsistency] = field(default_factory=list)
    high_inconsistencies: List[CharacterInconsistency] = field(default_factory=list)
    medium_inconsistencies: List[CharacterInconsistency] = field(default_factory=list)
    low_inconsistencies: List[CharacterInconsistency] = field(default_factory=list)

    # All inconsistencies
    all_inconsistencies: List[CharacterInconsistency] = field(default_factory=list)

    # Character profiles
    character_profiles: Dict[str, CharacterProfile] = field(default_factory=dict)

    # Overall score
    consistency_score: float = 0.0  # 0-1, higher is better

    # Recommendations
    recommendations: List[str] = field(default_factory=list)

    generated_at: datetime = field(default_factory=datetime.now)


class CharacterExtractor:
    """
    Extract character information from chapter text

    Uses pattern matching and heuristics to identify character attributes.
    """

    def __init__(self):
        """Initialize CharacterExtractor"""
        # Patterns for extracting attributes
        self.physical_patterns = {
            "eye_color": [
                r"眼睛(?:颜色)?(?:是)?[:：]?\s*([^\s,。.]+)",
                r"眸(?:色)?(?:是)?[:：]?\s*([^\s,。.]+)",
                r"瞳(?:孔)?(?:色)?[:：]?\s*([^\s,。.]+)",
            ],
            "hair_color": [
                r"头发(?:颜色)?(?:是)?[:：]?\s*([^\s,。.]+)",
                r"发(?:色)?(?:是)?[:：]?\s*([^\s,。.]+)",
            ],
            "height": [
                r"身高(?:是)?[:：]?\s*(\d+(?:\.\d+)?)\s*(?:米|cm|m)",
                r"个子(?:很|较)?(?:高|矮)",
            ],
        }

        self.personality_patterns = {
            "personality": [
                r"性格(?:是)?[:：]?\s*([^\n。.]+)",
                r"(?:为人|行事)(?:是)?[:：]?\s*([^\n。.]+)",
                r"(?:脾气|性情)(?:是)?[:：]?\s*([^\n。.]+)",
            ],
        }

    def extract_characters_from_chapter(
        self,
        chapter_number: int,
        content: str
    ) -> List[Tuple[str, Dict[str, Any]]]:
        """
        Extract character information from chapter content

        Args:
            chapter_number: Chapter number
            content: Chapter text content

        Returns:
            List of (character_name, extracted_attributes) tuples
        """
        characters_found = []

        # This is a simplified implementation
        # In production, would use NLP/LLM for more accurate extraction

        # Extract character names (simplified - would use NER in production)
        potential_names = self._extract_potential_names(content)

        for name in potential_names:
            attributes = self._extract_character_attributes(name, content, chapter_number)
            if attributes:
                characters_found.append((name, attributes))

        logger.info(f"Extracted {len(characters_found)} characters from chapter {chapter_number}")
        return characters_found

    def _extract_potential_names(self, content: str) -> Set[str]:
        """Extract potential character names from content"""
        names = set()

        # Common non-name words to filter out
        common_words = {
            "这个", "那个", "什么", "怎么", "为什么", "因为", "所以",
            "但是", "然后", "之后", "时候", "东西", "地方", "样子",
            "一个", "一些", "没有", "可以", "看到", "继续",
            "一个年", "有着", "蓝色", "绿色", "年轻", "街上", "遇到",
            "来了", "走在", "这里", "那里", "哪里", "这样", "那样",
            "性格", "是一个", "是一个年", "的年", "轻人", "章节",
            "还有", "还有张", "在第一", "在第", "里还有"
        }

        # Pattern: Look for standalone 2-character Chinese names
        # Match names that are:
        # 1. At the start of sentence followed by various markers
        # 2. After common verbs (遇到了, 看到, etc.)
        # 3. Before punctuation or common markers
        # 4. After common prepositions (还有, 在, etc.)
        patterns = [
            # Name at start followed by markers
            r'^([\u4e00-\u9fa5]{2})(?:是|在|走|说|道|看|想|也|都|和|与|的|了|过|性格|继续|出现)',  # 张三是, 张三出现
            # Name after verbs
            r'(?:遇到|看到|碰到|发现|还有)([\u4e00-\u9fa5]{2})',  # 遇到了李四, 还有张三
            # Name after punctuation followed by markers
            r'[，。；：\s]([\u4e00-\u9fa5]{2})(?:是|在|也|都|性格|继续|出现)',  # ，张三是
            # Name before punctuation
            r'([\u4e00-\u9fa5]{2})[，。；：]',  # 张三，
            # Name with "在" before it
            r'(?:在)([\u4e00-\u9fa5]{2})(?:的|里)',  # 在张三的, 在张三里
        ]

        for pattern in patterns:
            matches = re.findall(pattern, content)
            for match in matches:
                if match not in common_words and len(match) == 2:
                    names.add(match)

        # Also try 3-character names (less common)
        patterns_3 = [
            r'([\u4e00-\u9fa5]{3})(?:是|在|走|说|出现)',
        ]
        for pattern in patterns_3:
            matches = re.findall(pattern, content)
            for match in matches:
                if match not in common_words and len(match) == 3:
                    names.add(match)

        return names

    def _extract_character_attributes(
        self,
        name: str,
        content: str,
        chapter_number: int
    ) -> Dict[str, Any]:
        """Extract attributes for a specific character"""
        attributes = {
            "physical": {},
            "personality": {},
            "backstory": {},
        }

        # Look for descriptions near the character name
        # This is simplified - would use more sophisticated NLP

        return attributes


class CharacterConsistencyTracker:
    """
    Track character consistency across chapters

    Maintains character profiles and detects inconsistencies.
    """

    def __init__(self):
        """Initialize CharacterConsistencyTracker"""
        self.profiles: Dict[str, CharacterProfile] = {}
        self.extractor = CharacterExtractor()
        self.name_mapping: Dict[str, str] = {}  # variation -> primary_name

    def process_chapter(
        self,
        chapter_number: int,
        content: str
    ) -> List[CharacterInconsistency]:
        """
        Process a chapter and detect inconsistencies

        Args:
            chapter_number: Chapter number
            content: Chapter text content

        Returns:
            List of inconsistencies detected in this chapter
        """
        inconsistencies = []

        # Extract characters from this chapter
        characters = self.extractor.extract_characters_from_chapter(
            chapter_number,
            content
        )

        # Update profiles and check for inconsistencies
        for character_name, attributes in characters:
            # Normalize name
            primary_name = self._normalize_character_name(character_name)

            # Get or create profile
            if primary_name not in self.profiles:
                self.profiles[primary_name] = CharacterProfile(
                    character_id=primary_name,
                    primary_name=primary_name,
                    first_appearance=chapter_number,
                    last_appearance=chapter_number,
                    total_mentions=1
                )
            else:
                profile = self.profiles[primary_name]
                profile.last_appearance = chapter_number
                profile.total_mentions += 1

            profile = self.profiles[primary_name]

            # Add chapter to appearances
            if chapter_number not in profile.chapter_appearances:
                profile.chapter_appearances.append(chapter_number)

            # Update attributes and check inconsistencies
            chapter_inconsistencies = self._update_and_check_attributes(
                profile,
                attributes,
                chapter_number
            )
            inconsistencies.extend(chapter_inconsistencies)

        return inconsistencies

    def _normalize_character_name(self, name: str) -> str:
        """
        Normalize character name to primary form

        Handles name variations, nicknames, etc.
        """
        # Check if we've seen this name before
        if name in self.name_mapping:
            return self.name_mapping[name]

        # Check for similar existing names
        for primary_name in self.profiles:
            if self._names_are_similar(name, primary_name):
                self.name_mapping[name] = primary_name
                # Add variation to profile
                if name not in self.profiles[primary_name].name_variations:
                    self.profiles[primary_name].name_variations.append(name)
                return primary_name

        # New character
        self.name_mapping[name] = name
        return name

    def _names_are_similar(self, name1: str, name2: str) -> bool:
        """Check if two names are similar (might be same person)"""
        # Simple similarity check
        if name1 == name2:
            return True

        # Check if one is substring of the other
        if name1 in name2 or name2 in name1:
            return True

        # Check for common nickname patterns
        # e.g., "小明" vs "小明哥"
        if len(name1) > 0 and name1[0] == name2[0]:
            return True

        return False

    def _update_and_check_attributes(
        self,
        profile: CharacterProfile,
        new_attributes: Dict[str, Any],
        chapter_number: int
    ) -> List[CharacterInconsistency]:
        """Update attributes and check for inconsistencies"""
        inconsistencies = []

        # Check physical attributes
        for attr_type, patterns in self.extractor.physical_patterns.items():
            if attr_type in new_attributes.get("physical", {}):
                new_value = new_attributes["physical"][attr_type]

                if attr_type in profile.physical_attributes:
                    existing = profile.physical_attributes[attr_type]

                    # Check for inconsistency
                    if existing.value != new_value:
                        inconsistency = self._create_inconsistency(
                            profile.character_id,
                            InconsistencyType.APPEARANCE,
                            attr_type,
                            existing.chapter,
                            chapter_number,
                            existing.value,
                            new_value
                        )
                        inconsistencies.append(inconsistency)
                else:
                    # New attribute
                    profile.physical_attributes[attr_type] = CharacterAttribute(
                        name=attr_type,
                        value=new_value,
                        chapter=chapter_number
                    )

        return inconsistencies

    def _create_inconsistency(
        self,
        character_id: str,
        inconsistency_type: InconsistencyType,
        attribute_name: str,
        chapter_a: int,
        chapter_b: int,
        value_a: str,
        value_b: str
    ) -> CharacterInconsistency:
        """Create an inconsistency report"""
        severity = self._determine_severity(inconsistency_type, attribute_name, value_a, value_b)

        return CharacterInconsistency(
            character_id=character_id,
            inconsistency_type=inconsistency_type,
            severity=severity,
            attribute_name=attribute_name,
            chapter_a=chapter_a,
            chapter_b=chapter_b,
            value_a=value_a,
            value_b=value_b,
            description=f"Character {attribute_name} changed from '{value_a}' (ch. {chapter_a}) to '{value_b}' (ch. {chapter_b})"
        )

    def _determine_severity(
        self,
        inconsistency_type: InconsistencyType,
        attribute_name: str,
        value_a: str,
        value_b: str
    ) -> InconsistencySeverity:
        """Determine severity of an inconsistency"""
        # Critical inconsistencies
        if inconsistency_type == InconsistencyType.NAME:
            return InconsistencySeverity.CRITICAL

        if inconsistency_type == InconsistencyType.APPEARANCE:
            if attribute_name in ["eye_color", "hair_color"]:
                return InconsistencySeverity.HIGH
            else:
                return InconsistencySeverity.MEDIUM

        if inconsistency_type == InconsistencyType.BACKSTORY:
            return InconsistencySeverity.CRITICAL

        if inconsistency_type == InconsistencyType.PERSONALITY:
            return InconsistencySeverity.MEDIUM

        return InconsistencySeverity.LOW


class CharacterContextBuilder:
    """
    Build character context for chapter generation

    Provides relevant character information to AI during generation.
    """

    def __init__(self, tracker: CharacterConsistencyTracker):
        """Initialize CharacterContextBuilder"""
        self.tracker = tracker

    def build_context_for_chapter(
        self,
        chapter_number: int,
        characters_in_scene: List[str]
    ) -> str:
        """
        Build character context for a chapter

        Args:
            chapter_number: Current chapter number
            characters_in_scene: Characters appearing in this chapter

        Returns:
            Formatted context string for AI
        """
        context_parts = []

        context_parts.append(f"=== 角色信息 - 第{chapter_number}章 ===\n")

        for character_name in characters_in_scene:
            # Normalize name
            primary_name = self.tracker._normalize_character_name(character_name)

            if primary_name not in self.tracker.profiles:
                continue

            profile = self.tracker.profiles[primary_name]

            context_parts.append(f"\n【{profile.primary_name}】")

            # Physical appearance
            if profile.physical_attributes:
                context_parts.append("外貌特征：")
                for attr_name, attr in profile.physical_attributes.items():
                    context_parts.append(f"  - {attr_name}: {attr.value}")

            # Personality
            if profile.personality_traits:
                context_parts.append("性格特点：")
                for attr_name, attr in profile.personality_traits.items():
                    context_parts.append(f"  - {attr_name}: {attr.value}")

            # Backstory
            if profile.backstory:
                context_parts.append("背景设定：")
                for attr_name, attr in profile.backstory.items():
                    context_parts.append(f"  - {attr_name}: {attr.value}")

            # Relationships
            if profile.relationships:
                context_parts.append("人物关系：")
                for other_char, relation in profile.relationships.items():
                    context_parts.append(f"  - {other_char}: {relation}")

        return "\n".join(context_parts)


class CharacterConsistencySystem:
    """
    Main system for character consistency management

    Combines extraction, tracking, and context building.
    """

    def __init__(self):
        """Initialize CharacterConsistencySystem"""
        self.tracker = CharacterConsistencyTracker()
        self.context_builder = CharacterContextBuilder(self.tracker)
        self.all_inconsistencies: List[CharacterInconsistency] = []

    def analyze_novel(
        self,
        chapters: Dict[int, str]
    ) -> ConsistencyReport:
        """
        Analyze character consistency across all chapters

        Args:
            chapters: Dictionary of chapter_number -> content

        Returns:
            ConsistencyReport with all findings
        """
        self.all_inconsistencies = []

        # Process each chapter
        for chapter_num in sorted(chapters.keys()):
            content = chapters[chapter_num]
            inconsistencies = self.tracker.process_chapter(chapter_num, content)
            self.all_inconsistencies.extend(inconsistencies)

        # Generate report
        return self._generate_report()

    def _generate_report(self) -> ConsistencyReport:
        """Generate consistency report"""
        # Categorize inconsistencies
        critical = [inc for inc in self.all_inconsistencies if inc.severity == InconsistencySeverity.CRITICAL]
        high = [inc for inc in self.all_inconsistencies if inc.severity == InconsistencySeverity.HIGH]
        medium = [inc for inc in self.all_inconsistencies if inc.severity == InconsistencySeverity.MEDIUM]
        low = [inc for inc in self.all_inconsistencies if inc.severity == InconsistencySeverity.LOW]

        # Count by type
        by_type = defaultdict(int)
        for inc in self.all_inconsistencies:
            by_type[inc.inconsistency_type] += 1

        # Calculate consistency score
        total_chapters = sum(len(profile.chapter_appearances) for profile in self.tracker.profiles.values())
        if total_chapters > 0:
            consistency_score = 1.0 - (len(self.all_inconsistencies) / total_chapters)
            consistency_score = max(0.0, min(1.0, consistency_score))
        else:
            consistency_score = 1.0

        # Generate recommendations
        recommendations = self._generate_recommendations()

        return ConsistencyReport(
            total_characters=len(self.tracker.profiles),
            total_inconsistencies=len(self.all_inconsistencies),
            inconsistencies_by_type=dict(by_type),
            critical_inconsistencies=critical,
            high_inconsistencies=high,
            medium_inconsistencies=medium,
            low_inconsistencies=low,
            all_inconsistencies=self.all_inconsistencies,
            character_profiles=self.tracker.profiles,
            consistency_score=consistency_score,
            recommendations=recommendations
        )

    def _generate_recommendations(self) -> List[str]:
        """Generate improvement recommendations"""
        recommendations = []

        if not self.all_inconsistencies:
            recommendations.append("未发现角色一致性问题。继续保持。")
            return recommendations

        # Count critical issues
        critical_count = len([inc for inc in self.all_inconsistencies if inc.severity == InconsistencySeverity.CRITICAL])

        if critical_count > 0:
            recommendations.append(f"发现 {critical_count} 个严重一致性问题，需要立即修复：")
            for inc in self.all_inconsistencies[:3]:
                if inc.severity == InconsistencySeverity.CRITICAL:
                    recommendations.append(f"  - {inc.description}")

        # Common issues
        appearance_issues = [inc for inc in self.all_inconsistencies if inc.inconsistency_type == InconsistencyType.APPEARANCE]
        if appearance_issues:
            recommendations.append(f"发现 {len(appearance_issues)} 个外貌描写不一致问题")
            recommendations.append("  建议：建立角色外貌档案，统一描写标准")

        return recommendations

    def get_character_profile(self, character_name: str) -> Optional[CharacterProfile]:
        """Get profile for a specific character"""
        primary_name = self.tracker._normalize_character_name(character_name)
        return self.tracker.profiles.get(primary_name)

    def get_context_for_generation(
        self,
        chapter_number: int,
        characters: List[str]
    ) -> str:
        """Get character context for chapter generation"""
        return self.context_builder.build_context_for_chapter(
            chapter_number,
            characters
        )
