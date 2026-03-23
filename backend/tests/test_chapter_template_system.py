"""
Tests for Chapter Templates and Genre-Specific Structure System

Test suite for chapter template functionality.
"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime
from unittest.mock import AsyncMock

from app.services.chapter_template_system import (
    StructureType,
    SectionType,
    GenreType,
    TemplateSection,
    ChapterTemplate,
    GenreGuideline,
    StructureAnalysis,
    CustomTemplate,
    TemplateEngine,
    StructureAnalyzer,
    GenreGuidelineEngine,
    TemplateCustomizer,
    ChapterTemplateSystem
)


class TestStructureType:
    """Test StructureType enumeration"""

    def test_all_types_defined(self):
        types = [
            StructureType.THREE_ACT,
            StructureType.HEROS_JOURNEY,
            StructureType.SAVE_THE_CAT,
            StructureType.FIVE_ACT,
            StructureType.KISHOUSTENKETSU,
            StructureType.EPISODIC,
            StructureType.NON_LINEAR
        ]
        assert len(types) >= 7


class TestSectionType:
    """Test SectionType enumeration"""

    def test_all_types_defined(self):
        types = [
            SectionType.HOOK,
            SectionType.INTRODUCTION,
            SectionType.INCITING_INCIDENT,
            SectionType.RISING_ACTION,
            SectionType.CLIMAX,
            SectionType.FALLING_ACTION,
            SectionType.RESOLUTION,
            SectionType.CLIFFHANGER
        ]
        assert len(types) >= 8


class TestGenreType:
    """Test GenreType enumeration"""

    def test_all_genres_defined(self):
        genres = [
            GenreType.FANTASY,
            GenreType.SCIENCE_FICTION,
            GenreType.ROMANCE,
            GenreType.MYSTERY,
            GenreType.THRILLER,
            GenreType.HORROR,
            GenreType.HISTORICAL_FICTION,
            GenreType.LITERARY_FICTION,
            GenreType.YOUNG_ADULT,
            GenreType.ADVENTURE
        ]
        assert len(genres) >= 10


class TestTemplateSection:
    """Test template section model"""

    def test_create_section(self):
        section = TemplateSection(
            section_id="section_1",
            template_id="template_1",
            section_type=SectionType.HOOK,
            order=1,
            name="Opening Hook",
            description="Grab reader's attention",
            word_count_min=200,
            word_count_max=400,
            word_count_percentage=0.15,
            purpose="Engage reader immediately",
            key_elements=["Action", "Question", "Atmosphere"],
            optional=False
        )

        assert section.section_id == "section_1"
        assert section.section_type == SectionType.HOOK
        assert section.order == 1
        assert section.word_count_percentage == 0.15
        assert len(section.key_elements) == 3


class TestChapterTemplate:
    """Test chapter template model"""

    def test_create_template(self):
        template = ChapterTemplate(
            template_id="template_1",
            name="Fantasy Action Template",
            description="Template for fantasy action chapters",
            genre=GenreType.FANTASY,
            structure_type=StructureType.THREE_ACT,
            chapter_type="action",
            target_word_count=2500,
            recommended_scene_count=4,
            tone="epic",
            pacing="fast"
        )

        assert template.template_id == "template_1"
        assert template.genre == GenreType.FANTASY
        assert template.structure_type == StructureType.THREE_ACT
        assert template.target_word_count == 2500


class TestGenreGuideline:
    """Test genre guideline model"""

    def test_create_guideline(self):
        guideline = GenreGuideline(
            guideline_id="guideline_1",
            genre=GenreType.FANTASY,
            common_tropes=["Chosen one", "Magic system"],
            avoided_tropes=["Overpowered protagonist"],
            typical_pacing="slow",
            typical_tone="epic",
            common_themes=["Good vs evil"],
            typical_chapter_length=(2500, 4000),
            typical_scene_count=3,
            reader_expectations=["World-building", "Character growth"]
        )

        assert guideline.genre == GenreType.FANTASY
        assert guideline.typical_pacing == "slow"
        assert len(guideline.common_tropes) == 2


class TestStructureAnalysis:
    """Test structure analysis model"""

    def test_create_analysis(self):
        analysis = StructureAnalysis(
            analysis_id="analysis_1",
            chapter_id="chapter_1",
            template_id="template_1",
            follows_template=True,
            compliance_score=85.0,
            missing_sections=[],
            weak_sections=["Climax"],
            recommendations=["Strengthen climax"]
        )

        assert analysis.analysis_id == "analysis_1"
        assert analysis.follows_template is True
        assert analysis.compliance_score == 85.0
        assert len(analysis.recommendations) == 1


class TestCustomTemplate:
    """Test custom template model"""

    def test_create_custom(self):
        custom = CustomTemplate(
            custom_id="custom_1",
            user_id="user_1",
            base_template_id="template_1",
            name="My Fantasy Template",
            target_word_count=3000,
            preferred_pacing="medium",
            preferred_tone="serious"
        )

        assert custom.custom_id == "custom_1"
        assert custom.user_id == "user_1"
        assert custom.target_word_count == 3000


class TestTemplateEngine:
    """Test template engine"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def engine(self, mock_db_session):
        return TemplateEngine(mock_db_session)

    @pytest.mark.asyncio
    async def test_create_template(self, engine):
        """Test creating a template"""
        template = await engine.create_template(
            name="Three Act Fantasy",
            genre=GenreType.FANTASY,
            structure_type=StructureType.THREE_ACT,
            description="Fantasy template with three act structure"
        )

        assert template.name == "Three Act Fantasy"
        assert template.genre == GenreType.FANTASY
        assert template.structure_type == StructureType.THREE_ACT
        assert len(template.sections) > 0

    @pytest.mark.asyncio
    async def test_get_default_sections_three_act(self, engine):
        """Test getting default sections for three act structure"""
        sections = await engine._get_default_sections(StructureType.THREE_ACT)

        assert len(sections) == 4
        assert sections[0].section_type == SectionType.HOOK
        assert sections[1].section_type == SectionType.RISING_ACTION
        assert sections[2].section_type == SectionType.CLIMAX
        assert sections[3].section_type == SectionType.RESOLUTION

    @pytest.mark.asyncio
    async def test_get_default_sections_hero_journey(self, engine):
        """Test getting default sections for hero's journey"""
        sections = await engine._get_default_sections(StructureType.HEROS_JOURNEY)

        assert len(sections) == 4
        assert sections[0].section_type == SectionType.INTRODUCTION
        assert sections[1].section_type == SectionType.INCITING_INCIDENT

    @pytest.mark.asyncio
    async def test_get_template_for_genre(self, engine):
        """Test getting template for genre"""
        template = await engine.get_template_for_genre(GenreType.THRILLER)

        assert template.genre == GenreType.THRILLER
        assert template.structure_type == StructureType.THREE_ACT
        assert template.tone == "tense"
        assert template.pacing == "fast"

    @pytest.mark.asyncio
    async def test_apply_template(self, engine):
        """Test applying template to content"""
        template = await engine.create_template(
            name="Test Template",
            genre=GenreType.FANTASY,
            structure_type=StructureType.THREE_ACT
        )

        content = "This is test content for the chapter."

        result = await engine.apply_template(template, content)

        assert "template_id" in result
        assert "sections" in result
        assert len(result["sections"]) > 0

    @pytest.mark.asyncio
    async def test_customize_template(self, engine):
        """Test customizing template"""
        template = await engine.create_template(
            name="Base Template",
            genre=GenreType.FANTASY,
            structure_type=StructureType.THREE_ACT
        )

        customized = await engine.customize_template(template, {
            "target_word_count": 3000,
            "pacing": "slow",
            "tone": "dark"
        })

        assert customized.target_word_count == 3000
        assert customized.pacing == "slow"
        assert customized.tone == "dark"

    @pytest.mark.asyncio
    async def test_validate_against_template(self, engine):
        """Test validating chapter against template"""
        template = await engine.create_template(
            name="Test Template",
            genre=GenreType.FANTASY,
            structure_type=StructureType.THREE_ACT,
            target_word_count=2000
        )

        content = "Word " * 2000  # Exactly 2000 words

        follows, issues = await engine.validate_against_template(content, template)

        assert follows is True  # Exact match
        assert len(issues) == 0


