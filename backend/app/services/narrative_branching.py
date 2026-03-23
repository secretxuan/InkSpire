"""
Intelligent Narrative Branching and Alternative Storyline Management System

This system provides advanced tools for authors to explore different plot
possibilities, manage multiple storyline branches, and compare alternatives.
"""

from typing import Dict, List, Optional, Any, Tuple, Set
from dataclasses import dataclass, field
from datetime import datetime, date, timedelta
from enum import Enum
import json
import re
import random
import math
from collections import Counter, defaultdict
from decimal import Decimal

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, func, desc


class BranchType(str, Enum):
    """Types of narrative branches"""
    ALTERNATIVE_PLOT = "alternative_plot"  # Different plot direction
    CHARACTER_FATE = "character_fate"  # Different character outcome
    WHAT_IF = "what_if"  # Hypothetical scenario
    ENDING_VARIANT = "ending_variant"  # Alternative ending
    BACKSTORY_EXPLORATION = "backstory_exploration"  # Explore different backgrounds
    TIMELINE_DIVERGENCE = "timeline_divergence"  # Point of divergence
    PERSPECTIVE_SHIFT = "perspective_shift"  # Different POV
    GENRE_TWIST = "genre_twist"  # Different genre take


class BranchStatus(str, Enum):
    """Status of branches"""
    DRAFT = "draft"  # Initial exploration
    ACTIVE = "active"  # Currently being developed
    PAUSED = "paused"  # On hold
    MERGED = "merged"  # Merged into main
    ABANDONED = "abandoned"  # Discarded
    COMPLETED = "completed"  # Finished as standalone


class ComparisonMetric(str, Enum):
    """Metrics for comparing branches"""
    WORD_COUNT = "word_count"  # Length comparison
    PACING = "pacing"  # Story pacing
    EMOTIONAL_INTENSITY = "emotional_intensity"  # Emotional impact
    CHARACTER_DEVELOPMENT = "character_development"  # Character arcs
    PLOT_COMPLEXITY = "plot_complexity"  # Story complexity
    READABILITY = "readability"  # Reading ease
    DIALOGUE_RATIO = "dialogue_ratio"  # Dialogue proportion


@dataclass
class StoryBranch:
    """A narrative branch"""
    branch_id: str
    novel_id: int
    name: str
    description: str
    branch_type: BranchType
    parent_branch_id: Optional[str] = None  # None if branching from main

    # Branching point
    divergence_chapter: int = 0  # Where branch splits
    divergence_point: str = ""  # Description of divergence point

    # Content
    content_summary: str = ""
    key_changes: List[str] = field(default_factory=list)  # List of key changes

    # Status
    status: BranchStatus = BranchStatus.DRAFT
    is_main_branch: bool = False

    # Metrics
    word_count: int = 0
    chapter_count: int = 0
    completion_percentage: float = 0.0  # 0-100

    # Quality
    quality_score: float = 0.0  # 0-1
    reader_interest_score: float = 0.0  # 0-1

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)
    created_by: int = 0  # Author ID


@dataclass
class BranchComparison:
    """Comparison between two branches"""
    comparison_id: str
    branch_a_id: str
    branch_b_id: str

    # Metrics
    metrics: Dict[ComparisonMetric, Tuple[float, float]] = field(default_factory=dict)
    # metric -> (score_a, score_b)

    # Analysis
    similarities: List[str] = field(default_factory=list)
    differences: List[str] = field(default_factory=list)

    # Recommendation
    preferred_branch: Optional[str] = None
    reasoning: str = ""

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class BranchMerge:
    """Merge operation between branches"""
    merge_id: str
    target_branch_id: str
    source_branch_id: str

    # Merge strategy
    merge_strategy: str = "selective"  # "full", "selective", "hybrid"

    # Changes to merge
    selected_chapters: List[int] = field(default_factory=list)
    selected_elements: List[str] = field(default_factory=list)

    # Conflict resolution
    conflicts: List[Dict[str, Any]] = field(default_factory=list)
    resolutions: Dict[str, str] = field(default_factory=dict)

    # Status
    is_completed: bool = False
    completion_percentage: float = 0.0

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)
    completed_at: Optional[datetime] = None


