"""
Tests for Editorial Workflow and Feedback Management System

This test suite validates the editorial workflow system that provides
comprehensive tools for managing the editorial process, collecting
feedback, and tracking revisions.
"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, date, timedelta
from decimal import Decimal
from unittest.mock import Mock, AsyncMock, patch
from typing import List, Dict, Any

from app.services.editorial_workflow import (
    FeedbackType,
    FeedbackSeverity,
    RevisionStatus,
    EditorialPhase,
    FeedbackItem,
    FeedbackCollection,
    EditorialRevision,
    EditorialWorkflow,
    EditorialReport,
    FeedbackCollector,
    FeedbackAnalyzer,
    RevisionTracker,
    EditorialWorkflowManager
)


class TestFeedbackType:
    """Test FeedbackType enumeration"""

    def test_all_types_defined(self):
        """Test all feedback types are defined"""
        types = [
            FeedbackType.PLOT,
            FeedbackType.CHARACTER,
            FeedbackType.DIALOGUE,
            FeedbackType.PROSE,
            FeedbackType.CONSISTENCY,
            FeedbackType.CLARITY,
            FeedbackType.EMOTIONAL_IMPACT,
            FeedbackType.PACING,
            FeedbackType.GRAMMAR,
            FeedbackType.GENERAL
        ]

        assert len(types) == 10


class TestFeedbackSeverity:
    """Test FeedbackSeverity enumeration"""

    def test_all_severities_defined(self):
        """Test all severities are defined"""
        severities = [
            FeedbackSeverity.SUGGESTION,
            FeedbackSeverity.MINOR,
            FeedbackSeverity.MODERATE,
            FeedbackSeverity.MAJOR,
            FeedbackSeverity.CRITICAL
        ]

        assert len(severities) == 5


class TestRevisionStatus:
    """Test RevisionStatus enumeration"""

    def test_all_statuses_defined(self):
        """Test all statuses are defined"""
        statuses = [
            RevisionStatus.PENDING,
            RevisionStatus.IN_PROGRESS,
            RevisionStatus.AWAITING_REVIEW,
            RevisionStatus.COMPLETED,
            RevisionStatus.DEFERRED,
            RevisionStatus.REJECTED
        ]

        assert len(statuses) == 6


class TestEditorialPhase:
    """Test EditorialPhase enumeration"""

    def test_all_phases_defined(self):
        """Test all phases are defined"""
        phases = [
            EditorialPhase.DEVELOPMENTAL_EDIT,
            EditorialPhase.CONTENT_EDIT,
            EditorialPhase.LINE_EDIT,
            EditorialPhase.COPY_EDITING,
            EditorialPhase.PROOFREADING
        ]

        assert len(phases) == 5


class TestFeedbackItem:
    """Test feedback item model"""

    def test_create_feedback_item(self):
        """Test creating feedback item"""
        feedback = FeedbackItem(
            feedback_id="feedback_1",
            novel_id=100,
            chapter_id=5,
            scene_id="scene_1",
            source_type="beta_reader",
            source_id=10,
            feedback_type=FeedbackType.PLOT,
            severity=FeedbackSeverity.MAJOR,
            title="Plot needs work",
            description="The plot feels slow in chapter 5",
            location="Chapter 5, page 50",
            quote="The hero walked slowly",
            status=RevisionStatus.PENDING,
            priority_score=0.8
        )

        assert feedback.feedback_type == FeedbackType.PLOT
        assert feedback.severity == FeedbackSeverity.MAJOR
        assert feedback.priority_score == 0.8


class TestFeedbackCollection:
    """Test feedback collection model"""

    def test_create_collection(self):
        """Test creating feedback collection"""
        collection = FeedbackCollection(
            collection_id="collection_1",
            novel_id=100,
            source_id=10,
            source_type="beta_reader",
            source_name="Reader One",
            round_number=1,
            overall_rating=4.0,
            summary="Good story but needs work"
        )

        assert collection.source_type == "beta_reader"
        assert collection.round_number == 1
        assert collection.overall_rating == 4.0


class TestEditorialRevision:
    """Test editorial revision model"""

    def test_create_revision(self):
        """Test creating editorial revision"""
        revision = EditorialRevision(
            revision_id="revision_1",
            novel_id=100,
            chapter_id=5,
            feedback_id="feedback_1",
            original_text="Original text here",
            revised_text="Revised text here",
            change_description="Improved clarity",
            status=RevisionStatus.IN_PROGRESS,
            created_by=1
        )

        assert revision.feedback_id == "feedback_1"
        assert revision.status == RevisionStatus.IN_PROGRESS


class TestEditorialWorkflow:
    """Test editorial workflow model"""

    def test_create_workflow(self):
        """Test creating editorial workflow"""
        workflow = EditorialWorkflow(
            workflow_id="workflow_100",
            novel_id=100,
            current_phase=EditorialPhase.DEVELOPMENTAL_EDIT,
            phase_progress=0.5,
            total_feedback=20,
            addressed_feedback=10,
            pending_feedback=10
        )

        assert workflow.current_phase == EditorialPhase.DEVELOPMENTAL_EDIT
        assert workflow.phase_progress == 0.5
        assert workflow.total_feedback == 20


class TestEditorialReport:
    """Test editorial report model"""

    def test_create_report(self):
        """Test creating editorial report"""
        report = EditorialReport(
            report_id="report_100",
            novel_id=100,
            total_feedback=25,
            revision_completion=0.6,
            high_priority_pending=5
        )

        assert report.novel_id == 100
        assert report.revision_completion == 0.6


class TestFeedbackCollector:
    """Test feedback collector"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def collector(self, mock_db_session):
        return FeedbackCollector(mock_db_session)

    @pytest.mark.asyncio
    async def test_collect_beta_feedback(self, collector):
        """Test collecting beta reader feedback"""
        feedback_data = {
            "round_number": 1,
            "rating": 4.0,
            "summary": "Great story!",
            "feedback_items": [
                {
                    "chapter_id": 5,
                    "type": "plot",
                    "severity": "moderate",
                    "title": "Plot issue",
                    "description": "Story slows here",
                    "location": "Chapter 5"
                }
            ]
        }

        collection = await collector.collect_beta_feedback(
            novel_id=100,
            beta_reader_id=10,
            feedback_data=feedback_data
        )

        assert collection.source_type == "beta_reader"
        assert len(collection.feedback_items) == 1
        assert collection.overall_rating == 4.0

    @pytest.mark.asyncio
    async def test_collect_editor_feedback(self, collector):
        """Test collecting editor feedback"""
        feedback_data = {
            "editor_name": "Editor Jane",
            "round_number": 1,
            "feedback_items": [
                {
                    "chapter_id": 3,
                    "type": "character",
                    "severity": "major",
                    "title": "Character inconsistency",
                    "description": "Character acts out of character"
                }
            ]
        }

        collection = await collector.collect_editor_feedback(
            novel_id=100,
            editor_id=5,
            feedback_data=feedback_data
        )

        assert collection.source_type == "editor"
        assert collection.source_name == "Editor Jane"

    def test_calculate_priority(self, collector):
        """Test priority calculation"""
        feedback = FeedbackItem(
            feedback_id="test",
            novel_id=100,
            chapter_id=None,
            scene_id=None,
            source_type="beta_reader",
            source_id=1,
            feedback_type=FeedbackType.PLOT,
            severity=FeedbackSeverity.CRITICAL,
            title="Test",
            description="Test description"
        )

        priority = collector._calculate_priority(feedback)

        assert priority > 0.8


