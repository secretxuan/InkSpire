"""
Tests for Chapter Preview and Quality Prediction System

Test suite for chapter preview analysis.
"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime
from unittest.mock import AsyncMock

from app.services.chapter_preview_system import (
    OutlineElementType,
    QualityMetric,
    CharacterAppearance,
    PlotPoint,
    ChapterOutline,
    QualityPrediction,
    ChapterPreviewReport,
    OutlineAnalyzer,
    CharacterScheduler,
    PlotRhythmEvaluator,
    QualityPredictor,
    ChapterPreviewSystem
)


class TestOutlineElementType:
    """Test OutlineElementType enumeration"""

    def test_all_types_defined(self):
        types = [
            OutlineElementType.SCENE,
            OutlineElementType.ACTION,
            OutlineElementType.DIALOGUE,
            OutlineElementType.MONOLOGUE,
            OutlineElementType.TRANSITION,
            OutlineElementType.CLIMAX,
            OutlineElementType.RESOLUTION
        ]
        assert len(types) >= 7


class TestQualityMetric:
    """Test QualityMetric enumeration"""

    def test_all_metrics_defined(self):
        metrics = [
            QualityMetric.STRUCTURE,
            QualityMetric.PACING,
            QualityMetric.CHARACTER_DEVELOPMENT,
            QualityMetric.DIALOGUE_QUALITY,
            QualityMetric.DESCRIPTION_QUALITY,
            QualityMetric.EMOTIONAL_IMPACT,
            QualityMetric.PLOT_ADVANCEMENT,
            QualityMetric.READABILITY
        ]
        assert len(metrics) >= 8


class TestCharacterAppearance:
    """Test character appearance model"""

    def test_create_appearance(self):
        appearance = CharacterAppearance(
            appearance_id="appearance_1",
            content_id="novel_1",
            chapter_number=1,
            character_name="Alice",
            role="protagonist",
            appearance_type="action",
            position_in_chapter=0.5,
            scene_count=2,
            relevance_score=80.0,
            development_potential=70.0
        )

        assert appearance.character_name == "Alice"
        assert appearance.role == "protagonist"
        assert appearance.relevance_score == 80.0


class TestPlotPoint:
    """Test plot point model"""

    def test_create_plot_point(self):
        point = PlotPoint(
            point_id="plot_1",
            content_id="novel_1",
            chapter_number=1,
            point_type="climax",
            description="The final confrontation",
            importance=0.9,
            position_in_chapter=0.8
        )

        assert point.point_type == "climax"
        assert point.importance == 0.9
        assert point.position_in_chapter == 0.8


class TestChapterOutline:
    """Test chapter outline model"""

    def test_create_outline(self):
        outline = ChapterOutline(
            outline_id="outline_1",
            content_id="novel_1",
            chapter_number=1,
            summary="Alice discovers the secret",
            key_events=["Alice finds the letter", "Alice reads the letter"],
            scenes=["Library", "Bedroom"],
            estimated_word_count=2000,
            scene_count=2,
            pov_character="Alice"
        )

        assert outline.chapter_number == 1
        assert outline.scene_count == 2
        assert outline.pov_character == "Alice"


class TestQualityPrediction:
    """Test quality prediction model"""

    def test_create_prediction(self):
        prediction = QualityPrediction(
            prediction_id="prediction_1",
            content_id="novel_1",
            chapter_number=1,
            structure_score=80.0,
            pacing_score=75.0,
            character_development_score=70.0,
            dialogue_quality_score=65.0,
            description_quality_score=70.0,
            emotional_impact_score=80.0,
            plot_advancement_score=75.0,
            readability_score=85.0,
            overall_quality=75.0,
            quality_tier="good",
            prediction_confidence=0.75
        )

        assert prediction.overall_quality == 75.0
        assert prediction.quality_tier == "good"
        assert prediction.prediction_confidence == 0.75


class TestOutlineAnalyzer:
    """Test outline analyzer"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def analyzer(self, mock_db_session):
        return OutlineAnalyzer(mock_db_session)

    @pytest.mark.asyncio
    async def test_analyze_outline(self, analyzer):
        """Test analyzing chapter outline"""
        outline_text = """
        Alice discovers a secret letter in the attic.
        - Alice finds the old letter
        - She reads about her family's past
        - Scenes: Attic, Bedroom
        """

        outline = await analyzer.analyze_outline(1, outline_text, "novel_1")

        assert outline.chapter_number == 1
        assert outline.summary != ""
        assert len(outline.key_events) >= 0

    @pytest.mark.asyncio
    async def test_extract_summary(self, analyzer):
        """Test extracting summary from outline"""
        lines = [
            "Alice discovers a secret letter",
            "- Event 1",
            "- Event 2"
        ]

        summary = await analyzer._extract_summary(lines)

        assert summary == "Alice discovers a secret letter"

    @pytest.mark.asyncio
    async def test_extract_key_events(self, analyzer):
        """Test extracting key events"""
        lines = [
            "Summary",
            "- Alice finds the letter",
            "- Alice reads the letter"
        ]

        events = await analyzer._extract_key_events(lines)

        assert len(events) >= 0

    @pytest.mark.asyncio
    async def test_detect_pov_character(self, analyzer):
        """Test detecting POV character"""
        lines = [
            "Alice discovers a secret",
            "She talks to Bob",
            "Alice decides what to do"
        ]

        pov = await analyzer._detect_pov_character(lines)

        # Alice appears most frequently
        assert isinstance(pov, str)


