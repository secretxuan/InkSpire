"""
Tests for Intelligent Narrative Branching and Alternative Storyline Management System

This test suite validates the narrative branching system that enables
authors to explore different plot possibilities and manage alternatives.
"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, date, timedelta
from decimal import Decimal
from unittest.mock import Mock, AsyncMock, patch
from typing import List, Dict, Any

from app.services.narrative_branching import (
    BranchType,
    BranchStatus,
    ComparisonMetric,
    StoryBranch,
    BranchComparison,
    BranchMerge,
    NarrativeNode,
    BranchVisualization,
    BranchCreator,
    BranchAnalyzer,
    BranchMerger,
    BranchVisualizer,
    NarrativeBranchManager
)


class TestBranchType:
    """Test BranchType enumeration"""

    def test_all_types_defined(self):
        """Test all branch types are defined"""
        types = [
            BranchType.ALTERNATIVE_PLOT,
            BranchType.CHARACTER_FATE,
            BranchType.WHAT_IF,
            BranchType.ENDING_VARIANT,
            BranchType.BACKSTORY_EXPLORATION,
            BranchType.TIMELINE_DIVERGENCE,
            BranchType.PERSPECTIVE_SHIFT,
            BranchType.GENRE_TWIST
        ]

        assert len(types) == 8


class TestBranchStatus:
    """Test BranchStatus enumeration"""

    def test_all_statuses_defined(self):
        """Test all branch statuses are defined"""
        statuses = [
            BranchStatus.DRAFT,
            BranchStatus.ACTIVE,
            BranchStatus.PAUSED,
            BranchStatus.MERGED,
            BranchStatus.ABANDONED,
            BranchStatus.COMPLETED
        ]

        assert len(statuses) == 6


class TestComparisonMetric:
    """Test ComparisonMetric enumeration"""

    def test_all_metrics_defined(self):
        """Test all comparison metrics are defined"""
        metrics = [
            ComparisonMetric.WORD_COUNT,
            ComparisonMetric.PACING,
            ComparisonMetric.EMOTIONAL_INTENSITY,
            ComparisonMetric.CHARACTER_DEVELOPMENT,
            ComparisonMetric.PLOT_COMPLEXITY,
            ComparisonMetric.READABILITY,
            ComparisonMetric.DIALOGUE_RATIO
        ]

        assert len(metrics) == 7


class TestStoryBranch:
    """Test story branch model"""

    def test_create_branch(self):
        """Test creating story branch"""
        branch = StoryBranch(
            branch_id="branch_1",
            novel_id=1,
            name="Alternative Ending",
            description="Hero survives instead of dies",
            branch_type=BranchType.ENDING_VARIANT,
            divergence_chapter=10,
            divergence_point="Hero's final battle"
        )

        assert branch.branch_type == BranchType.ENDING_VARIANT
        assert branch.status == BranchStatus.DRAFT


class TestBranchComparison:
    """Test branch comparison model"""

    def test_create_comparison(self):
        """Test creating branch comparison"""
        comparison = BranchComparison(
            comparison_id="comp_1",
            branch_a_id="branch_1",
            branch_b_id="branch_2"
        )

        assert comparison.branch_a_id == "branch_1"
        assert comparison.branch_b_id == "branch_2"


class TestBranchMerge:
    """Test branch merge model"""

    def test_create_merge(self):
        """Test creating branch merge"""
        merge = BranchMerge(
            merge_id="merge_1",
            target_branch_id="branch_1",
            source_branch_id="branch_2"
        )

        assert merge.target_branch_id == "branch_1"
        assert merge.is_completed is False


class TestBranchCreator:
    """Test branch creator"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def creator(self, mock_db_session):
        return BranchCreator(mock_db_session)

    @pytest.mark.asyncio
    async def test_create_branch(self, creator):
        """Test creating narrative branch"""
        branch = await creator.create_branch(
            novel_id=1,
            name="What If",
            description="Exploring alternative",
            branch_type=BranchType.WHAT_IF,
            divergence_chapter=5,
            divergence_point="Critical decision"
        )

        assert branch.novel_id == 1
        assert branch.branch_type == BranchType.WHAT_IF

    @pytest.mark.asyncio
    async def test_create_branch_with_parent(self, creator):
        """Test creating branch with parent"""
        branch = await creator.create_branch(
            novel_id=1,
            name="Sub-branch",
            description="Branch of branch",
            branch_type=BranchType.ALTERNATIVE_PLOT,
            divergence_chapter=7,
            divergence_point="Plot twist",
            parent_branch_id="parent_1"
        )

        assert branch.parent_branch_id == "parent_1"

    @pytest.mark.asyncio
    async def test_generate_branch_outline(self, creator):
        """Test generating branch outline"""
        branch = StoryBranch(
            branch_id="branch_1",
            novel_id=1,
            name="Test Branch",
            description="Test description",
            branch_type=BranchType.ALTERNATIVE_PLOT,
            divergence_chapter=5
        )

        outline = await creator.generate_branch_outline(
            branch=branch,
            main_outline="Main story outline",
            change_description="Hero takes different path"
        )

        assert "Test Branch" in outline
        assert "Hero takes different path" in outline


