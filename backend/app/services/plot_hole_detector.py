"""
Automated Plot Hole Detection and Consistency Validation System

This system proactively detects plot holes, timeline inconsistencies,
character behavior contradictions, and logical gaps in narratives.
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


class InconsistencyType(str, Enum):
    """Types of inconsistencies"""
    TIMELINE = "timeline"  # Timeline contradictions
    CHARACTER_BEHAVIOR = "character_behavior"  # Character acts out of character
    CAUSALITY = "causality"  # Cause and effect issues
    CONTRADICTION = "contradiction"  # Direct contradictions
    PLOT_HOLE = "plot_hole"  # Logical gaps
    WORLD_RULE = "world_rule"  # Worldbuilding violations
    ABILITY = "ability"  # Character ability inconsistencies
    MOTIVATION = "motivation"  # Motivation inconsistencies
    UNRESOLVED = "unresolved"  # Unresolved plot threads
    GEOGRAPHY = "geography"  # Location/geography issues


class InconsistencySeverity(str, Enum):
    """Severity levels"""
    CRITICAL = "critical"  # Breaks the story
    MAJOR = "major"  # Significantly affects understanding
    MINOR = "minor"  # Small inconsistency
    NOTE = "note"  # Potential issue


@dataclass
class Inconsistency:
    """Detected inconsistency"""
    inconsistency_id: str
    type: InconsistencyType
    severity: InconsistencySeverity
    description: str

    # Location
    chapter_id: int
    scene_id: Optional[str] = None
    text_snippet: str = ""

    # Related content
    related_chapters: List[int] = field(default_factory=list)
    conflicting_facts: List[str] = field(default_factory=list)

    # Suggested fix
    suggested_fix: str = ""

    # Metadata
    detected_at: datetime = field(default_factory=datetime.utcnow)
    confidence: float = 0.0  # 0-1


@dataclass
class TimelineEvent:
    """Timeline event"""
    event_id: str
    chapter_id: int
    scene_id: Optional[str]
    story_time: str  # "Day 1", "3 months later"
    absolute_time: Optional[date]  # If known
    duration: Optional[str] = None  # "2 hours", "3 days"

    # Context
    description: str = ""
    characters_present: List[str] = field(default_factory=list)
    location: Optional[str] = None

    # Ordering
    sequence_order: int = 0  # Order in story


@dataclass
class CharacterFact:
    """Character fact/attribute"""
    character_id: int
    character_name: str
    fact_type: str  # "ability", "trait", "relationship", "history"
    fact_key: str
    fact_value: str

    # Source
    chapter_introduced: int
    scene_introduced: Optional[str] = None

    # Verification
    verified: bool = True
    last_verified: Optional[datetime] = None


@dataclass
class PlotThread:
    """Plot thread tracking"""
    thread_id: str
    name: str
    introduced_chapter: int
    introduced_scene: Optional[str] = None

    # Status
    status: str = "active"  # active, resolved, abandoned
    resolved_chapter: Optional[int] = None
    resolved_scene: Optional[str] = None

    # Content
    key_events: List[int] = field(default_factory=list)  # Chapter numbers
    characters_involved: List[int] = field(default_factory=list)

    # Type
    thread_type: str = "main"  # main, subplot, mystery, romance, etc.


@dataclass
class WorldRule:
    """Worldbuilding rule"""
    rule_id: str
    rule_type: str  # "magic", "technology", "geography", "culture"
    rule_description: str

    # Source
    chapter_introduced: int

    # Applications
    applications: List[int] = field(default_factory=list)  # Chapter numbers where referenced


@dataclass
class ConsistencyReport:
    """Complete consistency report"""
    novel_id: int
    chapter_count: int

    # Findings
    inconsistencies: List[Inconsistency] = field(default_factory=list)

    # Breakdown by type
    by_type: Dict[InconsistencyType, int] = field(default_factory=dict)
    by_severity: Dict[InconsistencySeverity, int] = field(default_factory=dict)

    # Specific analyses
    timeline_issues: List[Inconsistency] = field(default_factory=list)
    character_issues: List[Inconsistency] = field(default_factory=list)
    plot_holes: List[Inconsistency] = field(default_factory=list)
    unresolved_threads: List[PlotThread] = field(default_factory=list)

    # Scores
    overall_consistency_score: float = 0.0  # 0-1
    timeline_consistency: float = 0.0
    character_consistency: float = 0.0
    plot_coherence: float = 0.0

    # Metadata
    generated_at: datetime = field(default_factory=datetime.utcnow)


class TimelineValidator:
    """
    Timeline consistency validator

    Features:
    - Timeline construction
    - Contradiction detection
    - Sequence validation
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def build_timeline(
        self,
        chapters: List[Dict[str, Any]]
    ) -> List[TimelineEvent]:
        """
        Build story timeline

        Args:
            chapters: List of chapters with time info

        Returns:
            Timeline events
        """
        events = []
        sequence = 0

        for chapter in chapters:
            # Extract time markers (simplified)
            content = chapter.get("content", "")
            time_markers = self._extract_time_markers(content)

            for time_marker in time_markers:
                event = TimelineEvent(
                    event_id=f"timeline_{chapter['id']}_{sequence}",
                    chapter_id=chapter["id"],
                    scene_id=None,
                    story_time=time_marker,
                    absolute_time=None,
                    description=f"Time marker in chapter {chapter['id']}",
                    sequence_order=sequence
                )
                events.append(event)
                sequence += 1

        return events

    def _extract_time_markers(self, content: str) -> List[str]:
        """Extract time markers from content"""
        markers = []

        # Common time patterns
        patterns = [
            r"Day \d+",
            r"\d+ (?:days?|weeks?|months?|years?) later",
            r"The next (?:day|morning|evening)",
            r"(?:Morning|Afternoon|Evening|Night)"
        ]

        for pattern in patterns:
            matches = re.findall(pattern, content, re.IGNORECASE)
            markers.extend(matches)

        return markers

    async def validate_timeline(
        self,
        timeline: List[TimelineEvent]
    ) -> List[Inconsistency]:
        """
        Validate timeline for inconsistencies

        Args:
            timeline: Timeline events

        Returns:
            List of inconsistencies
        """
        inconsistencies = []

        # Check for out-of-order events
        for idx in range(len(timeline) - 1):
            current = timeline[idx]
            next_event = timeline[idx + 1]

            # Simple check: sequence should increase
            if current.sequence_order >= next_event.sequence_order:
                inconsistencies.append(Inconsistency(
                    inconsistency_id=f"timeline_{idx}",
                    type=InconsistencyType.TIMELINE,
                    severity=InconsistencySeverity.MAJOR,
                    description=f"Timeline sequence issue: event {idx} comes after event {idx + 1}",
                    chapter_id=current.chapter_id,
                    confidence=0.7
                ))

        return inconsistencies