class TestStructureAnalyzer:
    """Test structure analyzer"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def analyzer(self, mock_db_session):
        return StructureAnalyzer(mock_db_session)

    @pytest.fixture
    def template(self, mock_db_session):
        template = ChapterTemplate(
            template_id="template_1",
            name="Test Template",
            description="Test template description",
            genre=GenreType.FANTASY,
            structure_type=StructureType.THREE_ACT,
            target_word_count=2000
        )
        # Add sections
        from app.services.chapter_template_system import TemplateSection
        template.sections = [
            TemplateSection(
                section_id="section_1",
                template_id="template_1",
                section_type=SectionType.HOOK,
                order=1,
                name="Hook",
                description="Opening",
                word_count_percentage=0.25
            ),
            TemplateSection(
                section_id="section_2",
                template_id="template_1",
                section_type=SectionType.RISING_ACTION,
                order=2,
                name="Rising Action",
                description="Build tension",
                word_count_percentage=0.50
            ),
            TemplateSection(
                section_id="section_3",
                template_id="template_1",
                section_type=SectionType.CLIMAX,
                order=3,
                name="Climax",
                description="Peak",
                word_count_percentage=0.25
            )
        ]
        return template

    @pytest.mark.asyncio
    async def test_analyze_structure(self, analyzer, template):
        """Test analyzing chapter structure"""
        content = "This is paragraph one.\n\nThis is paragraph two.\n\nThis is paragraph three."

        analysis = await analyzer.analyze_structure(content, template)

        assert analysis.template_id == template.template_id
        assert len(analysis.identified_sections) > 0
        assert 0 <= analysis.compliance_score <= 100

    @pytest.mark.asyncio
    async def test_identify_sections(self, analyzer):
        """Test identifying sections in chapter"""
        content = "Hook paragraph.\n\nRising action paragraph.\n\nClimax paragraph.\n\nResolution paragraph."

        sections = await analyzer.identify_sections(content)

        assert len(sections) == 4
        assert sections[0]["section_type"] == SectionType.HOOK.value

    @pytest.mark.asyncio
    async def test_check_pacing_correct(self, analyzer, template):
        """Test checking pacing when correct"""
        content = "Word " * 2000  # Exactly matches target

        result = await analyzer.check_pacing(content, template)

        assert result["follows_pacing"] is True
        assert result["target_word_count"] == 2000
        assert result["actual_word_count"] == 2000

    @pytest.mark.asyncio
    async def test_check_pacing_incorrect(self, analyzer, template):
        """Test checking pacing when incorrect"""
        content = "Word " * 1000  # Too short

        result = await analyzer.check_pacing(content, template)

        assert result["follows_pacing"] is False
        assert len(result["issues"]) > 0

    @pytest.mark.asyncio
    async def test_suggest_improvements(self, analyzer):
        """Test suggesting improvements"""
        analysis = StructureAnalysis(
            analysis_id="analysis_1",
            chapter_id="chapter_1",
            template_id="template_1",
            follows_template=False,
            compliance_score=50.0,
            missing_sections=["Climax"],
            weak_sections=["Resolution"]
        )

        improvements = await analyzer.suggest_improvements(analysis)

        assert len(improvements) > 0
        assert any("Climax" in imp for imp in improvements)


class TestGenreGuidelineEngine:
    """Test genre guideline engine"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def engine(self, mock_db_session):
        return GenreGuidelineEngine(mock_db_session)

    @pytest.mark.asyncio
    async def test_get_genre_guidelines_fantasy(self, engine):
        """Test getting fantasy guidelines"""
        guidelines = await engine.get_genre_guidelines(GenreType.FANTASY)

        assert guidelines.genre == GenreType.FANTASY
        assert guidelines.typical_pacing == "slow"
        assert guidelines.typical_tone == "epic"
        assert len(guidelines.common_tropes) > 0
        assert len(guidelines.common_themes) > 0

    @pytest.mark.asyncio
    async def test_get_genre_guidelines_thriller(self, engine):
        """Test getting thriller guidelines"""
        guidelines = await engine.get_genre_guidelines(GenreType.THRILLER)

        assert guidelines.typical_pacing == "fast"
        assert guidelines.typical_tone == "tense"

    @pytest.mark.asyncio
    async def test_check_conventions(self, engine):
        """Test checking genre conventions"""
        result = await engine.check_conventions(
            "Chapter content here",
            GenreType.FANTASY
        )

        assert "follows_conventions" in result
        assert "genre" in result

    @pytest.mark.asyncio
    async def test_suggest_tropes(self, engine):
        """Test suggesting tropes"""
        tropes = await engine.suggest_tropes(GenreType.ROMANCE)

        assert len(tropes) > 0
        assert len(tropes) <= 3

    @pytest.mark.asyncio
    async def test_avoid_cliches(self, engine):
        """Test identifying clichés"""
        cliches = await engine.avoid_cliches(
            "Chapter content",
            GenreType.FANTASY
        )

        assert isinstance(cliches, list)


