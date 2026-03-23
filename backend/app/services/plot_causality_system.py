"""
Intelligent Plot Causality and Coherence Analysis System

This system analyzes plot causality and coherence across chapters,
identifies logical gaps, and provides suggestions for improvement.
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


class CausalRelationType(str, Enum):
    """Types of causal relationships"""
    DIRECT_CAUSE = "direct_cause"  # A directly causes B
    INDIRECT_CAUSE = "indirect_cause"  # A indirectly leads to B
    PREREQUISITE = "prerequisite"  # A must happen before B
    ENABLER = "enabler"  # A makes B possible
    TRIGGER = "trigger"  # A triggers B
    CONTRIBUTOR = "contributor"  # A contributes to B


class CoherenceIssueType(str, Enum):
    """Types of coherence issues"""
    MISSING_CAUSE = "missing_cause"  # Effect without clear cause
    MISSING_EFFECT = "missing_effect"  # Cause without clear effect
    ILLOGICAL_SEQUENCE = "illogical_sequence"  # Events in wrong order
    CONTRADICTION = "contradiction"  # Conflicting information
    UNRESOLVED = "unresolved"  # Plot point left hanging
    INCONSISTENT_MOTIVATION = "inconsistent_motivation"  # Character acts against motivation
    TEMPORAL_VIOLATION = "temporal_violation"  # Time sequence violation


class PlotEventType(str, Enum):
    """Types of plot events"""
    INCITING_INCIDENT = "inciting_incident"
    PLOT_POINT = "plot_point"
    CHARACTER_ACTION = "character_action"
    DISCOVERY = "discovery"
    CONFLICT = "conflict"
    RESOLUTION = "resolution"
    CLIMAX = "climax"
    TWIST = "twist"
    REVELATION = "revelation"
    CONSEQUENCE = "consequence"


@dataclass
class PlotEvent:
    """A plot event in the story"""
    event_id: str
    content_id: str
    chapter_number: int

    # Event details
    event_type: PlotEventType
    description: str
    participants: List[str] = field(default_factory=list)
    location: Optional[str] = None

    # Causal links
    causes: List[str] = field(default_factory=list)  # Event IDs that cause this
    effects: List[str] = field(default_factory=list)  # Event IDs this causes
    prerequisites: List[str] = field(default_factory=list)

    # Metadata
    position_in_chapter: float = 0.0  # 0-100
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class CausalRelation:
    """Causal relationship between events"""
    relation_id: str
    content_id: str

    # Related events
    from_event_id: str
    to_event_id: str
    relation_type: CausalRelationType

    # Strength and clarity
    strength: float = 50.0  # 0-100
    clarity: float = 50.0  # 0-100

    # Evidence
    evidence: List[str] = field(default_factory=list)

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class CoherenceIssue:
    """Identified coherence issue"""
    issue_id: str
    content_id: str
    issue_type: CoherenceIssueType

    # Location
    chapter_number: int
    event_description: str

    # Details
    severity: str  # low, medium, high
    description: str
    missing_element: Optional[str] = None
    suggestion: str = ""

    # Related events
    related_event_ids: List[str] = field(default_factory=list)

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class PlotCausalityReport:
    """Complete plot causality analysis report"""
    report_id: str
    content_id: str
    chapter_count: int

    # Events and relations
    plot_events: List[PlotEvent] = field(default_factory=list)
    causal_relations: List[CausalRelation] = field(default_factory=list)

    # Coherence metrics
    overall_coherence_score: float = 50.0  # 0-100
    causal_clarity_score: float = 50.0  # 0-100
    resolution_completeness: float = 50.0  # 0-100

    # Issues
    coherence_issues: List[CoherenceIssue] = field(default_factory=list)

    # Summary
    summary: str = ""

    # Metadata
    generated_at: datetime = field(default_factory=datetime.utcnow)


class EventExtractor:
    """Extract plot events from chapter content"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def extract_events(
        self,
        chapter_number: int,
        chapter_content: str,
        content_id: str
    ) -> List[PlotEvent]:
        """Extract plot events from chapter"""

        events = []

        # Split into scenes/paragraphs
        paragraphs = [p.strip() for p in chapter_content.split('\n\n') if p.strip()]

        for i, paragraph in enumerate(paragraphs):
            # Detect event types
            event_type = await self._classify_event_type(paragraph)

            # Extract participants
            participants = await self._extract_participants(paragraph)

            # Extract location
            location = await self._extract_location(paragraph)

            # Create event
            if event_type and participants:
                event = PlotEvent(
                    event_id=f"event_{chapter_number}_{i}",
                    content_id=content_id,
                    chapter_number=chapter_number,
                    event_type=event_type,
                    description=paragraph[:200],  # Truncate for storage
                    participants=participants,
                    location=location,
                    position_in_chapter=(i / len(paragraphs)) * 100
                )
                events.append(event)

        return events

    async def _classify_event_type(self, text: str) -> Optional[PlotEventType]:
        """Classify the type of plot event"""

        text_lower = text.lower()

        # Action/event indicators
        if any(word in text_lower for word in ['discovered', 'found', 'realized', 'learned']):
            return PlotEventType.DISCOVERY

        if any(word in text_lower for word in ['fought', 'argued', 'conflicted', 'clashed']):
            return PlotEventType.CONFLICT

        if any(word in text_lower for word in ['resolved', 'solved', 'fixed', 'concluded']):
            return PlotEventType.RESOLUTION

        if any(word in text_lower for word in ['began', 'started', 'initiated']):
            return PlotEventType.INCITING_INCIDENT

        if any(word in text_lower for word in ['decided', 'chose', 'acted']):
            return PlotEventType.CHARACTER_ACTION

        # Check for character names (capitalized words)
        if any(word[0].isupper() for word in text.split() if len(word) > 3):
            return PlotEventType.PLOT_POINT

        return None

    async def _extract_participants(self, text: str) -> List[str]:
        """Extract character names from text"""

        # Simple capitalization detection
        words = text.split()
        participants = []

        for word in words:
            # Look for capitalized words that might be names
            if word[0].isupper() and len(word) > 2 and word not in ['The', 'A', 'An', 'In', 'On', 'At']:
                # Check if it's not at the start of a sentence
                idx = text.index(word) if word in text else -1
                if idx > 2 and text[idx-1] in '.!?':
                    continue
                participants.append(word.strip('.,!?'))

        return list(set(participants))[:5]  # Top 5 unique

    async def _extract_location(self, text: str) -> Optional[str]:
        """Extract location from text"""

        location_words = ['in', 'at', 'on', 'inside', 'outside', 'room', 'house', 'forest', 'city']

        for word in location_words:
            if word in text.lower():
                # Extract surrounding phrase
                idx = text.lower().find(word)
                phrase = text[max(0, idx-10):idx+30]
                return phrase.strip()

        return None


