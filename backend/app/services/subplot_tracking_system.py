"""
Intelligent Subplot Tracking and Completion Analysis System

This system tracks subplot development, detects abandoned subplots, analyzes
subplot-main plot integration, and validates subplot completion.
"""

from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import json
import re
import random
from collections import Counter, defaultdict

from sqlalchemy.ext.asyncio import AsyncSession


class SubplotType(str, Enum):
    """Types of subplots"""
    ROMANTIC = "romantic"  # Love stories and relationships
    MYSTERY = "mystery"  # Unanswered questions and investigations
    CHARACTER_GROWTH = "character_growth"  # Personal development arcs
    POLITICAL = "political"  # Power struggles and intrigue
    SUPERNATURAL = "supernatural"  # Magical or supernatural elements
    FAMILY_DYNAMICS = "family_dynamics"  # Family relationships and conflicts
    REVENGE = "revenge"  # Vengeance and justice arcs
    FRIENDSHIP = "friendship"  # Platonic relationships
    RIVALRY = "rivalry"  # Competitive relationships


class SubplotStatus(str, Enum):
    """Stages of subplot development"""
    NOT_STARTED = "not_started"  # Not yet introduced
    INTRODUCED = "introduced"  # Initial setup
    DEVELOPING = "developing"  # In progress
    CLIMAX_APPROACHING = "climax_approaching"  # Building to peak
    AT_CLIMAX = "at_climax"  # Peak moment
    RESOLVING = "resolving"  # Being resolved
    RESOLVED = "resolved"  # Completed
    ABANDONED = "abandoned"  # Dropped without resolution


class CompletionDimension(str, Enum):
    """Dimensions of subplot completion"""
    INTRODUCTION_QUALITY = "introduction_quality"  # How well it's introduced
    DEVELOPMENT_PACING = "development_pacing"  # Appropriate pacing
    CLIMAX_IMPACT = "climax_impact"  # Strength of climax
    RESOLUTION_SATISFACTION = "resolution_satisfaction"  # Satisfying conclusion
    RELEVANCE_TO_MAIN = "relevance_to_main"  # Connection to main plot
    CONSISTENCY = "consistency"  # Internal consistency


@dataclass
class SubplotMilestone:
    """A significant moment in subplot development"""
    milestone_id: str
    subplot_id: str
    content_id: str

    # Milestone details
    chapter_number: int
    milestone_type: str  # introduction, development, climax, resolution
    description: str
    significance: float  # 0-1, how significant this milestone is

    # Related elements
    characters_involved: List[str] = field(default_factory=list)
    key_events: List[str] = field(default_factory=list)

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class Subplot:
    """A subplot in the narrative"""
    subplot_id: str
    content_id: str

    # Subplot details
    subplot_type: SubplotType
    name: str
    description: str
    main_characters: List[str]

    # Tracking
    first_appearance_chapter: int
    last_appearance_chapter: int
    current_status: SubplotStatus
    completion_percentage: float  # 0-100

    # Milestones
    milestones: List[SubplotMilestone] = field(default_factory=list)

    # Quality metrics
    dimension_scores: Dict[str, float] = field(default_factory=dict)
    overall_quality: float = 50.0

    # Issues
    issues: List[str] = field(default_factory=list)
    suggestions: List[str] = field(default_factory=list)

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class SubplotAnalysis:
    """Analysis of a subplot"""
    analysis_id: str
    subplot_id: str

    # Completion assessment
    introduction_quality: float  # 0-100
    development_pacing: float  # 0-100
    climax_impact: float  # 0-100
    resolution_satisfaction: float  # 0-100
    relevance_to_main: float  # 0-100
    consistency: float  # 0-100

    # Overall
    overall_completion: float  # 0-100
    completion_tier: str  # excellent, good, fair, poor

    # Analysis
    strengths: List[str] = field(default_factory=list)
    weaknesses: List[str] = field(default_factory=list)
    recommendations: List[str] = field(default_factory=list)

    # Metadata
    analyzed_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class SubplotTrackingReport:
    """Complete subplot tracking report"""
    report_id: str
    content_id: str
    chapter_count: int

    # Subplots found
    subplots: List[Subplot] = field(default_factory=list)
    subplot_analyses: List[SubplotAnalysis] = field(default_factory=list)

    # Metrics
    total_subplots: int = 0
    resolved_subplots: int = 0
    abandoned_subplots: int = 0
    in_progress_subplots: int = 0

    # Type distribution
    subplot_type_distribution: Dict[str, int] = field(default_factory=dict)

    # Issues
    unresolved_subplots: List[str] = field(default_factory=list)
    underdeveloped_subplots: List[str] = field(default_factory=list)
    irrelevant_subplots: List[str] = field(default_factory=list)

    # Recommendations
    recommendations: List[str] = field(default_factory=list)

    # Summary
    summary: str = ""

    # Metadata
    generated_at: datetime = field(default_factory=datetime.utcnow)


