"""
Intelligent Narrative Structure Analysis System

This system provides comprehensive tools for analyzing and optimizing
the overall narrative structure of novels, helping authors understand
and improve story architecture.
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


class NarrativeStructureType(str, Enum):
    """Types of narrative structures"""
    FREYTAGS_PYRAMID = "freytags_pyramid"  # Exposition, rising action, climax, falling action, resolution
    HEROS_JOURNEY = "heros_journey"  # Campbell's monomyth
    THREE_ACT = "three_act"  # Setup, confrontation, resolution
    FIVE_ACT = "five_act"  # Shakespearean structure
    KISHOETENKETSU = "kishoetenketsu"  # Japanese structure (introduction, development, twist, conclusion)
    IN_MEDIA_RES = "in_media_res"  # Start in the middle
    NONLINEAR = "nonlinear"  # Non-linear timeline
    EPILOGICAL = "episodal"  # Series of episodes
    FRAME_STORY = "frame_story"  # Story within a story


class StructuralElementType(str, Enum):
    """Types of structural elements"""
    EXPOSITION = "exposition"  # Background information
    INCITING_INCIDENT = "inciting_incident"  # Event that starts the story
    RISING_ACTION = "rising_action"  # Building tension
    COMPLICATION = "complication"  # Obstacles and challenges
    CRISIS = "crisis"  # Turning point
    CLIMAX = "climax"  # Peak of tension
    FALLING_ACTION = "falling_action"  # Aftermath of climax
    RESOLUTION = "resolution"  # Ending and conclusion
    DENOUEMENT = "denouement"  # Unraveling of plot
    TURNING_POINT = "turning_point"  # Major shift


class StructuralIssue(str, Enum):
    """Types of structural issues"""
    WEAK_OPENING = "weak_opening"  # Slow or unclear start
    SAGGING_MIDDLE = "sagging_middle"  # Loss of momentum
    WEAK_CLIMAX = "weak_climax"  # Underwhelming peak
    RUSHED_ENDING = "rushed_ending"  # Abrupt conclusion
    PACING_PROBLEMS = "pacing_problems"  # Inconsistent pacing
    UNRESOLVED_PLOT_THREADS = "unresolved_plot_threads"  # Loose ends
    STRUCTURAL_IMBALANCE = "structural_imbalance"  # Uneven structure
    MISSING_ARC = "missing_arc"  # Incomplete character development
    CONFLICTS_TOO_EARLY = "conflicts_too_early"  # Premature resolution
    INSUFFICIENT_TENSION = "insufficient_tension"  # Low engagement


@dataclass
class StructuralElement:
    """Structural element in narrative"""
    element_id: str
    novel_id: int
    chapter_id: int

    # Classification
    element_type: StructuralElementType
    name: str
    description: str

    # Position
    position_in_narrative: float  # 0-1, where in story it occurs
    chapter_position: int  # Chapter number

    # Quality
    effectiveness_score: float = 0.5  # 0-1
    tension_level: float = 0.5  # 0-1

    # Analysis
    purpose: str = ""
    setup_elements: List[str] = field(default_factory=list)
    payoff_elements: List[str] = field(default_factory=list)


@dataclass
class NarrativeArc:
    """Complete narrative arc analysis"""
    arc_id: str
    novel_id: int

    # Structure
    structure_type: NarrativeStructureType
    structural_elements: List[StructuralElement] = field(default_factory=list)

    # Quality metrics
    structural_integrity: float = 0.0  # 0-1
    pacing_consistency: float = 0.0  # 0-1
    emotional_resonance: float = 0.0  # 0-1

    # Analysis
    identified_issues: List[StructuralIssue] = field(default_factory=list)
    strong_points: List[str] = field(default_factory=list)
    weak_points: List[str] = field(default_factory=list)

    # Comparison
    genre_compliance: float = 0.0  # 0-1, how well it matches genre expectations

    # Metadata
    analyzed_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class StructureComparison:
    """Comparison with genre standards"""
    comparison_id: str
    novel_id: int
    genre: str

    # Reference data
    reference_structure: NarrativeStructureType
    typical_length: str  # "60,000-80,000 words"
    typical_pacing: str  # "Moderate to fast"

    # Comparison metrics
    structure_match: float = 0.0  # 0-1
    length_appropriateness: float = 0.0  # 0-1
    pacing_appropriateness: float = 0.0  # 0-1

    # Analysis
    deviations: List[str] = field(default_factory=list)
    strengths: List[str] = field(default_factory=list)
    recommendations: List[str] = field(default_factory=list)


@dataclass
class StructuralSuggestion:
    """AI-generated structural improvement suggestion"""
    suggestion_id: str
    novel_id: int
    issue_type: StructuralIssue

    # Suggestion
    description: str
    priority: str  # "low", "medium", "high", "critical"

    # Details
    suggested_change: str = ""
    target_chapters: List[int] = field(default_factory=list)
    expected_impact: str = ""
    examples: List[str] = field(default_factory=list)


@dataclass
class StructureReport:
    """Complete structural analysis report"""
    report_id: str
    novel_id: int

    # Overall assessment
    overall_structure_quality: float = 0.0  # 0-1
    narrative_arc: NarrativeArc = None

    # Detailed analysis
    act_structure: Dict[str, Tuple[int, int]] = field(default_factory=dict)  # act -> (start_chapter, end_chapter)
    pacing_profile: List[float] = field(default_factory=list)  # tension per chapter
    tension_arc: List[Tuple[int, float]] = field(default_factory=list)  # (chapter, tension)

    # Issues
    structural_issues: List[StructuralIssue] = field(default_factory=list)
    critical_issues: List[StructuralIssue] = field(default_factory=list)

    # Recommendations
    suggestions: List[StructuralSuggestion] = field(default_factory=list)

    # Comparison
    genre_comparison: Optional[StructureComparison] = None

    # Metadata
    generated_at: datetime = field(default_factory=datetime.utcnow)


class StructureDetector:
    """
    Detect narrative structure

    Features:
    - Structure type identification
    - Element detection
    - Arc analysis
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def detect_structure_type(
        self,
        chapter_count: int,
        chapter_summaries: List[str]
    ) -> Tuple[NarrativeStructureType, float]:
        """
        Detect narrative structure type

        Args:
            chapter_count: Total number of chapters
            chapter_summaries: Summary of each chapter

        Returns:
            (structure_type, confidence)
        """
        # Analyze patterns
        combined_summary = " ".join(chapter_summaries).lower()

        # Check for hero's journey patterns
        hero_journey_indicators = [
            "call to adventure", "mentor", "threshold", "trials",
            "transformation", "return"
        ]
        hero_score = sum(1 for ind in hero_journey_indicators if ind in combined_summary)

        # Check for three-act structure
        if chapter_count >= 3:
            # Roughly: act 1 = 25%, act 2 = 50%, act 3 = 25%
            act1_end = int(chapter_count * 0.25)
            act2_end = int(chapter_count * 0.75)

            # Check if this pattern matches
            if act1_end >= 3 and act2_end >= chapter_count * 0.6:
                return NarrativeStructureType.THREE_ACT, 0.8

        # Default to Freytag's pyramid
        if hero_score >= 3:
            return NarrativeStructureType.HEROS_JOURNEY, 0.7
        else:
            return NarrativeStructureType.FREYTAGS_PYRAMID, 0.6

    async def identify_structural_elements(
        self,
        chapters: List[Dict[str, Any]]
    ) -> List[StructuralElement]:
        """
        Identify structural elements in chapters

        Args:
            chapters: List of chapter data

        Returns:
            List of identified elements
        """
        elements = []
        total_chapters = len(chapters)

        for idx, chapter in enumerate(chapters):
            chapter_num = chapter.get("chapter_number", idx + 1)
            content = chapter.get("content", "")
            summary = chapter.get("summary", "")

            position = chapter_num / total_chapters

            # Identify element type based on position and content
            element_type = await self._classify_element(
                position, content, summary, total_chapters
            )

            if element_type:
                element = StructuralElement(
                    element_id=f"element_{chapter_num}",
                    novel_id=chapter.get("novel_id", 0),
                    chapter_id=chapter.get("id", 0),
                    element_type=element_type,
                    name=element_type.value.replace("_", " ").title(),
                    description=f"{element_type.value} at chapter {chapter_num}",
                    position_in_narrative=position,
                    chapter_position=chapter_num
                )
                elements.append(element)

        return elements

    async def _classify_element(
        self,
        position: float,
        content: str,
        summary: str,
        total_chapters: int
    ) -> Optional[StructuralElementType]:
        """Classify structural element based on position and content"""
        combined = (content + " " + summary).lower()

        # Early chapters
        if position < 0.15:
            if "begin" in combined or "start" in combined:
                return StructuralElementType.EXPOSITION
            elif "suddenly" in combined or "everything changed" in combined:
                return StructuralElementType.INCITING_INCIDENT

        # Middle chapters
        elif 0.15 <= position < 0.85:
            if "climax" in combined or "peak" in combined:
                return StructuralElementType.CLIMAX
            elif "problem" in combined or "obstacle" in combined:
                return StructuralElementType.COMPLICATION
            elif "crisis" in combined or "turning point" in combined:
                return StructuralElementType.CRISIS
            else:
                return StructuralElementType.RISING_ACTION

        # Late chapters
        else:
            if "ending" in combined or "conclusion" in combined:
                return StructuralElementType.RESOLUTION
            elif "aftermath" in combined or "following" in combined:
                return StructuralElementType.FALLING_ACTION
            elif "unravel" in combined or "reveal" in combined:
                return StructuralElementType.DENOUEMENT

        return None


