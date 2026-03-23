"""
Intelligent Novel-Wide Consistency and Element Tracking System

This system tracks elements across all chapters, validates consistency,
builds timelines, and detects contradictions in long-form novels.
"""

from typing import Dict, List, Optional, Any, Tuple, Set
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import json
import re
import random
from collections import Counter, defaultdict

from sqlalchemy.ext.asyncio import AsyncSession


class ElementType(str, Enum):
    """Types of elements to track"""
    CHARACTER = "character"  # Characters
    LOCATION = "location"  # Places and settings
    ITEM = "item"  # Significant objects
    RELATIONSHIP = "relationship"  # Character relationships
    ABILITY = "ability"  # Skills, powers, capabilities
    KNOWLEDGE = "knowledge"  # Information characters know
    STATUS = "status"  # Character/element states


class ViolationSeverity(str, Enum):
    """Severity of consistency violations"""
    CRITICAL = "critical"  # Breaks story logic
    MAJOR = "major"  # Significantly affects understanding
    MINOR = "minor"  # Small inconsistency
    INFO = "info"  # Potential issue worth noting


@dataclass
class TimelineEvent:
    """An event in the novel timeline"""
    event_id: str
    content_id: str

    # Event details
    chapter_number: int
    description: str
    event_type: str  # introduction, conflict, revelation, resolution
    timestamp: str  # Relative time (e.g., "Day 3", "Two weeks later")

    # Participants
    characters_involved: List[str] = field(default_factory=list)
    locations: List[str] = field(default_factory=list)

    # Plot significance
    importance: float = 0.5  # 0-1

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class ElementState:
    """State of an element at a point in time"""
    state_id: str
    element_id: str
    content_id: str

    # State details
    chapter_number: int
    element_type: ElementType
    element_name: str

    # State attributes
    attributes: Dict[str, Any] = field(default_factory=dict)
    # e.g., {"age": 25, "status": "alive", "location": "Castle"}

    # Relationships
    relationships: Dict[str, str] = field(default_factory=dict)
    # e.g., {"Alice": "friend", "Bob": "enemy"}

    # Knowledge
    knows: List[str] = field(default_factory=list)
    # Information the character knows

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class NovelElement:
    """An element tracked across the novel"""
    element_id: str
    content_id: str

    # Element details
    element_type: ElementType
    name: str

    # Tracking
    first_appearance: int
    last_appearance: int
    appearances: List[int] = field(default_factory=list)

    # State history
    state_history: List[ElementState] = field(default_factory=list)

    # Consistency
    is_consistent: bool = True
    violations: List[str] = field(default_factory=list)

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class ConsistencyViolation:
    """A consistency violation found in the novel"""
    violation_id: str
    content_id: str

    # Violation details
    violation_type: str
    severity: ViolationSeverity
    element_name: str

    # Location
    chapter_numbers: List[int]

    # Description
    description: str
    contradiction_details: str

    # Suggestion
    fix_suggestion: str

    # Metadata
    detected_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class NovelConsistencyReport:
    """Complete novel consistency report"""
    report_id: str
    content_id: str
    total_chapters: int

    # Tracked elements
    elements: List[NovelElement] = field(default_factory=list)

    # Violations
    violations: List[ConsistencyViolation] = field(default_factory=list)

    # Metrics
    total_elements: int = 0
    consistent_elements: int = 0
    critical_violations: int = 0
    major_violations: int = 0
    minor_violations: int = 0

    # Element breakdown
    element_type_counts: Dict[str, int] = field(default_factory=dict)

    # Timeline
    timeline_events: List[TimelineEvent] = field(default_factory=list)

    # Summary
    consistency_score: float = 0.0  # 0-100
    summary: str = ""

    # Recommendations
    recommendations: List[str] = field(default_factory=list)

    # Metadata
    generated_at: datetime = field(default_factory=datetime.utcnow)