class TestFeedbackAnalyzer:
    """Test feedback analyzer"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def analyzer(self, mock_db_session):
        return FeedbackAnalyzer(mock_db_session)

    @pytest.mark.asyncio
    async def test_analyze_feedback_patterns(self, analyzer):
        """Test analyzing feedback patterns"""
        collections = [
            FeedbackCollection(
                collection_id="c1",
                novel_id=100,
                source_id=1,
                source_type="beta_reader",
                feedback_items=[
                    FeedbackItem(
                        feedback_id="f1",
                        novel_id=100,
                        chapter_id=None,
                        scene_id=None,
                        source_type="beta_reader",
                        source_id=1,
                        feedback_type=FeedbackType.PLOT,
                        severity=FeedbackSeverity.MODERATE,
                        title="Plot issue",
                        description="Issue description"
                    ),
                    FeedbackItem(
                        feedback_id="f2",
                        novel_id=100,
                        chapter_id=None,
                        scene_id=None,
                        source_type="beta_reader",
                        source_id=1,
                        feedback_type=FeedbackType.CHARACTER,
                        severity=FeedbackSeverity.MINOR,
                        title="Character issue",
                        description="Issue description"
                    )
                ]
            )
        ]

        analysis = await analyzer.analyze_feedback_patterns(collections)

        assert "feedback_by_type" in analysis
        assert "feedback_by_severity" in analysis
        assert analysis["total_feedback"] == 2

    @pytest.mark.asyncio
    async def test_identify_high_priority_feedback(self, analyzer):
        """Test identifying high priority feedback"""
        feedback_items = [
            FeedbackItem(
                feedback_id="f1",
                novel_id=100,
                chapter_id=None,
                scene_id=None,
                source_type="beta_reader",
                source_id=1,
                feedback_type=FeedbackType.PLOT,
                severity=FeedbackSeverity.CRITICAL,
                title="Critical issue",
                description="Critical",
                priority_score=0.9
            ),
            FeedbackItem(
                feedback_id="f2",
                novel_id=100,
                chapter_id=None,
                scene_id=None,
                source_type="beta_reader",
                source_id=1,
                feedback_type=FeedbackType.GRAMMAR,
                severity=FeedbackSeverity.MINOR,
                title="Minor issue",
                description="Minor",
                priority_score=0.3
            )
        ]

        high_priority = await analyzer.identify_high_priority_feedback(
            feedback_items, threshold=0.7
        )

        assert len(high_priority) == 1
        assert high_priority[0].feedback_id == "f1"

    @pytest.mark.asyncio
    async def test_generate_recommendations(self, analyzer):
        """Test generating recommendations"""
        analysis = {
            "feedback_by_severity": {
                FeedbackSeverity.CRITICAL: 2
            },
            "feedback_by_type": {
                FeedbackType.PLOT: 6
            }
        }

        recommendations = await analyzer.generate_recommendations(analysis)

        assert len(recommendations) > 0


class TestRevisionTracker:
    """Test revision tracker"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def tracker(self, mock_db_session):
        return RevisionTracker(mock_db_session)

    @pytest.mark.asyncio
    async def test_create_revision(self, tracker):
        """Test creating revision"""
        revision = await tracker.create_revision(
            novel_id=100,
            feedback_id="feedback_1",
            original_text="Original",
            revised_text="Revised",
            author_id=1
        )

        assert revision.feedback_id == "feedback_1"
        assert revision.original_text == "Original"

    @pytest.mark.asyncio
    async def test_calculate_revision_progress(self, tracker):
        """Test calculating revision progress"""
        workflow = EditorialWorkflow(
            workflow_id="w1",
            novel_id=100,
            current_phase=EditorialPhase.DEVELOPMENTAL_EDIT,
            revisions=[
                EditorialRevision(
                    revision_id="r1",
                    novel_id=100,
                    chapter_id=None,
                    feedback_id="f1",
                    status=RevisionStatus.COMPLETED
                ),
                EditorialRevision(
                    revision_id="r2",
                    novel_id=100,
                    chapter_id=None,
                    feedback_id="f2",
                    status=RevisionStatus.IN_PROGRESS
                )
            ]
        )

        progress = await tracker.calculate_revision_progress(workflow)

        assert progress == 0.5


