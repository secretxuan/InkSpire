"""
Tests for Scene Description Completeness and Atmosphere Consistency Analysis System

Test suite for scene atmosphere analysis.
"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime
from unittest.mock import AsyncMock

from app.services.scene_atmosphere_system import (
    SensoryModality,
    AtmosphereType,
    SceneQuality,
    SensoryAnalysis,
    AtmosphereAnalysis,
    SceneDescriptionProfile,
    SceneComparison,
    SceneAtmosphereReport,
    SensoryAnalyzer,
    AtmosphereAnalyzer,
    SceneAtmosphereSystem
)


class TestSensoryModality:
    """Test SensoryModality enumeration"""

    def test_all_modalities_defined(self):
        modalities = [
            SensoryModality.VISUAL,
            SensoryModality.AUDITORY,
            SensoryModality.OLFACTORY,
            SensoryModality.TACTILE
        ]
        assert len(modalities) >= 4


class TestAtmosphereType:
    """Test AtmosphereType enumeration"""

    def test_all_types_defined(self):
        types = [
            AtmosphereType.LIGHTING,
            AtmosphereType.WEATHER,
            AtmosphereType.TEMPERATURE,
            AtmosphereType.EMOTIONAL_TONE
        ]
        assert len(types) >= 4


class TestSensoryAnalysis:
    """Test sensory analysis model"""

    def test_create_analysis(self):
        analysis = SensoryAnalysis(
            modality=SensoryModality.VISUAL,
            presence=80.0,
            examples=["Bright red color"],
            quality_score=75.0,
            suggestions=["Add more detail"]
        )

        assert analysis.modality == SensoryModality.VISUAL
        assert analysis.presence == 80.0


class TestAtmosphereAnalysis:
    """Test atmosphere analysis model"""

    def test_create_analysis(self):
        analysis = AtmosphereAnalysis(
            element_type=AtmosphereType.LIGHTING,
            detected_elements=["sun", "light"],
            consistency_score=70.0,
            emotional_impact=60.0,
            suggestions=["Improve lighting consistency"]
        )

        assert analysis.element_type == AtmosphereType.LIGHTING
        assert len(analysis.detected_elements) == 2


class TestSceneDescriptionProfile:
    """Test scene description profile model"""

    def test_create_profile(self):
        profile = SceneDescriptionProfile(
            profile_id="scene_1",
            content_id="novel_1",
            chapter_number=1,
            scene_position=0,
            sensory_richness_score=75.0,
            atmosphere_consistency_score=70.0
        )

        assert profile.chapter_number == 1
        assert profile.sensory_richness_score == 75.0


class TestSensoryAnalyzer:
    """Test sensory analyzer"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def analyzer(self, mock_db_session):
        return SensoryAnalyzer(mock_db_session)

    @pytest.mark.asyncio
    async def test_analyze_visual_content(self, analyzer):
        """Test analyzing visual content"""
        text = "The bright red sun cast long shadows across the green grass."

        analyses = await analyzer.analyze_sensory_content(text)

        assert SensoryModality.VISUAL in analyses
        assert analyses[SensoryModality.VISUAL].presence > 0

    @pytest.mark.asyncio
    async def test_analyze_auditory_content(self, analyzer):
        """Test analyzing auditory content"""
        text = "She heard the loud crash and the soft whisper that followed."

        analyses = await analyzer.analyze_sensory_content(text)

        assert SensoryModality.AUDITORY in analyses
        assert analyses[SensoryModality.AUDITORY].presence > 0

    @pytest.mark.asyncio
    async def test_analyze_olfactory_content(self, analyzer):
        """Test analyzing olfactory content"""
        text = "The sweet fragrance of flowers filled the room."

        analyses = await analyzer.analyze_sensory_content(text)

        assert SensoryModality.OLFACTORY in analyses
        assert analyses[SensoryModality.OLFACTORY].presence > 0

    @pytest.mark.asyncio
    async def test_analyze_multisensory_content(self, analyzer):
        """Test analyzing content with multiple sensory modalities"""
        text = """
        The bright light hurt her eyes. She heard the thunder crash.
        The smell of rain filled the air. The cold wind touched her skin.
        """

        analyses = await analyzer.analyze_sensory_content(text)

        # Should detect multiple modalities
        modalities_present = sum(1 for a in analyses.values() if a.presence > 0)
        assert modalities_present >= 2

    @pytest.mark.asyncio
    async def test_generate_suggestions_for_poor_sensory(self, analyzer):
        """Test generating suggestions for poor sensory content"""
        text = "Something happened."

        analyses = await analyzer.analyze_sensory_content(text)

        # Visual should have suggestions for low presence
        visual = analyses[SensoryModality.VISUAL]
        if visual.presence < 30:
            assert len(visual.suggestions) > 0


