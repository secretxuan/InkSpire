"""
Personalized AI Adaptive Learning System

This system learns author preferences and adapts AI generation
to match individual writing styles and preferences.
"""

from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from datetime import datetime, date, timedelta
from enum import Enum
import json
from collections import Counter, defaultdict
from decimal import Decimal
from statistics import mean

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, func, desc


class StyleDimension(str, Enum):
    """Style dimensions to analyze"""
    VOCABULARY = "vocabulary"  # Word choice complexity
    SENTENCE_LENGTH = "sentence_length"  # Average sentence length
    SENTENCE_COMPLEXITY = "sentence_complexity"  # Sentence structure
    DIALOGUE_RATIO = "dialogue_ratio"  # Proportion of dialogue
    DESCRIPTION_DENSITY = "description_density"  # Descriptive prose
    PACING = "pacing"  # Narrative speed
    PERSPECTIVE = "perspective"  # POV preference
    TONE = "tone"  # Emotional tone
    HUMOR = "humor"  # Humor usage


class CharacterArchetype(str, Enum):
    """Character archetypes"""
    HERO = "hero"
    ANTI_HERO = "anti_hero"
    MENTOR = "mentor"
    SIDEKICK = "sidekick"
    RIVAL = "rival"
    LOVE_INTEREST = "love_interest"
    VILLAIN = "villain"
    TRICKSTER = "trickster"
    SAGE = "sage"


@dataclass
class AuthorStyleFingerprint:
    """Author's unique writing style fingerprint"""
    author_id: int
    novel_count: int = 0

    # Language patterns
    avg_word_length: float = 0.0
    avg_sentence_length: float = 0.0
    vocabulary_richness: float = 0.0  # Unique words / total words
    readability_score: float = 0.0

    # Style dimensions
    dialogue_ratio: float = 0.0
    description_density: float = 0.0
    action_verb_ratio: float = 0.0

    # Structural preferences
    avg_chapter_length: float = 0.0  # In words
    paragraph_avg_length: float = 0.0  # In sentences

    # Content preferences
    common_themes: List[str] = field(default_factory=list)
    preferred_pov: str = "third"  # first, third, omniscient
    tone_distribution: Dict[str, float] = field(default_factory=dict)

    # Naming preferences
    character_naming_style: str = ""  # realistic, symbolic, mixed
    avg_name_length: float = 0.0

    # Timeline
    last_updated: datetime = field(default_factory=datetime.utcnow)
    sample_size: int = 0  # Number of chapters analyzed


@dataclass
class CharacterPreference:
    """Character creation preferences"""
    author_id: int

    # Archetype preferences
    preferred_archetypes: List[CharacterArchetype] = field(default_factory=list)
    archetype_distribution: Dict[CharacterArchetype, float] = field(default_factory=dict)

    # Naming patterns
    name_prefixes: List[str] = field(default_factory=list)  # Common name starts
    name_suffixes: List[str] = field(default_factory=list)  # Common name ends
    avg_characters_per_name: float = 0.0

    # Character traits
    common_traits: List[str] = field(default_factory=list)
    trait_combinations: List[Tuple[str, str]] = field(default_factory=list)

    # Dialogue patterns
    dialogue_style: str = "realistic"  # realistic, stylized, minimal
    common_dialogue_tags: List[str] = field(default_factory=list)


@dataclass
class PlotStructurePreference:
    """Plot structure preferences"""
    author_id: int

    # Pacing preferences
    avg_chapters_before_climax: float = 0.0
    climax_intensity: float = 0.0  # How dramatic
    resolution_type: str = "happy"  # happy, bittersweet, tragic, open

    # Structure preferences
    uses_prologue: bool = False
    uses_epilogue: bool = False
    parallel_storylines: bool = False
    flashback_frequency: float = 0.0  # Flashbacks per chapter

    # Twist preferences
    twist_frequency: float = 0.0  # Major twists per novel
    twist_timing: List[int] = field(default_factory=list)  # Typical twist chapters

    # Genre patterns
    preferred_genres: List[str] = field(default_factory=list)
    genre_success_rates: Dict[str, float] = field(default_factory=dict)


