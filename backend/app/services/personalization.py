"""
Personalization and Advanced Settings System

This system provides advanced customization options for power users,
including custom prompt templates, generation parameters, and preferences.
"""

from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import json

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, func, desc


class GenerationType(str, Enum):
    """Types of generation customization"""
    OUTLINE = "outline"
    CHAPTER = "chapter"
    CHARACTER = "character"
    DIALOGUE = "dialogue"
    SCENE = "scene"
    WORLD_BUILDING = "world_building"


class ParameterCategory(str, Enum):
    """Categories of generation parameters"""
    LLM_SETTINGS = "llm_settings"
    CONTENT_STYLE = "content_style"
    LENGTH_CONTROL = "length_control"
    CREATIVITY = "creativity"
    FORMAT = "format"


@dataclass
class CustomPromptTemplate:
    """User-defined prompt template"""
    id: int
    user_id: int
    template_name: str
    generation_type: GenerationType
    template_content: str
    variables: List[str] = field(default_factory=list)  # e.g., ["{genre}", "{protagonist}"]
    description: str = ""
    is_public: bool = False  # Share with community
    usage_count: int = 0
    rating: float = 0.0
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class GenerationParameters:
    """Advanced generation parameters"""
    id: int
    user_id: int
    parameter_name: str
    category: ParameterCategory
    parameters: Dict[str, Any] = field(default_factory=dict)
    is_default: bool = False
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class UserPreference:
    """User preference for generation behavior"""
    id: int
    user_id: int
    preference_key: str
    preference_value: Any
    category: str
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class BatchOperation:
    """Batch operation request"""
    operation_id: str
    user_id: int
    operation_type: str  # "batch_generate", "batch_edit", "batch_analyze"
    targets: List[Dict[str, Any]] = field(default_factory=list)
    parameters: Dict[str, Any] = field(default_factory=dict)
    status: str = "pending"  # pending, running, completed, failed
    progress: int = 0  # 0-100
    results: List[Dict[str, Any]] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.utcnow)