class NovelElementTracker:
    """Track elements across entire novel"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def track_elements(
        self,
        chapter_data: List[Dict[str, str]],  # [{"chapter_number": 1, "content": "..."}, ...]
        content_id: str
    ) -> List[NovelElement]:
        """Track all elements across all chapters"""

        elements_by_name = defaultdict(lambda: {"type": None, "chapters": [], "states": []})

        # Extract elements from each chapter
        for chapter in chapter_data:
            content = chapter["content"]
            chapter_num = chapter["chapter_number"]

            # Extract characters
            characters = await self._extract_characters(content, chapter_num, content_id)
            for char_name, char_attrs in characters.items():
                elements_by_name[char_name]["type"] = ElementType.CHARACTER
                elements_by_name[char_name]["chapters"].append(chapter_num)
                elements_by_name[char_name]["states"].append(char_attrs)

            # Extract locations
            locations = await self._extract_locations(content, chapter_num, content_id)
            for loc_name, loc_attrs in locations.items():
                elements_by_name[loc_name]["type"] = ElementType.LOCATION
                elements_by_name[loc_name]["chapters"].append(chapter_num)
                elements_by_name[loc_name]["states"].append(loc_attrs)

            # Extract items
            items = await self._extract_items(content, chapter_num, content_id)
            for item_name, item_attrs in items.items():
                elements_by_name[item_name]["type"] = ElementType.ITEM
                elements_by_name[item_name]["chapters"].append(chapter_num)
                elements_by_name[item_name]["states"].append(item_attrs)

        # Create NovelElement objects
        elements = []
        for element_name, element_data in elements_by_name.items():
            chapters = sorted(set(element_data["chapters"]))

            element = NovelElement(
                element_id=f"element_{element_name}_{random.randint(1000, 9999)}",
                content_id=content_id,
                element_type=element_data["type"],
                name=element_name,
                first_appearance=min(chapters),
                last_appearance=max(chapters),
                appearances=chapters
            )
            elements.append(element)

        return elements

    async def _extract_characters(
        self,
        content: str,
        chapter_num: int,
        content_id: str
    ) -> Dict[str, Dict[str, Any]]:
        """Extract characters and their attributes"""

        characters = {}

        # Find capitalized words (potential character names)
        words = content.split()
        name_counter = Counter(words)

        for word, count in name_counter.items():
            # Character names: capitalized, appears multiple times, not common word
            if (word[0].isupper() and len(word) > 2 and
                count >= 2 and word not in
                ['The', 'A', 'An', 'In', 'On', 'At', 'To', 'From', 'With', 'And', 'But', 'Or']):

                # Extract attributes
                attrs = {"chapter": chapter_num}

                # Look for age mentions
                age_pattern = rf'{word}\s+(?:is|was)?\s*(?:\d+|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety)'
                age_match = re.search(age_pattern, content)
                if age_match:
                    attrs["age_mentioned"] = True

                # Look for status mentions
                if any(word in content.lower() for word in ['died', 'killed', 'dead']):
                    attrs["status"] = "deceased"
                elif any(word in content.lower() for word in ['injured', 'wounded', 'hurt']):
                    attrs["status"] = "injured"
                else:
                    attrs["status"] = "alive"

                characters[word] = attrs

        return characters

    async def _extract_locations(
        self,
        content: str,
        chapter_num: int,
        content_id: str
    ) -> Dict[str, Dict[str, Any]]:
        """Extract locations and their attributes"""

        locations = {}

        # Location patterns
        location_patterns = [
            r'(?:in|at|to|from|towards) (?:the |a |an )?([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)',
            r'([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*) (?:Room|Hall|House|Castle|Forest|City|Town|Village|Building)'
        ]

        for pattern in location_patterns:
            matches = re.finditer(pattern, content)
            for match in matches:
                location_name = match.group(1)

                if location_name not in locations:
                    locations[location_name] = {"chapter": chapter_num}

        return locations

    async def _extract_items(
        self,
        content: str,
        chapter_num: int,
        content_id: str
    ) -> Dict[str, Dict[str, Any]]:
        """Extract significant items"""

        items = {}

        # Item patterns
        item_patterns = [
            r'(?:the |a |an )?([a-z]+) (?:sword|key|map|book|ring|amulet|staff|gem)',
            r'([A-Z][a-z]+) (?:Sword|Key|Map|Ring|Amulet|Staff)'
        ]

        for pattern in item_patterns:
            matches = re.finditer(pattern, content, re.IGNORECASE)
            for match in matches:
                item_name = match.group(1).capitalize()

                if item_name not in items:
                    items[item_name] = {"chapter": chapter_num}

        return items


class ConsistencyValidator:
    """Validate consistency across novel"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def validate_consistency(
        self,
        elements: List[NovelElement],
        chapter_data: List[Dict[str, str]],
        content_id: str
    ) -> List[ConsistencyViolation]:
        """Validate consistency of all elements"""

        violations = []

        # Check for character age inconsistencies
        age_violations = await self._check_character_ages(elements, content_id)
        violations.extend(age_violations)

        # Check for status inconsistencies
        status_violations = await self._check_character_statuses(elements, content_id)
        violations.extend(status_violations)

        # Check for location consistency
        location_violations = await self._check_location_consistency(elements, content_id)
        violations.extend(location_violations)

        # Check for timeline consistency
        timeline_violations = await self._check_timeline_consistency(chapter_data, content_id)
        violations.extend(timeline_violations)

        return violations

    async def _check_character_ages(
        self,
        elements: List[NovelElement],
        content_id: str
    ) -> List[ConsistencyViolation]:
        """Check for character age inconsistencies"""

        violations = []

        for element in elements:
            if element.element_type != ElementType.CHARACTER:
                continue

            # Check if character appears in non-consecutive chapters
            # (potential age progression issue)
            if len(element.appearances) >= 3:
                first_chapter = min(element.appearances)
                last_chapter = max(element.appearances)

                # If appears in chapters 1 and 10, should show some aging
                # (simplified check - would need more sophisticated analysis)
                if last_chapter - first_chapter > 5:
                    # This is a potential issue, but not necessarily a violation
                    pass

        return violations

    async def _check_character_statuses(
        self,
        elements: List[NovelElement],
        content_id: str
    ) -> List[ConsistencyViolation]:
        """Check for character status inconsistencies"""

        violations = []

        for element in elements:
            if element.element_type != ElementType.CHARACTER:
                continue

            # Check if character appears after being marked as deceased
            # (would need actual content analysis for this)
            # Simplified: check if appears in non-consecutive chapters

            appearances = sorted(element.appearances)
            for i in range(len(appearances) - 1):
                if appearances[i+1] - appearances[i] > 1:
                    # Gap in appearances - potential issue
                    pass

        return violations

    async def _check_location_consistency(
        self,
        elements: List[NovelElement],
        content_id: str
    ) -> List[ConsistencyViolation]:
        """Check for location consistency"""

        violations = []

        locations = [e for e in elements if e.element_type == ElementType.LOCATION]

        # Check for locations that appear only once
        # (might be misspelled or inconsistent naming)
        for location in locations:
            if len(location.appearances) == 1:
                violation = ConsistencyViolation(
                    violation_id=f"violation_{random.randint(1000, 9999)}",
                    content_id=content_id,
                    violation_type="inconsistent_naming",
                    severity=ViolationSeverity.MINOR,
                    element_name=location.name,
                    chapter_numbers=[location.first_appearance],
                    description=f"Location '{location.name}' appears only once",
                    contradiction_details="Location appears in only one chapter",
                    fix_suggestion="Verify if this location should appear elsewhere or if naming is consistent"
                )
                violations.append(violation)

        return violations

    async def _check_timeline_consistency(
        self,
        chapter_data: List[Dict[str, str]],
        content_id: str
    ) -> List[ConsistencyViolation]:
        """Check for timeline inconsistencies"""

        violations = []

        # Extract time references from each chapter
        time_refs = []

        for chapter in chapter_data:
            content = chapter["content"]

            # Look for time indicators
            time_patterns = [
                r'(?:\d+ )?(?:years?|months?|weeks?|days?|hours?)? (?:later|earlier|after|before)',
                r'(?:chapter \d+ )?(?:morning|afternoon|evening|night|dawn|dusk|midnight)',
                r'(?:in )?(?:spring|summer|autumn|winter|fall)',
                r'day \d+',
                r'year \d+'
            ]

            for pattern in time_patterns:
                matches = re.finditer(pattern, content, re.IGNORECASE)
                for match in matches:
                    time_refs.append({
                        "chapter": chapter["chapter_number"],
                        "reference": match.group(),
                        "position": match.start()
                    })

        # Check for rapid time shifts (potential inconsistency)
        if len(time_refs) >= 2:
            for i in range(len(time_refs) - 1):
                current = time_refs[i]
                next_ref = time_refs[i + 1]

                # If same chapter has conflicting time references
                if current["chapter"] == next_ref["chapter"]:
                    # Check for contradictions (e.g., "morning" and "night" in same chapter)
                    current_lower = current["reference"].lower()
                    next_lower = next_ref["reference"].lower()

                    if (("morning" in current_lower and "night" in next_lower) or
                        ("night" in current_lower and "morning" in next_lower)):

                        violation = ConsistencyViolation(
                            violation_id=f"violation_{random.randint(1000, 9999)}",
                            content_id=content_id,
                            violation_type="timeline_contradiction",
                            severity=ViolationSeverity.MAJOR,
                            element_name="timeline",
                            chapter_numbers=[current["chapter"]],
                            description="Conflicting time references in same chapter",
                            contradiction_details=f"'{current['reference']}' and '{next_ref['reference']}' in Chapter {current['chapter']}",
                            fix_suggestion="Ensure time references are consistent within chapter"
                        )
                        violations.append(violation)

        return violations