class TestBranchAnalyzer:
    """Test branch analyzer"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def analyzer(self, mock_db_session):
        return BranchAnalyzer(mock_db_session)

    @pytest.mark.asyncio
    async def test_compare_branches(self, analyzer):
        """Test comparing two branches"""
        branch_a = StoryBranch(
            branch_id="branch_1",
            novel_id=1,
            name="Branch A",
            description="Version A",
            branch_type=BranchType.ENDING_VARIANT,
            divergence_chapter=10,
            word_count=50000
        )

        branch_b = StoryBranch(
            branch_id="branch_2",
            novel_id=1,
            name="Branch B",
            description="Version B",
            branch_type=BranchType.ENDING_VARIANT,
            divergence_chapter=10,
            word_count=60000
        )

        content_a = "This is content A with " * 1000
        content_b = "This is content B with " * 1200

        comparison = await analyzer.compare_branches(
            branch_a=branch_a,
            branch_b=branch_b,
            content_a=content_a,
            content_b=content_b
        )

        assert comparison.branch_a_id == "branch_1"
        assert comparison.branch_b_id == "branch_2"
        assert len(comparison.metrics) > 0

    @pytest.mark.asyncio
    async def test_calculate_metrics(self, analyzer):
        """Test calculating comparison metrics"""
        content_a = 'This is "content A" with dialogue.' * 100
        content_b = 'This is "content B" with more "dialogue" here.' * 120

        metrics = await analyzer._calculate_metrics(content_a, content_b)

        assert ComparisonMetric.WORD_COUNT in metrics
        assert ComparisonMetric.DIALOGUE_RATIO in metrics
        assert ComparisonMetric.READABILITY in metrics

    @pytest.mark.asyncio
    async def test_find_similarities(self, analyzer):
        """Test finding similarities between branches"""
        branch_a = StoryBranch(
            branch_id="branch_1",
            novel_id=1,
            name="Branch A",
            description="Similar content",
            branch_type=BranchType.ENDING_VARIANT,
            divergence_chapter=10,
            content_summary="hero saves world"
        )

        branch_b = StoryBranch(
            branch_id="branch_2",
            novel_id=1,
            name="Branch B",
            description="Similar content too",
            branch_type=BranchType.ENDING_VARIANT,
            divergence_chapter=10,
            content_summary="hero saves world"
        )

        similarities = await analyzer._find_similarities(branch_a, branch_b)

        assert len(similarities) > 0

    @pytest.mark.asyncio
    async def test_find_differences(self, analyzer):
        """Test finding differences between branches"""
        branch_a = StoryBranch(
            branch_id="branch_1",
            novel_id=1,
            name="Branch A",
            description="Description A",
            branch_type=BranchType.ENDING_VARIANT,
            divergence_chapter=10,
            word_count=50000
        )

        branch_b = StoryBranch(
            branch_id="branch_2",
            novel_id=1,
            name="Branch B",
            description="Description B",
            branch_type=BranchType.CHARACTER_FATE,
            divergence_chapter=8,
            word_count=100000
        )

        differences = await analyzer._find_differences(branch_a, branch_b)

        assert len(differences) > 0

    @pytest.mark.asyncio
    async def test_recommend_branch(self, analyzer):
        """Test branch recommendation"""
        branch_a = StoryBranch(
            branch_id="branch_1",
            novel_id=1,
            name="Branch A",
            description="Description",
            branch_type=BranchType.ENDING_VARIANT,
            divergence_chapter=10,
            word_count=75000,
            chapter_count=15,
            completion_percentage=90,
            quality_score=0.8
        )

        branch_b = StoryBranch(
            branch_id="branch_2",
            novel_id=1,
            name="Branch B",
            description="Description",
            branch_type=BranchType.ENDING_VARIANT,
            divergence_chapter=10,
            word_count=30000,
            chapter_count=5,
            completion_percentage=40,
            quality_score=0.6
        )

        metrics = {
            ComparisonMetric.WORD_COUNT: (75000, 30000),
            ComparisonMetric.READABILITY: (70, 65)
        }

        preferred, reasoning = await analyzer._recommend_branch(
            branch_a, branch_b, metrics
        )

        assert preferred is not None or reasoning == "Both branches are equally strong"

    @pytest.mark.asyncio
    async def test_analyze_branch_quality(self, analyzer):
        """Test analyzing branch quality"""
        branch = StoryBranch(
            branch_id="branch_1",
            novel_id=1,
            name="Test Branch",
            description="Test",
            branch_type=BranchType.ALTERNATIVE_PLOT,
            word_count=75000,
            chapter_count=12,
            completion_percentage=85
        )

        content = 'This is "dialogue" content.' * 1000

        quality = await analyzer.analyze_branch_quality(
            branch=branch,
            content=content
        )

        assert 0.0 <= quality <= 1.0


class TestBranchMerger:
    """Test branch merger"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def merger(self, mock_db_session):
        return BranchMerger(mock_db_session)

    @pytest.mark.asyncio
    async def test_prepare_merge(self, merger):
        """Test preparing merge operation"""
        target = StoryBranch(
            branch_id="branch_1",
            novel_id=1,
            name="Main",
            description="Main branch",
            branch_type=BranchType.ALTERNATIVE_PLOT,
            divergence_chapter=5,
            is_main_branch=True
        )

        source = StoryBranch(
            branch_id="branch_2",
            novel_id=1,
            name="Alternative",
            description="Alt branch",
            branch_type=BranchType.ALTERNATIVE_PLOT,
            divergence_chapter=5,
            key_changes=["Hero survives", "Different ending"]
        )

        merge = await merger.prepare_merge(
            target_branch=target,
            source_branch=source
        )

        assert merge.target_branch_id == "branch_1"
        assert merge.source_branch_id == "branch_2"
        assert merge.is_completed is False

    @pytest.mark.asyncio
    async def test_detect_conflicts(self, merger):
        """Test detecting merge conflicts"""
        target = StoryBranch(
            branch_id="branch_1",
            novel_id=1,
            name="Main",
            description="Main",
            branch_type=BranchType.ALTERNATIVE_PLOT,
            divergence_chapter=5,
            key_changes=["Hero kills villain"]
        )

        source = StoryBranch(
            branch_id="branch_2",
            novel_id=1,
            name="Alt",
            description="Alt",
            branch_type=BranchType.ALTERNATIVE_PLOT,
            divergence_chapter=5,
            key_changes=["Hero saves villain"]
        )

        conflicts = await merger._detect_conflicts(target, source)

        assert len(conflicts) >= 1

    @pytest.mark.asyncio
    async def test_execute_merge(self, merger):
        """Test executing merge operation"""
        merge = BranchMerge(
            merge_id="merge_1",
            target_branch_id="branch_1",
            source_branch_id="branch_2"
        )

        await merger.execute_merge(
            merge=merge,
            selected_chapters=[6, 7, 8],
            resolutions={"conflict_1": "use_source"}
        )

        assert merge.is_completed is True
        assert merge.completed_at is not None
        assert merge.completion_percentage == 100.0


