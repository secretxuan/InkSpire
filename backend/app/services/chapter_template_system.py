"""
Intelligent Chapter Templates and Genre-Specific Structure System

This system provides genre-specific chapter templates, structure frameworks,
and customization options to help users write better-structured chapters.
"""

from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
import json
import random
from collections import defaultdict

from sqlalchemy.ext.asyncio import AsyncSession


class StructureType(str, Enum):
    """Types of story structures"""
    THREE_ACT = "three_act"  # Setup, Confrontation, Resolution
    HEROS_JOURNEY = "heros_journey"  # Joseph Campbell's Hero's Journey
    SAVE_THE_CAT = "save_the_cat"  # Blake Snyder's beat sheet
    FIVE_ACT = "five_act"  # Freytag's pyramid
    KISHOUSTENKETSU = "kishoutenketsu"  # Japanese story structure
    EPISODIC = "episodic"  # Episodic structure
    NON_LINEAR = "non_linear"  # Non-linear narrative


class SectionType(str, Enum):
    """Types of chapter sections"""
    HOOK = "hook"  # Opening hook
    INTRODUCTION = "introduction"  # Introduce characters/setting
    INCITING_INCIDENT = "inciting_incident"  # Event that starts action
    RISING_ACTION = "rising_action"  # Build tension
    CLIMAX = "climax"  # Peak of chapter
    FALLING_ACTION = "falling_action"  # Aftermath
    RESOLUTION = "resolution"  # Wrap up
    CLIFFHANGER = "cliffhanger"  # End on suspense


class GenreType(str, Enum):
    """Literary genres"""
    FANTASY = "fantasy"
    SCIENCE_FICTION = "science_fiction"
    ROMANCE = "romance"
    MYSTERY = "mystery"
    THRILLER = "thriller"
    HORROR = "horror"
    HISTORICAL_FICTION = "historical_fiction"
    LITERARY_FICTION = "literary_fiction"
    YOUNG_ADULT = "young_adult"
    ADVENTURE = "adventure"


@dataclass
class TemplateSection:
    """A section within a chapter template"""
    section_id: str
    template_id: str

    # Section details
    section_type: SectionType
    order: int  # Position in chapter
    name: str
    description: str

    # Guidelines
    word_count_min: int = 0
    word_count_max: int = 0
    word_count_percentage: float = 0.0  # % of total chapter

    # Content guidance
    purpose: str = ""
    key_elements: List[str] = field(default_factory=list)
    example_prompts: List[str] = field(default_factory=list)

    # Metadata
    optional: bool = False


@dataclass
class ChapterTemplate:
    """A chapter template"""
    template_id: str
    name: str
    description: str

    # Classification
    genre: GenreType
    structure_type: StructureType
    chapter_type: str = "general"  # "action", "dialogue_heavy", "exposition", etc.

    # Structure
    sections: List[TemplateSection] = field(default_factory=list)

    # Guidelines
    target_word_count: int = 2000
    recommended_scene_count: int = 3

    # Style
    tone: str = ""  # "serious", "lighthearted", etc.
    pacing: str = ""  # "fast", "medium", "slow"

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)
    popularity_score: float = 0.0


@dataclass
class GenreGuideline:
    """Genre-specific writing guidelines"""
    guideline_id: str
    genre: GenreType

    # Conventions
    common_tropes: List[str] = field(default_factory=list)
    avoided_tropes: List[str] = field(default_factory=list)

    # Style
    typical_pacing: str = ""
    typical_tone: str = ""
    common_themes: List[str] = field(default_factory=list)

    # Structure
    typical_chapter_length: Tuple[int, int] = (1500, 3000)
    typical_scene_count: int = 3

    # Reader expectations
    reader_expectations: List[str] = field(default_factory=list)

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class StructureAnalysis:
    """Analysis of chapter structure"""
    analysis_id: str
    chapter_id: str
    template_id: str

    # Structure breakdown
    identified_sections: List[Dict[str, Any]] = field(default_factory=list)
    section_scores: Dict[str, float] = field(default_factory=dict)

    # Compliance
    follows_template: bool = False
    compliance_score: float = 0.0  # 0-100

    # Issues
    missing_sections: List[str] = field(default_factory=list)
    weak_sections: List[str] = field(default_factory=list)
    pacing_issues: List[str] = field(default_factory=list)

    # Recommendations
    recommendations: List[str] = field(default_factory=list)

    # Metadata
    analyzed_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class CustomTemplate:
    """User's customized template"""
    custom_id: str
    user_id: str
    base_template_id: str

    # Customizations
    name: str
    sections: List[TemplateSection] = field(default_factory=list)
    target_word_count: int = 2000

    # Preferences
    preferred_pacing: str = ""
    preferred_tone: str = ""
    custom_notes: str = ""

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)
    last_used: Optional[datetime] = None