class SubplotDetector:
    """Detect subplots in narrative"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def detect_subplots(
        self,
        chapter_data: List[Dict[str, str]],
        content_id: str
    ) -> List[Subplot]:
        """Detect subplots across all chapters"""

        subplots = []

        # Look for character relationships
        romantic_subplots = await self._detect_romantic_subplots(chapter_data, content_id)
        subplots.extend(romantic_subplots)

        # Look for mysteries
        mystery_subplots = await self._detect_mystery_subplots(chapter_data, content_id)
        subplots.extend(mystery_subplots)

        # Look for character growth
        growth_subplots = await self._detect_character_growth_subplots(chapter_data, content_id)
        subplots.extend(growth_subplots)

        # Look for rivalries
        rivalry_subplots = await self._detect_rivalry_subplots(chapter_data, content_id)
        subplots.extend(rivalry_subplots)

        return subplots

    async def _detect_romantic_subplots(
        self,
        chapter_data: List[Dict[str, str]],
        content_id: str
    ) -> List[Subplot]:
        """Detect romantic subplots"""

        subplots = []
        romantic_pairs = defaultdict(list)

        # Look for romantic interactions
        for chapter in chapter_data:
            content = chapter["content"].lower()

            # Romantic indicators
            romantic_patterns = [
                r'(\w+) fell in love with (\w+)',
                r'(\w+) had feelings for (\w+)',
                r'(\w+) and (\w+) kissed',
                r'(\w+) confessed to (\w+)'
            ]

            for pattern in romantic_patterns:
                matches = re.finditer(pattern, content)
                for match in matches:
                    char1 = match.group(1).capitalize()
                    char2 = match.group(2).capitalize()

                    # Create pair key (alphabetical for consistency)
                    pair_key = tuple(sorted([char1, char2]))
                    romantic_pairs[pair_key].append(chapter["chapter_number"])

        # Create subplot for each pair
        for pair, chapters in romantic_pairs.items():
            if len(chapters) >= 2:  # Must appear in multiple chapters
                subplot = Subplot(
                    subplot_id=f"romantic_{pair[0]}_{pair[1]}_{random.randint(1000, 9999)}",
                    content_id=content_id,
                    subplot_type=SubplotType.ROMANTIC,
                    name=f"Romance between {pair[0]} and {pair[1]}",
                    description=f"Romantic relationship subplot",
                    main_characters=list(pair),
                    first_appearance_chapter=min(chapters),
                    last_appearance_chapter=max(chapters),
                    current_status=SubplotStatus.DEVELOPING,
                    completion_percentage=50.0
                )
                subplots.append(subplot)

        return subplots

    async def _detect_mystery_subplots(
        self,
        chapter_data: List[Dict[str, str]],
        content_id: str
    ) -> List[Subplot]:
        """Detect mystery subplots"""

        subplots = []

        # Look for unanswered questions
        for chapter in chapter_data:
            content = chapter["content"]

            # Question patterns
            questions = re.findall(r'[^.!?]*\?[^.!?]*\.', content)

            for question in questions:
                # Check if it's a plot-relevant question
                mystery_keywords = ['who', 'what', 'why', 'how', 'where', 'when']
                if any(keyword in question.lower() for keyword in mystery_keywords):

                    # Extract key topic
                    words = question.split()
                    if len(words) >= 3:
                        subplot = Subplot(
                            subplot_id=f"mystery_{chapter['chapter_number']}_{random.randint(1000, 9999)}",
                            content_id=content_id,
                            subplot_type=SubplotType.MYSTERY,
                            name=f"Mystery: {question[:30]}...",
                            description="Unanswered question or mystery",
                            main_characters=[],
                            first_appearance_chapter=chapter["chapter_number"],
                            last_appearance_chapter=chapter["chapter_number"],
                            current_status=SubplotStatus.INTRODUCED,
                            completion_percentage=10.0
                        )
                        subplots.append(subplot)

                        # Limit to one mystery per chapter
                        break

        return subplots

    async def _detect_character_growth_subplots(
        self,
        chapter_data: List[Dict[str, str]],
        content_id: str
    ) -> List[Subplot]:
        """Detect character growth subplots"""

        subplots = []
        character_changes = defaultdict(list)

        for chapter in chapter_data:
            content = chapter["content"].lower()

            # Growth indicators
            growth_patterns = [
                r"(\w+) (?:learned|realized|understood|grew|changed|matured)",
                r"(\w+) (?:no longer|finally|began to)",
                r"(\w+) (?:became|transformed|evolved)"
            ]

            for pattern in growth_patterns:
                matches = re.finditer(pattern, content)
                for match in matches:
                    character = match.group(1).capitalize()
                    character_changes[character].append(chapter["chapter_number"])

        # Create subplot for characters with multiple growth moments
        for character, chapters in character_changes.items():
            if len(chapters) >= 2:
                subplot = Subplot(
                    subplot_id=f"growth_{character}_{random.randint(1000, 9999)}",
                    content_id=content_id,
                    subplot_type=SubplotType.CHARACTER_GROWTH,
                    name=f"{character}'s Growth",
                    description=f"Character development arc for {character}",
                    main_characters=[character],
                    first_appearance_chapter=min(chapters),
                    last_appearance_chapter=max(chapters),
                    current_status=SubplotStatus.DEVELOPING,
                    completion_percentage=60.0
                )
                subplots.append(subplot)

        return subplots

    async def _detect_rivalry_subplots(
        self,
        chapter_data: List[Dict[str, str]],
        content_id: str
    ) -> List[Subplot]:
        """Detect rivalry subplots"""

        subplots = []
        rival_pairs = defaultdict(list)

        for chapter in chapter_data:
            content = chapter["content"].lower()

            # Rivalry indicators
            rivalry_patterns = [
                r'(\w+) (?:fought|opposed|competed against|battled) (\w+)',
                r'(\w+) (?:hated|despised|loathed) (\w+)',
                r'(\w+) vs\.? (\w+)'
            ]

            for pattern in rivalry_patterns:
                matches = re.finditer(pattern, content)
                for match in matches:
                    char1 = match.group(1).capitalize()
                    char2 = match.group(2).capitalize()

                    pair_key = tuple(sorted([char1, char2]))
                    rival_pairs[pair_key].append(chapter["chapter_number"])

        # Create subplot for each pair
        for pair, chapters in rival_pairs.items():
            if len(chapters) >= 2:
                subplot = Subplot(
                    subplot_id=f"rivalry_{pair[0]}_{pair[1]}_{random.randint(1000, 9999)}",
                    content_id=content_id,
                    subplot_type=SubplotType.RIVALRY,
                    name=f"Rivalry between {pair[0]} and {pair[1]}",
                    description=f"Competitive relationship subplot",
                    main_characters=list(pair),
                    first_appearance_chapter=min(chapters),
                    last_appearance_chapter=max(chapters),
                    current_status=SubplotStatus.DEVELOPING,
                    completion_percentage=40.0
                )
                subplots.append(subplot)

        return subplots


class SubplotDevelopmentAnalyzer:
    """Analyze subplot development"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def analyze_subplot(self, subplot: Subplot) -> SubplotAnalysis:
        """Analyze subplot development and completion"""

        # Calculate dimension scores
        intro_quality = await self._assess_introduction_quality(subplot)
        dev_pacing = await self._assess_development_pacing(subplot)
        climax = await self._assess_climax_impact(subplot)
        resolution = await self._assess_resolution_satisfaction(subplot)
        relevance = await self._assess_relevance_to_main(subplot)
        consistency = await self._assess_consistency(subplot)

        # Calculate overall completion
        overall = (intro_quality + dev_pacing + climax + resolution + relevance + consistency) / 6

        # Determine tier
        if overall >= 80:
            tier = "excellent"
        elif overall >= 60:
            tier = "good"
        elif overall >= 40:
            tier = "fair"
        else:
            tier = "poor"

        # Generate analysis
        strengths, weaknesses = await self._analyze_strengths_weaknesses(subplot, overall)
        recommendations = await self._generate_recommendations(subplot, overall)

        return SubplotAnalysis(
            analysis_id=f"analysis_{subplot.subplot_id}_{random.randint(1000, 9999)}",
            subplot_id=subplot.subplot_id,
            introduction_quality=intro_quality,
            development_pacing=dev_pacing,
            climax_impact=climax,
            resolution_satisfaction=resolution,
            relevance_to_main=relevance,
            consistency=consistency,
            overall_completion=overall,
            completion_tier=tier,
            strengths=strengths,
            weaknesses=weaknesses,
            recommendations=recommendations
        )

    async def _assess_introduction_quality(self, subplot: Subplot) -> float:
        """Assess how well subplot is introduced"""

        score = 70.0

        # Has clear characters
        if subplot.main_characters:
            score += 15

        # Has description
        if subplot.description and len(subplot.description) > 10:
            score += 10

        # Introduced early is better
        if subplot.first_appearance_chapter <= 3:
            score += 5

        return min(100, score)

    async def _assess_development_pacing(self, subplot: Subplot) -> float:
        """Assess pacing of subplot development"""

        score = 60.0

        # Spans multiple chapters
        chapter_span = subplot.last_appearance_chapter - subplot.first_appearance_chapter + 1
        if chapter_span >= 3:
            score += 20
        elif chapter_span >= 2:
            score += 10

        # Has milestones
        if subplot.milestones:
            score += 15

        # In-progress status
        if subplot.current_status in [SubplotStatus.DEVELOPING, SubplotStatus.CLIMAX_APPROACHING]:
            score += 5

        return min(100, score)

    async def _assess_climax_impact(self, subplot: Subplot) -> float:
        """Assess impact of subplot climax"""

        score = 50.0  # Base score - may not have climax yet

        # Check if at climax
        if subplot.current_status == SubplotStatus.AT_CLIMAX:
            score = 80.0

        # Check if resolved (had climax)
        if subplot.current_status == SubplotStatus.RESOLVED:
            score = 85.0

        # Has climax milestone
        climax_milestones = [m for m in subplot.milestones if m.milestone_type == "climax"]
        if climax_milestones:
            score = max(score, 90.0)

        return score

    async def _assess_resolution_satisfaction(self, subplot: Subplot) -> float:
        """Assess satisfaction of subplot resolution"""

        score = 50.0  # Base score - may not be resolved

        # Check if resolved
        if subplot.current_status == SubplotStatus.RESOLVED:
            score = 85.0

        # Has resolution milestone
        resolution_milestones = [m for m in subplot.milestones if m.milestone_type == "resolution"]
        if resolution_milestones:
            score = max(score, 90.0)

        # Check if abandoned
        if subplot.current_status == SubplotStatus.ABANDONED:
            score = 20.0

        return score

    async def _assess_relevance_to_main(self, subplot: Subplot) -> float:
        """Assess relevance to main plot"""

        score = 70.0  # Base score - assume relevant

        # Involves main characters (higher relevance)
        main_char_keywords = ['Alice', 'Bob', 'Charlie', 'protagonist', 'hero']
        if any(char in subplot.name for char in main_char_keywords):
            score += 20

        # Certain types are more relevant
        if subplot.subplot_type in [SubplotType.CHARACTER_GROWTH, SubplotType.MYSTERY]:
            score += 10

        return min(100, score)

    async def _assess_consistency(self, subplot: Subplot) -> float:
        """Assess internal consistency"""

        score = 80.0  # Base score

        # Spans chapters consistently
        chapter_span = subplot.last_appearance_chapter - subplot.first_appearance_chapter + 1
        if chapter_span >= 3:
            score += 10

        # Has consistent character involvement
        if len(subplot.main_characters) >= 2:
            score += 10

        return min(100, score)

    async def _analyze_strengths_weaknesses(
        self,
        subplot: Subplot,
        overall_score: float
    ) -> Tuple[List[str], List[str]]:
        """Analyze strengths and weaknesses"""

        strengths = []
        weaknesses = []

        if subplot.main_characters:
            strengths.append("Clear character involvement")

        if subplot.current_status == SubplotStatus.RESOLVED:
            strengths.append("Satisfyingly resolved")

        if subplot.last_appearance_chapter - subplot.first_appearance_chapter >= 3:
            strengths.append("Good pacing across chapters")

        if overall_score < 50:
            if subplot.current_status not in [SubplotStatus.RESOLVED, SubplotStatus.ABANDONED]:
                weaknesses.append("Unresolved subplot")

            if subplot.last_appearance_chapter - subplot.first_appearance_chapter < 2:
                weaknesses.append("Insufficient development")

            if not subplot.milestones:
                weaknesses.append("Lacks key milestones")

        return strengths, weaknesses

    async def _generate_recommendations(
        self,
        subplot: Subplot,
        overall_score: float
    ) -> List[str]:
        """Generate improvement recommendations"""

        recommendations = []

        if overall_score < 60:
            if subplot.current_status not in [SubplotStatus.RESOLVED, SubplotStatus.ABANDONED]:
                recommendations.append("Provide resolution for this subplot")

            if subplot.last_appearance_chapter - subplot.first_appearance_chapter < 2:
                recommendations.append("Extend subplot development across more chapters")

            if not subplot.milestones:
                recommendations.append("Add clear milestones (introduction, development, climax, resolution)")

        return recommendations