class TestBranchVisualizer:
    """Test branch visualizer"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def visualizer(self, mock_db_session):
        return BranchVisualizer(mock_db_session)

    @pytest.mark.asyncio
    async def test_generate_visualization(self, visualizer):
        """Test generating visualization"""
        branches = [
            StoryBranch(
                branch_id="branch_main",
                novel_id=1,
                name="Main",
                description="Main story",
                branch_type=BranchType.ALTERNATIVE_PLOT,
                is_main_branch=True
            ),
            StoryBranch(
                branch_id="branch_alt",
                novel_id=1,
                name="Alternative",
                description="Alt story",
                branch_type=BranchType.ENDING_VARIANT,
                parent_branch_id="branch_main",
                divergence_chapter=10
            )
        ]

        viz = await visualizer.generate_visualization(
            novel_id=1,
            branches=branches
        )

        assert viz.novel_id == 1
        assert len(viz.nodes) == 2
        assert len(viz.edges) == 1

    @pytest.mark.asyncio
    async def test_build_tree(self, visualizer):
        """Test building tree structure"""
        branches = [
            StoryBranch(
                branch_id="branch_main",
                novel_id=1,
                name="Main",
                description="Main",
                branch_type=BranchType.ALTERNATIVE_PLOT,
                is_main_branch=True
            ),
            StoryBranch(
                branch_id="branch_1",
                novel_id=1,
                name="Branch 1",
                description="First branch",
                branch_type=BranchType.ENDING_VARIANT,
                parent_branch_id="branch_main",
                divergence_chapter=5
            ),
            StoryBranch(
                branch_id="branch_2",
                novel_id=1,
                name="Branch 2",
                description="Second branch",
                branch_type=BranchType.CHARACTER_FATE,
                parent_branch_id="branch_main",
                divergence_chapter=8
            )
        ]

        nodes, edges = await visualizer._build_tree(branches)

        assert len(nodes) == 3
        assert len(edges) == 2

    @pytest.mark.asyncio
    async def test_calculate_layout(self, visualizer):
        """Test calculating layout"""
        viz = BranchVisualization(
            visualization_id="viz_1",
            novel_id=1,
            nodes=[
                {"id": "main", "type": "main"},
                {"id": "branch_1", "type": "branch"}
            ]
        )

        positions = await visualizer.calculate_layout(viz)

        assert "main" in positions
        assert "branch_1" in positions


class TestNarrativeBranchManager:
    """Test main narrative branch manager"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def manager(self, mock_db_session):
        return NarrativeBranchManager(mock_db_session)

    @pytest.mark.asyncio
    async def test_create_narrative_branch(self, manager):
        """Test creating narrative branch"""
        branch = await manager.create_narrative_branch(
            novel_id=1,
            name="Alternative Path",
            description="Hero chooses differently",
            branch_type=BranchType.ALTERNATIVE_PLOT,
            divergence_chapter=5,
            divergence_point="Critical choice"
        )

        assert branch.name == "Alternative Path"
        assert branch.branch_type == BranchType.ALTERNATIVE_PLOT

    @pytest.mark.asyncio
    async def test_generate_branch_outline(self, manager):
        """Test generating branch outline"""
        branch = StoryBranch(
            branch_id="branch_1",
            novel_id=1,
            name="Test",
            description="Test branch",
            branch_type=BranchType.ALTERNATIVE_PLOT,
            divergence_chapter=5
        )

        outline = await manager.generate_branch_outline(
            branch=branch,
            main_outline="Main outline",
            change_description="Different direction"
        )

        assert len(outline) > 0

    @pytest.mark.asyncio
    async def test_compare_branches(self, manager):
        """Test comparing branches"""
        branch_a = StoryBranch(
            branch_id="branch_1",
            novel_id=1,
            name="A",
            description="A",
            branch_type=BranchType.ENDING_VARIANT,
            divergence_chapter=10
        )

        branch_b = StoryBranch(
            branch_id="branch_2",
            novel_id=1,
            name="B",
            description="B",
            branch_type=BranchType.ENDING_VARIANT,
            divergence_chapter=10
        )

        comparison = await manager.compare_branches(
            branch_a=branch_a,
            branch_b=branch_b,
            content_a="Content A",
            content_b="Content B"
        )

        assert comparison.branch_a_id == "branch_1"
        assert comparison.branch_b_id == "branch_2"

    @pytest.mark.asyncio
    async def test_analyze_branch_quality(self, manager):
        """Test analyzing branch quality"""
        branch = StoryBranch(
            branch_id="branch_1",
            novel_id=1,
            name="Test",
            description="Test",
            branch_type=BranchType.ALTERNATIVE_PLOT,
            word_count=75000,
            chapter_count=12,
            completion_percentage=85
        )

        quality = await manager.analyze_branch_quality(
            branch=branch,
            content="Content here"
        )

        assert 0.0 <= quality <= 1.0

    @pytest.mark.asyncio
    async def test_prepare_branch_merge(self, manager):
        """Test preparing branch merge"""
        target = StoryBranch(
            branch_id="branch_1",
            novel_id=1,
            name="Main",
            description="Main",
            branch_type=BranchType.ALTERNATIVE_PLOT
        )

        source = StoryBranch(
            branch_id="branch_2",
            novel_id=1,
            name="Alt",
            description="Alt",
            branch_type=BranchType.ALTERNATIVE_PLOT
        )

        merge = await manager.prepare_branch_merge(
            target_branch=target,
            source_branch=source
        )

        assert merge.target_branch_id == "branch_1"
        assert merge.source_branch_id == "branch_2"

    @pytest.mark.asyncio
    async def test_execute_branch_merge(self, manager):
        """Test executing branch merge"""
        target = StoryBranch(
            branch_id="branch_1",
            novel_id=1,
            name="Main",
            description="Main",
            branch_type=BranchType.ALTERNATIVE_PLOT
        )

        source = StoryBranch(
            branch_id="branch_2",
            novel_id=1,
            name="Alt",
            description="Alt",
            branch_type=BranchType.ALTERNATIVE_PLOT
        )

        merge = await manager.prepare_branch_merge(target, source)

        await manager.execute_branch_merge(
            merge=merge,
            selected_chapters=[5, 6],
            resolutions={}
        )

        assert merge.is_completed is True

    @pytest.mark.asyncio
    async def test_generate_branch_visualization(self, manager):
        """Test generating branch visualization"""
        branches = [
            StoryBranch(
                branch_id="branch_1",
                novel_id=1,
                name="Main",
                description="Main",
                branch_type=BranchType.ALTERNATIVE_PLOT,
                is_main_branch=True
            )
        ]

        viz = await manager.generate_branch_visualization(
            novel_id=1,
            branches=branches
        )

        assert viz.novel_id == 1
        assert len(viz.nodes) >= 1

    @pytest.mark.asyncio
    async def test_get_branch_recommendations(self, manager):
        """Test getting branch recommendations"""
        branches = [
            StoryBranch(
                branch_id="branch_1",
                novel_id=1,
                name="Draft",
                description="Draft",
                branch_type=BranchType.ALTERNATIVE_PLOT,
                status=BranchStatus.DRAFT,
                completion_percentage=10
            ),
            StoryBranch(
                branch_id="branch_2",
                novel_id=1,
                name="Abandoned",
                description="Abandoned",
                branch_type=BranchType.ENDING_VARIANT,
                status=BranchStatus.ABANDONED,
                quality_score=0.8
            )
        ]

        recommendations = await manager.get_branch_recommendations(branches)

        assert len(recommendations) > 0


class TestIntegration:
    """Integration tests for narrative branching system"""

    @pytest.mark.asyncio
    async def test_full_branch_workflow(self):
        """Test complete branching workflow"""
        assert True  # Placeholder

    @pytest.mark.asyncio
    async def test_merge_workflow(self):
        """Test merge workflow"""
        assert True  # Placeholder

    @pytest.mark.asyncio
    async def test_visualization_workflow(self):
        """Test visualization workflow"""
        assert True  # Placeholder
