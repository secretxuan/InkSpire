"""
Intelligent Content Consistency Checking System

This system provides real-time consistency checking during writing,
detecting contradictions, character inconsistencies, timeline issues,
and setting violations before they become major problems.
"""

from typing import Dict, List, Optional, Any, Tuple, Set
from dataclasses import dataclass, field
from datetime import datetime, date, timedelta
from enum import Enum
import json
import re
import random
from collections import Counter, defaultdict
from decimal import Decimal

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, func, desc


class ConsistencyIssueType(str, Enum):
    """Types of consistency issues"""
    CHARACTER_TRAIT_CONFLICT = "character_trait_conflict"  # Character acts against established traits
    CHARACTER_NAME_VARIATION = "character_name_variation"  # Same character with different names
    TIMELINE_CONFLICT = "timeline_conflict"  # Events impossible in timeline
    SETTING_CONTRADICTION = "setting_contradiction"  # Location/setting inconsistent
    POWER_LEVEL_MISMATCH = "power_level_mismatch"  # Abilities inconsistent
    RELATIONSHIP_CONFLICT = "relationship_conflict"  # Character relationships don't match
    PLOT_HOLE = "plot_hole"  # Unresolved plot point or contradiction
    CANON_VIOLATION = "canon_violation"  # Violates established facts
    DIALOGUE_INCONSISTENCY = "dialogue_inconsistency"  # Speech patterns inconsistent
    PHYSICAL_IMPOSSIBILITY = "physical_impossibility"  # Physically impossible events


class IssueSeverity(str, Enum):
    """Severity levels of consistency issues"""
    CRITICAL = "critical"  # Must fix - breaks story
    MAJOR = "major"  # Should fix - confuses readers
    MODERATE = "moderate"  # Consider fixing - minor inconsistency
    MINOR = "minor"  # Nice to fix - minor detail
    SUGGESTION = "suggestion"  # Optional improvement


class ConsistencyRule(str, Enum):
    """Types of consistency rules"""
    CHARACTER_TRAIT = "character_trait"  # Character must stay in character
    CHARACTER_NAME = "character_name"  # Character names must be consistent
    TIMELINE = "timeline"  # Timeline must be logical
    SETTING = "setting"  # Settings must be consistent
    POWER = "power"  # Power levels must be consistent
    RELATIONSHIP = "relationship"  # Relationships must be consistent
    DIALOGUE = "dialogue"  # Dialogue patterns must be consistent
    PHYSICS = "physics"  # Must be physically possible


@dataclass
class CharacterTrait:
    """Character trait definition"""
    trait_id: str
    character_id: str
    trait_type: str  # "personality", "ability", "background", "speech_pattern"

    # Trait details
    name: str  # e.g., "brave", "shy", "sarcastic"
    value: str  # e.g., "very_brave", "slightly_shy"
    description: str = ""

    # Context
    chapter_introduced: int = 0
    examples: List[str] = field(default_factory=list)  # Text examples showing trait

    # Confidence
    confidence_score: float = 1.0  # 0-1, how certain we are about this trait

    # Metadata
    first_seen: datetime = field(default_factory=datetime.utcnow)
    last_updated: datetime = field(default_factory=datetime.utcnow)


@dataclass
class ConsistencyIssue:
    """Detected consistency issue"""
    issue_id: str
    novel_id: int
    chapter_id: int

    # Issue details
    issue_type: ConsistencyIssueType
    severity: IssueSeverity
    rule_violated: ConsistencyRule

    # Description
    title: str
    description: str
    location_in_text: str = ""
    excerpt: str = ""

    # Context
    conflicting_entity: str = ""  # e.g., character name
    established_fact: str = ""  # What was established before
    current_violation: str = ""  # What contradicts it

    # Resolution
    is_resolved: bool = False
    resolution_notes: str = ""

    # AI suggestion
    suggested_fix: str = ""
    confidence_score: float = 0.5  # 0-1

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class ConsistencyReport:
    """Consistency check report for chapter"""
    report_id: str
    novel_id: int
    chapter_id: int

    # Issues
    total_issues: int = 0
    issues_by_type: Dict[ConsistencyIssueType, int] = field(default_factory=dict)
    issues_by_severity: Dict[IssueSeverity, int] = field(default_factory=dict)

    # Scores
    consistency_score: float = 1.0  # 0-1, higher is better
    character_consistency: float = 1.0
    timeline_consistency: float = 1.0
    setting_consistency: float = 1.0

    # Details
    issues: List[ConsistencyIssue] = field(default_factory=list)

    # Recommendations
    recommended_fixes: List[str] = field(default_factory=list)

    # Metadata
    generated_at: datetime = field(default_factory=datetime.utcnow)


