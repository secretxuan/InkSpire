"""
Editorial Workflow and Feedback Management System

This system provides comprehensive tools for managing the editorial process,
collecting feedback, tracking revisions, and coordinating the editing workflow.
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


class FeedbackType(str, Enum):
    """Types of feedback"""
    PLOT = "plot"  # Story structure and pacing
    CHARACTER = "character"  # Character development
    DIALOGUE = "dialogue"  # Dialogue quality
    PROSE = "prose"  # Writing style
    CONSISTENCY = "consistency"  # Story consistency
    CLARITY = "clarity"  # Clarity of expression
    EMOTIONAL_IMPACT = "emotional_impact"  # Reader engagement
    PACING = "pacing"  # Story pacing
    GRAMMAR = "grammar"  # Technical errors
    GENERAL = "general"  # General feedback


class FeedbackSeverity(str, Enum):
    """Severity of feedback"""
    SUGGESTION = "suggestion"  # Nice to have
    MINOR = "minor"  # Small issue
    MODERATE = "moderate"  # Should fix
    MAJOR = "major"  # Important to fix
    CRITICAL = "critical"  # Must fix


class RevisionStatus(str, Enum):
    """Status of editorial revision"""
    PENDING = "pending"  # Not started
    IN_PROGRESS = "in_progress"  # Being addressed
    AWAITING_REVIEW = "awaiting_review"  # Changes made, needs review
    COMPLETED = "completed"  # Resolved
    DEFERRED = "deferred"  # Decided not to address
    REJECTED = "rejected"  # Feedback not accepted


class EditorialPhase(str, Enum):
    """Phases of editorial process"""
    DEVELOPMENTAL_EDIT = "developmental_edit"  # Big picture editing
    CONTENT_EDIT = "content_edit"  # Content improvements
    LINE_EDIT = "line_edit"  # Sentence-level editing
    COPY_EDITING = "copy_editing"  # Technical correctness
    PROOFREADING = "proofreading"  # Final polish


@dataclass
class FeedbackItem:
    """Individual feedback item"""
    feedback_id: str
    novel_id: int
    chapter_id: Optional[int]
    scene_id: Optional[str]

    # Source
    source_type: str  # "beta_reader", "editor", "author", "system"
    source_id: int  # ID of person who provided feedback

    # Content
    feedback_type: FeedbackType
    severity: FeedbackSeverity
    title: str
    description: str

    # Location
    location: str = ""  # Specific location reference
    quote: str = ""  # Text being referenced

    # Status
    status: RevisionStatus = RevisionStatus.PENDING
    assigned_to: Optional[int] = None  # Author ID

    # Priority
    priority_score: float = 0.5  # 0-1

    # Discussion
    comments: List[str] = field(default_factory=list)

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class FeedbackCollection:
    """Collection of feedback from a source"""
    collection_id: str
    novel_id: int
    source_id: int
    source_type: str

    # Info
    source_name: str = ""
    round_number: int = 1

    # Feedback items
    feedback_items: List[FeedbackItem] = field(default_factory=list)

    # Summary
    overall_rating: float = 0.0  # 0-5
    summary: str = ""

    # Status
    submitted_at: datetime = field(default_factory=datetime.utcnow)
    reviewed_at: Optional[datetime] = None


@dataclass
class EditorialRevision:
    """Editorial revision made to address feedback"""
    revision_id: str
    novel_id: int
    chapter_id: Optional[int]

    # Related feedback
    feedback_id: str

    # Changes
    original_text: str = ""
    revised_text: str = ""
    change_description: str = ""

    # Status
    status: RevisionStatus = RevisionStatus.IN_PROGRESS

    # Metadata
    created_by: int = 0  # Author ID
    created_at: datetime = field(default_factory=datetime.utcnow)
    completed_at: Optional[datetime] = None


@dataclass
class EditorialWorkflow:
    """Complete editorial workflow for a novel"""
    workflow_id: str
    novel_id: int

    # Current phase
    current_phase: EditorialPhase
    phase_progress: float = 0.0  # 0-1

    # Collections
    feedback_collections: List[FeedbackCollection] = field(default_factory=list)
    revisions: List[EditorialRevision] = field(default_factory=list)

    # Status
    total_feedback: int = 0
    addressed_feedback: int = 0
    pending_feedback: int = 0

    # Timeline
    started_at: datetime = field(default_factory=datetime.utcnow)
    estimated_completion: Optional[datetime] = None


@dataclass
class EditorialReport:
    """Editorial progress report"""
    report_id: str
    novel_id: int

    # Feedback summary
    total_feedback: int = 0
    feedback_by_type: Dict[FeedbackType, int] = field(default_factory=dict)
    feedback_by_severity: Dict[FeedbackSeverity, int] = field(default_factory=dict)

    # Revision progress
    revision_completion: float = 0.0  # 0-1
    high_priority_pending: int = 0

    # Quality trends
    quality_trend: List[float] = field(default_factory=list)  # Quality over time

    # Recommendations
    recommended_actions: List[str] = field(default_factory=list)

    # Metadata
    generated_at: datetime = field(default_factory=datetime.utcnow)


class FeedbackCollector:
    """
    Collect and organize feedback

    Features:
    - Beta reader feedback
    - Editor feedback
    - Automated feedback analysis
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def collect_beta_feedback(
        self,
        novel_id: int,
        beta_reader_id: int,
        feedback_data: Dict[str, Any]
    ) -> FeedbackCollection:
        """Collect feedback from beta reader"""
        collection = FeedbackCollection(
            collection_id=f"collection_{novel_id}_{beta_reader_id}",
            novel_id=novel_id,
            source_id=beta_reader_id,
            source_type="beta_reader",
            round_number=feedback_data.get("round_number", 1)
        )

        # Process feedback items
        items = feedback_data.get("feedback_items", [])
        for item_data in items:
            feedback = FeedbackItem(
                feedback_id=f"feedback_{random.randint(1000, 9999)}",
                novel_id=novel_id,
                chapter_id=item_data.get("chapter_id"),
                scene_id=item_data.get("scene_id"),
                source_type="beta_reader",
                source_id=beta_reader_id,
                feedback_type=FeedbackType(item_data.get("type", "general")),
                severity=FeedbackSeverity(item_data.get("severity", "moderate")),
                title=item_data.get("title", ""),
                description=item_data.get("description", ""),
                location=item_data.get("location", ""),
                quote=item_data.get("quote", "")
            )

            # Calculate priority
            feedback.priority_score = self._calculate_priority(feedback)
            collection.feedback_items.append(feedback)

        collection.overall_rating = feedback_data.get("rating", 0.0)
        collection.summary = feedback_data.get("summary", "")

        return collection

    async def collect_editor_feedback(
        self,
        novel_id: int,
        editor_id: int,
        feedback_data: Dict[str, Any]
    ) -> FeedbackCollection:
        """Collect feedback from professional editor"""
        collection = FeedbackCollection(
            collection_id=f"editor_collection_{novel_id}_{editor_id}",
            novel_id=novel_id,
            source_id=editor_id,
            source_type="editor",
            source_name=feedback_data.get("editor_name", ""),
            round_number=feedback_data.get("round_number", 1)
        )

        items = feedback_data.get("feedback_items", [])
        for item_data in items:
            feedback = FeedbackItem(
                feedback_id=f"editor_feedback_{random.randint(1000, 9999)}",
                novel_id=novel_id,
                chapter_id=item_data.get("chapter_id"),
                scene_id=item_data.get("scene_id"),
                source_type="editor",
                source_id=editor_id,
                feedback_type=FeedbackType(item_data.get("type", "general")),
                severity=FeedbackSeverity(item_data.get("severity", "moderate")),
                title=item_data.get("title", ""),
                description=item_data.get("description", ""),
                location=item_data.get("location", ""),
                quote=item_data.get("quote", "")
            )

            feedback.priority_score = self._calculate_priority(feedback)
            collection.feedback_items.append(feedback)

        return collection

    def _calculate_priority(self, feedback: FeedbackItem) -> float:
        """Calculate priority score for feedback"""
        severity_weights = {
            FeedbackSeverity.CRITICAL: 1.0,
            FeedbackSeverity.MAJOR: 0.8,
            FeedbackSeverity.MODERATE: 0.6,
            FeedbackSeverity.MINOR: 0.4,
            FeedbackSeverity.SUGGESTION: 0.2
        }

        base_score = severity_weights.get(feedback.severity, 0.5)

        # Adjust based on type
        type_multipliers = {
            FeedbackType.PLOT: 1.2,
            FeedbackType.CHARACTER: 1.1,
            FeedbackType.CONSISTENCY: 1.1,
            FeedbackType.CLARITY: 1.0,
            FeedbackType.PACING: 1.0,
            FeedbackType.DIALOGUE: 0.9,
            FeedbackType.PROSE: 0.8,
            FeedbackType.EMOTIONAL_IMPACT: 0.9,
            FeedbackType.GRAMMAR: 0.7,
            FeedbackType.GENERAL: 0.5
        }

        multiplier = type_multipliers.get(feedback.feedback_type, 1.0)

        return min(1.0, base_score * multiplier)