class TestTemplateCustomizer:
    """Test template customizer"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def customizer(self, mock_db_session):
        return TemplateCustomizer(mock_db_session)

    @pytest.mark.asyncio
    async def test_adapt_to_user_style(self, customizer):
        """Test adapting template to user style"""
        template = ChapterTemplate(
            template_id="template_1",
            name="Base Template",
            description="Base template description",
            genre=GenreType.FANTASY,
            structure_type=StructureType.THREE_ACT,
            target_word_count=2000
        )

        adapted = await customizer.adapt_to_user_style(template, "user_1")

        assert adapted.target_word_count > 0

    @pytest.mark.asyncio
    async def test_adjust_pacing_fast(self, customizer):
        """Test adjusting pacing to fast"""
        template = ChapterTemplate(
            template_id="template_1",
            name="Base Template",
            description="Base template description",
            genre=GenreType.FANTASY,
            structure_type=StructureType.THREE_ACT,
            target_word_count=2000
        )

        adjusted = await customizer.adjust_pacing(template, "fast")

        assert adjusted.pacing == "fast"
        assert adjusted.target_word_count < 2000

    @pytest.mark.asyncio
    async def test_adjust_pacing_slow(self, customizer):
        """Test adjusting pacing to slow"""
        template = ChapterTemplate(
            template_id="template_1",
            name="Base Template",
            description="Base template description",
            genre=GenreType.FANTASY,
            structure_type=StructureType.THREE_ACT,
            target_word_count=2000
        )

        adjusted = await customizer.adjust_pacing(template, "slow")

        assert adjusted.pacing == "slow"
        assert adjusted.target_word_count > 2000

    @pytest.mark.asyncio
    async def test_save_custom_template(self, customizer):
        """Test saving custom template"""
        template = ChapterTemplate(
            template_id="template_1",
            name="Base Template",
            description="Base template description",
            genre=GenreType.FANTASY,
            structure_type=StructureType.THREE_ACT
        )

        custom = await customizer.save_custom_template(
            user_id="user_1",
            template=template,
            custom_name="My Custom Template"
        )

        assert custom.user_id == "user_1"
        assert custom.name == "My Custom Template"
        assert custom.base_template_id == template.template_id


class TestChapterTemplateSystem:
    """Test main chapter template system"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def system(self, mock_db_session):
        return ChapterTemplateSystem(mock_db_session)

    @pytest.mark.asyncio
    async def test_get_template(self, system):
        """Test getting template"""
        template = await system.get_template(GenreType.FANTASY, StructureType.THREE_ACT)

        assert template.genre == GenreType.FANTASY
        assert template.structure_type == StructureType.THREE_ACT

    @pytest.mark.asyncio
    async def test_apply_to_chapter(self, system):
        """Test applying template to chapter"""
        template = await system.get_template(GenreType.FANTASY)
        content = "Test chapter content."

        result = await system.apply_to_chapter(content, template)

        assert "template_id" in result
        assert "sections" in result

    @pytest.mark.asyncio
    async def test_validate_structure(self, system):
        """Test validating chapter structure"""
        template = await system.get_template(GenreType.FANTASY)
        content = "Test chapter content with multiple paragraphs.\n\nSecond paragraph here.\n\nThird paragraph."

        analysis = await system.validate_structure(content, template)

        assert analysis.template_id == template.template_id
        assert 0 <= analysis.compliance_score <= 100

    @pytest.mark.asyncio
    async def test_generate_outline_from_template(self, system):
        """Test generating outline from template"""
        template = await system.get_template(GenreType.FANTASY)

        outline = await system.generate_outline_from_template(
            template=template,
            chapter_topic="The Hero's Call to Adventure"
        )

        assert "Chapter:" in outline
        assert "Structure:" in outline
        assert "Target Word Count:" in outline
        assert "##" in outline  # Section headers

    @pytest.mark.asyncio
    async def test_suggest_improvements(self, system):
        """Test suggesting improvements"""
        template = await system.get_template(GenreType.FANTASY)
        content = "Short content."

        suggestions = await system.suggest_improvements(content, template)

        assert isinstance(suggestions, list)