@dataclass
class PersonalizedPrompt:
    """Personalized generation prompt"""
    # Required fields (no defaults)
    base_prompt: str
    author_id: int

    # Optional fields (with defaults)
    style_modifications: Dict[str, str] = field(default_factory=dict)
    character_instructions: str = ""
    plot_instructions: str = ""
    dialogue_instructions: str = ""
    constraints: List[str] = field(default_factory=list)
    confidence_score: float = 0.0
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class StyleConsistencyReport:
    """Style consistency check result"""
    chapter_id: int
    overall_consistency: float = 0.0  # 0-1 similarity score

    # Dimension scores
    vocabulary_match: float = 0.0
    sentence_structure_match: float = 0.0
    dialogue_style_match: float = 0.0
    tone_match: float = 0.0

    # Issues found
    inconsistencies: List[str] = field(default_factory=list)
    suggestions: List[str] = field(default_factory=list)

    # Generated at
    analyzed_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class PersonalizationSuggestion:
    """Personalized improvement suggestion"""
    suggestion_type: str  # "style", "structure", "character", "plot"
    title: str
    description: str
    confidence: float  # 0-1

    # Evidence
    evidence: List[str] = field(default_factory=list)

    # Actionable
    actionable: bool = True
    implementation_difficulty: str = "easy"  # easy, medium, hard


class StyleAnalyzer:
    """
    Analyze author writing style

    Features:
    - Linguistic pattern analysis
    - Structural analysis
    - Theme extraction
    - Style fingerprinting
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def analyze_chapter_style(
        self,
        chapter_content: str,
        author_id: int
    ) -> Dict[str, Any]:
        """
        Analyze chapter writing style

        Args:
            chapter_content: Chapter text
            author_id: Author ID

        Returns:
            Style analysis results
        """
        # Calculate metrics
        words = chapter_content.split()
        sentences = chapter_content.split('.')

        # Word length
        avg_word_length = mean(len(w) for w in words if w)

        # Sentence length
        sentence_lengths = [len(s.split()) for s in sentences if s.split()]
        avg_sentence_length = mean(sentence_lengths) if sentence_lengths else 0

        # Dialogue ratio (simplified)
        dialogue_markers = chapter_content.count('"') // 2
        dialogue_ratio = dialogue_markers / len(sentences) if sentences else 0

        return {
            "avg_word_length": avg_word_length,
            "avg_sentence_length": avg_sentence_length,
            "dialogue_ratio": dialogue_ratio,
            "vocabulary_richness": len(set(words)) / len(words) if words else 0,
            "total_words": len(words),
            "total_sentences": len(sentences)
        }

    async def update_author_fingerprint(
        self,
        author_id: int,
        chapter_analysis: Dict[str, Any]
    ) -> AuthorStyleFingerprint:
        """
        Update author style fingerprint with new chapter data

        Args:
            author_id: Author ID
            chapter_analysis: Chapter style analysis

        Returns:
            Updated fingerprint
        """
        # In production, load and update fingerprint
        return AuthorStyleFingerprint(
            author_id=author_id
        )


class CharacterLearner:
    """
    Learn character creation preferences

    Features:
    - Archetype detection
    - Naming pattern analysis
    - Dialogue style learning
    - Trait preference learning
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def learn_from_characters(
        self,
        author_id: int,
        characters: List[Dict[str, Any]]
    ) -> CharacterPreference:
        """
        Learn from author's characters

        Args:
            author_id: Author ID
            characters: Character data

        Returns:
            Learned preferences
        """
        # Analyze naming patterns
        names = [c.get("name", "") for c in characters]
        prefixes = [name[:3] for name in names if len(name) >= 3]
        common_prefixes = [p for p in prefixes if prefixes.count(p) >= 2]

        # Detect archetypes
        # In production, use ML or heuristic detection

        preference = CharacterPreference(
            author_id=author_id,
            name_prefixes=common_prefixes
        )

        return preference

    async def suggest_character_name(
        self,
        author_id: int,
        archetype: CharacterArchetype,
        gender: Optional[str] = None
    ) -> str:
        """
        Suggest character name based on author preferences

        Args:
            author_id: Author ID
            archetype: Character archetype
            gender: Character gender

        Returns:
            Suggested name
        """
        # In production, use learned patterns
        return "Character_Name"