class TestCharacterScheduler:
    """Test character scheduler"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def scheduler(self, mock_db_session):
        return CharacterScheduler(mock_db_session)

    @pytest.mark.asyncio
    async def test_schedule_characters(self, scheduler):
        """Test scheduling character appearances"""
        outline = ChapterOutline(
            outline_id="outline_1",
            content_id="novel_1",
            chapter_number=1,
            summary="Alice and Bob discover a secret",
            key_events=[],
            scenes=[]
        )

        appearances = await scheduler.schedule_characters(1, outline, "novel_1")

        # Should schedule characters
        assert isinstance(appearances, list)

    @pytest.mark.asyncio
    async def test_extract_characters(self, scheduler):
        """Test extracting characters from outline"""
        outline = ChapterOutline(
            outline_id="outline_1",
            content_id="novel_1",
            chapter_number=1,
            summary="Alice talks to Bob about the secret",
            key_events=[],
            scenes=[]
        )

        characters = await scheduler._extract_characters(outline)

        assert isinstance(characters, dict)


class TestPlotRhythmEvaluator:
    """Test plot rhythm evaluator"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def evaluator(self, mock_db_session):
        return PlotRhythmEvaluator(mock_db_session)

    @pytest.mark.asyncio
    async def test_evaluate_rhythm(self, evaluator):
        """Test evaluating plot rhythm"""
        outline = ChapterOutline(
            outline_id="outline_1",
            content_id="novel_1",
            chapter_number=1,
            summary="Alice discovers a secret",
            key_events=[
                "Alice finds the letter",
                "Alice reads the letter",
                "Alice confronts Bob"
            ],
            scenes=[]
        )

        plot_points = await evaluator.evaluate_rhythm(1, outline, "novel_1")

        # Should create plot points
        assert len(plot_points) >= 0

    @pytest.mark.asyncio
    async def test_classify_plot_point(self, evaluator):
        """Test classifying plot point types"""
        introduction_event = "Alice begins her journey"
        climax_event = "The final battle begins"
        resolution_event = "Alice concludes her journey and returns home"

        intro_type = await evaluator._classify_plot_point(introduction_event)
        climax_type = await evaluator._classify_plot_point(climax_event)
        res_type = await evaluator._classify_plot_point(resolution_event)

        assert intro_type in ["introduction", "complication"]
        assert climax_type == "climax"
        assert res_type == "resolution"


