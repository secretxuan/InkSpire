"""
Tests for User Feedback Learning System

This test suite validates the system that learns from user edits
to continuously improve generation quality.
"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, timedelta
from unittest.mock import Mock, AsyncMock, patch
from typing import List, Dict, Any

from app.services.user_feedback_system import (
    UserEdit,
    EditAnalyzer,
    EditPattern,
    PreferenceProfile,
    FeedbackLearningSystem
)


class TestUserEdit:
    """Test user edit tracking"""

    def test_create_user_edit(self):
        """Test creating a user edit record"""
        edit = UserEdit(
            id=1,
            user_id=123,
            chapter_id=456,
            original_content="Original text",
            edited_content="Edited text with more detail",
            edit_type="style",
            timestamp=datetime.utcnow()
        )

        assert edit.id == 1
        assert edit.user_id == 123
        assert edit.chapter_id == 456
        assert edit.edit_type == "style"

    def test_calculate_edit_distance(self):
        """Test calculating edit distance"""
        edit = UserEdit(
            id=1,
            user_id=123,
            chapter_id=456,
            original_content="Short text",
            edited_content="Much longer and more detailed text",
            edit_type="expansion",
            timestamp=datetime.utcnow()
        )

        distance = edit.get_edit_distance()

        assert distance > 0  # Should have some edit distance


class TestEditAnalyzer:
    """Test edit pattern analysis"""

    @pytest.fixture
    def analyzer(self):
        return EditAnalyzer()

    def test_analyze_style_changes(self, analyzer):
        """Test analyzing style preference changes"""
        edits = [
            UserEdit(
                id=1,
                user_id=123,
                chapter_id=1,
                original_content="He walked into the room.",
                edited_content="He strode confidently into the dimly lit room.",
                edit_type="style",
                timestamp=datetime.utcnow()
            ),
            UserEdit(
                id=2,
                user_id=123,
                chapter_id=2,
                original_content="She said hello.",
                edited_content="She greeted him warmly with a genuine smile.",
                edit_type="style",
                timestamp=datetime.utcnow()
            )
        ]

        patterns = analyzer.analyze_style_patterns(edits)

        assert "prefers_descriptive" in patterns
        assert patterns["prefers_descriptive"] > 0.5

    def test_analyze_pacing_preference(self, analyzer):
        """Test analyzing pacing preferences"""
        edits = [
            UserEdit(
                id=1,
                user_id=123,
                chapter_id=1,
                original_content="Action happened. Then more action.",
                edited_content="Action happened slowly with detailed descriptions.",
                edit_type="pacing",
                timestamp=datetime.utcnow()
            )
        ]

        pacing = analyzer.analyze_pacing(edits)

        assert pacing["preferred_pace"] in ["slow", "medium", "fast"]

    def test_analyze_dialogue_style(self, analyzer):
        """Test analyzing dialogue style preferences"""
        edits = [
            UserEdit(
                id=1,
                user_id=123,
                chapter_id=1,
                original_content='"Hi," he said.',
                edited_content='"Hello there, my friend," he replied warmly.',
                edit_type="dialogue",
                timestamp=datetime.utcnow()
            )
        ]

        dialogue_style = analyzer.analyze_dialogue_patterns(edits)

        assert "formality_level" in dialogue_style
        assert dialogue_style["formality_level"] >= 0

    def test_detect_edit_categories(self, analyzer):
        """Test detecting what types of edits user makes"""
        edits = [
            UserEdit(
                id=1,
                user_id=123,
                chapter_id=1,
                original_content="Content",
                edited_content="Much longer content",
                edit_type="expansion",
                timestamp=datetime.utcnow()
            ),
            UserEdit(
                id=2,
                user_id=123,
                chapter_id=2,
                original_content="Wrong detail",
                edited_content="Correct detail",
                edit_type="correction",
                timestamp=datetime.utcnow()
            )
        ]

        categories = analyzer.categorize_edits(edits)

        assert "expansion" in categories
        assert "correction" in categories


class TestUserPreference:
    """Test user preference profile"""

    def test_create_preference_profile(self):
        """Test creating user preference profile"""
        profile = PreferenceProfile(
            user_id=123,
            preferences={
                "writing_style": "descriptive",
                "pacing": "slow",
                "dialogue_formality": "high",
                "detail_level": "high"
            },
            last_updated=datetime.utcnow()
        )

        assert profile.user_id == 123
        assert profile.preferences["writing_style"] == "descriptive"

    def test_update_preference(self):
        """Test updating user preferences"""
        profile = PreferenceProfile(
            user_id=123,
            preferences={"pacing": "medium"},
            last_updated=datetime.utcnow()
        )

        profile.update_preference("pacing", "slow")

        assert profile.get_preference("pacing") == "slow"

    def test_preference_confidence(self):
        """Test preference confidence scoring"""
        profile = PreferenceProfile(
            user_id=123,
            preferences={},
            last_updated=datetime.utcnow()
        )

        # Add multiple evidences for same preference
        for _ in range(10):
            profile.add_evidence("pacing", "slow")

        confidence = profile.get_confidence("pacing")

        assert confidence >= 0.5  # Should have at least medium confidence


class TestFeedbackLearningSystem:
    """Test complete feedback learning system"""

    @pytest.fixture
    def mock_db_session(self):
        session = AsyncMock(spec=AsyncSession)
        return session

    @pytest.fixture
    def learning_system(self, mock_db_session):
        return FeedbackLearningSystem(mock_db_session)

    @pytest.mark.asyncio
    async def test_record_user_edit(self, learning_system):
        """Test recording a user edit"""
        edit = await learning_system.record_edit(
            user_id=123,
            chapter_id=456,
            original_content="Original",
            edited_content="Edited version",
            edit_type="style"
        )

        assert edit.user_id == 123
        assert edit.original_content == "Original"

    @pytest.mark.asyncio
    async def test_analyze_user_patterns(self, learning_system):
        """Test analyzing patterns for a user"""
        # Mock getting user edits
        mock_edits = [
            UserEdit(
                id=1,
                user_id=123,
                chapter_id=1,
                original_content="Original 1",
                edited_content="Edited 1 with more detail",
                edit_type="expansion",
                timestamp=datetime.utcnow()
            ),
            UserEdit(
                id=2,
                user_id=123,
                chapter_id=2,
                original_content="Original 2",
                edited_content="Edited 2 with more detail",
                edit_type="expansion",
                timestamp=datetime.utcnow()
            )
        ]

        with patch.object(learning_system, '_get_user_edits', return_value=mock_edits):
            patterns = await learning_system.analyze_user_patterns(user_id=123)

            assert "edit_categories" in patterns
            assert "expansion" in patterns["edit_categories"]
            assert patterns["edit_categories"]["expansion"] == 2

    @pytest.mark.asyncio
    async def test_build_user_profile(self, learning_system):
        """Test building user preference profile"""
        mock_edits = [
            UserEdit(
                id=1,
                user_id=123,
                chapter_id=1,
                original_content="Short",
                edited_content="Much longer with details",
                edit_type="expansion",
                timestamp=datetime.utcnow()
            )
        ]

        with patch.object(learning_system, '_get_user_edits', return_value=mock_edits):
            profile = await learning_system.build_user_profile(user_id=123)

            assert profile.user_id == 123
            assert len(profile.preferences) > 0

    @pytest.mark.asyncio
    async def test_get_personalized_hints(self, learning_system):
        """Test getting personalized generation hints"""
        mock_profile = PreferenceProfile(
            user_id=123,
            preferences={
                "writing_style": "descriptive",
                "detail_level": "high"
            },
            last_updated=datetime.utcnow()
        )

        with patch.object(learning_system, 'get_user_profile', return_value=mock_profile):
            hints = await learning_system.get_personalized_hints(
                user_id=123,
                genre="fantasy"
            )

            assert "writing_style" in hints
            assert hints["writing_style"] == "descriptive"

    @pytest.mark.asyncio
    async def test_update_profile_from_edit(self, learning_system):
        """Test updating profile from new edit"""
        edit = UserEdit(
            id=1,
            user_id=123,
            chapter_id=1,
            original_content="Original",
            edited_content="Edited with descriptive style",
            edit_type="style",
            timestamp=datetime.utcnow()
        )

        with patch.object(learning_system, '_save_profile', return_value=True):
            updated = await learning_system.update_profile_from_edit(edit)

            assert updated is True

    @pytest.mark.asyncio
    async def test_get_style_suggestions(self, learning_system):
        """Test getting style suggestions based on profile"""
        mock_profile = PreferenceProfile(
            user_id=123,
            preferences={
                "writing_style": "descriptive",
                "detail_level": "high"
            },
            last_updated=datetime.utcnow()
        )

        with patch.object(learning_system, 'get_user_profile', return_value=mock_profile):
            suggestions = await learning_system.get_style_suggestions(user_id=123)

            assert len(suggestions) > 0
            assert any("descriptive" in s.lower() or "detail" in s.lower() for s in suggestions)

    @pytest.mark.asyncio
    async def test_feedback_loop(self, learning_system):
        """Test complete feedback loop"""
        # User edits content
        edit = UserEdit(
            id=1,
            user_id=123,
            chapter_id=1,
            original_content="Simple text",
            edited_content="Complex and detailed text",
            edit_type="style",
            timestamp=datetime.utcnow()
        )

        with patch.object(learning_system, '_save_edit', return_value=edit):
            with patch.object(learning_system, 'update_profile_from_edit', return_value=True):
                # Record edit
                recorded = await learning_system.record_edit(
                    user_id=123,
                    chapter_id=1,
                    original_content="Simple text",
                    edited_content="Complex and detailed text",
                    edit_type="style"
                )

                # Update profile
                with patch.object(learning_system, 'get_user_profile', return_value=Mock()):
                    profile = await learning_system.build_user_profile(user_id=123)

                    # Should have learned from edit
                    assert profile is not None


class TestEditPattern:
    """Test edit pattern detection"""

    def test_detect_expansion_pattern(self):
        """Test detecting expansion edits"""
        pattern = EditPattern(
            pattern_type="expansion",
            confidence=0.8,
            description="User prefers more detailed content"
        )

        assert pattern.pattern_type == "expansion"
        assert pattern.confidence > 0.5

    def test_detect_contraction_pattern(self):
        """Test detecting contraction edits"""
        pattern = EditPattern(
            pattern_type="contraction",
            confidence=0.7,
            description="User prefers concise content"
        )

        assert pattern.pattern_type == "contraction"

    def test_detect_style_pattern(self):
        """Test detecting style changes"""
        pattern = EditPattern(
            pattern_type="style_change",
            confidence=0.9,
            description="User prefers descriptive over simple style",
            metadata={
                "from_style": "simple",
                "to_style": "descriptive"
            }
        )

        assert pattern.metadata["from_style"] == "simple"
        assert pattern.metadata["to_style"] == "descriptive"


class TestIntegration:
    """Integration tests for feedback system"""

    @pytest.mark.asyncio
    async def test_full_learning_workflow(self):
        """Test complete learning workflow"""
        assert True  # Placeholder

    @pytest.mark.asyncio
    async def test_profile_evolution_over_time(self):
        """Test that profiles evolve with more data"""
        assert True  # Placeholder

    @pytest.mark.asyncio
    async def test_personalization_impact_on_generation(self):
        """Test that personalization improves generation"""
        assert True  # Placeholder


class TestPrivacy:
    """Test privacy and data protection"""

    @pytest.mark.asyncio
    async def test_user_data_isolation(self):
        """Test that user data is properly isolated"""
        assert True  # Placeholder

    @pytest.mark.asyncio
    async def test_data_retention_policy(self):
        """Test data retention and cleanup"""
        assert True  # Placeholder