class CustomPromptManager:
    """
    Manage custom prompt templates

    Features:
    - Create and store custom templates
    - Template variable system
    - Template sharing
    - Template rating
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_template(
        self,
        user_id: int,
        template_name: str,
        generation_type: GenerationType,
        template_content: str,
        description: str = "",
        is_public: bool = False
    ) -> CustomPromptTemplate:
        """
        Create custom prompt template

        Args:
            user_id: User ID
            template_name: Template name
            generation_type: Type of generation
            template_content: Template content with variables
            description: Template description
            is_public: Share with community

        Returns:
            Created template
        """
        # Extract variables from template
        variables = self._extract_variables(template_content)

        return CustomPromptTemplate(
            id=0,
            user_id=user_id,
            template_name=template_name,
            generation_type=generation_type,
            template_content=template_content,
            variables=variables,
            description=description,
            is_public=is_public
        )

    def _extract_variables(self, template: str) -> List[str]:
        """Extract variables from template"""
        import re
        variables = re.findall(r'\{(\w+)\}', template)
        return list(set(variables))

    async def render_template(
        self,
        template_id: int,
        variables: Dict[str, Any]
    ) -> str:
        """
        Render template with variables

        Args:
            template_id: Template ID
            variables: Variable values

        Returns:
            Rendered prompt
        """
        # In production, fetch from database
        # For now, return example
        return "Generate a {genre} novel about {topic}".format(**variables)

    async def get_community_templates(
        self,
        generation_type: Optional[GenerationType] = None,
        sort_by: str = "rating",
        limit: int = 10
    ) -> List[CustomPromptTemplate]:
        """
        Get community-shared templates

        Args:
            generation_type: Filter by type
            sort_by: Sort by rating/usage
            limit: Max results

        Returns:
            List of templates
        """
        # In production, query database
        return [
            CustomPromptTemplate(
                id=1,
                user_id=999,
                template_name="Wuxia Outline Template",
                generation_type=GenerationType.OUTLINE,
                template_content="Create a wuxia novel outline with {protagonist} in {setting}",
                variables=["protagonist", "setting"],
                description="Traditional wuxia novel outline structure",
                is_public=True,
                usage_count=150,
                rating=4.8
            ),
            CustomPromptTemplate(
                id=2,
                user_id=888,
                template_name="Romance Character Template",
                generation_type=GenerationType.CHARACTER,
                template_content="Create a romance protagonist who is {personality} and wants {goal}",
                variables=["personality", "goal"],
                description="Character template for romance novels",
                is_public=True,
                usage_count=200,
                rating=4.6
            )
        ]

    async def rate_template(
        self,
        template_id: int,
        user_id: int,
        rating: float
    ) -> bool:
        """
        Rate a template

        Args:
            template_id: Template ID
            user_id: User ID
            rating: Rating 1-5

        Returns:
            True if rated
        """
        # In production, update database
        return True


class AdvancedParameterManager:
    """
    Manage advanced generation parameters

    Features:
    - LLM settings (temperature, top_p, etc.)
    - Content style settings
    - Length control
    - Creativity settings
    - Format settings
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_parameter_set(
        self,
        user_id: int,
        parameter_name: str,
        category: ParameterCategory,
        parameters: Dict[str, Any],
        is_default: bool = False
    ) -> GenerationParameters:
        """
        Create parameter set

        Args:
            user_id: User ID
            parameter_name: Parameter set name
            category: Parameter category
            parameters: Parameter values
            is_default: Set as default

        Returns:
            Created parameters
        """
        return GenerationParameters(
            id=0,
            user_id=user_id,
            parameter_name=parameter_name,
            category=category,
            parameters=parameters,
            is_default=is_default
        )

    async def get_default_parameters(
        self,
        category: ParameterCategory
    ) -> Dict[str, Any]:
        """
        Get default parameters for category

        Args:
            category: Parameter category

        Returns:
            Default parameters
        """
        defaults = {
            ParameterCategory.LLM_SETTINGS: {
                "temperature": 0.7,
                "top_p": 0.9,
                "max_tokens": 2000,
                "frequency_penalty": 0.0,
                "presence_penalty": 0.0
            },
            ParameterCategory.CONTENT_STYLE: {
                "narrative_voice": "third_person",
                "pacing": "balanced",
                "description_density": "medium",
                "dialogue_ratio": 0.3
            },
            ParameterCategory.LENGTH_CONTROL: {
                "target_chapter_length": 2000,
                "min_length": 1500,
                "max_length": 3000,
                "flexibility": 0.2
            },
            ParameterCategory.CREATIVITY: {
                "originality": 0.7,
                "convention_adherence": 0.5,
                "surprise_factor": 0.6
            },
            ParameterCategory.FORMAT: {
                "paragraph_style": "standard",
                "dialogue_format": "standard",
                "chapter_numbering": "numeric"
            }
        }

        return defaults.get(category, {})

    async def validate_parameters(
        self,
        category: ParameterCategory,
        parameters: Dict[str, Any]
    ) -> Tuple[bool, List[str]]:
        """
        Validate parameters

        Args:
            category: Parameter category
            parameters: Parameters to validate

        Returns:
            (is_valid, error_messages)
        """
        errors = []

        if category == ParameterCategory.LLM_SETTINGS:
            if "temperature" in parameters:
                if not 0 <= parameters["temperature"] <= 2:
                    errors.append("Temperature must be between 0 and 2")
            if "top_p" in parameters:
                if not 0 <= parameters["top_p"] <= 1:
                    errors.append("Top_p must be between 0 and 1")

        elif category == ParameterCategory.LENGTH_CONTROL:
            if "target_chapter_length" in parameters:
                if parameters["target_chapter_length"] < 100:
                    errors.append("Target length must be at least 100")

        return len(errors) == 0, errors