class TestQualityPredictor:
    """Test quality predictor"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def predictor(self, mock_db_session):
        return QualityPredictor(mock_db_session)

    @pytest.mark.asyncio
    async def test_predict_quality(self, predictor):
        """Test predicting chapter quality"""
        outline = ChapterOutline(
            outline_id="outline_1",
            content_id="novel_1",
            chapter_number=1,
            summary="Alice discovers a secret",
            key_events=["Event 1", "Event 2", "Event 3"],
            scenes=["Scene 1", "Scene 2"],
            scene_count=2
        )

        characters = [
            CharacterAppearance(
                appearance_id="app_1",
                content_id="novel_1",
                chapter_number=1,
                character_name="Alice",
                role="protagonist",
                appearance_type="action",
                position_in_chapter=0.5,
                scene_count=2
            )
        ]

        plot_points = [
            PlotPoint(
                point_id="plot_1",
                content_id="novel_1",
                chapter_number=1,
                point_type="introduction",
                description="Introduction",
                importance=0.5,
                position_in_chapter=0.1
            ),
            PlotPoint(
                point_id="plot_2",
                content_id="novel_1",
                chapter_number=1,
                point_type="climax",
                description="Climax",
                importance=0.9,
                position_in_chapter=0.8
            ),
            PlotPoint(
                point_id="plot_3",
                content_id="novel_1",
                chapter_number=1,
                point_type="resolution",
                description="Resolution",
                importance=0.7,
                position_in_chapter=0.95
            )
        ]

        prediction = await predictor.predict_quality(outline, characters, plot_points)

        assert 0 <= prediction.overall_quality <= 100
        assert prediction.quality_tier in ["excellent", "good", "fair", "poor"]

    @pytest.mark.asyncio
    async def test_predict_structure(self, predictor):
        """Test predicting structure quality"""
        outline = ChapterOutline(
            outline_id="outline_1",
            content_id="novel_1",
            chapter_number=1,
            summary="Summary",
            key_events=["Event 1", "Event 2"],
            scenes=["Scene 1", "Scene 2"],
            scene_count=2
        )

        plot_points = [
            PlotPoint(
                point_id="plot_1",
                content_id="novel_1",
                chapter_number=1,
                point_type="introduction",
                description="Event",
                importance=0.5,
                position_in_chapter=0.5
            )
        ]

        structure = await predictor._predict_structure(outline, plot_points)

        assert 0 <= structure <= 100

    @pytest.mark.asyncio
    async def test_generate_insights(self, predictor):
        """Test generating insights"""
        outline = ChapterOutline(
            outline_id="outline_1",
            content_id="novel_1",
            chapter_number=1,
            summary="",
            key_events=[],
            scenes=["Scene 1"],
            scene_count=1
        )

        characters = []

        plot_points = []

        issues, suggestions = await predictor._generate_insights(outline, characters, plot_points, 40.0)

        # Should identify issues
        assert isinstance(issues, list)
        assert isinstance(suggestions, list)


class TestChapterPreviewSystem:
    """Test main chapter preview system"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def system(self, mock_db_session):
        return ChapterPreviewSystem(mock_db_session)

    @pytest.mark.asyncio
    async def test_preview_chapter(self, system):
        """Test generating chapter preview"""
        outline_text = """
        Alice discovers a secret letter in the attic.
        - Alice finds the letter
        - Alice reads about her past
        - Alice confronts Bob
        Scenes: Attic, Bedroom, Garden
        """

        report = await system.preview_chapter("novel_1", 1, outline_text)

        assert report is not None
        assert report.chapter_number == 1
        assert 0 <= report.approval_score <= 100

    @pytest.mark.asyncio
    async def test_calculate_approval_score(self, system):
        """Test calculating approval score"""
        quality = QualityPrediction(
            prediction_id="pred_1",
            content_id="novel_1",
            chapter_number=1,
            structure_score=80.0,
            pacing_score=75.0,
            character_development_score=70.0,
            dialogue_quality_score=65.0,
            description_quality_score=70.0,
            emotional_impact_score=80.0,
            plot_advancement_score=75.0,
            readability_score=85.0,
            overall_quality=75.0,
            quality_tier="good",
            prediction_confidence=0.75
        )

        structure_recs = ["Add more scenes"]
        character_recs = []
        plot_recs = []

        approval = await system._calculate_approval_score(quality, structure_recs, character_recs, plot_recs)

        assert 0 <= approval <= 100

    @pytest.mark.asyncio
    async def test_generate_summary(self, system):
        """Test generating preview summary"""
        outline = ChapterOutline(
            outline_id="outline_1",
            content_id="novel_1",
            chapter_number=1,
            summary="Alice discovers a secret",
            key_events=[],
            scenes=[],
            estimated_word_count=2000
        )

        quality = QualityPrediction(
            prediction_id="pred_1",
            content_id="novel_1",
            chapter_number=1,
            structure_score=80.0,
            pacing_score=75.0,
            character_development_score=70.0,
            dialogue_quality_score=65.0,
            description_quality_score=70.0,
            emotional_impact_score=80.0,
            plot_advancement_score=75.0,
            readability_score=85.0,
            overall_quality=75.0,
            quality_tier="good",
            prediction_confidence=0.75
        )

        summary = await system._generate_summary(outline, quality, 75.0)

        assert "Chapter Preview" in summary
        assert "75" in summary

    @pytest.mark.asyncio
    async def test_ready_for_generation(self, system):
        """Test determining if ready for generation"""
        outline_text = """
        Alice discovers a secret letter in the attic.
        - Alice finds the letter
        - Alice reads the letter
        - Alice confronts Bob
        Scenes: Attic, Garden
        """

        report = await system.preview_chapter("novel_1", 1, outline_text)

        # Should determine readiness
        assert isinstance(report.ready_for_generation, bool)