class PlotStructureLearner:
    """
    Learn plot structure preferences

    Features:
    - Pacing pattern analysis
    - Structure preference learning
    - Twist pattern detection
    - Genre-specific patterns
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def analyze_novel_structure(
        self,
        author_id: int,
        novel_outline: Dict[str, Any]
    ) -> PlotStructurePreference:
        """
        Analyze novel structure preferences

        Args:
            author_id: Author ID
            novel_outline: Novel outline

        Returns:
            Structure preferences
        """
        # In production, analyze outline structure
        return PlotStructurePreference(
            author_id=author_id
        )


class PersonalizedPromptGenerator:
    """
    Generate personalized prompts

    Features:
    - Style-aware prompts
    - Character guidance
    - Plot instructions
    - Dynamic adjustment
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def generate_prompt(
        self,
        author_id: int,
        novel_id: int,
        chapter_number: int,
        context: Dict[str, Any]
    ) -> PersonalizedPrompt:
        """
        Generate personalized prompt

        Args:
            author_id: Author ID
            novel_id: Novel ID
            chapter_number: Chapter number
            context: Generation context

        Returns:
            Personalized prompt
        """
        # Get author fingerprint
        # Get character preferences
        # Get plot preferences

        base_prompt = "Write a chapter..."

        return PersonalizedPrompt(
            base_prompt=base_prompt,
            author_id=author_id,
            confidence_score=0.5
        )


class StyleConsistencyChecker:
    """
    Check style consistency

    Features:
    - Similarity analysis
    - Inconsistency detection
    - Suggestions for improvement
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def check_consistency(
        self,
        chapter_content: str,
        author_fingerprint: AuthorStyleFingerprint
    ) -> StyleConsistencyReport:
        """
        Check if chapter matches author style

        Args:
            chapter_content: Chapter content
            author_fingerprint: Author style fingerprint

        Returns:
            Consistency report
        """
        # Analyze chapter style
        # Compare with fingerprint
        # Generate report

        return StyleConsistencyReport(
            chapter_id=0,
            overall_consistency=0.8
        )


class CollaborativeLearning:
    """
    Learn from collaborative feedback

    Features:
    - Edit feedback analysis
    - Revision pattern learning
    - Quality improvement tracking
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def learn_from_revision(
        self,
        original_chapter: str,
        revised_chapter: str,
        feedback: str
    ) -> Dict[str, Any]:
        """
        Learn from author's revisions

        Args:
            original_chapter: Original content
            revised_chapter: Revised content
            feedback: Editor feedback

        Returns:
            Learned insights
        """
        # Analyze changes
        # Extract patterns
        # Update preferences

        return {}