class PreferenceLearningSystem:
    """
    Learn and adapt to user preferences

    Features:
    - Preference tracking
    - Pattern recognition
    - Automatic adjustment suggestions
    - Preference export/import
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def track_preference(
        self,
        user_id: int,
        preference_key: str,
        preference_value: Any,
        category: str
    ) -> UserPreference:
        """
        Track user preference

        Args:
            user_id: User ID
            preference_key: Preference key
            preference_value: Preference value
            category: Preference category

        Returns:
            Created preference
        """
        return UserPreference(
            id=0,
            user_id=user_id,
            preference_key=preference_key,
            preference_value=preference_value,
            category=category
        )

    async def get_learned_preferences(
        self,
        user_id: int
    ) -> Dict[str, Any]:
        """
        Get learned preferences for user

        Args:
            user_id: User ID

        Returns:
            Learned preferences
        """
        # In production, analyze user behavior
        return {
            "preferred_genres": ["fantasy", "wuxia"],
            "avg_chapter_length": 2500,
            "preferred_narrative_voice": "third_person",
            "favorite_time_to_write": "evening",
            "common_themes": ["adventure", "friendship"]
        }

    async def suggest_parameters(
        self,
        user_id: int,
        context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Suggest parameters based on learned preferences

        Args:
            user_id: User ID
            context: Current context

        Returns:
            Suggested parameters
        """
        preferences = await self.get_learned_preferences(user_id)

        return {
            "temperature": 0.7,
            "target_length": preferences.get("avg_chapter_length", 2000),
            "narrative_voice": preferences.get("preferred_narrative_voice", "third_person")
        }

    async def export_preferences(
        self,
        user_id: int
    ) -> Dict[str, Any]:
        """
        Export user preferences

        Args:
            user_id: User ID

        Returns:
            Exported preferences
        """
        preferences = await self.get_learned_preferences(user_id)

        return {
            "version": "1.0",
            "export_date": datetime.utcnow().isoformat(),
            "preferences": preferences
        }

    async def import_preferences(
        self,
        user_id: int,
        preferences_data: Dict[str, Any]
    ) -> bool:
        """
        Import user preferences

        Args:
            user_id: User ID
            preferences_data: Preferences to import

        Returns:
            True if imported
        """
        # In production, save to database
        return True