@dataclass
class NarrativeNode:
    """A node in the narrative tree"""
    node_id: str
    branch_id: str
    chapter_number: int

    # Content
    title: str
    summary: str
    content: str = ""

    # Connections
    parent_node_id: Optional[str] = None
    child_node_ids: List[str] = field(default_factory=list)

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class BranchVisualization:
    """Visualization data for branch tree"""
    visualization_id: str
    novel_id: int

    # Tree structure
    nodes: List[Dict[str, Any]] = field(default_factory=list)
    edges: List[Dict[str, Any]] = field(default_factory=list)

    # Layout
    layout_type: str = "horizontal"  # "horizontal", "vertical", "radial"

    # Styling
    color_scheme: str = "default"

    # Metadata
    generated_at: datetime = field(default_factory=datetime.utcnow)


class BranchCreator:
    """
    Create narrative branches

    Features:
    - Branch creation
    - Divergence point selection
    - Initial content generation
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_branch(
        self,
        novel_id: int,
        name: str,
        description: str,
        branch_type: BranchType,
        divergence_chapter: int,
        divergence_point: str,
        parent_branch_id: Optional[str] = None,
        author_id: int = 0
    ) -> StoryBranch:
        """Create new narrative branch"""
        branch = StoryBranch(
            branch_id=f"branch_{random.randint(1000, 9999)}",
            novel_id=novel_id,
            name=name,
            description=description,
            branch_type=branch_type,
            parent_branch_id=parent_branch_id,
            divergence_chapter=divergence_chapter,
            divergence_point=divergence_point,
            status=BranchStatus.DRAFT,
            created_by=author_id
        )

        return branch

    async def generate_branch_outline(
        self,
        branch: StoryBranch,
        main_outline: str,
        change_description: str
    ) -> str:
        """Generate outline for branch based on changes"""
        # Simple outline generation - in production would use LLM
        branch_outline = f"""
Branch: {branch.name}
Type: {branch.branch_type.value}
Divergence: Chapter {branch.divergence_chapter} - {branch.divergence_point}

Key Changes:
- {change_description}

This branch explores: {branch.description}