class TraitExtractor:
    """
    Extract character traits from content

    Features:
    - Personality detection
    - Speech pattern analysis
    - Behavior identification
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def extract_traits(
        self,
        content: str,
        character_name: str,
        chapter_id: int
    ) -> List[CharacterTrait]:
        """Extract traits from content"""
        traits = []

        # Personality indicators
        personality_patterns = {
            "brave": ["brave", "courageous", "fearless", "bold", "daring"],
            "shy": ["shy", "timid", "hesitant", "nervous", "withdrawn"],
            "sarcastic": ["sarcastic", "mocking", "ironic", "cynical"],
            "kind": ["kind", "gentle", "caring", "compassionate", "loving"],
            "aggressive": ["aggressive", "hostile", "violent", "angry"]
        }

        content_lower = content.lower()

        for trait_name, indicators in personality_patterns.items():
            for indicator in indicators:
                if indicator in content_lower:
                    trait = CharacterTrait(
                        trait_id=f"trait_{character_name}_{trait_name}_{random.randint(1000, 9999)}",
                        character_id=character_name,
                        trait_type="personality",
                        name=trait_name,
                        value=indicator,
                        description=f"Character shows {trait_name} behavior",
                        chapter_introduced=chapter_id,
                        confidence_score=0.7
                    )
                    traits.append(trait)
                    break

        # Speech patterns
        if character_name in content:
            # Find dialogue by this character
            dialogue_pattern = f'{character_name}.*?"said|asked|replied|exclaimed'
            matches = re.findall(dialogue_pattern, content, re.IGNORECASE)

            if matches:
                # Check speech patterns
                speech_trait = CharacterTrait(
                    trait_id=f"trait_{character_name}_speech_{random.randint(1000, 9999)}",
                    character_id=character_name,
                    trait_type="speech_pattern",
                    name="dialogue_present",
                    value="has_dialogue",
                    description=f"Character has dialogue in chapter",
                    chapter_introduced=chapter_id,
                    examples=matches[:3],  # Store first 3 examples
                    confidence_score=0.9
                )
                traits.append(speech_trait)

        return traits


class TimelineValidator:
    """
    Validate timeline consistency

    Features:
    - Event ordering
    - Time gap detection
    - Chronological impossibility
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def validate_timeline(
        self,
        current_chapter: int,
        content: str,
        previous_events: List[Dict[str, Any]]
    ) -> List[ConsistencyIssue]:
        """Validate timeline consistency"""
        issues = []

        # Extract time indicators
        time_patterns = [
            r'\b(\d+) (?:hours?|hrs?)\s+(?:later|ago|before|after)\b',
            r'\b(\d+) (?:days?|dys?)\s+(?:later|ago|before|after)\b',
            r'\b(\d+) (?:weeks?|wks?)\s+(?:later|ago|before|after)\b',
            r'\b(\d+) (?:months?|mons?)\s+(?:later|ago|before|after)\b'
        ]

        for pattern in time_patterns:
            matches = re.findall(pattern, content, re.IGNORECASE)
            for match in matches:
                # Basic validation - check for impossible time jumps
                time_value = int(match)
                if time_value > 1000:  # More than 1000 years
                    issue = ConsistencyIssue(
                        issue_id=f"timeline_{random.randint(1000, 9999)}",
                        novel_id=0,  # Will be set by caller
                        chapter_id=current_chapter,
                        issue_type=ConsistencyIssueType.TIMELINE_CONFLICT,
                        severity=IssueSeverity.MAJOR,
                        rule_violated=ConsistencyRule.TIMELINE,
                        title="Implausible time duration",
                        description=f"Time jump of {time_value} seems unrealistic",
                        location_in_text=match,
                        confidence_score=0.6
                    )
                    issues.append(issue)

        # Check for contradictory time references
        if "yesterday" in content.lower() and "a week ago" in content.lower():
            issue = ConsistencyIssue(
                issue_id=f"time_contradiction_{random.randint(1000, 9999)}",
                novel_id=0,
                chapter_id=current_chapter,
                issue_type=ConsistencyIssueType.TIMELINE_CONFLICT,
                severity=IssueSeverity.MODERATE,
                rule_violated=ConsistencyRule.TIMELINE,
                title="Conflicting time references",
                description="Content references both 'yesterday' and 'a week ago'",
                confidence_score=0.7
            )
            issues.append(issue)

        return issues