class CharacterConsistencyChecker:
    """
    Character behavior consistency checker

    Features:
    - Character fact tracking
    - Behavior validation
    - Ability consistency
    """

    def __init__(self, db: AsyncSession):
        self.db = db
        self.character_facts: Dict[int, List[CharacterFact]] = defaultdict(list)

    async def track_character_fact(
        self,
        character_id: int,
        character_name: str,
        fact_type: str,
        fact_key: str,
        fact_value: str,
        chapter_introduced: int
    ) -> None:
        """
        Track character fact

        Args:
            character_id: Character ID
            character_name: Character name
            fact_type: Type of fact
            fact_key: Fact key
            fact_value: Fact value
            chapter_introduced: Chapter where introduced
        """
        fact = CharacterFact(
            character_id=character_id,
            character_name=character_name,
            fact_type=fact_type,
            fact_key=fact_key,
            fact_value=fact_value,
            chapter_introduced=chapter_introduced
        )

        self.character_facts[character_id].append(fact)

    async def check_character_consistency(
        self,
        character_id: int,
        chapter_content: str,
        chapter_number: int
    ) -> List[Inconsistency]:
        """
        Check character consistency

        Args:
            character_id: Character ID
            chapter_content: Chapter content
            chapter_number: Chapter number

        Returns:
            List of inconsistencies
        """
        inconsistencies = []

        # Check if behavior matches established facts
        facts = self.character_facts.get(character_id, [])

        for fact in facts:
            # Simplified check: does content contradict fact?
            if fact.fact_type == "ability" and fact.fact_value.lower() in ["cannot fly", "has no magic"]:
                if "flew" in chapter_content.lower() or "cast a spell" in chapter_content.lower():
                    inconsistencies.append(Inconsistency(
                        inconsistency_id=f"char_{character_id}_{chapter_number}",
                        type=InconsistencyType.ABILITY,
                        severity=InconsistencySeverity.MAJOR,
                        description=f"{fact.character_name} displays ability they shouldn't have",
                        chapter_id=chapter_number,
                        conflicting_facts=[fact.fact_value],
                        suggested_fix=f"Remove ability use or establish ability change",
                        confidence=0.8
                    ))

        return inconsistencies