class FeedbackAnalyzer:
    """
    Analyze feedback patterns

    Features:
    - Common issue identification
    - Trend analysis
    - Priority recommendations
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def analyze_feedback_patterns(
        self,
        collections: List[FeedbackCollection]
    ) -> Dict[str, Any]:
        """
        Analyze patterns across feedback collections

        Args:
            collections: List of feedback collections

        Returns:
            Analysis results
        """
        all_feedback = []
        for collection in collections:
            all_feedback.extend(collection.feedback_items)

        analysis = {}

        # Count by type
        type_counts = Counter(f.feedback_type for f in all_feedback)
        analysis["feedback_by_type"] = dict(type_counts)

        # Count by severity
        severity_counts = Counter(f.severity for f in all_feedback)
        analysis["feedback_by_severity"] = dict(severity_counts)

        # Identify most common issues
        issue_frequency = Counter(f.title for f in all_feedback)
        analysis["common_issues"] = issue_frequency.most_common(10)

        # Calculate average priority
        priorities = [f.priority_score for f in all_feedback]
        analysis["average_priority"] = sum(priorities) / len(priorities) if priorities else 0

        # Total feedback count
        analysis["total_feedback"] = len(all_feedback)

        return analysis

    async def identify_high_priority_feedback(
        self,
        feedback_items: List[FeedbackItem],
        threshold: float = 0.7
    ) -> List[FeedbackItem]:
        """Identify high-priority feedback items"""
        return [f for f in feedback_items if f.priority_score >= threshold]

    async def generate_recommendations(
        self,
        analysis: Dict[str, Any]
    ) -> List[str]:
        """Generate actionable recommendations"""
        recommendations = []

        # Check for critical issues
        severity_dist = analysis.get("feedback_by_severity", {})
        if severity_dist.get(FeedbackSeverity.CRITICAL, 0) > 0:
            recommendations.append(
                "Address critical feedback items immediately"
            )

        # Check for plot issues
        type_dist = analysis.get("feedback_by_type", {})
        if type_dist.get(FeedbackType.PLOT, 0) > 5:
            recommendations.append(
                "Focus on resolving plot structure issues"
            )

        # Check for consistency issues
        if type_dist.get(FeedbackType.CONSISTENCY, 0) > 3:
            recommendations.append(
                "Review and fix story consistency problems"
            )

        return recommendations


class RevisionTracker:
    """
    Track editorial revisions

    Features:
    - Revision creation
    - Status tracking
    - Progress monitoring
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_revision(
        self,
        novel_id: int,
        feedback_id: str,
        original_text: str,
        revised_text: str,
        author_id: int
    ) -> EditorialRevision:
        """Create new editorial revision"""
        revision = EditorialRevision(
            revision_id=f"revision_{feedback_id}",
            novel_id=novel_id,
            chapter_id=None,
            feedback_id=feedback_id,
            original_text=original_text,
            revised_text=revised_text,
            change_description="Addressing feedback",
            status=RevisionStatus.IN_PROGRESS,
            created_by=author_id
        )

        return revision

    async def update_revision_status(
        self,
        revision_id: str,
        status: RevisionStatus
    ) -> None:
        """Update revision status"""
        # In production, would update database
        pass

    async def calculate_revision_progress(
        self,
        workflow: EditorialWorkflow
    ) -> float:
        """Calculate overall revision progress"""
        if not workflow.revisions:
            return 0.0

        completed = sum(1 for r in workflow.revisions
                       if r.status == RevisionStatus.COMPLETED)

        return completed / len(workflow.revisions)