Story continues from divergence point with new direction...
        """.strip()

        return branch_outline


class BranchAnalyzer:
    """
    Analyze and compare branches

    Features:
    - Branch comparison
    - Quality assessment
    - Similarity detection
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def compare_branches(
        self,
        branch_a: StoryBranch,
        branch_b: StoryBranch,
        content_a: str,
        content_b: str
    ) -> BranchComparison:
        """Compare two branches"""
        comparison = BranchComparison(
            comparison_id=f"comp_{random.randint(1000, 9999)}",
            branch_a_id=branch_a.branch_id,
            branch_b_id=branch_b.branch_id
        )

        # Calculate metrics
        comparison.metrics = await self._calculate_metrics(content_a, content_b)

        # Analyze similarities and differences
        comparison.similarities = await self._find_similarities(branch_a, branch_b)
        comparison.differences = await self._find_differences(branch_a, branch_b)

        # Generate recommendation
        comparison.preferred_branch, comparison.reasoning = await self._recommend_branch(
            branch_a, branch_b, comparison.metrics
        )

        return comparison

    async def _calculate_metrics(
        self,
        content_a: str,
        content_b: str
    ) -> Dict[ComparisonMetric, Tuple[float, float]]:
        """Calculate comparison metrics"""
        metrics = {}

        # Word count
        words_a = len(content_a.split())
        words_b = len(content_b.split())
        metrics[ComparisonMetric.WORD_COUNT] = (words_a, words_b)

        # Dialogue ratio (simplified)
        dialogue_pattern = r'"[^"]*"'
        dialogue_a = len(re.findall(dialogue_pattern, content_a))
        dialogue_b = len(re.findall(dialogue_pattern, content_b))

        dialogue_ratio_a = dialogue_a / max(1, words_a) * 100
        dialogue_ratio_b = dialogue_b / max(1, words_b) * 100
        metrics[ComparisonMetric.DIALOGUE_RATIO] = (dialogue_ratio_a, dialogue_ratio_b)

        # Readability (simplified - average sentence length)
        sentences_a = len(re.split(r'[.!?]+', content_a))
        sentences_b = len(re.split(r'[.!?]+', content_b))

        avg_sentence_a = words_a / max(1, sentences_a)
        avg_sentence_b = words_b / max(1, sentences_b)

        # Lower is generally more readable
        readability_a = max(0, 100 - avg_sentence_a)
        readability_b = max(0, 100 - avg_sentence_b)
        metrics[ComparisonMetric.READABILITY] = (readability_a, readability_b)

        return metrics

    async def _find_similarities(
        self,
        branch_a: StoryBranch,
        branch_b: StoryBranch
    ) -> List[str]:
        """Find similarities between branches"""
        similarities = []

        # Check if same branch type
        if branch_a.branch_type == branch_b.branch_type:
            similarities.append(f"Both are {branch_a.branch_type.value} branches")

        # Check if diverged at same point
        if branch_a.divergence_chapter == branch_b.divergence_chapter:
            similarities.append(f"Diverge at same chapter: {branch_a.divergence_chapter}")

        # Check content similarity (simplified)
        if branch_a.content_summary and branch_b.content_summary:
            words_a = set(branch_a.content_summary.lower().split())
            words_b = set(branch_b.content_summary.lower().split())

            if words_a and words_b:
                overlap = len(words_a & words_b) / len(words_a | words_b)
                if overlap > 0.3:
                    similarities.append(f"Content overlap: {overlap:.1%}")

        return similarities

    async def _find_differences(
        self,
        branch_a: StoryBranch,
        branch_b: StoryBranch
    ) -> List[str]:
        """Find differences between branches"""
        differences = []

        # Different branch types
        if branch_a.branch_type != branch_b.branch_type:
            differences.append(f"Different types: {branch_a.branch_type.value} vs {branch_b.branch_type.value}")

        # Different divergence points
        if branch_a.divergence_chapter != branch_b.divergence_chapter:
            differences.append(f"Diverge at different chapters: {branch_a.divergence_chapter} vs {branch_b.divergence_chapter}")

        # Different status
        if branch_a.status != branch_b.status:
            differences.append(f"Different status: {branch_a.status.value} vs {branch_b.status.value}")

        # Length difference
        if branch_a.word_count and branch_b.word_count:
            diff_pct = abs(branch_a.word_count - branch_b.word_count) / max(branch_a.word_count, branch_b.word_count)
            if diff_pct > 0.2:
                differences.append(f"Length differs by {diff_pct:.1%}")

        return differences

    async def _recommend_branch(
        self,
        branch_a: StoryBranch,
        branch_b: StoryBranch,
        metrics: Dict[ComparisonMetric, Tuple[float, float]]
    ) -> Tuple[Optional[str], str]:
        """Recommend which branch to prefer"""
        # Score branches
        score_a = 0
        score_b = 0

        # Word count (moderate length preferred)
        wc_a, wc_b = metrics.get(ComparisonMetric.WORD_COUNT, (0, 0))
        if 50000 <= wc_a <= 100000:
            score_a += 1
        if 50000 <= wc_b <= 100000:
            score_b += 1

        # Readability (higher is better)
        rd_a, rd_b = metrics.get(ComparisonMetric.READABILITY, (0, 0))
        if rd_a > rd_b:
            score_a += 1
        elif rd_b > rd_a:
            score_b += 1

        # Quality score
        if branch_a.quality_score > branch_b.quality_score:
            score_a += 1
        elif branch_b.quality_score > branch_a.quality_score:
            score_b += 1

        # Completion
        if branch_a.completion_percentage > branch_b.completion_percentage:
            score_a += 1
        elif branch_b.completion_percentage > branch_a.completion_percentage:
            score_b += 1

        # Generate recommendation
        if score_a > score_b:
            return branch_a.branch_id, f"Branch A scores higher ({score_a} vs {score_b}) based on multiple factors"
        elif score_b > score_a:
            return branch_b.branch_id, f"Branch B scores higher ({score_b} vs {score_a}) based on multiple factors"
        else:
            return None, "Both branches are equally strong"

    async def analyze_branch_quality(
        self,
        branch: StoryBranch,
        content: str
    ) -> float:
        """Analyze branch quality (0-1)"""
        quality_score = 0.5  # Base score

        # Factor in completion
        if branch.completion_percentage > 80:
            quality_score += 0.1
        elif branch.completion_percentage > 50:
            quality_score += 0.05

        # Factor in content length
        if branch.word_count >= 50000:
            quality_score += 0.1
        elif branch.word_count >= 20000:
            quality_score += 0.05

        # Factor in chapter count
        if branch.chapter_count >= 10:
            quality_score += 0.1
        elif branch.chapter_count >= 5:
            quality_score += 0.05

        # Factor in content variety (dialogue, description)
        words = content.lower().split()
        if words:
            dialogue_ratio = len(re.findall(r'"[^"]*"', content)) / len(words)
            if 0.1 <= dialogue_ratio <= 0.3:  # 10-30% dialogue is good
                quality_score += 0.1

        return min(1.0, quality_score)


