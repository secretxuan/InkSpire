"""
Intelligent Worldbuilding Consistency Validation and Tracking System

This system validates worldbuilding logic, detects setting contradictions,
tracks world state changes, and ensures consistency across the narrative.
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


class WorldElementType(str, Enum):
    """Types of worldbuilding elements"""
    LOCATION = "location"  # Places, buildings, geographical features
    CHARACTER = "character"  # People and their attributes
    ITEM = "item"  # Objects of significance
    EVENT = "event"  # Historical events, timeline points
    RULE = "rule"  # World rules (magic systems, laws, etc.)
    RELATIONSHIP = "relationship"  # Connections between entities
    TIME = "time"  # Temporal markers and timeline


class ConsistencyIssueType(str, Enum):
    """Types of consistency issues"""
    CONTRADICTION = "contradiction"  # Direct contradiction
    IMPOSSIBILITY = "impossibility"  # Logically impossible
    INCONSISTENCY = "inconsistency"  # Doesn't match established facts
    ANACHRONISM = "anachronism"  # Wrong time period
    GEOGRAPHICAL_ERROR = "geographical_error"  # Impossible geography
    TIMELINE_VIOLATION = "timeline_violation"  # Wrong sequence
    AGE_MISMATCH = "age_mismatch"  # Character age inconsistency


@dataclass
class WorldElement:
    """An element in the world"""
    element_id: str
    content_id: str
    element_type: WorldElementType

    # Element details
    name: str
    attributes: Dict[str, Any] = field(default_factory=dict)

    # Tracking
    first_mentioned: int = 1  # Chapter number
    last_mentioned: int = 1
    mention_count: int = 1

    # Consistency
    is_consistent: bool = True
    issues: List[str] = field(default_factory=list)

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class ConsistencyViolation:
    """A detected consistency issue"""
    violation_id: str
    content_id: str
    issue_type: ConsistencyIssueType

    # Details
    description: str
    element_name: str
    chapter_number: int

    # Evidence
    contradiction_evidence: List[str] = field(default_factory=list)

    # Severity
    severity: str = "medium"  # low, medium, high

    # Suggestion
    fix_suggestion: str = ""

    # Metadata
    detected_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class WorldState:
    """Snapshot of world state at a point in time"""
    state_id: str
    content_id: str
    chapter_number: int

    # Character states
    character_locations: Dict[str, str] = field(default_factory=dict)  # name -> location
    character_states: Dict[str, Dict[str, Any]] = field(default_factory=dict)

    # World conditions
    timeline_events: List[str] = field(default_factory=list)
    active_rules: List[str] = field(default_factory=list)

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class WorldbuildingConsistencyReport:
    """Complete worldbuilding consistency report"""
    report_id: str
    content_id: str
    chapter_count: int

    # Tracked elements
    world_elements: List[WorldElement] = field(default_factory=list)

    # Violations
    consistency_violations: List[ConsistencyViolation] = field(default_factory=list)

    # Metrics
    consistency_score: float = 50.0  # 0-100
    violation_count: int = 0
    high_severity_count: int = 0

    # World states
    world_states: List[WorldState] = field(default_factory=list)

    # Summary
    summary: str = ""

    # Recommendations
    recommendations: List[str] = field(default_factory=list)

    # Metadata
    generated_at: datetime = field(default_factory=datetime.utcnow)


class WorldElementTracker:
    """Track worldbuilding elements across narrative"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def extract_elements(
        self,
        chapter_number: int,
        chapter_content: str,
        content_id: str
    ) -> List[WorldElement]:
        """Extract worldbuilding elements from chapter"""

        elements = []

        # Extract locations
        locations = await self._extract_locations(chapter_content, chapter_number, content_id)
        elements.extend(locations)

        # Extract characters
        characters = await self._extract_characters(chapter_content, chapter_number, content_id)
        elements.extend(characters)

        # Extract items
        items = await self._extract_items(chapter_content, chapter_number, content_id)
        elements.extend(items)

        return elements

    async def _extract_locations(
        self,
        content: str,
        chapter_number: int,
        content_id: str
    ) -> List[WorldElement]:
        """Extract location information"""

        locations = []

        # Common location indicators
        location_patterns = [
            r'(?:in|at|to|from|towards|into) (?:the |a |an )?([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)',
            r'([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*) (?:Room|Hall|House|Castle|Forest|City|Town|Village|Building)'
        ]

        for pattern in location_patterns:
            matches = re.finditer(pattern, content)
            for match in matches:
                location_name = match.group(1) if match.groups() else match.group(0)
                
                element = WorldElement(
                    element_id=f"loc_{random.randint(1000, 9999)}",
                    content_id=content_id,
                    element_type=WorldElementType.LOCATION,
                    name=location_name,
                    attributes={"type": "place"},
                    first_mentioned=chapter_number,
                    last_mentioned=chapter_number,
                    mention_count=1
                )
                locations.append(element)

        return locations

    async def _extract_characters(
        self,
        content: str,
        chapter_number: int,
        content_id: str
    ) -> List[WorldElement]:
        """Extract character mentions"""

        characters = []
        seen = set()

        # Find capitalized words that might be character names
        words = content.split()
        for word in words:
            clean_word = word.strip('.,!?;:"')

            # Character name: capitalized, not common word, appears multiple times
            if clean_word[0].isupper() and len(clean_word) > 2:
                if clean_word not in seen:
                    seen.add(clean_word)
                    
                    # Count occurrences
                    count = content.split().count(clean_word)

                    if count >= 2:  # Must appear at least twice
                        character = WorldElement(
                            element_id=f"char_{random.randint(1000, 9999)}",
                            content_id=content_id,
                            element_type=WorldElementType.CHARACTER,
                            name=clean_word,
                            attributes={"mention_count": count},
                            first_mentioned=chapter_number,
                            last_mentioned=chapter_number,
                            mention_count=count
                        )
                        characters.append(character)

        return characters

    async def _extract_items(
        self,
        content: str,
        chapter_number: int,
        content_id: str
    ) -> List[WorldElement]:
        """Extract significant items"""

        items = []

        # Look for specific item indicators
        item_patterns = [
            r'(?:the |a |an )?([a-z]+) (?:sword|key|map|book|ring|amulet|staff)',
            r'([A-Z][a-z]+) (?:Sword|Key|Map|Ring)'
        ]

        for pattern in item_patterns:
            matches = re.finditer(pattern, content, re.IGNORECASE)
            for match in matches:
                item_name = match.group(1) if match.groups() else match.group(0)

                item = WorldElement(
                    element_id=f"item_{random.randint(1000, 9999)}",
                    content_id=content_id,
                    element_type=WorldElementType.ITEM,
                    name=item_name,
                    attributes={},
                    first_mentioned=chapter_number,
                    last_mentioned=chapter_number,
                    mention_count=1
                )
                items.append(item)

        return items