class TestIntegration:
    """Integration tests for chapter template system"""

    @pytest.mark.asyncio
    async def test_full_template_workflow(self):
        """Test complete template workflow"""
        mock_db = AsyncMock(spec=AsyncSession)
        system = ChapterTemplateSystem(mock_db)

        # Get template
        template = await system.get_template(
            genre=GenreType.FANTASY,
            structure_type=StructureType.HEROS_JOURNEY
        )

        # Generate outline
        outline = await system.generate_outline_from_template(
            template=template,
            chapter_topic="Hero discovers magic"
        )

        assert "Hero discovers magic" in outline
        assert "heros_journey" in outline.lower()

        # Apply to chapter
        content = "Chapter content based on outline."
        result = await system.apply_to_chapter(content, template)

        assert result["template_id"] == template.template_id

        # Validate
        analysis = await system.validate_structure(content, template)

        assert analysis.compliance_score >= 0

    @pytest.mark.asyncio
    async def test_genre_specific_workflow(self):
        """Test genre-specific template workflow"""
        mock_db = AsyncMock(spec=AsyncSession)
        system = ChapterTemplateSystem(mock_db)

        # Fantasy template
        fantasy_template = await system.get_template(GenreType.FANTASY)

        assert fantasy_template.tone == "epic"
        assert fantasy_template.pacing == "slow"

        # Thriller template
        thriller_template = await system.get_template(GenreType.THRILLER)

        assert thriller_template.tone == "tense"
        assert thriller_template.pacing == "fast"

    @pytest.mark.asyncio
    async def test_customization_workflow(self):
        """Test template customization workflow"""
        mock_db = AsyncMock(spec=AsyncSession)
        system = ChapterTemplateSystem(mock_db)

        # Get base template
        template = await system.get_template(GenreType.ROMANCE)

        # Customize for user
        custom = await system.template_customizer.save_custom_template(
            user_id="user_1",
            template=template,
            custom_name="My Romance Style"
        )

        assert custom.name == "My Romance Style"
        assert custom.user_id == "user_1"

    @pytest.mark.asyncio
    async def test_structure_validation_workflow(self):
        """Test structure validation workflow"""
        mock_db = AsyncMock(spec=AsyncSession)
        system = ChapterTemplateSystem(mock_db)

        # Get template
        template = await system.get_template(GenreType.MYSTERY)

        # Validate well-structured chapter
        good_content = "Word " * 2500  # Matches typical mystery length

        analysis = await system.validate_structure(good_content, template)

        assert analysis.compliance_score >= 0

        # Get suggestions
        suggestions = await system.suggest_improvements(good_content, template)

        assert isinstance(suggestions, list)

    @pytest.mark.asyncio
    async def test_genre_guidelines_workflow(self):
        """Test genre guidelines workflow"""
        mock_db = AsyncMock(spec=AsyncSession)
        system = ChapterTemplateSystem(mock_db)

        # Get guidelines for different genres
        fantasy_guidelines = await system.genre_guideline_engine.get_genre_guidelines(GenreType.FANTASY)
        romance_guidelines = await system.genre_guideline_engine.get_genre_guidelines(GenreType.ROMANCE)

        # Different pacing
        assert fantasy_guidelines.typical_pacing != romance_guidelines.typical_pacing

        # Different tropes
        assert len(fantasy_guidelines.common_tropes) > 0
        assert len(romance_guidelines.common_tropes) > 0