class CausalityValidator:
    """
    Cause and effect validator

    Features:
    - Causal chain validation
    - Logical flow checking
    - Consequence verification
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def validate_causality(
        self,
        chapters: List[Dict[str, Any]]
    ) -> List[Inconsistency]:
        """
        Validate cause and effect chains

        Args:
            chapters: List of chapters

        Returns:
            List of inconsistencies
        """
        inconsistencies = []

        # Check for effects without causes
        for idx, chapter in enumerate(chapters):
            content = chapter.get("content", "").lower()

            # Look for effect indicators without clear cause
            effect_patterns = [
                "suddenly",
                "without warning",
                "out of nowhere",
                "unexpectedly"
            ]

            for pattern in effect_patterns:
                if pattern in content:
                    # Check if there's a cause established
                    if not any(cause in content for cause in ["because", "due to", "caused by", "result of"]):
                        inconsistencies.append(Inconsistency(
                            inconsistency_id=f"causality_{idx}",
                            type=InconsistencyType.CAUSALITY,
                            severity=InconsistencySeverity.MINOR,
                            description=f"Event appears without clear cause (uses '{pattern}')",
                            chapter_id=chapter.get("id", 0),
                            text_snippet=pattern,
                            suggested_fix="Establish cause before event occurs",
                            confidence=0.6
                        ))

        return inconsistencies


class ContradictionDetector:
    """
    Statement contradiction detector

    Features:
    - Direct contradiction detection
    - Fact comparison
    - Statement tracking
    """

    def __init__(self, db: AsyncSession):
        self.db = db
        self.statements: Dict[str, List[Tuple[int, str]]] = defaultdict(list)

    async def detect_contradictions(
        self,
        chapters: List[Dict[str, Any]]
    ) -> List[Inconsistency]:
        """
        Detect contradictory statements

        Args:
            chapters: List of chapters

        Returns:
            List of contradictions
        """
        inconsistencies = []

        # Track statements
        for chapter in chapters:
            content = chapter.get("content", "")
            chapter_id = chapter.get("id", 0)

            # Extract factual statements (simplified)
            statements = self._extract_statements(content)

            for statement in statements:
                # Check against previous statements
                for prev_chapter, prev_statement in self.statements.get(statement, []):
                    if self._are_contradictory(statement, prev_statement):
                        inconsistencies.append(Inconsistency(
                            inconsistency_id=f"contradiction_{chapter_id}_{prev_chapter}",
                            type=InconsistencyType.CONTRADICTION,
                            severity=InconsistencySeverity.CRITICAL,
                            description=f"Contradictory statements detected",
                            chapter_id=chapter_id,
                            related_chapters=[prev_chapter],
                            conflicting_facts=[statement, prev_statement],
                            suggested_fix="Revise one statement to maintain consistency",
                            confidence=0.9
                        ))

                self.statements[statement].append((chapter_id, statement))

        return inconsistencies

    def _extract_statements(self, content: str) -> List[str]:
        """Extract factual statements"""
        # Simplified: look for "is", "has", "was" patterns
        statements = []

        sentences = content.split('.')
        for sentence in sentences:
            if any(keyword in sentence.lower() for keyword in [" is ", " was ", " has ", " can "]):
                statements.append(sentence.strip())

        return statements

    def _are_contradictory(self, stmt1: str, stmt2: str) -> bool:
        """Check if two statements contradict"""
        # Simplified contradiction detection
        negations = ["not", "never", "no", "neither", "nor"]

        has_negation_1 = any(neg in stmt1.lower() for neg in negations)
        has_negation_2 = any(neg in stmt2.lower() for neg in negations)

        # If similar statements but one has negation
        if has_negation_1 != has_negation_2:
            # Check if statements are similar
            words1 = set(w.lower() for w in stmt1.split() if len(w) > 3)
            words2 = set(w.lower() for w in stmt2.split() if len(w) > 3)

            overlap = len(words1 & words2) / max(len(words1), len(words2), 1)

            if overlap > 0.5:  # 50% word overlap
                return True

        return False


class PlotHoleDetector:
    """
    Plot hole detection

    Features:
    - Logical gap detection
    - Missing element identification
    - Narrative flow analysis
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def detect_plot_holes(
        self,
        chapters: List[Dict[str, Any]]
    ) -> List[Inconsistency]:
        """
        Detect plot holes

        Args:
            chapters: List of chapters

        Returns:
            List of plot holes
        """
        inconsistencies = []

        # Check for missing transitions
        for idx in range(len(chapters) - 1):
            current = chapters[idx]
            next_ch = chapters[idx + 1]

            current_content = current.get("content", "").lower()
            next_content = next_ch.get("content", "").lower()

            # Check if there's a location jump without transition
            current_locations = self._extract_locations(current_content)
            next_locations = self._extract_locations(next_content)

            if current_locations and next_locations:
                if not any(loc in next_content for loc in current_locations):
                    # No clear transition
                    inconsistencies.append(Inconsistency(
                        inconsistency_id=f"plothole_{idx}",
                        type=InconsistencyType.PLOT_HOLE,
                        severity=InconsistencySeverity.MINOR,
                        description=f"Possible missing transition between chapters {idx + 1} and {idx + 2}",
                        chapter_id=next_ch.get("id", 0),
                        related_chapters=[current.get("id", 0)],
                        suggested_fix="Add transition scene or explanation",
                        confidence=0.5
                    ))

        return inconsistencies

    def _extract_locations(self, content: str) -> List[str]:
        """Extract location mentions"""
        # Simplified: would use NLP in production
        location_indicators = ["in the", "at the", "inside", "outside"]
        locations = []

        for indicator in location_indicators:
            if indicator in content:
                # Extract potential location
                idx = content.find(indicator)
                words = content[idx:idx + 50].split()
                if len(words) > 2:
                    locations.append(words[2])

        return locations[:3]  # Limit to 3 locations