class StructureAnalyzer:
    """
    Analyze narrative structure quality

    Features:
    - Integrity assessment
    - Pacing evaluation
    - Issue identification
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def analyze_narrative_arc(
        self,
        structure_type: NarrativeStructureType,
        elements: List[StructuralElement]
    ) -> NarrativeArc:
        """
        Analyze complete narrative arc

        Args:
            structure_type: Type of narrative structure
            elements: Structural elements

        Returns:
            Narrative arc analysis
        """
        arc = NarrativeArc(
            arc_id="arc_analysis",
            novel_id=0,
            structure_type=structure_type,
            structural_elements=elements
        )

        # Check for required elements
        required_elements = self._get_required_elements(structure_type)
        present_types = {elem.element_type for elem in elements}

        missing = required_elements - present_types
        if missing:
            arc.identified_issues.append(StructuralIssue.MISSING_ARC)
            arc.weak_points.append(f"Missing elements: {', '.join(m.value for m in missing)}")

        # Calculate structural integrity
        arc.structural_integrity = 1.0 - (len(missing) / max(1, len(required_elements)))

        # Check pacing
        if elements:
            positions = [elem.position_in_narrative for elem in elements]
            arc.pacing_consistency = self._calculate_pacing_consistency(positions)

        # Identify strong points
        if StructuralElementType.CLIMAX in present_types:
            arc.strong_points.append("Clear climax identified")

        if StructuralElementType.INCITING_INCIDENT in present_types:
            arc.strong_points.append("Clear inciting incident")

        return arc

    def _get_required_elements(
        self,
        structure_type: NarrativeStructureType
    ) -> Set[StructuralElementType]:
        """Get required elements for structure type"""
        if structure_type == NarrativeStructureType.FREYTAGS_PYRAMID:
            return {
                StructuralElementType.EXPOSITION,
                StructuralElementType.INCITING_INCIDENT,
                StructuralElementType.RISING_ACTION,
                StructuralElementType.CLIMAX,
                StructuralElementType.FALLING_ACTION,
                StructuralElementType.RESOLUTION
            }
        elif structure_type == NarrativeStructureType.THREE_ACT:
            return {
                StructuralElementType.INCITING_INCIDENT,
                StructuralElementType.CRISIS,
                StructuralElementType.CLIMAX,
                StructuralElementType.RESOLUTION
            }
        else:
            return {
                StructuralElementType.INCITING_INCIDENT,
                StructuralElementType.CLIMAX,
                StructuralElementType.RESOLUTION
            }

    def _calculate_pacing_consistency(
        self,
        positions: List[float]
    ) -> float:
        """Calculate pacing consistency (0-1)"""
        if len(positions) < 2:
            return 1.0

        # Check if elements are evenly distributed
        gaps = [positions[i+1] - positions[i] for i in range(len(positions)-1)]
        avg_gap = sum(gaps) / len(gaps)

        # Calculate variance
        variance = sum((gap - avg_gap) ** 2 for gap in gaps) / len(gaps)

        # Lower variance = higher consistency
        return max(0.0, 1.0 - variance)


class StructureValidator:
    """
    Validate structural quality

    Features:
    - Issue detection
    - Weakness identification
    - Compliance checking
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def validate_structure(
        self,
        arc: NarrativeArc,
        chapter_count: int,
        tension_levels: List[float]
    ) -> List[StructuralIssue]:
        """
        Validate narrative structure

        Args:
            arc: Narrative arc to validate
            chapter_count: Total chapters
            tension_levels: Tension per chapter

        Returns:
            List of identified issues
        """
        issues = []

        # Check opening
        if not any(elem.element_type == StructuralElementType.EXPOSITION
                  for elem in arc.structural_elements[:3]):
            issues.append(StructuralIssue.WEAK_OPENING)

        # Check climax
        climax_elements = [elem for elem in arc.structural_elements
                         if elem.element_type == StructuralElementType.CLIMAX]

        if not climax_elements:
            issues.append(StructuralIssue.WEAK_CLIMAX)
        elif len(climax_elements) > 1:
            issues.append(StructuralIssue.STRUCTURAL_IMBALANCE)

        # Check pacing
        if tension_levels:
            avg_tension = sum(tension_levels) / len(tension_levels)
            if avg_tension < 0.4:
                issues.append(StructuralIssue.INSUFFICIENT_TENSION)

        # Check ending
        if not any(elem.element_type == StructuralElementType.RESOLUTION
                  for elem in arc.structural_elements[-3:]):
            issues.append(StructuralIssue.RUSHED_ENDING)

        return issues


