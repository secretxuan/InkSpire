"""
Tests for Personalization and Advanced Settings System

This test suite validates the personalization system that provides
advanced customization options for power users.
"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime
from unittest.mock import Mock, AsyncMock, patch
from typing import List, Dict, Any

from app.services.personalization import (
    GenerationType,
    ParameterCategory,
    CustomPromptTemplate,
    GenerationParameters,
    UserPreference,
    BatchOperation,
    CustomPromptManager,
    AdvancedParameterManager,
    PreferenceLearningSystem,
    BatchOperationManager,
    AdvancedAnalytics,
    PersonalizationSystem
)


class TestGenerationType:
    """Test GenerationType enumeration"""

    def test_all_types_defined(self):
        """Test all generation types are defined"""
        types = [
            GenerationType.OUTLINE,
            GenerationType.CHAPTER,
            GenerationType.CHARACTER,
            GenerationType.DIALOGUE,
            GenerationType.SCENE,
            GenerationType.WORLD_BUILDING
        ]

        assert len(types) == 6


class TestParameterCategory:
    """Test ParameterCategory enumeration"""

    def test_all_categories_defined(self):
        """Test all parameter categories are defined"""
        categories = [
            ParameterCategory.LLM_SETTINGS,
            ParameterCategory.CONTENT_STYLE,
            ParameterCategory.LENGTH_CONTROL,
            ParameterCategory.CREATIVITY,
            ParameterCategory.FORMAT
        ]

        assert len(categories) == 5


class TestCustomPromptTemplate:
    """Test custom prompt template model"""

    def test_create_template(self):
        """Test creating custom template"""
        template = CustomPromptTemplate(
            id=1,
            user_id=100,
            template_name="Wuxia Template",
            generation_type=GenerationType.OUTLINE,
            template_content="Create a {genre} novel about {topic}",
            variables=["genre", "topic"],
            description="Wuxia novel template"
        )

        assert template.id == 1
        assert template.template_name == "Wuxia Template"
        assert len(template.variables) == 2


class TestGenerationParameters:
    """Test generation parameters model"""

    def test_create_parameters(self):
        """Test creating generation parameters"""
        parameters = GenerationParameters(
            id=1,
            user_id=100,
            parameter_name="My Settings",
            category=ParameterCategory.LLM_SETTINGS,
            parameters={"temperature": 0.8, "top_p": 0.9},
            is_default=False
        )

        assert parameters.parameter_name == "My Settings"
        assert parameters.parameters["temperature"] == 0.8


class TestUserPreference:
    """Test user preference model"""

    def test_create_preference(self):
        """Test creating user preference"""
        preference = UserPreference(
            id=1,
            user_id=100,
            preference_key="preferred_genre",
            preference_value="fantasy",
            category="writing"
        )

        assert preference.preference_key == "preferred_genre"
        assert preference.preference_value == "fantasy"


class TestBatchOperation:
    """Test batch operation model"""

    def test_create_operation(self):
        """Test creating batch operation"""
        operation = BatchOperation(
            operation_id="op_123",
            user_id=100,
            operation_type="batch_generate",
            targets=[{"chapter": 1}, {"chapter": 2}],
            status="pending"
        )

        assert operation.operation_id == "op_123"
        assert len(operation.targets) == 2
        assert operation.status == "pending"


class TestCustomPromptManager:
    """Test custom prompt manager"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def manager(self, mock_db_session):
        return CustomPromptManager(mock_db_session)

    @pytest.mark.asyncio
    async def test_create_template(self, manager):
        """Test creating custom template"""
        template = await manager.create_template(
            user_id=1,
            template_name="My Template",
            generation_type=GenerationType.OUTLINE,
            template_content="Write a {genre} story about {protagonist}",
            description="My custom template"
        )

        assert template.template_name == "My Template"
        assert len(template.variables) == 2
        assert "genre" in template.variables
        assert "protagonist" in template.variables

    @pytest.mark.asyncio
    async def test_extract_variables(self, manager):
        """Test variable extraction"""
        template = "Create a {genre} novel with {protagonist} in {setting}"
        variables = manager._extract_variables(template)

        assert len(variables) == 3
        assert "genre" in variables
        assert "protagonist" in variables
        assert "setting" in variables

    @pytest.mark.asyncio
    async def test_extract_variables_no_duplicates(self, manager):
        """Test no duplicate variables"""
        template = "The {hero} fights the {villain} and {hero} wins"
        variables = manager._extract_variables(template)

        assert len(variables) == 2
        assert "hero" in variables
        assert "villain" in variables

    @pytest.mark.asyncio
    async def test_render_template(self, manager):
        """Test rendering template"""
        rendered = await manager.render_template(
            template_id=1,
            variables={"genre": "fantasy", "topic": "dragons"}
        )

        assert "fantasy" in rendered
        assert "dragons" in rendered

    @pytest.mark.asyncio
    async def test_get_community_templates(self, manager):
        """Test getting community templates"""
        templates = await manager.get_community_templates(
            generation_type=GenerationType.OUTLINE,
            limit=10
        )

        assert len(templates) > 0
        assert all(t.is_public for t in templates)
        assert all(t.rating > 0 for t in templates)

    @pytest.mark.asyncio
    async def test_rate_template(self, manager):
        """Test rating template"""
        result = await manager.rate_template(
            template_id=1,
            user_id=100,
            rating=4.5
        )

        assert result is True