class BatchOperationManager:
    """
    Manage batch operations

    Features:
    - Batch chapter generation
    - Batch editing
    - Batch analysis
    - Progress tracking
    - Result aggregation
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_batch_operation(
        self,
        user_id: int,
        operation_type: str,
        targets: List[Dict[str, Any]],
        parameters: Dict[str, Any]
    ) -> BatchOperation:
        """
        Create batch operation

        Args:
            user_id: User ID
            operation_type: Type of operation
            targets: Target items
            parameters: Operation parameters

        Returns:
            Created operation
        """
        import uuid

        return BatchOperation(
            operation_id=str(uuid.uuid4()),
            user_id=user_id,
            operation_type=operation_type,
            targets=targets,
            parameters=parameters
        )

    async def execute_batch_generation(
        self,
        novel_id: int,
        chapter_range: Tuple[int, int],
        parameters: Dict[str, Any]
    ) -> BatchOperation:
        """
        Execute batch chapter generation

        Args:
            novel_id: Novel ID
            chapter_range: (start, end) chapter range
            parameters: Generation parameters

        Returns:
            Batch operation
        """
        import uuid

        start, end = chapter_range
        targets = [
            {"novel_id": novel_id, "chapter_number": i}
            for i in range(start, end + 1)
        ]

        operation = BatchOperation(
            operation_id=str(uuid.uuid4()),
            user_id=0,  # Will be set from context
            operation_type="batch_generate",
            targets=targets,
            parameters=parameters,
            status="running"
        )

        # In production, execute in background
        return operation

    async def get_operation_status(
        self,
        operation_id: str
    ) -> Optional[BatchOperation]:
        """
        Get batch operation status

        Args:
            operation_id: Operation ID

        Returns:
            Operation status
        """
        # In production, query database
        return None

    async def cancel_operation(
        self,
        operation_id: str
    ) -> bool:
        """
        Cancel batch operation

        Args:
            operation_id: Operation ID

        Returns:
            True if cancelled
        """
        # In production, update status
        return True


class AdvancedAnalytics:
    """
    Provide advanced analytics and insights

    Features:
    - Writing pattern analysis
    - Productivity metrics
    - Quality trends
    - Comparison with community
    - Improvement suggestions
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_writing_patterns(
        self,
        user_id: int
    ) -> Dict[str, Any]:
        """
        Analyze user's writing patterns

        Args:
            user_id: User ID

        Returns:
            Writing patterns
        """
        return {
            "most_productive_hours": ["20:00-23:00", "08:00-09:00"],
            "avg_session_length": 45,  # minutes
            "avg_chapters_per_session": 2.3,
            "preferred_genres": ["fantasy", "wuxia"],
            "common_word_count": 2500,
            "writing_streak": 7  # days
        }

    async def get_productivity_metrics(
        self,
        user_id: int,
        time_range: str = "30d"
    ) -> Dict[str, Any]:
        """
        Get productivity metrics

        Args:
            user_id: User ID
            time_range: Time range (7d, 30d, 90d, all)

        Returns:
            Productivity metrics
        """
        return {
            "total_words_written": 45000,
            "total_chapters_completed": 18,
            "total_novels_created": 2,
            "avg_daily_words": 1500,
            "completion_rate": 0.85,
            "trend": "increasing"
        }

    async def get_quality_trends(
        self,
        user_id: int
    ) -> Dict[str, Any]:
        """
        Get quality trends over time

        Args:
            user_id: User ID

        Returns:
            Quality trends
        """
        return {
            "overall_quality_score": 8.2,
            "quality_trend": "improving",
            "strengths": ["character_development", "dialogue"],
            "areas_for_improvement": ["pacing", "description"],
            "reader_rating": 4.5
        }

    async def compare_with_community(
        self,
        user_id: int,
        genre: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Compare user metrics with community

        Args:
            user_id: User ID
            genre: Filter by genre

        Returns:
            Comparison data
        """
        return {
            "percentile": 75,
            "words_written_vs_avg": {
                "user": 45000,
                "avg": 30000,
                "percentile": 80
            },
            "quality_score_vs_avg": {
                "user": 8.2,
                "avg": 7.0,
                "percentile": 85
            },
            "completion_rate_vs_avg": {
                "user": 0.85,
                "avg": 0.60,
                "percentile": 90
            }
        }

    async def get_improvement_suggestions(
        self,
        user_id: int
    ) -> List[Dict[str, Any]]:
        """
        Get personalized improvement suggestions

        Args:
            user_id: User ID

        Returns:
            List of suggestions
        """
        return [
            {
                "category": "pacing",
                "suggestion": "Try varying sentence length to control pacing",
                "priority": "high",
                "potential_impact": "+0.5 quality score"
            },
            {
                "category": "description",
                "suggestion": "Add more sensory details to scenes",
                "priority": "medium",
                "potential_impact": "+0.3 quality score"
            }
        ]


class PersonalizationSystem:
    """
    Main personalization system orchestrator

    Features:
    - Integration of all personalization tools
    - Unified interface
    - Preference application
    """

    def __init__(self, db: AsyncSession):
        self.db = db
        self.prompt_manager = CustomPromptManager(db)
        self.parameter_manager = AdvancedParameterManager(db)
        self.preference_learner = PreferenceLearningSystem(db)
        self.batch_manager = BatchOperationManager(db)
        self.analytics = AdvancedAnalytics(db)

    async def get_user_profile(
        self,
        user_id: int
    ) -> Dict[str, Any]:
        """
        Get complete user personalization profile

        Args:
            user_id: User ID

        Returns:
            User profile
        """
        return {
            "preferences": await self.preference_learner.get_learned_preferences(user_id),
            "writing_patterns": await self.analytics.get_writing_patterns(user_id),
            "productivity": await self.analytics.get_productivity_metrics(user_id),
            "quality_trends": await self.analytics.get_quality_trends(user_id),
            "community_comparison": await self.analytics.compare_with_community(user_id)
        }

    async def apply_preferences_to_generation(
        self,
        user_id: int,
        base_parameters: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Apply learned preferences to generation

        Args:
            user_id: User ID
            base_parameters: Base parameters

        Returns:
            Enhanced parameters
        """
        suggestions = await self.preference_learner.suggest_parameters(
            user_id, {}
        )

        # Merge suggestions with base parameters
        return {**base_parameters, **suggestions}

    async def get_dashboard_data(
        self,
        user_id: int
    ) -> Dict[str, Any]:
        """
        Get personalization dashboard data

        Args:
            user_id: User ID

        Returns:
            Dashboard data
        """
        return {
            "user_profile": await self.get_user_profile(user_id),
            "suggestions": await self.analytics.get_improvement_suggestions(user_id),
            "recent_templates": await self.prompt_manager.get_community_templates(limit=5),
            "batch_operations": []  # Recent batch operations
        }