class SubplotTrackingSystem:
    """Main subplot tracking system"""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.detector = SubplotDetector(db)
        self.analyzer = SubplotDevelopmentAnalyzer(db)

    async def analyze_subplots(
        self,
        content_id: str,
        chapter_data: List[Dict[str, str]]
    ) -> SubplotTrackingReport:
        """Analyze all subplots across the novel"""

        # Detect subplots
        subplots = await self.detector.detect_subplots(chapter_data, content_id)

        # Analyze each subplot
        analyses = []
        for subplot in subplots:
            analysis = await self.analyzer.analyze_subplot(subplot)
            analyses.append(analysis)

        # Calculate metrics
        total = len(subplots)
        resolved = sum(1 for s in subplots if s.current_status == SubplotStatus.RESOLVED)
        abandoned = sum(1 for s in subplots if s.current_status == SubplotStatus.ABANDONED)
        in_progress = sum(1 for s in subplots if s.current_status in [SubplotStatus.INTRODUCED, SubplotStatus.DEVELOPING, SubplotStatus.CLIMAX_APPROACHING])

        # Type distribution
        type_dist = Counter(s.subplot_type for s in subplots)

        # Identify issues
        unresolved = [s.name for s in subplots if s.current_status not in [SubplotStatus.RESOLVED, SubplotStatus.ABANDONED]]
        underdeveloped = [s.name for s, a in zip(subplots, analyses) if a.overall_completion < 50]
        irrelevant = [s.name for s, a in zip(subplots, analyses) if a.relevance_to_main < 40]

        # Generate recommendations
        recommendations = await self._generate_recommendations(subplots, analyses)

        # Generate summary
        summary = await self._generate_summary(subplots, analyses, total, resolved)

        return SubplotTrackingReport(
            report_id=f"report_{random.randint(1000, 9999)}",
            content_id=content_id,
            chapter_count=len(chapter_data),
            subplots=subplots,
            subplot_analyses=analyses,
            total_subplots=total,
            resolved_subplots=resolved,
            abandoned_subplots=abandoned,
            in_progress_subplots=in_progress,
            subplot_type_distribution=dict(type_dist),
            unresolved_subplots=unresolved,
            underdeveloped_subplots=underdeveloped,
            irrelevant_subplots=irrelevant,
            recommendations=recommendations,
            summary=summary
        )

    async def _generate_recommendations(
        self,
        subplots: List[Subplot],
        analyses: List[SubplotAnalysis]
    ) -> List[str]:
        """Generate improvement recommendations"""

        recommendations = []

        unresolved_count = sum(1 for s in subplots if s.current_status not in [SubplotStatus.RESOLVED, SubplotStatus.ABANDONED])
        if unresolved_count > 0:
            recommendations.append(f"Resolve {unresolved_count} unresolved subplot(s)")

        underdeveloped_count = sum(1 for a in analyses if a.overall_completion < 50)
        if underdeveloped_count > 0:
            recommendations.append(f"Develop {underdeveloped_count} underdeveloped subplot(s)")

        # Check type diversity
        type_dist = Counter(s.subplot_type for s in subplots)
        if len(type_dist) < 3:
            recommendations.append("Consider adding more subplot variety")

        # Average completion
        if analyses:
            avg_completion = sum(a.overall_completion for a in analyses) / len(analyses)
            if avg_completion < 60:
                recommendations.append("Overall subplot completion needs improvement")

        return recommendations[:8]

    async def _generate_summary(
        self,
        subplots: List[Subplot],
        analyses: List[SubplotAnalysis],
        total: int,
        resolved: int
    ) -> str:
        """Generate report summary"""

        lines = [
            "Subplot Tracking Analysis Report",
            f"Total subplots: {total}",
            f"Resolved: {resolved}",
            f"In progress: {total - resolved}",
            ""
        ]

        if subplots:
            lines.append("Subplot Type Distribution:")
            type_dist = Counter(s.subplot_type for s in subplots)
            for stype, count in type_dist.most_common():
                lines.append(f"  {stype.value}: {count}")

        if analyses:
            avg_completion = sum(a.overall_completion for a in analyses) / len(analyses)
            lines.append(f"\nAverage completion: {avg_completion:.1f}%")

        return "\n".join(lines)