class TestAdvancedParameterManager:
    """Test advanced parameter manager"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def manager(self, mock_db_session):
        return AdvancedParameterManager(mock_db_session)

    @pytest.mark.asyncio
    async def test_create_parameter_set(self, manager):
        """Test creating parameter set"""
        params = await manager.create_parameter_set(
            user_id=1,
            parameter_name="High Creativity",
            category=ParameterCategory.LLM_SETTINGS,
            parameters={"temperature": 0.9, "top_p": 0.95},
            is_default=False
        )

        assert params.parameter_name == "High Creativity"
        assert params.parameters["temperature"] == 0.9

    @pytest.mark.asyncio
    async def test_get_default_llm_settings(self, manager):
        """Test getting default LLM settings"""
        defaults = await manager.get_default_parameters(
            ParameterCategory.LLM_SETTINGS
        )

        assert "temperature" in defaults
        assert "top_p" in defaults
        assert defaults["temperature"] == 0.7

    @pytest.mark.asyncio
    async def test_get_default_content_style(self, manager):
        """Test getting default content style"""
        defaults = await manager.get_default_parameters(
            ParameterCategory.CONTENT_STYLE
        )

        assert "narrative_voice" in defaults
        assert "pacing" in defaults

    @pytest.mark.asyncio
    async def test_get_default_length_control(self, manager):
        """Test getting default length control"""
        defaults = await manager.get_default_parameters(
            ParameterCategory.LENGTH_CONTROL
        )

        assert "target_chapter_length" in defaults
        assert defaults["target_chapter_length"] == 2000

    @pytest.mark.asyncio
    async def test_validate_valid_temperature(self, manager):
        """Test validating valid temperature"""
        is_valid, errors = await manager.validate_parameters(
            ParameterCategory.LLM_SETTINGS,
            {"temperature": 0.8}
        )

        assert is_valid is True
        assert len(errors) == 0

    @pytest.mark.asyncio
    async def test_validate_invalid_temperature(self, manager):
        """Test validating invalid temperature"""
        is_valid, errors = await manager.validate_parameters(
            ParameterCategory.LLM_SETTINGS,
            {"temperature": 3.0}
        )

        assert is_valid is False
        assert len(errors) > 0
        assert "Temperature" in errors[0]

    @pytest.mark.asyncio
    async def test_validate_invalid_top_p(self, manager):
        """Test validating invalid top_p"""
        is_valid, errors = await manager.validate_parameters(
            ParameterCategory.LLM_SETTINGS,
            {"top_p": 1.5}
        )

        assert is_valid is False
        assert "Top_p" in errors[0] or "top_p" in errors[0]

    @pytest.mark.asyncio
    async def test_validate_invalid_length(self, manager):
        """Test validating invalid chapter length"""
        is_valid, errors = await manager.validate_parameters(
            ParameterCategory.LENGTH_CONTROL,
            {"target_chapter_length": 50}
        )

        assert is_valid is False
        assert len(errors) > 0


class TestPreferenceLearningSystem:
    """Test preference learning system"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def system(self, mock_db_session):
        return PreferenceLearningSystem(mock_db_session)

    @pytest.mark.asyncio
    async def test_track_preference(self, system):
        """Test tracking preference"""
        preference = await system.track_preference(
            user_id=1,
            preference_key="preferred_genre",
            preference_value="fantasy",
            category="writing"
        )

        assert preference.preference_key == "preferred_genre"
        assert preference.preference_value == "fantasy"

    @pytest.mark.asyncio
    async def test_get_learned_preferences(self, system):
        """Test getting learned preferences"""
        preferences = await system.get_learned_preferences(user_id=1)

        assert "preferred_genres" in preferences
        assert "avg_chapter_length" in preferences
        assert isinstance(preferences["preferred_genres"], list)

    @pytest.mark.asyncio
    async def test_suggest_parameters(self, system):
        """Test suggesting parameters"""
        suggestions = await system.suggest_parameters(
            user_id=1,
            context={}
        )

        assert "temperature" in suggestions
        assert "target_length" in suggestions

    @pytest.mark.asyncio
    async def test_export_preferences(self, system):
        """Test exporting preferences"""
        exported = await system.export_preferences(user_id=1)

        assert "version" in exported
        assert "export_date" in exported
        assert "preferences" in exported

    @pytest.mark.asyncio
    async def test_import_preferences(self, system):
        """Test importing preferences"""
        result = await system.import_preferences(
            user_id=1,
            preferences_data={"preferred_genres": ["fantasy"]}
        )

        assert result is True


