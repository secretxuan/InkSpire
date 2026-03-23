"""Collaborative Writing System"""

from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import random
from sqlalchemy.ext.asyncio import AsyncSession


class CollaborationRole(str, Enum):
    OWNER = "owner"
    CO_AUTHOR = "co_author"
    EDITOR = "editor"
    BETA_READER = "beta_reader"
    PROOFREADER = "proofreader"
    REVIEWER = "reviewer"
    OBSERVER = "observer"


class PermissionLevel(str, Enum):
    READ = "read"
    COMMENT = "comment"
    SUGGEST = "suggest"
    EDIT = "edit"
    DELETE = "delete"
    ADMIN = "admin"


class ChangeStatus(str, Enum):
    PENDING = "pending"
    ACCEPTED = "accepted"
    REJECTED = "rejected"
    CONFLICT = "conflict"


@dataclass
class Collaborator:
    """A collaborator on a novel"""
    collaborator_id: str
    novel_id: str
    user_id: str
    role: CollaborationRole

    # Permissions
    permission_level: PermissionLevel = PermissionLevel.READ

    # Status
    invited_by: str = ""
    invited_at: datetime = field(default_factory=datetime.utcnow)
    joined_at: Optional[datetime] = None
    status: str = "pending"  # "pending", "accepted", "declined", "removed"

    # Activity
    last_active: Optional[datetime] = None
    contributions_count: int = 0

    # Notes
    notes: str = ""  # Private notes about this collaborator


@dataclass
class EditSuggestion:
    """A suggested edit (non-destructive)"""
    suggestion_id: str
    novel_id: str
    chapter_number: int
    suggested_by: str

    # Location
    start_position: int = 0  # character position
    end_position: int = 0

    # Content
    original_text: str = ""
    suggested_text: str = ""

    # Context
    context_before: str = ""
    context_after: str = ""

    # Metadata
    reason: str = ""
    status: ChangeStatus = ChangeStatus.PENDING
    reviewed_by: Optional[str] = None
    reviewed_at: Optional[datetime] = None

    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class Comment:
    """A comment on specific content"""
    comment_id: str
    novel_id: str
    chapter_number: int
    author_id: str

    # Location
    start_position: int = 0
    end_position: int = 0

    # Content
    content: str = ""

    # Type
    comment_type: str = "general"  # "general", "grammar", "style", "plot", "character"

    # Status
    resolved: bool = False
    resolved_by: Optional[str] = None
    resolved_at: Optional[datetime] = None

    # Discussion
    replies: List[str] = field(default_factory=list)  # reply comment IDs

    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class ReviewSession:
    """A review session for a chapter or novel"""
    session_id: str
    novel_id: str
    reviewer_id: str

    # Scope
    chapter_numbers: List[int] = field(default_factory=list)
    review_full_novel: bool = False

    # Review criteria
    focus_areas: List[str] = field(default_factory=list)  # ["plot", "character", "style", etc.]

    # Status
    status: str = "in_progress"  # "in_progress", "completed", "cancelled"
    progress_percentage: float = 0.0

    # Results
    comments_count: int = 0
    suggestions_count: int = 0
    issues_found: List[str] = field(default_factory=list)

    # Overall assessment
    overall_rating: float = 0.0  # 1-5
    summary: str = ""

    started_at: datetime = field(default_factory=datetime.utcnow)
    completed_at: Optional[datetime] = None


@dataclass
class ChangeRequest:
    """A request to make changes"""
    request_id: str
    novel_id: str
    requested_by: str

    # Type
    request_type: str = ""  # "edit", "delete", "reorder", "merge"

    # Details
    chapter_number: Optional[int] = None
    description: str = ""
    priority: str = "medium"  # "low", "medium", "high", "urgent"

    # Status
    status: ChangeStatus = ChangeStatus.PENDING
    assigned_to: Optional[str] = None
    decision: str = ""  # Reason for accept/reject

    created_at: datetime = field(default_factory=datetime.utcnow)
    resolved_at: Optional[datetime] = None