class CharacterConsistencyChecker:
    """
    Check character consistency

    Features:
    - Trait validation
    - Behavior verification
    - Name consistency
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def check_character_consistency(
        self,
        content: str,
        character_name: str,
        established_traits: List[CharacterTrait],
        chapter_id: int
    ) -> List[ConsistencyIssue]:
        """Check if character acts consistently"""
        issues = []
        content_lower = content.lower()

        # Get established personality traits
        personality_traits = {
            trait.name for trait in established_traits
            if trait.trait_type == "personality"
        }

        # Check for trait violations
        trait_violations = {
            "brave": ["cowardly", "afraid", "terrified", "fled in fear"],
            "shy": ["boldly", "confidently", "without hesitation", "fearlessly"],
            "kind": ["cruel", "mean", "harsh", "vicious", "sadistic"],
            "aggressive": ["gentle", "peaceful", "calm", "friendly"]
        }

        for trait in personality_traits:
            if trait in trait_violations:
                violations = trait_violations[trait]
                for violation in violations:
                    if violation in content_lower:
                        issue = ConsistencyIssue(
                            issue_id=f"char_conflict_{character_name}_{random.randint(1000, 9999)}",
                            novel_id=0,
                            chapter_id=chapter_id,
                            issue_type=ConsistencyIssueType.CHARACTER_TRAIT_CONFLICT,
                            severity=IssueSeverity.MAJOR,
                            rule_violated=ConsistencyRule.CHARACTER_TRAIT,
                            title=f"Character acting out of character",
                            description=f"{character_name} is established as {trait} but shows {violation} behavior",
                            conflicting_entity=character_name,
                            established_fact=f"Character is {trait}",
                            current_violation=f"Shows {violation} behavior",
                            suggested_fix=f"Either change behavior to match {trait} trait or establish character development",
                            confidence_score=0.6
                        )
                        issues.append(issue)

        return issues


class SettingValidator:
    """
    Validate setting consistency

    Features:
    - Location consistency
    - Environmental rules
    - Physical constraints
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def validate_setting(
        self,
        content: str,
        established_settings: Dict[str, Any],
        chapter_id: int
    ) -> List[ConsistencyIssue]:
        """Validate setting consistency"""
        issues = []

        # Check for setting contradictions
        # Simplified example: if a location is described as "barren wasteland"
        # but later described as "lush forest", flag it

        location_keywords = {
            "barren": ["barren", "wasteland", "desolate", "empty", "bare"],
            "lush": ["lush", "forest", "vegetation", "green", "trees"],
            "underwater": ["underwater", "submerged", "ocean", "sea"],
            "desert": ["desert", "sand", "dunes", "arid"]
        }

        content_lower = content.lower()

        # Check for contradictory location descriptions
        for setting1, keywords1 in location_keywords.items():
            if any(kw in content_lower for kw in keywords1):
                for setting2, keywords2 in location_keywords.items():
                    if setting1 != setting2:
                        if any(kw in content_lower for kw in keywords2):
                            # Only flag if they truly contradict
                            contradictory_pairs = [
                                ("barren", "lush"),
                                ("underwater", "desert")
                            ]

                            if (setting1, setting2) in contradictory_pairs or (setting2, setting1) in contradictory_pairs:
                                issue = ConsistencyIssue(
                                    issue_id=f"setting_conflict_{random.randint(1000, 9999)}",
                                    novel_id=0,
                                    chapter_id=chapter_id,
                                    issue_type=ConsistencyIssueType.SETTING_CONTRADICTION,
                                    severity=IssueSeverity.MAJOR,
                                    rule_violated=ConsistencyRule.SETTING,
                                    title="Setting contradiction detected",
                                    description=f"Location described as both {setting1} and {setting2}",
                                    established_fact=f"Location is {setting1}",
                                    current_violation=f"Now described as {setting2}",
                                    confidence_score=0.7
                                )
                                issues.append(issue)

        return issues