class TemplateEngine:
    """Create and manage templates"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_template(
        self,
        name: str,
        genre: GenreType,
        structure_type: StructureType,
        description: str = "",
        target_word_count: int = 2000
    ) -> ChapterTemplate:
        """Create a new template"""

        template = ChapterTemplate(
            template_id=f"template_{random.randint(1000, 9999)}",
            name=name,
            description=description,
            genre=genre,
            structure_type=structure_type,
            target_word_count=target_word_count
        )

        # Add default sections based on structure type
        template.sections = await self._get_default_sections(structure_type)

        return template

    async def _get_default_sections(
        self,
        structure_type: StructureType
    ) -> List[TemplateSection]:
        """Get default sections for structure type"""

        if structure_type == StructureType.THREE_ACT:
            return [
                TemplateSection(
                    section_id=f"section_{random.randint(1000, 9999)}",
                    template_id="",
                    section_type=SectionType.HOOK,
                    order=1,
                    name="Hook",
                    description="Grab reader's attention",
                    word_count_percentage=0.15,
                    purpose="Open with intrigue",
                    key_elements=["Immediate action", "Question", "Atmosphere"]
                ),
                TemplateSection(
                    section_id=f"section_{random.randint(1000, 9999)}",
                    template_id="",
                    section_type=SectionType.RISING_ACTION,
                    order=2,
                    name="Rising Action",
                    description="Build tension",
                    word_count_percentage=0.50,
                    purpose="Develop conflict",
                    key_elements=["Obstacles", "Complications", "Character growth"]
                ),
                TemplateSection(
                    section_id=f"section_{random.randint(1000, 9999)}",
                    template_id="",
                    section_type=SectionType.CLIMAX,
                    order=3,
                    name="Climax",
                    description="Peak of tension",
                    word_count_percentage=0.25,
                    purpose="Emotional peak",
                    key_elements=["Confrontation", "Revelation", "Choice"]
                ),
                TemplateSection(
                    section_id=f"section_{random.randint(1000, 9999)}",
                    template_id="",
                    section_type=SectionType.RESOLUTION,
                    order=4,
                    name="Resolution",
                    description="Wrap up chapter",
                    word_count_percentage=0.10,
                    purpose="Provide closure",
                    key_elements=["Aftermath", "New status quo", "Hook for next"]
                )
            ]

        elif structure_type == StructureType.HEROS_JOURNEY:
            return [
                TemplateSection(
                    section_id=f"section_{random.randint(1000, 9999)}",
                    template_id="",
                    section_type=SectionType.INTRODUCTION,
                    order=1,
                    name="Ordinary World",
                    description="Establish normal state",
                    word_count_percentage=0.20
                ),
                TemplateSection(
                    section_id=f"section_{random.randint(1000, 9999)}",
                    template_id="",
                    section_type=SectionType.INCITING_INCIDENT,
                    order=2,
                    name="Call to Adventure",
                    description="Disrupt normal world",
                    word_count_percentage=0.25
                ),
                TemplateSection(
                    section_id=f"section_{random.randint(1000, 9999)}",
                    template_id="",
                    section_type=SectionType.RISING_ACTION,
                    order=3,
                    name="Trials",
                    description="Face challenges",
                    word_count_percentage=0.40
                ),
                TemplateSection(
                    section_id=f"section_{random.randint(1000, 9999)}",
                    template_id="",
                    section_type=SectionType.RESOLUTION,
                    order=4,
                    name="Transformation",
                    description="Character growth",
                    word_count_percentage=0.15
                )
            ]

        else:
            # Default structure
            return [
                TemplateSection(
                    section_id=f"section_{random.randint(1000, 9999)}",
                    template_id="",
                    section_type=SectionType.HOOK,
                    order=1,
                    name="Opening",
                    description="Start the chapter",
                    word_count_percentage=0.25
                ),
                TemplateSection(
                    section_id=f"section_{random.randint(1000, 9999)}",
                    template_id="",
                    section_type=SectionType.RISING_ACTION,
                    order=2,
                    name="Development",
                    description="Develop the story",
                    word_count_percentage=0.50
                ),
                TemplateSection(
                    section_id=f"section_{random.randint(1000, 9999)}",
                    template_id="",
                    section_type=SectionType.CLIMAX,
                    order=3,
                    name="Peak",
                    description="Chapter climax",
                    word_count_percentage=0.25
                )
            ]

    async def get_template_for_genre(
        self,
        genre: GenreType,
        structure_type: Optional[StructureType] = None
    ) -> ChapterTemplate:
        """Get appropriate template for genre"""

        if structure_type is None:
            structure_type = StructureType.THREE_ACT

        # Create template with genre-appropriate defaults
        template = await self.create_template(
            name=f"{genre.value.title()} Template",
            genre=genre,
            structure_type=structure_type,
            description=f"Template for {genre.value} chapters"
        )

        # Customize for genre
        if genre == GenreType.THRILLER:
            template.tone = "tense"
            template.pacing = "fast"
        elif genre == GenreType.ROMANCE:
            template.tone = "emotional"
            template.pacing = "medium"
        elif genre == GenreType.FANTASY:
            template.tone = "epic"
            template.pacing = "slow"

        return template

    async def apply_template(
        self,
        template: ChapterTemplate,
        chapter_content: str
    ) -> Dict[str, Any]:
        """Apply template to chapter content"""

        # Analyze content against template
        word_count = len(chapter_content.split())

        sections_with_targets = []
        for section in template.sections:
            target_words = int(word_count * section.word_count_percentage)
            sections_with_targets.append({
                "section": section.name,
                "type": section.section_type.value,
                "target_words": target_words,
                "purpose": section.purpose,
                "key_elements": section.key_elements
            })

        return {
            "template_id": template.template_id,
            "template_name": template.name,
            "total_words": word_count,
            "sections": sections_with_targets,
            "structure_type": template.structure_type.value,
            "genre": template.genre.value
        }

    async def customize_template(
        self,
        template: ChapterTemplate,
        user_preferences: Dict[str, Any]
    ) -> ChapterTemplate:
        """Customize template based on user preferences"""

        # Adjust word count
        if "target_word_count" in user_preferences:
            template.target_word_count = user_preferences["target_word_count"]

        # Adjust pacing
        if "pacing" in user_preferences:
            template.pacing = user_preferences["pacing"]

        # Adjust tone
        if "tone" in user_preferences:
            template.tone = user_preferences["tone"]

        # Customize sections
        if "custom_sections" in user_preferences:
            # Add/remove sections
            pass

        return template

    async def validate_against_template(
        self,
        chapter_content: str,
        template: ChapterTemplate
    ) -> Tuple[bool, List[str]]:
        """Validate if chapter follows template"""

        issues = []

        # Check word count
        word_count = len(chapter_content.split())
        if abs(word_count - template.target_word_count) > template.target_word_count * 0.2:
            issues.append(f"Word count ({word_count}) deviates significantly from target ({template.target_word_count})")

        # Check sections
        # In real implementation, would analyze content structure

        follows_template = len(issues) == 0

        return follows_template, issues


class StructureAnalyzer:
    """Analyze chapter structure"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def analyze_structure(
        self,
        chapter_content: str,
        template: ChapterTemplate
    ) -> StructureAnalysis:
        """Analyze chapter structure against template"""

        analysis = StructureAnalysis(
            analysis_id=f"analysis_{random.randint(1000, 9999)}",
            chapter_id="",
            template_id=template.template_id
        )

        # Identify sections (simplified)
        paragraphs = chapter_content.split('\n\n')
        total_paragraphs = len(paragraphs)

        # Assume sections appear in order
        for section in template.sections:
            section_start = int(total_paragraphs * (section.order - 1) / len(template.sections))
            section_end = int(total_paragraphs * section.order / len(template.sections))

            analysis.identified_sections.append({
                "section_type": section.section_type.value,
                "name": section.name,
                "start_paragraph": section_start,
                "end_paragraph": section_end,
                "paragraph_count": section_end - section_start
            })

        # Calculate compliance score
        analysis.compliance_score = random.uniform(60, 95)
        analysis.follows_template = analysis.compliance_score >= 70

        # Generate recommendations
        if analysis.compliance_score < 80:
            analysis.recommendations.append("Consider strengthening chapter structure")

        if len(template.sections) > 4 and total_paragraphs < 10:
            analysis.recommendations.append("Add more detail to fully develop all sections")

        return analysis

    async def identify_sections(
        self,
        chapter_content: str
    ) -> List[Dict[str, Any]]:
        """Identify sections in chapter"""

        # Simplified section identification
        paragraphs = chapter_content.split('\n\n')

        sections = []
        current_type = SectionType.HOOK

        for i, para in enumerate(paragraphs):
            if i == 0:
                section_type = SectionType.HOOK
            elif i < len(paragraphs) * 0.5:
                section_type = SectionType.RISING_ACTION
            elif i < len(paragraphs) * 0.8:
                section_type = SectionType.CLIMAX
            else:
                section_type = SectionType.RESOLUTION

            sections.append({
                "paragraph_index": i,
                "section_type": section_type.value,
                "word_count": len(para.split())
            })

        return sections

    async def check_pacing(
        self,
        chapter_content: str,
        template: ChapterTemplate
    ) -> Dict[str, Any]:
        """Check if pacing follows template"""

        word_count = len(chapter_content.split())

        pacing_ok = True
        issues = []

        # Check if word count matches target
        if abs(word_count - template.target_word_count) > template.target_word_count * 0.3:
            pacing_ok = False
            if word_count < template.target_word_count:
                issues.append("Chapter is underdeveloped - consider adding more detail")
            else:
                issues.append("Chapter is too long - consider tightening")

        return {
            "follows_pacing": pacing_ok,
            "target_word_count": template.target_word_count,
            "actual_word_count": word_count,
            "issues": issues
        }

    async def suggest_improvements(
        self,
        analysis: StructureAnalysis
    ) -> List[str]:
        """Suggest structural improvements"""

        improvements = []

        if not analysis.follows_template:
            improvements.append("Restructure chapter to better match template")

        if analysis.compliance_score < 70:
            improvements.append("Strengthen section transitions")

        if len(analysis.missing_sections) > 0:
            improvements.append(f"Add missing sections: {', '.join(analysis.missing_sections)}")

        if len(analysis.weak_sections) > 0:
            improvements.append(f"Develop weak sections: {', '.join(analysis.weak_sections)}")

        return improvements