class CausalAnalyzer:
    """Analyze causal relationships between events"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def analyze_causal_relations(
        self,
        events: List[PlotEvent],
        content_id: str
    ) -> List[CausalRelation]:
        """Analyze causal relationships between events"""

        relations = []

        # Sort events by chapter and position
        sorted_events = sorted(events, key=lambda e: (e.chapter_number, e.position_in_chapter))

        # Look for causal patterns
        for i, event_a in enumerate(sorted_events):
            for event_b in sorted_events[i+1:]:
                # Check if event_b could be caused by event_a
                relation_type = await self._detect_causal_relation(event_a, event_b)

                if relation_type:
                    relation = CausalRelation(
                        relation_id=f"rel_{random.randint(1000, 9999)}",
                        content_id=content_id,
                        from_event_id=event_a.event_id,
                        to_event_id=event_b.event_id,
                        relation_type=relation_type,
                        strength=70.0,
                        clarity=60.0,
                        evidence=[f"{event_a.description[:50]}... -> {event_b.description[:50]}..."]
                    )
                    relations.append(relation)

        return relations

    async def _detect_causal_relation(
        self,
        event_a: PlotEvent,
        event_b: PlotEvent
    ) -> Optional[CausalRelationType]:
        """Detect if there's a causal relationship between events"""

        # Check if same participants (likely causal)
        common_participants = set(event_a.participants) & set(event_b.participants)

        if not common_participants:
            return None

        # Check event types
        if event_a.event_type == PlotEventType.DISCOVERY:
            if event_b.event_type in [PlotEventType.CHARACTER_ACTION, PlotEventType.CONFLICT]:
                return CausalRelationType.TRIGGER

        if event_a.event_type == PlotEventType.CONFLICT:
            if event_b.event_type == PlotEventType.RESOLUTION:
                return CausalRelationType.DIRECT_CAUSE

        if event_a.event_type == PlotEventType.INCITING_INCIDENT:
            if event_b.event_type in [PlotEventType.CHARACTER_ACTION, PlotEventType.PLOT_POINT]:
                return CausalRelationType.TRIGGER

        # Check for temporal proximity
        if event_a.chapter_number == event_b.chapter_number:
            if abs(event_a.position_in_chapter - event_b.position_in_chapter) < 20:
                return CausalRelationType.DIRECT_CAUSE

        # Default: prerequisite
        if event_a.chapter_number < event_b.chapter_number:
            return CausalRelationType.PREREQUISITE

        return None