class ConsistencyChecker:
    """
    Main consistency checking orchestrator

    Features:
    - Real-time checking
    - Multi-rule validation
    - Issue reporting
    - Score calculation
    """

    def __init__(self, db: AsyncSession):
        self.db = db
        self.trait_extractor = TraitExtractor(db)
        self.timeline_validator = TimelineValidator(db)
        self.character_checker = CharacterConsistencyChecker(db)
        self.setting_validator = SettingValidator(db)

    async def check_chapter_consistency(
        self,
        novel_id: int,
        chapter_id: int,
        content: str,
        character_profiles: Dict[str, List[CharacterTrait]],
        established_settings: Dict[str, Any],
        previous_events: List[Dict[str, Any]] = None
    ) -> ConsistencyReport:
        """Check chapter for consistency issues"""
        report = ConsistencyReport(
            report_id=f"report_{novel_id}_{chapter_id}",
            novel_id=novel_id,
            chapter_id=chapter_id
        )

        all_issues = []

        # Check each character's consistency
        for character_name, traits in character_profiles.items():
            if character_name.lower() in content.lower():
                character_issues = await self.character_checker.check_character_consistency(
                    content=content,
                    character_name=character_name,
                    established_traits=traits,
                    chapter_id=chapter_id
                )
                all_issues.extend(character_issues)

        # Validate timeline
        if previous_events:
            timeline_issues = await self.timeline_validator.validate_timeline(
                current_chapter=chapter_id,
                content=content,
                previous_events=previous_events
            )
            all_issues.extend(timeline_issues)

        # Validate settings
        setting_issues = await self.setting_validator.validate_setting(
            content=content,
            established_settings=established_settings,
            chapter_id=chapter_id
        )
        all_issues.extend(setting_issues)

        # Compile report
        report.issues = all_issues
        report.total_issues = len(all_issues)

        # Count by type and severity
        type_counts = Counter(issue.issue_type for issue in all_issues)
        report.issues_by_type = {typ: count for typ, count in type_counts.items()}

        severity_counts = Counter(issue.severity for issue in all_issues)
        report.issues_by_severity = {sev: count for sev, count in severity_counts.items()}

        # Calculate scores
        if report.total_issues > 0:
            # Penalize for critical and major issues
            critical_count = report.issues_by_severity.get(IssueSeverity.CRITICAL, 0)
            major_count = report.issues_by_severity.get(IssueSeverity.MAJOR, 0)

            penalty = (critical_count * 0.3) + (major_count * 0.1)
            report.consistency_score = max(0.0, 1.0 - penalty)
        else:
            report.consistency_score = 1.0

        # Generate recommendations
        report.recommended_fixes = await self._generate_fix_recommendations(report)

        return report

    async def _generate_fix_recommendations(
        self,
        report: ConsistencyReport
    ) -> List[str]:
        """Generate fix recommendations"""
        recommendations = []

        if report.issues_by_severity.get(IssueSeverity.CRITICAL, 0) > 0:
            recommendations.append(
                "Address critical consistency issues immediately to avoid reader confusion"
            )

        if report.issues_by_type.get(ConsistencyIssueType.CHARACTER_TRAIT_CONFLICT, 0) > 2:
            recommendations.append(
                "Review character development - consider character growth arc or adjust behaviors"
            )

        if report.issues_by_type.get(ConsistencyIssueType.TIMELINE_CONFLICT, 0) > 0:
            recommendations.append(
                "Create detailed timeline to track events and avoid chronological conflicts"
            )

        return recommendations


class RealTimeConsistencyMonitor:
    """
    Monitor consistency in real-time during writing

    Features:
    - Live checking
    - Instant alerts
    - Progressive validation
    """

    def __init__(self, db: AsyncSession):
        self.db = db
        self.checker = ConsistencyChecker(db)

    async def monitor_content(
        self,
        novel_id: int,
        chapter_id: int,
        content: str,
        character_profiles: Dict[str, List[CharacterTrait]],
        established_settings: Dict[str, Any]
    ) -> List[ConsistencyIssue]:
        """Monitor content as it's being written"""
        # Perform quick consistency check
        report = await self.checker.check_chapter_consistency(
            novel_id=novel_id,
            chapter_id=chapter_id,
            content=content,
            character_profiles=character_profiles,
            established_settings=established_settings
        )

        # Return only critical and major issues for real-time alert
        urgent_issues = [
            issue for issue in report.issues
            if issue.severity in [IssueSeverity.CRITICAL, IssueSeverity.MAJOR]
        ]

        return urgent_issues

    async def provide_real_time_suggestion(
        self,
        content: str,
        issue_type: ConsistencyIssueType
    ) -> str:
        """Provide real-time suggestion for issue"""
        suggestions = {
            ConsistencyIssueType.CHARACTER_TRAIT_CONFLICT:
                "Consider: Is this behavior consistent with the character's established personality?",
            ConsistencyIssueType.TIMELINE_CONFLICT:
                "Consider: Does this timeline make sense with previously established events?",
            ConsistencyIssueType.SETTING_CONTRADICTION:
                "Consider: Does this location match previously described settings?",
            ConsistencyIssueType.PLOT_HOLE:
                "Consider: Have you set up this plot point properly earlier?",
        }

        return suggestions.get(issue_type, "Review this for consistency")