class GenreStructureComparator:
    """
    Compare structure with genre standards

    Features:
    - Genre-specific analysis
    - Comparison metrics
    - Recommendations
    """

    def __init__(self, db: AsyncSession):
        self.db = db
        self.genre_standards = self._initialize_standards()

    def _initialize_standards(self) -> Dict[str, Dict[str, Any]]:
        """Initialize genre structure standards"""
        return {
            "fantasy": {
                "typical_structure": NarrativeStructureType.HEROS_JOURNEY,
                "typical_length": "80,000-120,000 words",
                "typical_pacing": "Moderate with epic climax",
                "required_elements": [
                    StructuralElementType.INCITING_INCIDENT,
                    StructuralElementType.RISING_ACTION,
                    StructuralElementType.CLIMAX,
                    StructuralElementType.RESOLUTION
                ]
            },
            "romance": {
                "typical_structure": NarrativeStructureType.THREE_ACT,
                "typical_length": "50,000-80,000 words",
                "typical_pacing": "Moderate to fast",
                "required_elements": [
                    StructuralElementType.INCITING_INCIDENT,
                    StructuralElementType.CRISIS,
                    StructuralElementType.CLIMAX,
                    StructuralElementType.RESOLUTION
                ]
            },
            "mystery": {
                "typical_structure": NarrativeStructureType.FREYTAGS_PYRAMID,
                "typical_length": "60,000-80,000 words",
                "typical_pacing": "Slow building to fast climax",
                "required_elements": [
                    StructuralElementType.EXPOSITION,
                    StructuralElementType.INCITING_INCIDENT,
                    StructuralElementType.RISING_ACTION,
                    StructuralElementType.CLIMAX,
                    StructuralElementType.DENOUEMENT
                ]
            }
        }

    async def compare_with_genre(
        self,
        novel_id: int,
        genre: str,
        arc: NarrativeArc,
        word_count: int
    ) -> StructureComparison:
        """
        Compare novel structure with genre standards

        Args:
            novel_id: Novel ID
            genre: Novel genre
            arc: Narrative arc
            word_count: Total word count

        Returns:
            Structure comparison
        """
        standard = self.genre_standards.get(genre, self.genre_standards["fantasy"])

        comparison = StructureComparison(
            comparison_id=f"comparison_{novel_id}",
            novel_id=novel_id,
            genre=genre,
            reference_structure=standard["typical_structure"],
            typical_length=standard["typical_length"],
            typical_pacing=standard["typical_pacing"]
        )

        # Calculate structure match
        if arc.structure_type == standard["typical_structure"]:
            comparison.structure_match = 1.0
        else:
            comparison.structure_match = 0.5

        # Check required elements
        required = set(standard["required_elements"])
        present = {elem.element_type for elem in arc.structural_elements}

        missing = required - present
        comparison.recommendations = [
            f"Consider adding: {m.value}" for m in missing
        ]

        # Calculate compliance
        comparison.genre_compliance = 1.0 - (len(missing) / len(required))

        return comparison