class BranchMerger:
    """
    Merge branches together

    Features:
    - Conflict detection
    - Selective merging
    - Hybrid creation
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def prepare_merge(
        self,
        target_branch: StoryBranch,
        source_branch: StoryBranch,
        strategy: str = "selective"
    ) -> BranchMerge:
        """Prepare merge operation"""
        merge = BranchMerge(
            merge_id=f"merge_{random.randint(1000, 9999)}",
            target_branch_id=target_branch.branch_id,
            source_branch_id=source_branch.branch_id,
            merge_strategy=strategy
        )

        # Detect potential conflicts
        merge.conflicts = await self._detect_conflicts(target_branch, source_branch)

        return merge

    async def _detect_conflicts(
        self,
        target: StoryBranch,
        source: StoryBranch
    ) -> List[Dict[str, Any]]:
        """Detect potential merge conflicts"""
        conflicts = []

        # Check if both have modified same chapters
        # Simplified: assume divergence_chapter onwards are modified
        if target.divergence_chapter == source.divergence_chapter:
            conflicts.append({
                "type": "chapter_overlap",
                "description": f"Both branches modify chapters from {target.divergence_chapter}",
                "severity": "high"
            })

        # Check for contradictory changes
        contradictory_keywords = {
            "kills": ["saves", "rescues", "heals"],
            "dies": ["lives", "survives", "returns"],
            "fails": ["succeeds", "wins", "triumphs"]
        }

        # This is simplified - would need full content analysis in production
        for change_target in target.key_changes:
            for change_source in source.key_changes:
                for keyword, opposites in contradictory_keywords.items():
                    if keyword in change_target.lower():
                        if any(opp in change_source.lower() for opp in opposites):
                            conflicts.append({
                                "type": "contradictory_changes",
                                "description": f"Contradictory changes: '{change_target}' vs '{change_source}'",
                                "severity": "medium"
                            })

        return conflicts

    async def execute_merge(
        self,
        merge: BranchMerge,
        selected_chapters: List[int],
        resolutions: Dict[str, str]
    ) -> None:
        """Execute the merge operation"""
        merge.selected_chapters = selected_chapters
        merge.resolutions = resolutions
        merge.is_completed = True
        merge.completed_at = datetime.utcnow()
        merge.completion_percentage = 100.0


class BranchVisualizer:
    """
    Visualize branch tree structure

    Features:
    - Tree generation
    - Layout calculation
    - Interactive visualization
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def generate_visualization(
        self,
        novel_id: int,
        branches: List[StoryBranch]
    ) -> BranchVisualization:
        """Generate visualization data"""
        viz = BranchVisualization(
            visualization_id=f"viz_{random.randint(1000, 9999)}",
            novel_id=novel_id
        )

        # Build tree structure
        viz.nodes, viz.edges = await self._build_tree(branches)

        return viz

    async def _build_tree(
        self,
        branches: List[StoryBranch]
    ) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
        """Build tree nodes and edges"""
        nodes = []
        edges = []

        # Create node for main branch (if exists)
        main_branch = next((b for b in branches if b.is_main_branch), None)

        branch_map = {b.branch_id: b for b in branches}

        for branch in branches:
            # Create node
            node = {
                "id": branch.branch_id,
                "label": branch.name,
                "type": "main" if branch.is_main_branch else "branch",
                "status": branch.status.value,
                "word_count": branch.word_count,
                "completion": branch.completion_percentage,
                "data": {
                    "branch_type": branch.branch_type.value,
                    "divergence_chapter": branch.divergence_chapter,
                    "description": branch.description
                }
            }
            nodes.append(node)

            # Create edge to parent
            if branch.parent_branch_id and branch.parent_branch_id in branch_map:
                edge = {
                    "from": branch.parent_branch_id,
                    "to": branch.branch_id,
                    "label": f"Ch. {branch.divergence_chapter}",
                    "type": "divergence"
                }
                edges.append(edge)

        return nodes, edges

    async def calculate_layout(
        self,
        visualization: BranchVisualization
    ) -> Dict[str, Any]:
        """Calculate node positions for layout"""
        # Simple layout - would use proper graph algorithms in production
        positions = {}

        nodes = visualization.nodes
        for i, node in enumerate(nodes):
            if node["type"] == "main":
                positions[node["id"]] = {"x": 0, "y": 0}
            else:
                # Arrange branches in a circle around main
                angle = (2 * math.pi * i) / max(1, len(nodes) - 1)
                radius = 200
                positions[node["id"]] = {
                    "x": radius * math.cos(angle),
                    "y": radius * math.sin(angle)
                }

        return positions


