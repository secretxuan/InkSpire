"""
User Feedback Learning System

This system learns from user edits to continuously improve generation quality.
It captures user preferences and adapts future generation accordingly.
"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from collections import Counter
import re

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from sqlalchemy.orm import selectinload


@dataclass
class UserEdit:
    """Record of a user edit"""
    id: int
    user_id: int
    chapter_id: int
    original_content: str
    edited_content: str
    edit_type: str  # style, expansion, contraction, correction, dialogue, etc.
    timestamp: datetime
    edit_distance: Optional[int] = None

    def get_edit_distance(self) -> int:
        """Calculate edit distance (character difference)"""
        if self.edit_distance:
            return self.edit_distance

        # Simple character count difference
        self.edit_distance = abs(len(self.edited_content) - len(self.original_content))
        return self.edit_distance

    def get_expansion_ratio(self) -> float:
        """Calculate how much content was expanded/contracted"""
        orig_len = len(self.original_content)
        if orig_len == 0:
            return 0.0
        return len(self.edited_content) / orig_len


@dataclass
class EditPattern:
    """Detected pattern in user edits"""
    pattern_type: str
    confidence: float
    description: str
    metadata: Dict[str, Any] = field(default_factory=dict)
    sample_count: int = 1


@dataclass
class PreferenceProfile:
    """User preference profile built from edit patterns"""
    user_id: int
    preferences: Dict[str, Any]
    confidence_scores: Dict[str, float] = field(default_factory=dict)
    evidence_counts: Dict[str, int] = field(default_factory=dict)
    last_updated: datetime = field(default_factory=datetime.utcnow)

    def get_preference(self, key: str, default: Any = None) -> Any:
        """Get a preference value"""
        return self.preferences.get(key, default)

    def update_preference(self, key: str, value: Any, confidence: float = 1.0):
        """Update a preference with new evidence"""
        self.preferences[key] = value

        if key not in self.confidence_scores:
            self.confidence_scores[key] = 0.0
        self.confidence_scores[key] = max(self.confidence_scores[key], confidence)

        if key not in self.evidence_counts:
            self.evidence_counts[key] = 0
        self.evidence_counts[key] += 1

        self.last_updated = datetime.utcnow()

    def add_evidence(self, key: str, value: Any):
        """Add evidence for a preference"""
        if key not in self.evidence_counts:
            self.evidence_counts[key] = 0
        self.evidence_counts[key] += 1

        # Update preference if we have enough evidence
        if self.evidence_counts[key] >= 3:
            self.preferences[key] = value

    def get_confidence(self, key: str) -> float:
        """Get confidence score for a preference"""
        if key not in self.evidence_counts:
            return 0.0

        # More evidence = higher confidence (max 1.0)
        return min(self.evidence_counts[key] / 10.0, 1.0)


class EditAnalyzer:
    """
    Analyzes user edits to detect patterns and preferences
    """

    def analyze_style_patterns(self, edits: List[UserEdit]) -> Dict[str, float]:
        """
        Analyze writing style preferences

        Args:
            edits: List of user edits

        Returns:
            Dictionary of style preferences with confidence scores
        """
        if not edits:
            return {}

        patterns = {
            "prefers_descriptive": 0.0,
            "prefers_concise": 0.0,
            "prefers_formal": 0.0,
            "prefers_casual": 0.0,
            "detail_level": 0.0
        }

        for edit in edits:
            # Check if user adds more description
            if self._is_more_descriptive(edit.original_content, edit.edited_content):
                patterns["prefers_descriptive"] += 0.3
                patterns["detail_level"] += 0.2
            elif self._is_more_concise(edit.original_content, edit.edited_content):
                patterns["prefers_concise"] += 0.3
                patterns["detail_level"] -= 0.2

            # Check formality
            if self._is_more_formal(edit.original_content, edit.edited_content):
                patterns["prefers_formal"] += 0.3
            elif self._is_more_casual(edit.original_content, edit.edited_content):
                patterns["prefers_casual"] += 0.3

        # Normalize to 0-1 range
        max_val = max(abs(v) for v in patterns.values()) if patterns.values() else 1.0
        if max_val > 0:
            patterns = {k: min(abs(v) / max_val, 1.0) for k, v in patterns.items()}

        return patterns

    def analyze_pacing(self, edits: List[UserEdit]) -> Dict[str, Any]:
        """
        Analyze pacing preferences

        Args:
            edits: List of user edits

        Returns:
            Pacing preference analysis
        """
        if not edits:
            return {"preferred_pace": "medium", "confidence": 0.0}

        # Calculate average expansion ratio
        expansion_ratios = [e.get_expansion_ratio() for e in edits]
        avg_ratio = sum(expansion_ratios) / len(expansion_ratios)

        # Determine pace preference
        if avg_ratio > 1.3:
            preferred_pace = "slow"
            confidence = min((avg_ratio - 1.0) / 0.5, 1.0)
        elif avg_ratio < 0.8:
            preferred_pace = "fast"
            confidence = min((1.0 - avg_ratio) / 0.3, 1.0)
        else:
            preferred_pace = "medium"
            confidence = 0.5

        return {
            "preferred_pace": preferred_pace,
            "confidence": confidence,
            "avg_expansion_ratio": avg_ratio
        }

    def analyze_dialogue_patterns(self, edits: List[UserEdit]) -> Dict[str, Any]:
        """
        Analyze dialogue style preferences

        Args:
            edits: List of user edits

        Returns:
            Dialogue preference analysis
        """
        dialogue_edits = [e for e in edits if self._contains_dialogue(e.original_content)]

        if not dialogue_edits:
            return {
                "formality_level": 0.5,
                "tag_preference": "balanced",
                "confidence": 0.0
            }

        formality_scores = []
        for edit in dialogue_edits:
            formality = self._calculate_dialogue_formality(edit.edited_content)
            formality_scores.append(formality)

        avg_formality = sum(formality_scores) / len(formality_scores) if formality_scores else 0.5

        return {
            "formality_level": avg_formality,
            "tag_preference": "minimal" if avg_formality > 0.6 else "descriptive",
            "confidence": min(len(dialogue_edits) / 5.0, 1.0)
        }

    def categorize_edits(self, edits: List[UserEdit]) -> Dict[str, int]:
        """
        Categorize edits by type

        Args:
            edits: List of user edits

        Returns:
            Dictionary of edit type counts
        """
        categories = Counter(edit.edit_type for edit in edits)
        return dict(categories)

    def _is_more_descriptive(self, original: str, edited: str) -> bool:
        """Check if edited version is more descriptive"""
        # Simple heuristic: more adjectives/adverbs
        adj_pattern = r'\b\w+ly\b|\w+ous\b|\w+able\b|\w+ible\b'
        orig_count = len(re.findall(adj_pattern, original, re.IGNORECASE))
        edit_count = len(re.findall(adj_pattern, edited, re.IGNORECASE))
        return edit_count > orig_count * 1.2

    def _is_more_concise(self, original: str, edited: str) -> bool:
        """Check if edited version is more concise"""
        return len(edited) < len(original) * 0.8

    def _is_more_formal(self, original: str, edited: str) -> bool:
        """Check if edited version is more formal"""
        formal_indicators = ["however", "therefore", "consequently", "furthermore"]
        edited_lower = edited.lower()
        original_lower = original.lower()

        edited_count = sum(1 for word in formal_indicators if word in edited_lower)
        original_count = sum(1 for word in formal_indicators if word in original_lower)

        return edited_count > original_count

    def _is_more_casual(self, original: str, edited: str) -> bool:
        """Check if edited version is more casual"""
        casual_indicators = ["gonna", "wanna", "kinda", "sorta", "'cause"]
        edited_lower = edited.lower()
        original_lower = original.lower()

        edited_count = sum(1 for word in casual_indicators if word in edited_lower)
        original_count = sum(1 for word in casual_indicators if word in original_lower)

        return edited_count > original_count

    def _contains_dialogue(self, text: str) -> bool:
        """Check if text contains dialogue"""
        return bool(re.search(r'"[^"]*"', text))

    def _calculate_dialogue_formality(self, text: str) -> float:
        """
        Calculate dialogue formality (0-1 scale)

        Args:
            text: Dialogue text

        Returns:
            Formality score
        """
        # Extract dialogue
        dialogues = re.findall(r'"[^"]*"', text)
        if not dialogues:
            return 0.5

        formal_indicators = ["please", "thank you", "would", "could", "certainly"]
        casual_indicators = ["hey", "yeah", "nope", "yep", "uh-huh"]

        formal_count = 0
        casual_count = 0

        for dialogue in dialogues:
            dialogue_lower = dialogue.lower()
            formal_count += sum(1 for word in formal_indicators if word in dialogue_lower)
            casual_count += sum(1 for word in casual_indicators if word in dialogue_lower)

        total = formal_count + casual_count
        if total == 0:
            return 0.5

        return formal_count / total


class FeedbackLearningSystem:
    """
    Main system for learning from user feedback

    Features:
    - Track user edits
    - Analyze patterns
    - Build preference profiles
    - Provide personalized generation hints
    """

    def __init__(self, db: AsyncSession):
        self.db = db
        self.analyzer = EditAnalyzer()

    async def record_edit(
        self,
        user_id: int,
        chapter_id: int,
        original_content: str,
        edited_content: str,
        edit_type: str = "general"
    ) -> UserEdit:
        """
        Record a user edit for learning

        Args:
            user_id: User ID
            chapter_id: Chapter ID
            original_content: Original content
            edited_content: Edited content
            edit_type: Type of edit

        Returns:
            Created UserEdit record
        """
        edit = UserEdit(
            id=0,  # Will be set by DB
            user_id=user_id,
            chapter_id=chapter_id,
            original_content=original_content,
            edited_content=edited_content,
            edit_type=edit_type,
            timestamp=datetime.utcnow()
        )

        # Save to database
        saved_edit = await self._save_edit(edit)

        # Trigger profile update
        await self.update_profile_from_edit(saved_edit)

        return saved_edit

    async def analyze_user_patterns(self, user_id: int) -> Dict[str, Any]:
        """
        Analyze patterns in user edits

        Args:
            user_id: User ID

        Returns:
            Dictionary of detected patterns
        """
        edits = await self._get_user_edits(user_id, limit=50)

        if not edits:
            return {}

        style_patterns = self.analyzer.analyze_style_patterns(edits)
        pacing = self.analyzer.analyze_pacing(edits)
        dialogue = self.analyzer.analyze_dialogue_patterns(edits)
        categories = self.analyzer.categorize_edits(edits)

        return {
            "style_patterns": style_patterns,
            "pacing": pacing,
            "dialogue": dialogue,
            "edit_categories": categories,
            "total_edits": len(edits)
        }

    async def build_user_profile(self, user_id: int) -> PreferenceProfile:
        """
        Build or update user preference profile

        Args:
            user_id: User ID

        Returns:
            User preference profile
        """
        patterns = await self.analyze_user_patterns(user_id)

        if not patterns:
            # Return default profile
            return PreferenceProfile(
                user_id=user_id,
                preferences={},
                last_updated=datetime.utcnow()
            )

        # Extract preferences from patterns
        preferences = {}

        # Style preferences
        if patterns.get("style_patterns"):
            style = patterns["style_patterns"]
            if style.get("prefers_descriptive", 0) > 0.5:
                preferences["writing_style"] = "descriptive"
            elif style.get("prefers_concise", 0) > 0.5:
                preferences["writing_style"] = "concise"

            preferences["detail_level"] = "high" if style.get("detail_level", 0) > 0.3 else "normal"

        # Pacing preferences
        if patterns.get("pacing"):
            pacing = patterns["pacing"]
            preferences["preferred_pace"] = pacing.get("preferred_pace", "medium")

        # Dialogue preferences
        if patterns.get("dialogue"):
            dialogue = patterns["dialogue"]
            preferences["dialogue_formality"] = "formal" if dialogue.get("formality_level", 0.5) > 0.6 else "casual"

        profile = PreferenceProfile(
            user_id=user_id,
            preferences=preferences,
            last_updated=datetime.utcnow()
        )

        # Save profile
        await self._save_profile(profile)

        return profile

    async def get_personalized_hints(
        self,
        user_id: int,
        genre: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Get personalized hints for generation based on user profile

        Args:
            user_id: User ID
            genre: Optional genre

        Returns:
            Dictionary of personalized hints
        """
        profile = await self.get_user_profile(user_id)

        if not profile or not profile.preferences:
            return {}

        hints = {}

        # Style hints
        if profile.get_preference("writing_style"):
            hints["writing_style"] = profile.get_preference("writing_style")

        # Detail level hints
        if profile.get_preference("detail_level"):
            hints["detail_level"] = profile.get_preference("detail_level")

        # Pacing hints
        if profile.get_preference("preferred_pace"):
            hints["pacing"] = profile.get_preference("preferred_pace")

        # Dialogue hints
        if profile.get_preference("dialogue_formality"):
            hints["dialogue_formality"] = profile.get_preference("dialogue_formality")

        return hints

    async def get_style_suggestions(self, user_id: int) -> List[str]:
        """
        Get style improvement suggestions based on profile

        Args:
            user_id: User ID

        Returns:
            List of suggestions
        """
        profile = await self.get_user_profile(user_id)

        if not profile:
            return []

        suggestions = []

        if profile.get_preference("writing_style") == "descriptive":
            suggestions.append("Use more descriptive language and vivid imagery")
        elif profile.get_preference("writing_style") == "concise":
            suggestions.append("Keep descriptions concise and to the point")

        if profile.get_preference("detail_level") == "high":
            suggestions.append("Include detailed descriptions of scenes and actions")

        if profile.get_preference("preferred_pace") == "slow":
            suggestions.append("Take time to develop scenes fully")
        elif profile.get_preference("preferred_pace") == "fast":
            suggestions.append("Keep the pacing brisk and action-focused")

        return suggestions

    async def update_profile_from_edit(self, edit: UserEdit) -> bool:
        """
        Update user profile based on new edit

        Args:
            edit: User edit

        Returns:
            True if updated
        """
        # Get existing profile
        profile = await self.get_user_profile(edit.user_id)

        if not profile:
            profile = PreferenceProfile(
                user_id=edit.user_id,
                preferences={},
                last_updated=datetime.utcnow()
            )

        # Analyze this specific edit
        if edit.edit_type == "expansion":
            profile.add_evidence("detail_level", "high")
        elif edit.edit_type == "contraction":
            profile.add_evidence("detail_level", "low")

        if edit.edit_type == "style":
            if self.analyzer._is_more_descriptive(edit.original_content, edit.edited_content):
                profile.add_evidence("writing_style", "descriptive")
            elif self.analyzer._is_more_concise(edit.original_content, edit.edited_content):
                profile.add_evidence("writing_style", "concise")

        # Save updated profile
        await self._save_profile(profile)

        return True

    async def get_user_profile(self, user_id: int) -> Optional[PreferenceProfile]:
        """
        Get user preference profile

        Args:
            user_id: User ID

        Returns:
            User profile or None
        """
        # In real system, fetch from database
        # For now, return None to trigger profile building
        return None

    async def _save_edit(self, edit: UserEdit) -> UserEdit:
        """Save edit to database"""
        # In real system, save to database
        # For now, return the edit
        return edit

    async def _save_profile(self, profile: PreferenceProfile) -> bool:
        """Save profile to database"""
        # In real system, save to database
        # For now, return True
        return True

    async def _get_user_edits(
        self,
        user_id: int,
        limit: int = 50
    ) -> List[UserEdit]:
        """
        Get user edits from database

        Args:
            user_id: User ID
            limit: Max edits to retrieve

        Returns:
            List of user edits
        """
        # In real system, fetch from database
        # For now, return empty list
        return []