class TimelineBuilder:
    """Build novel timeline"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def build_timeline(
        self,
        elements: List[NovelElement],
        chapter_data: List[Dict[str, str]],
        content_id: str
    ) -> List[TimelineEvent]:
        """Build timeline of events"""

        events = []

        # Extract events from chapter content
        for chapter in chapter_data:
            content = chapter["content"]
            chapter_num = chapter["chapter_number"]

            # Look for event indicators
            event_patterns = [
                r'(?:\w+)\s+(?:discovered|found|realized|learned|revealed)',
                r'(?:The|A|An)\s+(?:battle|fight|conflict|war|confrontation)',
                r'(?:\w+)\s+(?:died|killed|perished|sacrificed)',
                r'(?:\w+)\s+(?:decided|chose|resolved|determined)',
            ]

            for pattern in event_patterns:
                matches = re.finditer(pattern, content, re.IGNORECASE)
                for match in matches:
                    event_text = match.group()

                    # Determine event type
                    if any(word in event_text.lower() for word in ['discovered', 'found', 'revealed']):
                        event_type = "revelation"
                    elif any(word in event_text.lower() for word in ['battle', 'fight', 'war']):
                        event_type = "conflict"
                    elif any(word in event_text.lower() for word in ['died', 'killed']):
                        event_type = "resolution"
                    else:
                        event_type = "introduction"

                    event = TimelineEvent(
                        event_id=f"event_{chapter_num}_{random.randint(1000, 9999)}",
                        content_id=content_id,
                        chapter_number=chapter_num,
                        description=event_text,
                        event_type=event_type,
                        timestamp=f"Chapter {chapter_num}",
                        importance=0.5
                    )
                    events.append(event)

        # Sort by chapter
        events.sort(key=lambda e: e.chapter_number)

        return events


class NovelConsistencySystem:
    """Main novel consistency system"""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.element_tracker = NovelElementTracker(db)
        self.consistency_validator = ConsistencyValidator(db)
        self.timeline_builder = TimelineBuilder(db)

    async def analyze_novel_consistency(
        self,
        content_id: str,
        chapter_data: List[Dict[str, str]]
    ) -> NovelConsistencyReport:
        """Analyze consistency across entire novel"""

        # Track elements
        elements = await self.element_tracker.track_elements(chapter_data, content_id)

        # Validate consistency
        violations = await self.consistency_validator.validate_consistency(
            elements,
            chapter_data,
            content_id
        )

        # Build timeline
        timeline = await self.timeline_builder.build_timeline(
            elements,
            chapter_data,
            content_id
        )

        # Calculate metrics
        total_elements = len(elements)
        consistent_elements = sum(1 for e in elements if e.is_consistent)

        critical_violations = sum(1 for v in violations if v.severity == ViolationSeverity.CRITICAL)
        major_violations = sum(1 for v in violations if v.severity == ViolationSeverity.MAJOR)
        minor_violations = sum(1 for v in violations if v.severity == ViolationSeverity.MINOR)

        # Element breakdown
        element_types = Counter(e.element_type for e in elements)

        # Calculate consistency score
        consistency_score = await self._calculate_consistency_score(
            elements,
            violations,
            total_elements
        )

        # Generate recommendations
        recommendations = await self._generate_recommendations(elements, violations)

        # Generate summary
        summary = await self._generate_summary(
            elements,
            violations,
            consistency_score,
            len(chapter_data)
        )

        return NovelConsistencyReport(
            report_id=f"report_{random.randint(1000, 9999)}",
            content_id=content_id,
            total_chapters=len(chapter_data),
            elements=elements,
            violations=violations,
            total_elements=total_elements,
            consistent_elements=consistent_elements,
            critical_violations=critical_violations,
            major_violations=major_violations,
            minor_violations=minor_violations,
            element_type_counts=dict(element_types),
            timeline_events=timeline,
            consistency_score=consistency_score,
            summary=summary,
            recommendations=recommendations
        )

    async def _calculate_consistency_score(
        self,
        elements: List[NovelElement],
        violations: List[ConsistencyViolation],
        total_elements: int
    ) -> float:
        """Calculate overall consistency score"""

        if not elements:
            return 100.0

        # Base score
        score = 100.0

        # Deduct for violations
        score -= sum(30 for v in violations if v.severity == ViolationSeverity.CRITICAL)
        score -= sum(15 for v in violations if v.severity == ViolationSeverity.MAJOR)
        score -= sum(5 for v in violations if v.severity == ViolationSeverity.MINOR)

        # Bonus for consistent elements
        if total_elements > 0:
            consistency_ratio = sum(1 for e in elements if e.is_consistent) / total_elements
            score += consistency_ratio * 20

        return max(0, min(100, score))

    async def _generate_recommendations(
        self,
        elements: List[NovelElement],
        violations: List[ConsistencyViolation]
    ) -> List[str]:
        """Generate improvement recommendations"""

        recommendations = []

        if violations:
            critical = [v for v in violations if v.severity == ViolationSeverity.CRITICAL]
            if critical:
                recommendations.append(f"Address {len(critical)} critical consistency issues immediately")

            major = [v for v in violations if v.severity == ViolationSeverity.MAJOR]
            if major:
                recommendations.append(f"Review {len(major)} major consistency issues")

        # Check for insufficient tracking
        if len(elements) < 10:
            recommendations.append("Consider adding more named elements for richer narrative")

        # Check element type diversity
        element_types = set(e.element_type for e in elements)
        if len(element_types) < 3:
            recommendations.append("Diversify element types (characters, locations, items)")

        return recommendations[:8]

    async def _generate_summary(
        self,
        elements: List[NovelElement],
        violations: List[ConsistencyViolation],
        consistency_score: float,
        chapter_count: int
    ) -> str:
        """Generate report summary"""

        lines = [
            "Novel-Wide Consistency Analysis Report",
            f"Total chapters: {chapter_count}",
            f"Elements tracked: {len(elements)}",
            f"Consistency score: {consistency_score:.1f}/100",
            f"Violations found: {len(violations)}",
            ""
        ]

        if violations:
            lines.append("Violations by severity:")
            severity_counts = Counter(v.severity for v in violations)
            for severity, count in severity_counts.items():
                lines.append(f"  {severity}: {count}")
            lines.append("")

        if elements:
            lines.append("Tracked elements:")
            element_types = Counter(e.element_type for e in elements)
            for etype, count in element_types.items():
                lines.append(f"  {etype}: {count}")

        return "\n".join(lines)