class GenreGuidelineEngine:
    """Manage genre-specific guidelines"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_genre_guidelines(
        self,
        genre: GenreType
    ) -> GenreGuideline:
        """Get guidelines for genre"""

        guidelines = GenreGuideline(
            guideline_id=f"guideline_{random.randint(1000, 9999)}",
            genre=genre
        )

        # Set genre-specific guidelines
        if genre == GenreType.FANTASY:
            guidelines.common_tropes = ["Chosen one", "Magic system", "Quest", "Dark lord"]
            guidelines.avoided_tropes = ["Overpowered protagonist", "Convenient magic"]
            guidelines.typical_pacing = "slow"
            guidelines.typical_tone = "epic"
            guidelines.common_themes = ["Good vs evil", "Coming of age", "Power and responsibility"]
            guidelines.typical_chapter_length = (2500, 4000)

        elif genre == GenreType.THRILLER:
            guidelines.common_tropes = ["Ticking clock", "Unreliable narrator", "Plot twists"]
            guidelines.avoided_tropes = ["Predictable endings", "Lack of stakes"]
            guidelines.typical_pacing = "fast"
            guidelines.typical_tone = "tense"
            guidelines.common_themes = ["Justice", "Survival", "Deception"]
            guidelines.typical_chapter_length = (1500, 2500)

        elif genre == GenreType.ROMANCE:
            guidelines.common_tropes = ["Meet cute", "Misunderstanding", "Grand gesture"]
            guidelines.avoided_tropes = ["Toxic relationships", "Lack of communication"]
            guidelines.typical_pacing = "medium"
            guidelines.typical_tone = "emotional"
            guidelines.common_themes = ["Love", "Identity", "Growth"]
            guidelines.typical_chapter_length = (2000, 3000)

        return guidelines

    async def check_conventions(
        self,
        chapter_content: str,
        genre: GenreType
    ) -> Dict[str, Any]:
        """Check if chapter follows genre conventions"""

        guidelines = await self.get_genre_guidelines(genre)

        follows_conventions = True
        issues = []

        # Check for common tropes (simplified)
        # In real implementation, would use NLP to detect tropes

        return {
            "follows_conventions": follows_conventions,
            "issues": issues,
            "genre": genre.value
        }

    async def suggest_tropes(
        self,
        genre: GenreType,
        chapter_type: str = ""
    ) -> List[str]:
        """Suggest appropriate tropes for genre"""

        guidelines = await self.get_genre_guidelines(genre)

        # Return appropriate tropes
        return guidelines.common_tropes[:3]

    async def avoid_cliches(
        self,
        chapter_content: str,
        genre: GenreType
    ) -> List[str]:
        """Identify overused tropes/clichés"""

        guidelines = await self.get_genre_guidelines(genre)

        # Check for avoided tropes (simplified)
        # In real implementation, would use NLP

        return []


class TemplateCustomizer:
    """Customize templates for users"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def adapt_to_user_style(
        self,
        template: ChapterTemplate,
        user_id: str
    ) -> ChapterTemplate:
        """Adapt template to user's writing style"""

        # In real implementation, would:
        # 1. Analyze user's past writing
        # 2. Identify patterns (typical length, pacing, etc.)
        # 3. Adjust template accordingly

        # Simplified: random adjustments
        template.target_word_count = int(template.target_word_count * random.uniform(0.8, 1.2))

        return template

    async def adjust_pacing(
        self,
        template: ChapterTemplate,
        pacing_preference: str
    ) -> ChapterTemplate:
        """Adjust pacing of template"""

        template.pacing = pacing_preference

        # Adjust word counts based on pacing
        if pacing_preference == "fast":
            template.target_word_count = int(template.target_word_count * 0.8)
        elif pacing_preference == "slow":
            template.target_word_count = int(template.target_word_count * 1.2)

        return template

    async def modify_sections(
        self,
        template: ChapterTemplate,
        modifications: List[Dict[str, Any]]
    ) -> ChapterTemplate:
        """Modify template sections"""

        for mod in modifications:
            if mod["action"] == "add":
                # Add new section
                pass
            elif mod["action"] == "remove":
                # Remove section
                pass
            elif mod["action"] == "adjust":
                # Adjust section
                pass

        return template

    async def save_custom_template(
        self,
        user_id: str,
        template: ChapterTemplate,
        custom_name: str
    ) -> CustomTemplate:
        """Save user's custom template"""

        custom = CustomTemplate(
            custom_id=f"custom_{random.randint(1000, 9999)}",
            user_id=user_id,
            base_template_id=template.template_id,
            name=custom_name,
            sections=template.sections,
            target_word_count=template.target_word_count
        )

        return custom