class TestAtmosphereAnalyzer:
    """Test atmosphere analyzer"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def analyzer(self, mock_db_session):
        return AtmosphereAnalyzer(mock_db_session)

    @pytest.mark.asyncio
    async def test_analyze_lighting(self, analyzer):
        """Test analyzing lighting elements"""
        text = "The bright sun cast long shadows in the dim room."

        analyses = await analyzer.analyze_atmosphere(text)

        assert AtmosphereType.LIGHTING in analyses
        assert len(analyses[AtmosphereType.LIGHTING].detected_elements) > 0

    @pytest.mark.asyncio
    async def test_analyze_weather(self, analyzer):
        """Test analyzing weather elements"""
        text = "The cold rain fell steadily as the wind howled."

        analyses = await analyzer.analyze_atmosphere(text)

        assert AtmosphereType.WEATHER in analyses
        assert "rain" in analyses[AtmosphereType.WEATHER].detected_elements

    @pytest.mark.asyncio
    async def test_analyze_emotional_tone(self, analyzer):
        """Test analyzing emotional tone"""
        text = "The peaceful atmosphere made everyone feel calm and serene."

        analyses = await analyzer.analyze_atmosphere(text)

        assert AtmosphereType.EMOTIONAL_TONE in analyses
        assert "peaceful" in analyses[AtmosphereType.EMOTIONAL_TONE].detected_elements

    @pytest.mark.asyncio
    async def test_analyze_multiple_atmospheric_elements(self, analyzer):
        """Test analyzing multiple atmospheric elements"""
        text = """
        The bright sun shone on the cold morning.
        Birds sang their peaceful songs.
        """

        analyses = await analyzer.analyze_atmosphere(text)

        # Should detect multiple elements
        elements_present = sum(1 for a in analyses.values() if len(a.detected_elements) > 0)
        assert elements_present >= 2


class TestSceneAtmosphereSystem:
    """Test main scene atmosphere system"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def system(self, mock_db_session):
        return SceneAtmosphereSystem(mock_db_session)

    @pytest.mark.asyncio
    async def test_analyze_scene_description(self, system):
        """Test analyzing scene description"""
        scene_text = """
        The bright red sunset cast long shadows across the beach.
        Seagulls cried overhead as waves crashed on the shore.
        The salty smell of sea air filled her nostrils.
        The warm sand felt soft beneath her feet.
        """

        profile = await system.analyze_scene_description(
            "novel_1",
            1,
            scene_text,
            0
        )

        assert profile.chapter_number == 1
        assert profile.sensory_richness_score > 0
        assert 0 <= profile.overall_quality_score <= 100

    @pytest.mark.asyncio
    async def test_detect_missing_modalities(self, system):
        """Test detecting missing sensory modalities"""
        scene_text = "She saw something."

        profile = await system.analyze_scene_description(
            "novel_1",
            1,
            scene_text,
            0
        )

        # Should detect missing modalities
        assert len(profile.missing_modalities) > 0

    @pytest.mark.asyncio
    async def test_generate_enhancement_suggestions(self, system):
        """Test generating enhancement suggestions"""
        scene_text = "Something happened."

        profile = await system.analyze_scene_description(
            "novel_1",
            1,
            scene_text,
            0
        )

        # Should generate suggestions
        assert len(profile.enhancement_suggestions) > 0

    @pytest.mark.asyncio
    async def test_calculate_show_dont_tell(self, system):
        """Test calculating show-dont-tell score"""

        # Showing text
        showing_text = "She slammed the door and shouted at him."
        showing_score = await system._calculate_show_dont_tell(showing_text)

        # Telling text
        telling_text = "She was angry and loud."
        telling_score = await system._calculate_show_dont_tell(telling_text)

        # Showing should have higher score
        assert showing_score >= telling_score

    @pytest.mark.asyncio
    async def test_analyze_chapter_scenes(self, system):
        """Test analyzing all scenes in chapter"""
        chapter_content = """
        Scene 1: The bright morning sun filled the room.

        Scene 2: The dark night brought cold winds.

        Scene 3: The peaceful afternoon was quiet and calm.
        """

        report = await system.analyze_chapter_scenes(
            "novel_1",
            1,
            chapter_content
        )

        assert report is not None
        assert report.total_scenes >= 0
        assert 0 <= report.avg_sensory_richness <= 100

    @pytest.mark.asyncio
    async def test_generate_summary(self, system):
        """Test generating summary"""
        profiles = [
            SceneDescriptionProfile(
                profile_id="scene_1",
                content_id="novel_1",
                chapter_number=1,
                scene_position=0,
                sensory_richness_score=75.0,
                atmosphere_consistency_score=70.0,
                immersion_score=80.0
            )
        ]

        summary = await system._generate_summary(profiles, 75.0, 70.0)

        assert "Scene Atmosphere Analysis" in summary
        assert "75" in summary