class NarrativeBranchManager:
    """
    Main narrative branch management system

    Features:
    - Branch creation
    - Branch comparison
    - Branch merging
    - Visualization
    """

    def __init__(self, db: AsyncSession):
        self.db = db
        self.creator = BranchCreator(db)
        self.analyzer = BranchAnalyzer(db)
        self.merger = BranchMerger(db)
        self.visualizer = BranchVisualizer(db)

    async def create_narrative_branch(
        self,
        novel_id: int,
        name: str,
        description: str,
        branch_type: BranchType,
        divergence_chapter: int,
        divergence_point: str,
        parent_branch_id: Optional[str] = None,
        author_id: int = 0
    ) -> StoryBranch:
        """Create new narrative branch"""
        return await self.creator.create_branch(
            novel_id=novel_id,
            name=name,
            description=description,
            branch_type=branch_type,
            divergence_chapter=divergence_chapter,
            divergence_point=divergence_point,
            parent_branch_id=parent_branch_id,
            author_id=author_id
        )

    async def generate_branch_outline(
        self,
        branch: StoryBranch,
        main_outline: str,
        change_description: str
    ) -> str:
        """Generate outline for branch"""
        return await self.creator.generate_branch_outline(
            branch=branch,
            main_outline=main_outline,
            change_description=change_description
        )

    async def compare_branches(
        self,
        branch_a: StoryBranch,
        branch_b: StoryBranch,
        content_a: str,
        content_b: str
    ) -> BranchComparison:
        """Compare two branches"""
        return await self.analyzer.compare_branches(
            branch_a=branch_a,
            branch_b=branch_b,
            content_a=content_a,
            content_b=content_b
        )

    async def analyze_branch_quality(
        self,
        branch: StoryBranch,
        content: str
    ) -> float:
        """Analyze branch quality"""
        return await self.analyzer.analyze_branch_quality(
            branch=branch,
            content=content
        )

    async def prepare_branch_merge(
        self,
        target_branch: StoryBranch,
        source_branch: StoryBranch,
        strategy: str = "selective"
    ) -> BranchMerge:
        """Prepare merge operation"""
        return await self.merger.prepare_merge(
            target_branch=target_branch,
            source_branch=source_branch,
            strategy=strategy
        )

    async def execute_branch_merge(
        self,
        merge: BranchMerge,
        selected_chapters: List[int],
        resolutions: Dict[str, str]
    ) -> None:
        """Execute merge operation"""
        await self.merger.execute_merge(
            merge=merge,
            selected_chapters=selected_chapters,
            resolutions=resolutions
        )

    async def generate_branch_visualization(
        self,
        novel_id: int,
        branches: List[StoryBranch]
    ) -> BranchVisualization:
        """Generate branch tree visualization"""
        return await self.visualizer.generate_visualization(
            novel_id=novel_id,
            branches=branches
        )

    async def get_branch_recommendations(
        self,
        branches: List[StoryBranch]
    ) -> List[str]:
        """Get recommendations for branch development"""
        recommendations = []

        # Check for incomplete branches
        for branch in branches:
            if branch.status == BranchStatus.DRAFT and branch.completion_percentage < 20:
                recommendations.append(
                    f"Consider continuing '{branch.name}' - only {branch.completion_percentage:.0f}% complete"
                )

        # Check for abandoned branches that might be worth revisiting
        for branch in branches:
            if branch.status == BranchStatus.ABANDONED and branch.quality_score > 0.7:
                recommendations.append(
                    f"'{branch.name}' has high quality ({branch.quality_score:.1%}) - consider reviving"
                )

        # Check for similar branches that could be merged
        branch_types = Counter(b.branch_type for b in branches)
        for btype, count in branch_types.items():
            if count >= 2:
                recommendations.append(
                    f"You have {count} {btype.value} branches - consider comparing or merging them"
                )

        return recommendations