class NarrativeStructureAnalyzer:
    """
    Main narrative structure analyzer

    Features:
    - Structure detection
    - Quality analysis
    - Genre comparison
    - Improvement suggestions
    """

    def __init__(self, db: AsyncSession):
        self.db = db
        self.detector = StructureDetector(db)
        self.analyzer = StructureAnalyzer(db)
        self.validator = StructureValidator(db)
        self.comparator = GenreStructureComparator(db)

    async def analyze_structure(
        self,
        novel_id: int,
        chapters: List[Dict[str, Any]],
        genre: str
    ) -> StructureReport:
        """
        Analyze complete narrative structure

        Args:
            novel_id: Novel ID
            chapters: List of chapters
            genre: Novel genre

        Returns:
            Complete structure report
        """
        report = StructureReport(
            report_id=f"report_{novel_id}",
            novel_id=novel_id
        )

        # Detect structure type
        chapter_summaries = [c.get("summary", "") for c in chapters]
        structure_type, confidence = await self.detector.detect_structure_type(
            len(chapters), chapter_summaries
        )

        # Identify structural elements
        elements = await self.detector.identify_structural_elements(chapters)

        # Analyze narrative arc
        arc = await self.analyzer.analyze_narrative_arc(structure_type, elements)
        report.narrative_arc = arc

        # Collect tension levels
        tension_levels = [c.get("tension", 0.5) for c in chapters]
        report.tension_arc = [
            (idx + 1, level) for idx, level in enumerate(tension_levels)
        ]
        report.pacing_profile = tension_levels

        # Validate structure
        issues = await self.validator.validate_structure(
            arc, len(chapters), tension_levels
        )
        report.structural_issues = issues
        report.critical_issues = [issue for issue in issues
                                if issue in [StructuralIssue.WEAK_CLIMAX,
                                           StructuralIssue.RUSHED_ENDING]]

        # Compare with genre
        word_count = sum(c.get("word_count", 0) for c in chapters)
        comparison = await self.comparator.compare_with_genre(
            novel_id, genre, arc, word_count
        )
        report.genre_comparison = comparison

        # Calculate overall quality
        report.overall_structure_quality = (
            arc.structural_integrity * 0.4 +
            arc.pacing_consistency * 0.3 +
            comparison.genre_compliance * 0.3
        )

        return report

    async def generate_suggestions(
        self,
        report: StructureReport
    ) -> List[StructuralSuggestion]:
        """Generate structural improvement suggestions"""
        suggestions = []

        for issue in report.structural_issues:
            if issue == StructuralIssue.WEAK_CLIMAX:
                suggestions.append(StructuralSuggestion(
                    suggestion_id=f"suggest_climax_{report.novel_id}",
                    novel_id=report.novel_id,
                    issue_type=issue,
                    description="Strengthen the climax",
                    priority="critical",
                    suggested_change="Build more tension and stakes before climax",
                    expected_impact="More satisfying and memorable conclusion"
                ))

            elif issue == StructuralIssue.WEAK_OPENING:
                suggestions.append(StructuralSuggestion(
                    suggestion_id=f"suggest_opening_{report.novel_id}",
                    novel_id=report.novel_id,
                    issue_type=issue,
                    description="Improve the opening",
                    priority="high",
                    suggested_change="Add stronger hook and clearer inciting incident",
                    expected_impact="Better reader engagement from the start"
                ))

            elif issue == StructuralIssue.RUSHED_ENDING:
                suggestions.append(StructuralSuggestion(
                    suggestion_id=f"suggest_ending_{report.novel_id}",
                    novel_id=report.novel_id,
                    issue_type=issue,
                    description="Expand the ending",
                    priority="high",
                    suggested_change="Add denouement and more complete resolution",
                    expected_impact="More satisfying conclusion"
                ))

        return suggestions

    async def identify_act_structure(
        self,
        chapters: List[Dict[str, Any]],
        structure_type: NarrativeStructureType
    ) -> Dict[str, Tuple[int, int]]:
        """Identify act boundaries"""
        total_chapters = len(chapters)

        if structure_type == NarrativeStructureType.THREE_ACT:
            act1_end = int(total_chapters * 0.25)
            act2_end = int(total_chapters * 0.75)

            return {
                "Act 1": (1, act1_end),
                "Act 2": (act1_end + 1, act2_end),
                "Act 3": (act2_end + 1, total_chapters)
            }

        elif structure_type == NarrativeStructureType.FREYTAGS_PYRAMID:
            exposition_end = int(total_chapters * 0.15)
            rising_end = int(total_chapters * 0.75)
            falling_end = int(total_chapters * 0.90)

            return {
                "Exposition": (1, exposition_end),
                "Rising Action": (exposition_end + 1, rising_end),
                "Climax": (rising_end + 1, rising_end + 1),
                "Falling Action": (rising_end + 2, falling_end),
                "Resolution": (falling_end + 1, total_chapters)
            }

        else:
            return {"Complete": (1, total_chapters)}