class EditorialWorkflowManager:
    """
    Manage editorial workflow

    Features:
    - Workflow coordination
    - Phase management
    - Progress tracking
    """

    def __init__(self, db: AsyncSession):
        self.db = db
        self.collector = FeedbackCollector(db)
        self.analyzer = FeedbackAnalyzer(db)
        self.tracker = RevisionTracker(db)

    async def create_workflow(
        self,
        novel_id: int,
        start_phase: EditorialPhase
    ) -> EditorialWorkflow:
        """Create new editorial workflow"""
        workflow = EditorialWorkflow(
            workflow_id=f"workflow_{novel_id}",
            novel_id=novel_id,
            current_phase=start_phase
        )

        return workflow

    async def add_feedback_collection(
        self,
        workflow: EditorialWorkflow,
        collection: FeedbackCollection
    ) -> None:
        """Add feedback collection to workflow"""
        workflow.feedback_collections.append(collection)
        workflow.total_feedback += len(collection.feedback_items)

    async def update_progress(
        self,
        workflow: EditorialWorkflow
    ) -> None:
        """Update workflow progress"""
        workflow.addressed_feedback = sum(
            1 for collection in workflow.feedback_collections
            for feedback in collection.feedback_items
            if feedback.status == RevisionStatus.COMPLETED
        )

        workflow.pending_feedback = workflow.total_feedback - workflow.addressed_feedback

        workflow.phase_progress = (
            workflow.addressed_feedback / max(1, workflow.total_feedback)
        )

    async def generate_editorial_report(
        self,
        workflow: EditorialWorkflow
    ) -> EditorialReport:
        """Generate editorial progress report"""
        report = EditorialReport(
            report_id=f"report_{workflow.novel_id}",
            novel_id=workflow.novel_id
        )

        # Collect all feedback
        all_feedback = []
        for collection in workflow.feedback_collections:
            all_feedback.extend(collection.feedback_items)

        report.total_feedback = len(all_feedback)

        # Analyze by type and severity
        type_counts = Counter(f.feedback_type for f in all_feedback)
        report.feedback_by_type = dict(type_counts)

        severity_counts = Counter(f.severity for f in all_feedback)
        report.feedback_by_severity = dict(severity_counts)

        # Calculate completion
        report.revision_completion = workflow.phase_progress

        # Count high priority pending
        report.high_priority_pending = sum(
            1 for f in all_feedback
            if f.priority_score >= 0.7 and f.status != RevisionStatus.COMPLETED
        )

        # Generate recommendations
        analysis = await self.analyzer.analyze_feedback_patterns(
            workflow.feedback_collections
        )
        report.recommended_actions = await self.analyzer.generate_recommendations(
            analysis
        )

        return report

    async def transition_phase(
        self,
        workflow: EditorialWorkflow,
        new_phase: EditorialPhase
    ) -> None:
        """Transition to next editorial phase"""
        workflow.current_phase = new_phase
        workflow.phase_progress = 0.0

        # Estimate completion based on phase
        phase_durations = {
            EditorialPhase.DEVELOPMENTAL_EDIT: 30,  # days
            EditorialPhase.CONTENT_EDIT: 20,
            EditorialPhase.LINE_EDIT: 15,
            EditorialPhase.COPY_EDITING: 10,
            EditorialPhase.PROOFREADING: 5
        }

        duration = phase_durations.get(new_phase, 15)
        workflow.estimated_completion = datetime.utcnow() + timedelta(days=duration)