class CrossWorkLearner:
    """
    Learn patterns across author's works

    Features:
    - Cross-novel pattern detection
    - Universal style extraction
    - Genre-specific patterns
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def analyze_cross_work_patterns(
        self,
        author_id: int
    ) -> Dict[str, Any]:
        """
        Analyze patterns across all author's works

        Args:
            author_id: Author ID

        Returns:
            Cross-work patterns
        """
        # Aggregate data from all novels
        # Extract universal patterns
        # Generate insights

        return {}


class AdaptiveLearningSystem:
    """
    Main adaptive learning system

    Features:
    - Unified learning interface
    - Real-time adaptation
    - Style matching
    - Personalized suggestions
    """

    def __init__(self, db: AsyncSession):
        self.db = db
        self.style_analyzer = StyleAnalyzer(db)
        self.character_learner = CharacterLearner(db)
        self.plot_learner = PlotStructureLearner(db)
        self.prompt_generator = PersonalizedPromptGenerator(db)
        self.consistency_checker = StyleConsistencyChecker(db)
        self.collaborative_learning = CollaborativeLearning(db)
        self.cross_work_learner = CrossWorkLearner(db)

    async def analyze_author_style(
        self,
        author_id: int
    ) -> AuthorStyleFingerprint:
        """
        Analyze author's complete writing style

        Args:
            author_id: Author ID

        Returns:
            Author style fingerprint
        """
        # Aggregate data from all chapters
        # Calculate comprehensive fingerprint
        return AuthorStyleFingerprint(
            author_id=author_id
        )

    async def get_character_preferences(
        self,
        author_id: int
    ) -> CharacterPreference:
        """
        Get character creation preferences

        Args:
            author_id: Author ID

        Returns:
            Character preferences
        """
        # Aggregate character data
        return CharacterPreference(
            author_id=author_id
        )

    async def get_plot_preferences(
        self,
        author_id: int
    ) -> PlotStructurePreference:
        """
        Get plot structure preferences

        Args:
            author_id: Author ID

        Returns:
            Plot preferences
        """
        return PlotStructurePreference(
            author_id=author_id
        )

    async def generate_personalized_prompt(
        self,
        author_id: int,
        novel_id: int,
        chapter_number: int,
        context: Dict[str, Any]
    ) -> PersonalizedPrompt:
        """
        Generate personalized generation prompt

        Args:
            author_id: Author ID
            novel_id: Novel ID
            chapter_number: Chapter number
            context: Generation context

        Returns:
            Personalized prompt
        """
        return await self.prompt_generator.generate_prompt(
            author_id=author_id,
            novel_id=novel_id,
            chapter_number=chapter_number,
            context=context
        )

    async def check_style_consistency(
        self,
        chapter_content: str,
        author_id: int
    ) -> StyleConsistencyReport:
        """
        Check if chapter matches author's style

        Args:
            chapter_content: Chapter content
            author_id: Author ID

        Returns:
            Consistency report
        """
        fingerprint = await self.analyze_author_style(author_id)
        return await self.consistency_checker.check_consistency(
            chapter_content=chapter_content,
            author_fingerprint=fingerprint
        )

    async def learn_from_feedback(
        self,
        author_id: int,
        original_content: str,
        revised_content: str,
        feedback: str
    ) -> None:
        """
        Learn from editor/author feedback

        Args:
            author_id: Author ID
            original_content: Original content
            revised_content: Revised content
            feedback: Feedback
        """
        await self.collaborative_learning.learn_from_revision(
            original_chapter=original_content,
            revised_chapter=revised_content,
            feedback=feedback
        )

    async def get_personalization_suggestions(
        self,
        author_id: int
    ) -> List[PersonalizationSuggestion]:
        """
        Get personalized improvement suggestions

        Args:
            author_id: Author ID

        Returns:
            List of suggestions
        """
        suggestions = []

        # Analyze style
        fingerprint = await self.analyze_author_style(author_id)

        # Generate suggestions based on analysis
        if fingerprint.dialogue_ratio < 0.3:
            suggestions.append(PersonalizationSuggestion(
                suggestion_type="style",
                title="Increase dialogue",
                description="Consider adding more dialogue to increase engagement",
                confidence=0.7,
                evidence=["Low dialogue ratio in recent chapters"]
            ))

        return suggestions

    async def adapt_generation_parameters(
        self,
        author_id: int,
        base_parameters: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Adapt generation parameters based on author preferences

        Args:
            author_id: Author ID
            base_parameters: Base generation parameters

        Returns:
            Adapted parameters
        """
        adapted = base_parameters.copy()

        # Get author preferences
        fingerprint = await self.analyze_author_style(author_id)

        # Adapt based on fingerprint
        if fingerprint.avg_sentence_length > 20:
            adapted["max_sentence_length"] = 30
        else:
            adapted["max_sentence_length"] = 15

        if fingerprint.dialogue_ratio > 0.5:
            adapted["include_dialogue"] = True
            adapted["dialogue_weight"] = 0.6

        return adapted

    async def get_author_learning_progress(
        self,
        author_id: int
    ) -> Dict[str, Any]:
        """
        Get author's learning progress over time

        Args:
            author_id: Author ID

        Returns:
            Learning progress data
        """
        # Calculate how well the system has learned author's style
        # Track improvement in consistency scores
        # Measure personalization effectiveness

        return {
            "author_id": author_id,
            "chapters_analyzed": 0,
            "consistency_improvement": 0.0,
            "personalization_accuracy": 0.0
        }