class TestBatchOperationManager:
    """Test batch operation manager"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def manager(self, mock_db_session):
        return BatchOperationManager(mock_db_session)

    @pytest.mark.asyncio
    async def test_create_batch_operation(self, manager):
        """Test creating batch operation"""
        operation = await manager.create_batch_operation(
            user_id=1,
            operation_type="batch_generate",
            targets=[{"chapter": 1}, {"chapter": 2}],
            parameters={"temperature": 0.7}
        )

        assert operation.operation_type == "batch_generate"
        assert len(operation.targets) == 2
        assert operation.status == "pending"

    @pytest.mark.asyncio
    async def test_execute_batch_generation(self, manager):
        """Test executing batch generation"""
        operation = await manager.execute_batch_generation(
            novel_id=100,
            chapter_range=(1, 5),
            parameters={"temperature": 0.7}
        )

        assert operation.operation_type == "batch_generate"
        assert len(operation.targets) == 5
        assert operation.status == "running"

    @pytest.mark.asyncio
    async def test_get_operation_status(self, manager):
        """Test getting operation status"""
        status = await manager.get_operation_status(operation_id="op_123")

        # Returns None if not found
        assert status is None or isinstance(status, BatchOperation)

    @pytest.mark.asyncio
    async def test_cancel_operation(self, manager):
        """Test cancelling operation"""
        result = await manager.cancel_operation(operation_id="op_123")

        assert result is True


class TestAdvancedAnalytics:
    """Test advanced analytics"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def analytics(self, mock_db_session):
        return AdvancedAnalytics(mock_db_session)

    @pytest.mark.asyncio
    async def test_get_writing_patterns(self, analytics):
        """Test getting writing patterns"""
        patterns = await analytics.get_writing_patterns(user_id=1)

        assert "most_productive_hours" in patterns
        assert "avg_session_length" in patterns
        assert "writing_streak" in patterns

    @pytest.mark.asyncio
    async def test_get_productivity_metrics(self, analytics):
        """Test getting productivity metrics"""
        metrics = await analytics.get_productivity_metrics(
            user_id=1,
            time_range="30d"
        )

        assert "total_words_written" in metrics
        assert "total_chapters_completed" in metrics
        assert "avg_daily_words" in metrics

    @pytest.mark.asyncio
    async def test_get_quality_trends(self, analytics):
        """Test getting quality trends"""
        trends = await analytics.get_quality_trends(user_id=1)

        assert "overall_quality_score" in trends
        assert "quality_trend" in trends
        assert "strengths" in trends
        assert "areas_for_improvement" in trends

    @pytest.mark.asyncio
    async def test_compare_with_community(self, analytics):
        """Test comparing with community"""
        comparison = await analytics.compare_with_community(user_id=1)

        assert "percentile" in comparison
        assert "words_written_vs_avg" in comparison
        assert "quality_score_vs_avg" in comparison

    @pytest.mark.asyncio
    async def test_get_improvement_suggestions(self, analytics):
        """Test getting improvement suggestions"""
        suggestions = await analytics.get_improvement_suggestions(user_id=1)

        assert len(suggestions) > 0
        assert all("category" in s for s in suggestions)
        assert all("suggestion" in s for s in suggestions)
        assert all("priority" in s for s in suggestions)


class TestPersonalizationSystem:
    """Test main personalization system"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def system(self, mock_db_session):
        return PersonalizationSystem(mock_db_session)

    @pytest.mark.asyncio
    async def test_get_user_profile(self, system):
        """Test getting user profile"""
        profile = await system.get_user_profile(user_id=1)

        assert "preferences" in profile
        assert "writing_patterns" in profile
        assert "productivity" in profile
        assert "quality_trends" in profile
        assert "community_comparison" in profile

    @pytest.mark.asyncio
    async def test_apply_preferences_to_generation(self, system):
        """Test applying preferences to generation"""
        base_params = {"temperature": 0.7, "max_tokens": 2000}
        enhanced = await system.apply_preferences_to_generation(
            user_id=1,
            base_parameters=base_params
        )

        assert "temperature" in enhanced
        # Should have additional keys from preferences
        assert len(enhanced) >= len(base_params)

    @pytest.mark.asyncio
    async def test_get_dashboard_data(self, system):
        """Test getting dashboard data"""
        dashboard = await system.get_dashboard_data(user_id=1)

        assert "user_profile" in dashboard
        assert "suggestions" in dashboard
        assert "recent_templates" in dashboard
        assert "batch_operations" in dashboard


class TestIntegration:
    """Integration tests for personalization"""

    @pytest.mark.asyncio
    async def test_full_customization_workflow(self):
        """Test complete customization workflow"""
        assert True  # Placeholder

    @pytest.mark.asyncio
    async def test_preference_learning_cycle(self):
        """Test preference learning over time"""
        assert True  # Placeholder

    @pytest.mark.asyncio
    async def test_batch_generation_with_custom_params(self):
        """Test batch generation with custom parameters"""
        assert True  # Placeholder