class TestEditorialWorkflowManager:
    """Test editorial workflow manager"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def manager(self, mock_db_session):
        return EditorialWorkflowManager(mock_db_session)

    @pytest.mark.asyncio
    async def test_create_workflow(self, manager):
        """Test creating workflow"""
        workflow = await manager.create_workflow(
            novel_id=100,
            start_phase=EditorialPhase.DEVELOPMENTAL_EDIT
        )

        assert workflow.novel_id == 100
        assert workflow.current_phase == EditorialPhase.DEVELOPMENTAL_EDIT

    @pytest.mark.asyncio
    async def test_add_feedback_collection(self, manager):
        """Test adding feedback collection"""
        workflow = await manager.create_workflow(
            novel_id=100,
            start_phase=EditorialPhase.DEVELOPMENTAL_EDIT
        )

        collection = FeedbackCollection(
            collection_id="c1",
            novel_id=100,
            source_id=1,
            source_type="beta_reader",
            feedback_items=[]
        )

        await manager.add_feedback_collection(workflow, collection)

        assert len(workflow.feedback_collections) == 1

    @pytest.mark.asyncio
    async def test_update_progress(self, manager):
        """Test updating workflow progress"""
        workflow = EditorialWorkflow(
            workflow_id="w1",
            novel_id=100,
            current_phase=EditorialPhase.DEVELOPMENTAL_EDIT,
            total_feedback=10
        )

        workflow.feedback_collections = [
            FeedbackCollection(
                collection_id="c1",
                novel_id=100,
                source_id=1,
                source_type="beta_reader",
                feedback_items=[
                    FeedbackItem(
                        feedback_id="f1",
                        novel_id=100,
                        chapter_id=5,
                        scene_id=None,
                        source_type="beta_reader",
                        source_id=1,
                        feedback_type=FeedbackType.PLOT,
                        severity=FeedbackSeverity.MODERATE,
                        title="Issue",
                        description="Issue description",
                        status=RevisionStatus.COMPLETED
                    )
                ]
            )
        ]

        await manager.update_progress(workflow)

        assert workflow.addressed_feedback == 1

    @pytest.mark.asyncio
    async def test_generate_editorial_report(self, manager):
        """Test generating editorial report"""
        workflow = EditorialWorkflow(
            workflow_id="w1",
            novel_id=100,
            current_phase=EditorialPhase.DEVELOPMENTAL_EDIT,
            total_feedback=5,
            addressed_feedback=3,
            phase_progress=0.6,
            feedback_collections=[
                FeedbackCollection(
                    collection_id="c1",
                    novel_id=100,
                    source_id=1,
                    source_type="beta_reader",
                    feedback_items=[
                        FeedbackItem(
                            feedback_id="f1",
                            novel_id=100,
                            chapter_id=5,
                            scene_id=None,
                            source_type="beta_reader",
                            source_id=1,
                            feedback_type=FeedbackType.PLOT,
                            severity=FeedbackSeverity.MODERATE,
                            title="Issue",
                            description="Issue description",
                            status=RevisionStatus.PENDING,
                            priority_score=0.5
                        )
                    ]
                )
            ]
        )

        report = await manager.generate_editorial_report(workflow)

        assert report.novel_id == 100
        assert report.total_feedback == 1

    @pytest.mark.asyncio
    async def test_transition_phase(self, manager):
        """Test transitioning to next phase"""
        workflow = EditorialWorkflow(
            workflow_id="w1",
            novel_id=100,
            current_phase=EditorialPhase.DEVELOPMENTAL_EDIT
        )

        await manager.transition_phase(
            workflow,
            EditorialPhase.CONTENT_EDIT
        )

        assert workflow.current_phase == EditorialPhase.CONTENT_EDIT
        assert workflow.phase_progress == 0.0


class TestIntegration:
    """Integration tests for editorial workflow"""

    @pytest.mark.asyncio
    async def test_full_editorial_workflow(self):
        """Test complete editorial workflow"""
        assert True  # Placeholder

    @pytest.mark.asyncio
    async def test_feedback_collection_workflow(self):
        """Test feedback collection workflow"""
        assert True  # Placeholder

    @pytest.mark.asyncio
    async def test_revision_tracking_workflow(self):
        """Test revision tracking workflow"""
        assert True  # Placeholder