class CoherenceValidator:
    """Validate plot coherence and identify issues"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def validate_coherence(
        self,
        events: List[PlotEvent],
        relations: List[CausalRelation],
        content_id: str
    ) -> List[CoherenceIssue]:
        """Validate plot coherence and identify issues"""

        issues = []

        # Check for missing causes
        issues.extend(await self._check_missing_causes(events, relations, content_id))

        # Check for missing effects
        issues.extend(await self._check_missing_effects(events, relations, content_id))

        # Check for unresolved events
        issues.extend(await self._check_unresolved_events(events, content_id))

        # Check for temporal violations
        issues.extend(await self._check_temporal_consistency(events, content_id))

        return issues

    async def _check_missing_causes(
        self,
        events: List[PlotEvent],
        relations: List[CausalRelation],
        content_id: str
    ) -> List[CoherenceIssue]:
        """Check for effects without clear causes"""

        issues = []
        event_ids_with_causes = set(rel.to_event_id for rel in relations)

        for event in events:
            if event.event_id not in event_ids_with_causes:
                # First chapter events don't need causes
                if event.chapter_number > 1:
                    issue = CoherenceIssue(
                        issue_id=f"issue_{random.randint(1000, 9999)}",
                        content_id=content_id,
                        issue_type=CoherenceIssueType.MISSING_CAUSE,
                        chapter_number=event.chapter_number,
                        event_description=event.description,
                        severity="medium",
                        description=f"Event lacks clear cause or setup",
                        missing_element="cause",
                        suggestion="Add setup or foreshadowing in previous chapters",
                        related_event_ids=[event.event_id]
                    )
                    issues.append(issue)

        return issues

    async def _check_missing_effects(
        self,
        events: List[PlotEvent],
        relations: List[CausalRelation],
        content_id: str
    ) -> List[CoherenceIssue]:
        """Check for causes without clear effects"""

        issues = []
        event_ids_with_effects = set(rel.from_event_id for rel in relations)

        for event in events:
            if event.event_id not in event_ids_with_effects:
                # Resolution and climax don't need effects
                if event.event_type not in [PlotEventType.RESOLUTION, PlotEventType.CLIMAX]:
                    issue = CoherenceIssue(
                        issue_id=f"issue_{random.randint(1000, 9999)}",
                        content_id=content_id,
                        issue_type=CoherenceIssueType.MISSING_EFFECT,
                        chapter_number=event.chapter_number,
                        event_description=event.description,
                        severity="low",
                        description=f"Event doesn't clearly lead to consequences",
                        missing_element="effect",
                        suggestion="Consider adding follow-up or consequences",
                        related_event_ids=[event.event_id]
                    )
                    issues.append(issue)

        return issues

    async def _check_unresolved_events(
        self,
        events: List[PlotEvent],
        content_id: str
    ) -> List[CoherenceIssue]:
        """Check for unresolved plot points"""

        issues = []

        # Group by chapter
        max_chapter = max(e.chapter_number for e in events) if events else 0

        # Check last chapter for unresolved conflicts
        last_chapter_events = [e for e in events if e.chapter_number == max_chapter]

        for event in last_chapter_events:
            if event.event_type == PlotEventType.CONFLICT:
                issue = CoherenceIssue(
                    issue_id=f"issue_{random.randint(1000, 9999)}",
                    content_id=content_id,
                    issue_type=CoherenceIssueType.UNRESOLVED,
                    chapter_number=event.chapter_number,
                    event_description=event.description,
                    severity="high",
                    description=f"Conflict introduced without resolution",
                    suggestion="Add resolution or sequel setup",
                    related_event_ids=[event.event_id]
                )
                issues.append(issue)

        return issues

    async def _check_temporal_consistency(
        self,
        events: List[PlotEvent],
        content_id: str
    ) -> List[CoherenceIssue]:
        """Check for temporal violations"""

        issues = []

        # Sort by chapter
        sorted_events = sorted(events, key=lambda e: e.chapter_number)

        for i in range(1, len(sorted_events)):
            prev_event = sorted_events[i-1]
            curr_event = sorted_events[i]

            # Check for obvious temporal violations
            if curr_event.chapter_number < prev_event.chapter_number:
                issue = CoherenceIssue(
                    issue_id=f"issue_{random.randint(1000, 9999)}",
                    content_id=content_id,
                    issue_type=CoherenceIssueType.TEMPORAL_VIOLATION,
                    chapter_number=curr_event.chapter_number,
                    event_description=curr_event.description,
                    severity="high",
                    description=f"Event appears out of chronological order",
                    suggestion="Review chapter sequence",
                    related_event_ids=[prev_event.event_id, curr_event.event_id]
                )
                issues.append(issue)

        return issues


class PlotCausalitySystem:
    """Main plot causality analysis system"""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.extractor = EventExtractor(db)
        self.analyzer = CausalAnalyzer(db)
        self.validator = CoherenceValidator(db)

    async def analyze_plot_causality(
        self,
        content_id: str,
        chapter_data: List[Dict[str, str]]  # [{"chapter_number": 1, "content": "..."}, ...]
    ) -> PlotCausalityReport:
        """Analyze plot causality across all chapters"""

        # Extract events from all chapters
        all_events = []
        for chapter in chapter_data:
            events = await self.extractor.extract_events(
                chapter["chapter_number"],
                chapter["content"],
                content_id
            )
            all_events.extend(events)

        # Analyze causal relations
        relations = await self.analyzer.analyze_causal_relations(all_events, content_id)

        # Validate coherence
        issues = await self.validator.validate_coherence(all_events, relations, content_id)

        # Calculate metrics
        coherence_score = await self._calculate_coherence_score(all_events, relations, issues)
        causal_clarity = await self._calculate_causal_clarity(relations)
        resolution_completeness = await self._calculate_resolution_completeness(all_events, issues)

        # Generate summary
        summary = await self._generate_summary(all_events, relations, issues, coherence_score)

        return PlotCausalityReport(
            report_id=f"report_{random.randint(1000, 9999)}",
            content_id=content_id,
            chapter_count=len(chapter_data),
            plot_events=all_events,
            causal_relations=relations,
            overall_coherence_score=coherence_score,
            causal_clarity_score=causal_clarity,
            resolution_completeness=resolution_completeness,
            coherence_issues=issues,
            summary=summary
        )

    async def _calculate_coherence_score(
        self,
        events: List[PlotEvent],
        relations: List[CausalRelation],
        issues: List[CoherenceIssue]
    ) -> float:
        """Calculate overall coherence score"""

        if not events:
            return 100.0

        # Base score
        score = 100.0

        # Deduct for issues
        high_issues = sum(1 for i in issues if i.severity == "high")
        medium_issues = sum(1 for i in issues if i.severity == "medium")
        low_issues = sum(1 for i in issues if i.severity == "low")

        score -= (high_issues * 15 + medium_issues * 8 + low_issues * 3)

        # Bonus for causal relations
        score += min(20, len(relations) * 2)

        return max(0, min(100, score))

    async def _calculate_causal_clarity(self, relations: List[CausalRelation]) -> float:
        """Calculate causal clarity score"""

        if not relations:
            return 50.0

        avg_strength = sum(r.strength for r in relations) / len(relations)
        avg_clarity = sum(r.clarity for r in relations) / len(relations)

        return (avg_strength + avg_clarity) / 2

    async def _calculate_resolution_completeness(
        self,
        events: List[PlotEvent],
        issues: List[CoherenceIssue]
    ) -> float:
        """Calculate resolution completeness"""

        unresolved = sum(1 for i in issues if i.issue_type == CoherenceIssueType.UNRESOLVED)
        total_conflicts = sum(1 for e in events if e.event_type == PlotEventType.CONFLICT)

        if total_conflicts == 0:
            return 100.0

        resolved = total_conflicts - unresolved
        return (resolved / total_conflicts) * 100

    async def _generate_summary(
        self,
        events: List[PlotEvent],
        relations: List[CausalRelation],
        issues: List[CoherenceIssue],
        coherence_score: float
    ) -> str:
        """Generate report summary"""

        lines = [
            f"Plot Causality Analysis Report",
            f"Events analyzed: {len(events)}",
            f"Causal relations: {len(relations)}",
            f"Coherence issues: {len(issues)}",
            f"Overall coherence score: {coherence_score:.1f}/100",
            ""
        ]

        if issues:
            lines.append("⚠️  Coherence Issues:")
            for issue in issues[:5]:
                lines.append(f"  - Chapter {issue.chapter_number}: {issue.issue_type.value}")
            lines.append("")

        lines.append("Event Breakdown:")
        event_counts = Counter(e.event_type.value for e in events)
        for event_type, count in event_counts.most_common():
            lines.append(f"  - {event_type}: {count}")

        return "\n".join(lines)