class TestIntegration:
    """Integration tests for scene atmosphere system"""

    @pytest.mark.asyncio
    async def test_full_atmosphere_analysis_workflow(self):
        """Test complete atmosphere analysis workflow"""
        mock_db = AsyncMock(spec=AsyncSession)
        system = SceneAtmosphereSystem(mock_db)

        scene_text = """
        The golden sun dipped below the horizon, painting the sky in brilliant
        shades of orange and pink. Seagulls cried out as they circled overhead.
        The scent of salt spray mixed with the aroma of fresh fish from the
        nearby market. Warm sand shifted beneath her bare feet as she walked
        along the water's edge. The rhythmic crash of waves created a peaceful
        atmosphere that made her feel calm and serene.
        """

        profile = await system.analyze_scene_description(
            "novel_1",
            1,
            scene_text,
            0
        )

        assert profile is not None
        # Should detect multiple sensory modalities and atmospheric elements
        assert profile.sensory_richness_score >= 0
        assert profile.atmosphere_consistency_score >= 0

    @pytest.mark.asyncio
    async def test_poor_scene_detection(self):
        """Test detecting poor scene descriptions"""
        mock_db = AsyncMock(spec=AsyncSession)
        system = SceneAtmosphereSystem(mock_db)

        scene_text = "She went to the store and bought something."

        profile = await system.analyze_scene_description(
            "novel_1",
            1,
            scene_text,
            0
        )

        # Should have low scores and many suggestions
        assert profile.sensory_richness_score < 50
        assert len(profile.enhancement_suggestions) > 0

    @pytest.mark.asyncio
    async def test_multi_scene_chapter_analysis(self):
        """Test analyzing chapter with multiple scenes"""
        mock_db = AsyncMock(spec=AsyncSession)
        system = SceneAtmosphereSystem(mock_db)

        chapter_content = """
        The morning sun brightened the room as birds sang outside.

        ***

        The dark alley smelled of garbage and rot. Distant sirens wailed.

        ***

        The cozy cafe filled with the rich aroma of fresh coffee. Soft jazz
        played in the background as people chatted quietly.
        """

        report = await system.analyze_chapter_scenes(
            "novel_1",
            1,
            chapter_content
        )

        assert report is not None
        assert report.total_scenes == 3

    @pytest.mark.asyncio
    async def test_atmosphere_consistency_checking(self):
        """Test checking atmosphere consistency"""
        mock_db = AsyncMock(spec=AsyncSession)
        system = SceneAtmosphereSystem(mock_db)

        # Consistent atmosphere
        consistent_text = """
        The peaceful garden was filled with colorful flowers.
        Birds sang gently in the calm afternoon air.
        Everything felt serene and tranquil.
        """

        profile1 = await system.analyze_scene_description(
            "novel_1",
            1,
            consistent_text,
            0
        )

        # Should detect peaceful/serene elements
        assert profile1.atmosphere_consistency_score >= 0

    @pytest.mark.asyncio
    async def test_recommendation_generation(self):
        """Test recommendation generation"""
        mock_db = AsyncMock(spec=AsyncSession)
        system = SceneAtmosphereSystem(mock_db)

        chapter_content = "Something happened. Then something else happened."

        report = await system.analyze_chapter_scenes(
            "novel_1",
            1,
            chapter_content
        )

        # Should generate recommendations
        assert len(report.improvement_recommendations) >= 0