class UnresolvedThreadTracker:
    """
    Unresolved plot thread tracker

    Features:
    - Thread identification
    - Resolution tracking
    - Abandonment detection
    """

    def __init__(self, db: AsyncSession):
        self.db = db
        self.threads: Dict[str, PlotThread] = {}

    async def identify_threads(
        self,
        chapters: List[Dict[str, Any]]
    ) -> List[PlotThread]:
        """
        Identify plot threads

        Args:
            chapters: List of chapters

        Returns:
            List of plot threads
        """
        threads = []

        # Simplified thread detection
        # In production, would use NLP to identify plot elements
        for idx, chapter in enumerate(chapters):
            content = chapter.get("content", "").lower()

            # Look for thread introductions
            if "mystery" in content and "began" in content:
                thread = PlotThread(
                    thread_id=f"mystery_{idx}",
                    name="Mystery Thread",
                    introduced_chapter=chapter.get("id", 0),
                    thread_type="mystery"
                )
                threads.append(thread)
                self.threads[thread.thread_id] = thread

        return threads

    async def check_unresolved(
        self,
        total_chapters: int
    ) -> List[PlotThread]:
        """
        Check for unresolved threads

        Args:
            total_chapters: Total chapter count

        Returns:
            List of unresolved threads
        """
        unresolved = []

        for thread in self.threads.values():
            if thread.status == "active":
                # Check if thread should be resolved
                chapters_since_intro = total_chapters - thread.introduced_chapter

                # If more than 10 chapters and not resolved, flag as potentially unresolved
                if chapters_since_intro > 10 and not thread.resolved_chapter:
                    unresolved.append(thread)

        return unresolved


class WorldRuleValidator:
    """
    Worldbuilding rule validator

    Features:
    - Rule extraction
    - Rule consistency checking
    - Violation detection
    """

    def __init__(self, db: AsyncSession):
        self.db = db
        self.world_rules: Dict[str, WorldRule] = {}

    async def extract_rules(
        self,
        chapters: List[Dict[str, Any]]
    ) -> List[WorldRule]:
        """
        Extract worldbuilding rules

        Args:
            chapters: List of chapters

        Returns:
            List of rules
        """
        rules = []

        for chapter in chapters:
            content = chapter.get("content", "").lower()

            # Look for rule statements
            rule_patterns = [
                r"the magic system works by",
                r"in this world,",
                r"the rules are",
                r"only .* can"
            ]

            for pattern in rule_patterns:
                if re.search(pattern, content):
                    rule = WorldRule(
                        rule_id=f"rule_{chapter['id']}",
                        rule_type="magic",
                        rule_description=f"Rule in chapter {chapter['id']}",
                        chapter_introduced=chapter.get("id", 0)
                    )
                    rules.append(rule)
                    self.world_rules[rule.rule_id] = rule

        return rules

    async def validate_rules(
        self,
        chapters: List[Dict[str, Any]]
    ) -> List[Inconsistency]:
        """
        Validate rule consistency

        Args:
            chapters: List of chapters

        Returns:
            List of rule violations
        """
        inconsistencies = []

        # Simplified: check for violations
        for chapter in chapters:
            content = chapter.get("content", "").lower()
            chapter_id = chapter.get("id", 0)

            # Check against established rules
            for rule in self.world_rules.values():
                # Would do actual rule validation in production
                pass

        return inconsistencies