class ConsistencyValidator:
    """Validate worldbuilding consistency"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def validate_geographical_consistency(
        self,
        elements: List[WorldElement],
        chapter_data: List[Dict[str, Any]]
    ) -> List[ConsistencyViolation]:
        """Validate geographical consistency"""

        violations = []

        # Check for impossible geography
        location_elements = [e for e in elements if e.element_type == WorldElementType.LOCATION]

        # Simple check: same location with contradictory attributes
        location_attrs = defaultdict(list)
        for element in location_elements:
            location_attrs[element.name].append(element.attributes)

        for location, attrs_list in location_attrs.items():
            if len(attrs_list) > 1:
                # Check for contradictions
                for i in range(len(attrs_list)):
                    for j in range(i + 1, len(attrs_list)):
                        if await self._attributes_conflict(attrs_list[i], attrs_list[j]):
                            violation = ConsistencyViolation(
                                violation_id=f"violation_{random.randint(1000, 9999)}",
                                content_id=elements[0].content_id if elements else "",
                                issue_type=ConsistencyIssueType.CONTRADICTION,
                                description=f"Conflicting descriptions of {location}",
                                element_name=location,
                                chapter_number=attrs_list[j].get("chapter", 1),
                                severity="medium",
                                fix_suggestion=f"Ensure consistent description of {location}"
                            )
                            violations.append(violation)

        return violations

    async def _attributes_conflict(
        self,
        attrs1: Dict[str, Any],
        attrs2: Dict[str, Any]
    ) -> bool:
        """Check if two attribute dictionaries conflict"""

        # Simple conflict detection
        conflicting_keys = []

        for key in attrs1:
            if key in attrs2:
                val1 = str(attrs1[key]).lower()
                val2 = str(attrs2[key]).lower()

                if val1 != val2 and not self._is_compatible(val1, val2):
                    conflicting_keys.append(key)

        return len(conflicting_keys) > 0

    def _is_compatible(self, val1: str, val2: str) -> bool:
        """Check if two values might be compatible"""

        # Some values are inherently contradictory
        contradictions = [
            ('north', 'south'),
            ('east', 'west'),
            ('hot', 'cold'),
            ('indoor', 'outdoor'),
            ('day', 'night')
        ]

        for pair in contradictions:
            if pair[0] in val1 and pair[1] in val2:
                return False
            if pair[1] in val1 and pair[0] in val2:
                return False

        return True

    async def validate_timeline_consistency(
        self,
        chapter_data: List[Dict[str, Any]]
    ) -> List[ConsistencyViolation]:
        """Validate timeline consistency"""

        violations = []

        # Extract temporal markers
        temporal_markers = []

        for chapter in chapter_data:
            # Look for time indicators
            time_patterns = [
                r'(?:\d+ )?(?:years?|months?|weeks?|days?|hours?)? (?:later|earlier|after|before)',
                r'(?:chapter \d+ )?(?:morning|afternoon|evening|night|dawn|dusk|midnight)',
                r'(?:in )?(?:spring|summer|autumn|winter|fall)'
            ]

            content = chapter["content"]
            for pattern in time_patterns:
                if re.search(pattern, content, re.IGNORECASE):
                    temporal_markers.append({
                        "chapter": chapter["chapter_number"],
                        "pattern": pattern
                    })

        # Check for timeline violations
        # (Simplified - would need more sophisticated NLP for full validation)
        if len(temporal_markers) > 10:
            violations.append(ConsistencyViolation(
                violation_id=f"violation_{random.randint(1000, 9999)}",
                content_id=chapter_data[0].get("content_id", ""),
                issue_type=ConsistencyIssueType.TIMELINE_VIOLATION,
                description="Multiple temporal markers detected - review for consistency",
                element_name="timeline",
                chapter_number=temporal_markers[-1]["chapter"],
                severity="low",
                fix_suggestion="Ensure temporal flow is logical and consistent"
            ))

        return violations


class WorldbuildingConsistencySystem:
    """Main worldbuilding consistency system"""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.element_tracker = WorldElementTracker(db)
        self.validator = ConsistencyValidator(db)

    async def analyze_consistency(
        self,
        content_id: str,
        chapter_data: List[Dict[str, str]]  # [{"chapter_number": 1, "content": "..."}, ...]
    ) -> WorldbuildingConsistencyReport:
        """Analyze worldbuilding consistency across all chapters"""

        # Extract elements from all chapters
        all_elements = []
        element_history = defaultdict(lambda: defaultdict(list))  # element_name -> {chapter_num: [elements]}

        for chapter in chapter_data:
            elements = await self.element_tracker.extract_elements(
                chapter["chapter_number"],
                chapter["content"],
                content_id
            )
            all_elements.extend(elements)

            # Track by element name and chapter
            for element in elements:
                element_history[element.name][chapter["chapter_number"]].append(element)

        # Merge elements by name
        merged_elements = await self._merge_elements_by_name(all_elements)

        # Validate consistency
        violations = []

        # Geographical validation
        geo_violations = await self.validator.validate_geographical_consistency(
            merged_elements,
            chapter_data
        )
        violations.extend(geo_violations)

        # Timeline validation
        time_violations = await self.validator.validate_timeline_consistency(chapter_data)
        violations.extend(time_violations)

        # Calculate metrics
        consistency_score = await self._calculate_consistency_score(merged_elements, violations)
        high_severity = sum(1 for v in violations if v.severity == "high")

        # Generate recommendations
        recommendations = await self._generate_recommendations(violations, merged_elements)

        # Generate summary
        summary = await self._generate_summary(merged_elements, violations, consistency_score)

        return WorldbuildingConsistencyReport(
            report_id=f"report_{random.randint(1000, 9999)}",
            content_id=content_id,
            chapter_count=len(chapter_data),
            world_elements=merged_elements,
            consistency_violations=violations,
            consistency_score=consistency_score,
            violation_count=len(violations),
            high_severity_count=high_severity,
            recommendations=recommendations,
            summary=summary
        )

    async def _merge_elements_by_name(
        self,
        elements: List[WorldElement]
    ) -> List[WorldElement]:
        """Merge elements that appear across multiple chapters"""

        element_groups = defaultdict(list)

        for element in elements:
            element_groups[element.name].append(element)

        merged = []

        for name, group in element_groups.items():
            # Create merged element
            first = group[0]
            last = group[-1]
            total_mentions = sum(e.mention_count for e in group)

            merged_element = WorldElement(
                element_id=f"merged_{random.randint(1000, 9999)}",
                content_id=first.content_id,
                element_type=first.element_type,
                name=name,
                attributes=first.attributes,
                first_mentioned=min(e.first_mentioned for e in group),
                last_mentioned=max(e.last_mentioned for e in group),
                mention_count=total_mentions,
                is_consistent=all(e.is_consistent for e in group)
            )
            merged.append(merged_element)

        return merged

    async def _calculate_consistency_score(
        self,
        elements: List[WorldElement],
        violations: List[ConsistencyViolation]
    ) -> float:
        """Calculate overall consistency score"""

        if not elements:
            return 100.0

        # Base score
        score = 100.0

        # Deduct for violations
        score -= sum(20 for v in violations if v.severity == "high")
        score -= sum(10 for v in violations if v.severity == "medium")
        score -= sum(5 for v in violations if v.severity == "low")

        # Bonus for consistent elements
        consistent_count = sum(1 for e in elements if e.is_consistent)
        consistency_bonus = (consistent_count / len(elements)) * 20

        score = max(0, min(100, score + consistency_bonus))

        return score

    async def _generate_recommendations(
        self,
        violations: List[ConsistencyViolation],
        elements: List[WorldElement]
    ) -> List[str]:
        """Generate improvement recommendations"""

        recommendations = []

        if violations:
            high_severity = [v for v in violations if v.severity == "high"]
            if high_severity:
                recommendations.append(f"Address {len(high_severity)} high-severity consistency issues immediately")

            # Group violations by type
            violation_types = Counter(v.issue_type for v in violations)
            for vtype, count in violation_types.items():
                if count >= 2:
                    recommendations.append(f"Multiple {vtype.value} issues detected - review worldbuilding")

        # Check for element tracking
        if len(elements) < 5:
            recommendations.append("Consider adding more worldbuilding elements for richer narrative")

        return list(set(recommendations))[:8]

    async def _generate_summary(
        self,
        elements: List[WorldElement],
        violations: List[ConsistencyViolation],
        consistency_score: float
    ) -> str:
        """Generate report summary"""

        lines = [
            f"Worldbuilding Consistency Report",
            f"Elements tracked: {len(elements)}",
            f"Consistency score: {consistency_score:.1f}/100",
            f"Violations found: {len(violations)}",
            ""
        ]

        if elements:
            lines.append("Tracked Elements:")
            element_types = Counter(e.element_type for e in elements)
            for etype, count in element_types.items():
                lines.append(f"  {etype.value}: {count}")

        if violations:
            lines.append("\nConsistency Issues:")
            for violation in violations[:5]:
                lines.append(f"  - {violation.issue_type.value}: {violation.description}")

        return "\n".join(lines)