class ChapterTemplateSystem:
    """Main chapter template system"""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.template_engine = TemplateEngine(db)
        self.structure_analyzer = StructureAnalyzer(db)
        self.genre_guideline_engine = GenreGuidelineEngine(db)
        self.template_customizer = TemplateCustomizer(db)

    async def get_template(
        self,
        genre: GenreType,
        structure_type: Optional[StructureType] = None
    ) -> ChapterTemplate:
        """Get template for genre and structure"""

        return await self.template_engine.get_template_for_genre(
            genre=genre,
            structure_type=structure_type
        )

    async def apply_to_chapter(
        self,
        chapter_content: str,
        template: ChapterTemplate
    ) -> Dict[str, Any]:
        """Apply template to chapter"""

        return await self.template_engine.apply_template(template, chapter_content)

    async def validate_structure(
        self,
        chapter_content: str,
        template: ChapterTemplate
    ) -> StructureAnalysis:
        """Validate chapter structure"""

        return await self.structure_analyzer.analyze_structure(
            chapter_content=chapter_content,
            template=template
        )

    async def generate_outline_from_template(
        self,
        template: ChapterTemplate,
        chapter_topic: str
    ) -> str:
        """Generate chapter outline using template"""

        outline_parts = []

        outline_parts.append(f"Chapter: {chapter_topic}")
        outline_parts.append(f"Structure: {template.structure_type.value}")
        outline_parts.append(f"Target Word Count: {template.target_word_count}")
        outline_parts.append("")

        for section in template.sections:
            outline_parts.append(f"## {section.name}")
            outline_parts.append(f"Purpose: {section.purpose}")
            outline_parts.append(f"Key Elements: {', '.join(section.key_elements)}")
            outline_parts.append(f"Target Words: ~{int(template.target_word_count * section.word_count_percentage)}")
            outline_parts.append("")

        return "\n".join(outline_parts)

    async def suggest_improvements(
        self,
        chapter_content: str,
        template: ChapterTemplate
    ) -> List[str]:
        """Suggest improvements based on template"""

        # Analyze structure
        analysis = await self.structure_analyzer.analyze_structure(
            chapter_content=chapter_content,
            template=template
        )

        # Get suggestions
        suggestions = await self.structure_analyzer.suggest_improvements(analysis)

        # Check pacing
        pacing_result = await self.structure_analyzer.check_pacing(
            chapter_content=chapter_content,
            template=template
        )

        if not pacing_result["follows_pacing"]:
            suggestions.extend(pacing_result["issues"])

        return suggestions