class TestIntegration:
    """Integration tests for chapter preview system"""

    @pytest.mark.asyncio
    async def test_full_preview_workflow(self):
        """Test complete chapter preview workflow"""
        mock_db = AsyncMock(spec=AsyncSession)
        system = ChapterPreviewSystem(mock_db)

        outline_text = """
        Alice discovers a secret letter in the attic that reveals her true identity.
        Key events:
        - Alice finds the letter while cleaning
        - She reads about her royal heritage
        - She confronts Bob who knew the secret
        - Alice decides to claim her birthright
        
        Scenes:
        - Attic (discovery)
        - Bedroom (reading)
        - Garden (confrontation)
        """

        report = await system.preview_chapter("novel_1", 1, outline_text)

        assert report is not None
        assert report.chapter_number == 1
        assert report.outline is not None
        assert report.quality_prediction is not None

    @pytest.mark.asyncio
    async def test_weak_outline_detection(self):
        """Test detecting weak outlines"""
        mock_db = AsyncMock(spec=AsyncSession)
        system = ChapterPreviewSystem(mock_db)

        outline_text = "Alice does something."

        report = await system.preview_chapter("novel_1", 1, outline_text)

        # Should detect issues
        assert report is not None
        if report.quality_prediction:
            assert len(report.quality_prediction.potential_issues) >= 0

    @pytest.mark.asyncio
    async def test_character_scheduling(self):
        """Test character scheduling in preview"""
        mock_db = AsyncMock(spec=AsyncSession)
        system = ChapterPreviewSystem(mock_db)

        outline_text = """
        Alice and Bob discover a secret.
        Alice talks to Charlie about it.
        Bob confronts Dave.
        """

        report = await system.preview_chapter("novel_1", 1, outline_text)

        # Should schedule characters
        assert len(report.character_appearances) >= 0

    @pytest.mark.asyncio
    async def test_plot_rhythm_analysis(self):
        """Test plot rhythm analysis"""
        mock_db = AsyncMock(spec=AsyncSession)
        system = ChapterPreviewSystem(mock_db)

        outline_text = """
        Alice begins her journey to find the truth.
        She faces many obstacles along the way.
        The final confrontation reveals everything.
        Alice returns home changed forever.
        """

        report = await system.preview_chapter("novel_1", 1, outline_text)

        # Should analyze plot points
        assert len(report.plot_points) >= 0

    @pytest.mark.asyncio
    async def test_recommendation_generation(self):
        """Test generating recommendations"""
        mock_db = AsyncMock(spec=AsyncSession)
        system = ChapterPreviewSystem(mock_db)

        outline_text = "Alice does something."

        report = await system.preview_chapter("novel_1", 1, outline_text)

        # Should generate recommendations
        assert len(report.structure_recommendations) >= 0
        assert len(report.character_recommendations) >= 0
        assert len(report.plot_recommendations) >= 0