class ConsistencyValidator:
    """
    Main consistency validation system

    Features:
    - Unified validation interface
    - Comprehensive reporting
    - Issue tracking
    """

    def __init__(self, db: AsyncSession):
        self.db = db
        self.timeline_validator = TimelineValidator(db)
        self.character_checker = CharacterConsistencyChecker(db)
        self.causality_validator = CausalityValidator(db)
        self.contradiction_detector = ContradictionDetector(db)
        self.plot_hole_detector = PlotHoleDetector(db)
        self.thread_tracker = UnresolvedThreadTracker(db)
        self.rule_validator = WorldRuleValidator(db)

    async def validate_novel(
        self,
        novel_id: int,
        chapters: List[Dict[str, Any]]
    ) -> ConsistencyReport:
        """
        Perform complete consistency validation

        Args:
            novel_id: Novel ID
            chapters: List of chapters with content

        Returns:
            Complete consistency report
        """
        report = ConsistencyReport(
            novel_id=novel_id,
            chapter_count=len(chapters)
        )

        # Build timeline
        timeline = await self.timeline_validator.build_timeline(chapters)
        timeline_issues = await self.timeline_validator.validate_timeline(timeline)
        report.timeline_issues.extend(timeline_issues)
        report.inconsistencies.extend(timeline_issues)

        # Check character consistency
        # (Would need character data in production)
        character_issues = []
        report.character_issues.extend(character_issues)

        # Validate causality
        causality_issues = await self.causality_validator.validate_causality(chapters)
        report.inconsistencies.extend(causality_issues)

        # Detect contradictions
        contradictions = await self.contradiction_detector.detect_contradictions(chapters)
        report.inconsistencies.extend(contradictions)

        # Detect plot holes
        plot_holes = await self.plot_hole_detector.detect_plot_holes(chapters)
        report.plot_holes.extend(plot_holes)
        report.inconsistencies.extend(plot_holes)

        # Check unresolved threads
        threads = await self.thread_tracker.identify_threads(chapters)
        unresolved = await self.thread_tracker.check_unresolved(len(chapters))
        report.unresolved_threads.extend(unresolved)

        # Extract and validate world rules
        rules = await self.rule_validator.extract_rules(chapters)
        rule_violations = await self.rule_validator.validate_rules(chapters)
        report.inconsistencies.extend(rule_violations)

        # Categorize by type
        for inconsistency in report.inconsistencies:
            report.by_type[inconsistency.type] = report.by_type.get(inconsistency.type, 0) + 1
            report.by_severity[inconsistency.severity] = report.by_severity.get(inconsistency.severity, 0) + 1

        # Calculate scores
        total_chapters = len(chapters)
        critical_count = report.by_severity.get(InconsistencySeverity.CRITICAL, 0)
        major_count = report.by_severity.get(InconsistencySeverity.MAJOR, 0)

        report.timeline_consistency = max(0, 1 - (len(timeline_issues) / max(1, total_chapters)))
        report.character_consistency = max(0, 1 - (len(character_issues) / max(1, total_chapters)))
        report.plot_coherence = max(0, 1 - (len(plot_holes) / max(1, total_chapters)))

        report.overall_consistency_score = (
            report.timeline_consistency +
            report.character_consistency +
            report.plot_coherence
        ) / 3

        return report

    async def get_fix_suggestions(
        self,
        inconsistency: Inconsistency
    ) -> List[str]:
        """
        Get specific fix suggestions

        Args:
            inconsistency: Inconsistency to fix

        Returns:
            List of suggestions
        """
        suggestions = []

        if inconsistency.type == InconsistencyType.TIMELINE:
            suggestions = [
                "Reorder events to maintain chronological consistency",
                "Add time markers to clarify sequence",
                "Review chapter order"
            ]
        elif inconsistency.type == InconsistencyType.CHARACTER_BEHAVIOR:
            suggestions = [
                "Establish character motivation for behavior change",
                "Add character development arc",
                "Revise behavior to match established traits"
            ]
        elif inconsistency.type == InconsistencyType.PLOT_HOLE:
            suggestions = [
                "Add explanatory scene",
                "Insert foreshadowing",
                "Create bridge chapter"
            ]
        elif inconsistency.type == InconsistencyType.CONTRADICTION:
            suggestions = [
                "Revise one statement to match the other",
                "Add context to explain apparent contradiction",
                "Remove contradictory statement"
            ]

        return suggestions