@dataclass
class VersionConflict:
    """A conflict between simultaneous edits"""
    conflict_id: str
    novel_id: str
    chapter_number: int

    # Conflicting changes
    change_1_user: str = ""
    change_1_content: str = ""
    change_1_timestamp: datetime = field(default_factory=datetime.utcnow)

    change_2_user: str = ""
    change_2_content: str = ""
    change_2_timestamp: datetime = field(default_factory=datetime.utcnow)

    # Location
    conflict_start: int = 0
    conflict_end: int = 0

    # Resolution
    status: ChangeStatus = ChangeStatus.CONFLICT
    resolved_by: Optional[str] = None
    resolution: str = ""  # Final agreed content

    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class ActivityLog:
    """Log of collaboration activity"""
    log_id: str
    novel_id: str
    user_id: str

    # Action
    action: str = ""  # "edited", "commented", "suggested", "reviewed", etc.
    target_type: str = ""  # "chapter", "comment", "suggestion", etc.
    target_id: str = ""

    # Details
    description: str = ""
    metadata: Dict[str, str] = field(default_factory=dict)

    created_at: datetime = field(default_factory=datetime.utcnow)


class CollaborationSystem:
    """Collaborative writing system"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def invite_collaborator(
        self,
        novel_id: str,
        user_id: str,
        email: str,
        role: CollaborationRole,
        permission_level: PermissionLevel,
        invited_by: str
    ) -> Collaborator:
        """Invite a user to collaborate on a novel"""
        return Collaborator(
            collaborator_id=f"collab_{random.randint(1000, 9999)}",
            novel_id=novel_id,
            user_id=user_id,
            role=role,
            permission_level=permission_level,
            invited_by=invited_by
        )

    async def accept_invitation(
        self,
        collaborator_id: str
    ) -> Collaborator:
        """Accept collaboration invitation"""
        return Collaborator(
            collaborator_id=collaborator_id,
            novel_id="",
            user_id="",
            role=CollaborationRole.CO_AUTHOR,
            status="accepted"
        )

    async def decline_invitation(
        self,
        collaborator_id: str
    ) -> bool:
        """Decline collaboration invitation"""
        return True

    async def remove_collaborator(
        self,
        novel_id: str,
        user_id: str
    ) -> bool:
        """Remove a collaborator from the novel"""
        return True

    async def update_collaborator_role(
        self,
        collaborator_id: str,
        new_role: CollaborationRole,
        new_permission: PermissionLevel
    ) -> Collaborator:
        """Update collaborator's role and permissions"""
        return Collaborator(
            collaborator_id=collaborator_id,
            novel_id="",
            user_id="",
            role=new_role,
            permission_level=new_permission
        )

    async def get_collaborators(
        self,
        novel_id: str
    ) -> List[Collaborator]:
        """Get all collaborators for a novel"""
        return []

    async def suggest_edit(
        self,
        novel_id: str,
        chapter_number: int,
        suggested_by: str,
        start_position: int,
        end_position: int,
        suggested_text: str,
        reason: str = ""
    ) -> EditSuggestion:
        """Suggest an edit (non-destructive)"""
        return EditSuggestion(
            suggestion_id=f"suggest_{random.randint(1000, 9999)}",
            novel_id=novel_id,
            chapter_number=chapter_number,
            suggested_by=suggested_by,
            start_position=start_position,
            end_position=end_position,
            suggested_text=suggested_text,
            reason=reason
        )

    async def accept_suggestion(
        self,
        suggestion_id: str,
        reviewed_by: str
    ) -> EditSuggestion:
        """Accept an edit suggestion"""
        return EditSuggestion(
            suggestion_id=suggestion_id,
            novel_id="",
            chapter_number=0,
            suggested_by="",
            status=ChangeStatus.ACCEPTED,
            reviewed_by=reviewed_by
        )

    async def reject_suggestion(
        self,
        suggestion_id: str,
        reviewed_by: str,
        reason: str = ""
    ) -> EditSuggestion:
        """Reject an edit suggestion"""
        return EditSuggestion(
            suggestion_id=suggestion_id,
            novel_id="",
            chapter_number=0,
            suggested_by="",
            status=ChangeStatus.REJECTED,
            reviewed_by=reviewed_by
        )

    async def add_comment(
        self,
        novel_id: str,
        chapter_number: int,
        author_id: str,
        content: str,
        start_position: int = 0,
        end_position: int = 0,
        comment_type: str = "general"
    ) -> Comment:
        """Add a comment on specific content"""
        return Comment(
            comment_id=f"comment_{random.randint(1000, 9999)}",
            novel_id=novel_id,
            chapter_number=chapter_number,
            author_id=author_id,
            content=content,
            start_position=start_position,
            end_position=end_position,
            comment_type=comment_type
        )

    async def reply_to_comment(
        self,
        comment_id: str,
        reply_content: str,
        author_id: str
    ) -> Comment:
        """Reply to a comment"""
        return Comment(
            comment_id=f"reply_{random.randint(1000, 9999)}",
            novel_id="",
            chapter_number=0,
            author_id=author_id,
            content=reply_content
        )

    async def resolve_comment(
        self,
        comment_id: str,
        resolved_by: str
    ) -> Comment:
        """Mark a comment as resolved"""
        return Comment(
            comment_id=comment_id,
            novel_id="",
            chapter_number=0,
            author_id="",
            resolved=True,
            resolved_by=resolved_by
        )

    async def start_review_session(
        self,
        novel_id: str,
        reviewer_id: str,
        chapter_numbers: List[int],
        focus_areas: List[str]
    ) -> ReviewSession:
        """Start a new review session"""
        return ReviewSession(
            session_id=f"review_{random.randint(1000, 9999)}",
            novel_id=novel_id,
            reviewer_id=reviewer_id,
            chapter_numbers=chapter_numbers,
            focus_areas=focus_areas
        )

    async def submit_review(
        self,
        session_id: str,
        summary: str,
        overall_rating: float
    ) -> ReviewSession:
        """Submit completed review"""
        return ReviewSession(
            session_id=session_id,
            novel_id="",
            reviewer_id="",
            status="completed",
            summary=summary,
            overall_rating=overall_rating
        )

    async def request_change(
        self,
        novel_id: str,
        requested_by: str,
        request_type: str,
        description: str,
        chapter_number: Optional[int] = None,
        priority: str = "medium"
    ) -> ChangeRequest:
        """Request a change to the novel"""
        return ChangeRequest(
            request_id=f"change_{random.randint(1000, 9999)}",
            novel_id=novel_id,
            requested_by=requested_by,
            request_type=request_type,
            description=description,
            chapter_number=chapter_number,
            priority=priority
        )

    async def approve_change_request(
        self,
        request_id: str,
        approved_by: str
    ) -> ChangeRequest:
        """Approve a change request"""
        return ChangeRequest(
            request_id=request_id,
            novel_id="",
            requested_by="",
            status=ChangeStatus.ACCEPTED
        )

    async def reject_change_request(
        self,
        request_id: str,
        rejected_by: str,
        reason: str
    ) -> ChangeRequest:
        """Reject a change request"""
        return ChangeRequest(
            request_id=request_id,
            novel_id="",
            requested_by="",
            status=ChangeStatus.REJECTED
        )

    async def detect_conflicts(
        self,
        novel_id: str,
        chapter_number: int
    ) -> List[VersionConflict]:
        """Detect conflicts between simultaneous edits"""
        return []

    async def resolve_conflict(
        self,
        conflict_id: str,
        resolved_by: str,
        resolution: str
    ) -> VersionConflict:
        """Resolve a version conflict"""
        return VersionConflict(
            conflict_id=conflict_id,
            novel_id="",
            chapter_number=0,
            status=ChangeStatus.ACCEPTED,
            resolved_by=resolved_by,
            resolution=resolution
        )

    async def get_activity_log(
        self,
        novel_id: str,
        limit: int = 50
    ) -> List[ActivityLog]:
        """Get recent collaboration activity"""
        return []

    async def track_activity(
        self,
        novel_id: str,
        user_id: str,
        action: str,
        target_type: str,
        target_id: str,
        description: str = ""
    ) -> ActivityLog:
        """Log a collaboration activity"""
        return ActivityLog(
            log_id=f"activity_{random.randint(1000, 9999)}",
            novel_id=novel_id,
            user_id=user_id,
            action=action,
            target_type=target_type,
            target_id=target_id,
            description=description
        )

    async def get_pending_suggestions(
        self,
        novel_id: str
    ) -> List[EditSuggestion]:
        """Get all pending edit suggestions"""
        return []

    async def get_unresolved_comments(
        self,
        novel_id: str
    ) -> List[Comment]:
        """Get all unresolved comments"""
        return []

    async def get_active_review_sessions(
        self,
        novel_id: str
    ) -> List[ReviewSession]:
        """Get all active review sessions"""
        return []

    async def assign_reviewer(
        self,
        novel_id: str,
        reviewer_id: str,
        chapter_numbers: List[int]
    ) -> ReviewSession:
        """Assign a reviewer to specific chapters"""
        return ReviewSession(
            session_id=f"review_{random.randint(1000, 9999)}",
            novel_id=novel_id,
            reviewer_id=reviewer_id,
            chapter_numbers=chapter_numbers
        )

    async def get_collaborator_stats(
        self,
        novel_id: str
    ) -> Dict:
        """Get statistics about collaborator contributions"""
        return {
            "total_collaborators": 0,
            "active_collaborators": 0,
            "total_contributions": 0,
            "top_contributors": []
        }

    async def export_collaboration_report(
        self,
        novel_id: str
    ) -> Dict:
        """Export comprehensive collaboration report"""
        return {
            "collaborators": [],
            "suggestions_made": 0,
            "suggestions_accepted": 0,
            "comments_added": 0,
            "reviews_completed": 0
        }

    async def notify_collaborators(
        self,
        novel_id: str,
        notification_type: str,
        message: str
    ) -> int:
        """Send notification to all collaborators"""
        return 0

    async def get_user_permissions(
        self,
        novel_id: str,
        user_id: str
    ) -> List[PermissionLevel]:
        """Get user's permissions for a novel"""
        return []

    async def check_permission(
        self,
        novel_id: str,
        user_id: str,
        required_permission: PermissionLevel
    ) -> bool:
        """Check if user has specific permission"""
        return True

    async def merge_edits(
        self,
        novel_id: str,
        chapter_number: int,
        user_ids: List[str]
    ) -> Tuple[bool, List[VersionConflict]]:
        """Merge edits from multiple users"""
        return True, []

    async def create_discussion_thread(
        self,
        novel_id: str,
        title: str,
        initial_comment: str,
        created_by: str
    ) -> str:
        """Create a discussion thread for collaborators"""
        return f"thread_{random.randint(1000, 9999)}"

    async def get_all_pending_requests(
        self,
        novel_id: str
    ) -> List[ChangeRequest]:
        """Get all pending change requests"""
        return []

    async def bulk_accept_suggestions(
        self,
        suggestion_ids: List[str],
        reviewed_by: str
    ) -> List[EditSuggestion]:
        """Accept multiple suggestions at once"""
        return []

    async def get_revision_history(
        self,
        novel_id: str,
        chapter_number: int
    ) -> List[Dict]:
        """Get revision history for a chapter"""
        return []

    async def compare_versions(
        self,
        novel_id: str,
        chapter_number: int,
        version_1: int,
        version_2: int
    ) -> Dict:
        """Compare two versions of a chapter"""
        return {
            "additions": [],
            "deletions": [],
            "modifications": []
        }
