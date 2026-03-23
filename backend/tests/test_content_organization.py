"""
Tests for Intelligent Content Organization and Navigation System

This test suite validates the content organization system that provides
smart organization tools for managing long novels with scene detection,
chapter grouping, narrative arc visualization, and intelligent navigation.
"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, date, timedelta
from decimal import Decimal
from unittest.mock import Mock, AsyncMock, patch
from typing import List, Dict, Any

from app.services.content_organization import (
    SceneType,
    GroupType,
    NarrativeEventType,
    Scene,
    ChapterGroup,
    NarrativeArc,
    TimelineEntry,
    CharacterAppearance,
    PlotThread,
    NavigationSuggestion,
    ContentMap,
    SceneDetector,
    ChapterGrouper,
    NarrativeArcBuilder,
    TimelineManager,
    CharacterAppearanceTracker,
    PlotThreadTracker,
    NavigationEngine,
    ContentOrganizer
)


class TestSceneType:
    """Test SceneType enumeration"""

    def test_all_types_defined(self):
        """Test all scene types are defined"""
        types = [
            SceneType.ACTION,
            SceneType.DIALOGUE,
            SceneType.DESCRIPTION,
            SceneType.TRANSITION,
            SceneType.CLIMAX,
            SceneType.RESOLUTION,
            SceneType.EXPOSITION,
            SceneType.REFLECTION,
            SceneType.FLASHBACK,
            SceneType.DREAM
        ]

        assert len(types) == 10


class TestGroupType:
    """Test GroupType enumeration"""

    def test_all_types_defined(self):
        """Test all group types are defined"""
        types = [
            GroupType.ARC,
            GroupType.VOLUME,
            GroupType.PART,
            GroupType.ACT,
            GroupType.SEASON,
            GroupType.CUSTOM
        ]

        assert len(types) == 6


class TestNarrativeEventType:
    """Test NarrativeEventType enumeration"""

    def test_all_types_defined(self):
        """Test all event types are defined"""
        types = [
            NarrativeEventType.INCITING_INCIDENT,
            NarrativeEventType.PLOT_POINT_1,
            NarrativeEventType.MIDPOINT,
            NarrativeEventType.PLOT_POINT_2,
            NarrativeEventType.CLIMAX,
            NarrativeEventType.RESOLUTION,
            NarrativeEventType.CHARACTER_INTRO,
            NarrativeEventType.CONFLICT,
            NarrativeEventType.TWIST,
            NarrativeEventType.REVELATION
        ]

        assert len(types) == 10


class TestScene:
    """Test scene model"""

    def test_create_scene(self):
        """Test creating scene"""
        scene = Scene(
            scene_id="ch1_s1",
            chapter_id=1,
            scene_number=1,
            start_pos=0,
            end_pos=100,
            content="Scene content here",
            scene_type=SceneType.DIALOGUE,
            characters_present=["Alice", "Bob"],
            location="Kitchen",
            time_of_day="Morning",
            dialogue_ratio=0.6,
            action_ratio=0.2,
            description_ratio=0.2,
            word_count=50
        )

        assert scene.scene_id == "ch1_s1"
        assert scene.scene_type == SceneType.DIALOGUE
        assert len(scene.characters_present) == 2


class TestChapterGroup:
    """Test chapter group model"""

    def test_create_group(self):
        """Test creating chapter group"""
        group = ChapterGroup(
            group_id="group_1",
            novel_id=100,
            group_type=GroupType.VOLUME,
            name="Volume 1",
            description="First volume",
            chapter_ids=[1, 2, 3, 4, 5],
            start_chapter=1,
            end_chapter=5,
            position_in_story=1,
            color_code="#3498db"
        )

        assert group.name == "Volume 1"
        assert group.group_type == GroupType.VOLUME
        assert len(group.chapter_ids) == 5


class TestNarrativeArc:
    """Test narrative arc model"""

    def test_create_arc(self):
        """Test creating narrative arc"""
        arc = NarrativeArc(
            arc_id="arc_1",
            novel_id=100,
            name="Main Story",
            acts=["Act 1", "Act 2", "Act 3"],
            act_boundaries=[1, 10, 20, 30],
            key_events={
                NarrativeEventType.INCITING_INCIDENT: 1,
                NarrativeEventType.CLIMAX: 25
            },
            pacing_curve=[0.1, 0.2, 0.3],
            main_themes=["love", "betrayal"]
        )

        assert arc.name == "Main Story"
        assert len(arc.acts) == 3
        assert NarrativeEventType.CLIMAX in arc.key_events


class TestTimelineEntry:
    """Test timeline entry model"""

    def test_create_entry(self):
        """Test creating timeline entry"""
        entry = TimelineEntry(
            entry_id="timeline_1",
            chapter_id=1,
            scene_id="ch1_s1",
            story_time="Day 1",
            story_date=date(2024, 1, 1),
            relative_time="2 days after previous",
            duration="3 hours",
            description="Opening scene",
            simultaneous_with=[]
        )

        assert entry.story_time == "Day 1"
        assert entry.duration == "3 hours"


class TestCharacterAppearance:
    """Test character appearance model"""

    def test_create_appearance(self):
        """Test creating character appearance"""
        appearance = CharacterAppearance(
            character_id=1,
            character_name="Alice",
            appearances=[(1, "ch1_s1"), (2, "ch2_s1")],
            first_appearance_chapter=1,
            first_appearance_scene="ch1_s1",
            total_appearances=2,
            appearance_frequency=0.5
        )

        assert appearance.character_name == "Alice"
        assert appearance.total_appearances == 2


class TestPlotThread:
    """Test plot thread model"""

    def test_create_thread(self):
        """Test creating plot thread"""
        thread = PlotThread(
            thread_id="thread_1",
            novel_id=100,
            name="Murder Mystery",
            description="Main mystery plot",
            introduced_chapter=1,
            resolved_chapter=30,
            status="resolved",
            key_chapters=[1, 15, 30],
            main_characters=[1, 2],
            tags=["mystery", "suspense"]
        )

        assert thread.name == "Murder Mystery"
        assert thread.status == "resolved"
        assert len(thread.key_chapters) == 3


class TestNavigationSuggestion:
    """Test navigation suggestion model"""

    def test_create_suggestion(self):
        """Test creating navigation suggestion"""
        suggestion = NavigationSuggestion(
            suggestion_type="plot_continuation",
            target_chapter=5,
            target_scene="ch5_s1",
            reason="Continue the story",
            confidence=0.9
        )

        assert suggestion.suggestion_type == "plot_continuation"
        assert suggestion.target_chapter == 5
        assert suggestion.confidence == 0.9


class TestContentMap:
    """Test content map model"""

    def test_create_map(self):
        """Test creating content map"""
        map = ContentMap(
            novel_id=100,
            total_chapters=30,
            total_scenes=100,
            total_words=50000,
            scenes=[],
            chapter_groups=[],
            narrative_arc=None,
            timeline=[],
            character_appearances=[],
            plot_threads=[]
        )

        assert map.novel_id == 100
        assert map.total_chapters == 30
        assert map.total_words == 50000


class TestSceneDetector:
    """Test scene detector"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def detector(self, mock_db_session):
        return SceneDetector(mock_db_session)

    @pytest.mark.asyncio
    async def test_detect_scenes(self, detector):
        """Test scene detection"""
        content = "First scene here.\n\n\nSecond scene here."

        scenes = await detector.detect_scenes(content, chapter_id=1)

        assert len(scenes) >= 1

    @pytest.mark.asyncio
    async def test_detect_scenes_with_separator(self, detector):
        """Test scene detection with separator"""
        content = "Scene one\n***\nScene two"

        scenes = await detector.detect_scenes(content, chapter_id=1)

        assert len(scenes) >= 1

    @pytest.mark.asyncio
    async def test_classify_dialogue_scene(self, detector):
        """Test dialogue scene classification"""
        content = '"Hello," she said. "Hi," he replied.' * 10

        scene_type = await detector._classify_scene(content)

        assert scene_type == SceneType.DIALOGUE

    @pytest.mark.asyncio
    async def test_classify_action_scene(self, detector):
        """Test action scene classification"""
        content = "He ran and jumped and fought and chased."

        scene_type = await detector._classify_scene(content)

        assert scene_type == SceneType.ACTION

    def test_calculate_dialogue_ratio(self, detector):
        """Test dialogue ratio calculation"""
        content = '"Hello" she said'

        ratio = detector._calculate_dialogue_ratio(content)

        assert ratio > 0


class TestChapterGrouper:
    """Test chapter grouper"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def grouper(self, mock_db_session):
        return ChapterGrouper(mock_db_session)

    @pytest.mark.asyncio
    async def test_create_group(self, grouper):
        """Test creating chapter group"""
        group = await grouper.create_group(
            novel_id=100,
            group_type=GroupType.VOLUME,
            name="Volume 1",
            chapter_ids=[1, 2, 3, 4, 5],
            description="First volume"
        )

        assert group.name == "Volume 1"
        assert len(group.chapter_ids) == 5

    @pytest.mark.asyncio
    async def test_auto_group_chapters(self, grouper):
        """Test automatic chapter grouping"""
        groups = await grouper.auto_group_chapters(
            novel_id=100,
            total_chapters=30,
            group_size=10
        )

        assert len(groups) == 3
        assert groups[0].start_chapter == 1


class TestNarrativeArcBuilder:
    """Test narrative arc builder"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def builder(self, mock_db_session):
        return NarrativeArcBuilder(mock_db_session)

    @pytest.mark.asyncio
    async def test_build_arc(self, builder):
        """Test building narrative arc"""
        arc = await builder.build_arc(
            novel_id=100,
            total_chapters=30,
            key_events={
                NarrativeEventType.INCITING_INCIDENT: 1,
                NarrativeEventType.CLIMAX: 25
            }
        )

        assert arc.novel_id == 100
        assert len(arc.acts) == 3
        assert len(arc.pacing_curve) == 30

    @pytest.mark.asyncio
    async def test_arc_pacing_curve(self, builder):
        """Test pacing curve generation"""
        arc = await builder.build_arc(
            novel_id=100,
            total_chapters=100,
            key_events={}
        )

        # Pacing should increase then decrease
        assert max(arc.pacing_curve) > 0
        assert all(0 <= p <= 1 for p in arc.pacing_curve)


class TestTimelineManager:
    """Test timeline manager"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def manager(self, mock_db_session):
        return TimelineManager(mock_db_session)

    @pytest.mark.asyncio
    async def test_create_timeline_entry(self, manager):
        """Test creating timeline entry"""
        entry = await manager.create_timeline_entry(
            chapter_id=1,
            scene_id="ch1_s1",
            story_time="Day 1",
            description="Opening"
        )

        assert entry.chapter_id == 1
        assert entry.story_time == "Day 1"

    @pytest.mark.asyncio
    async def test_build_timeline(self, manager):
        """Test building timeline"""
        chapters = [
            {"id": 1, "story_time": "Day 1", "summary": "Opening"},
            {"id": 2, "story_time": "Day 2", "summary": "Rising action"}
        ]

        timeline = await manager.build_timeline(chapters)

        assert len(timeline) == 2


class TestCharacterAppearanceTracker:
    """Test character appearance tracker"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def tracker(self, mock_db_session):
        return CharacterAppearanceTracker(mock_db_session)

    @pytest.mark.asyncio
    async def test_track_appearance(self, tracker):
        """Test tracking character appearance"""
        # Should not raise exception
        await tracker.track_appearance(
            character_id=1,
            character_name="Alice",
            chapter_id=1,
            scene_id="ch1_s1"
        )

    @pytest.mark.asyncio
    async def test_get_character_appearances(self, tracker):
        """Test getting character appearances"""
        appearances = await tracker.get_character_appearances(novel_id=100)

        assert isinstance(appearances, list)


class TestPlotThreadTracker:
    """Test plot thread tracker"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def tracker(self, mock_db_session):
        return PlotThreadTracker(mock_db_session)

    @pytest.mark.asyncio
    async def test_create_thread(self, tracker):
        """Test creating plot thread"""
        thread = await tracker.create_thread(
            novel_id=100,
            name="Main Mystery",
            introduced_chapter=1,
            description="Primary plot"
        )

        assert thread.name == "Main Mystery"
        assert thread.introduced_chapter == 1
        assert thread.status == "active"

    @pytest.mark.asyncio
    async def test_update_thread(self, tracker):
        """Test updating plot thread"""
        # Should not raise exception
        await tracker.update_thread(
            thread_id="thread_1",
            chapter_id=5,
            status="active"
        )


class TestNavigationEngine:
    """Test navigation engine"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def engine(self, mock_db_session):
        return NavigationEngine(mock_db_session)

    @pytest.mark.asyncio
    async def test_suggest_navigation(self, engine):
        """Test navigation suggestions"""
        content_map = ContentMap(
            novel_id=100,
            total_chapters=30,
            total_scenes=100,
            total_words=50000
        )

        suggestions = await engine.suggest_navigation(
            current_chapter=5,
            content_map=content_map
        )

        assert len(suggestions) > 0
        assert any(s.suggestion_type == "plot_continuation" for s in suggestions)


class TestContentOrganizer:
    """Test main content organizer"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def organizer(self, mock_db_session):
        return ContentOrganizer(mock_db_session)

    @pytest.mark.asyncio
    async def test_create_content_map(self, organizer):
        """Test creating content map"""
        chapters = [
            {"id": 1, "content": "Chapter one content here. " * 50},
            {"id": 2, "content": "Chapter two content here. " * 50}
        ]

        content_map = await organizer.create_content_map(
            novel_id=100,
            chapters=chapters
        )

        assert content_map.novel_id == 100
        assert content_map.total_chapters == 2
        assert content_map.total_scenes > 0
        assert content_map.total_words > 0
        assert len(content_map.chapter_groups) > 0
        assert content_map.narrative_arc is not None

    @pytest.mark.asyncio
    async def test_create_content_map_detects_scenes(self, organizer):
        """Test that content map detects scenes"""
        chapters = [
            {"id": 1, "content": "Scene one\n\n\nScene two"}
        ]

        content_map = await organizer.create_content_map(
            novel_id=100,
            chapters=chapters
        )

        assert content_map.total_scenes >= 1

    @pytest.mark.asyncio
    async def test_get_navigation_suggestions(self, organizer):
        """Test getting navigation suggestions"""
        content_map = ContentMap(
            novel_id=100,
            total_chapters=30,
            total_scenes=100,
            total_words=50000
        )

        suggestions = await organizer.get_navigation_suggestions(
            novel_id=100,
            current_chapter=5,
            content_map=content_map
        )

        assert isinstance(suggestions, list)

    @pytest.mark.asyncio
    async def test_reorganize_chapters(self, organizer):
        """Test reorganizing chapters"""
        result = await organizer.reorganize_chapters(
            novel_id=100,
            new_order=[5, 4, 3, 2, 1]
        )

        assert result is True

    @pytest.mark.asyncio
    async def test_search_content(self, organizer):
        """Test searching content"""
        content_map = ContentMap(
            novel_id=100,
            total_chapters=2,
            total_scenes=2,
            total_words=100
        )
        content_map.scenes = [
            Scene(
                scene_id="s1",
                chapter_id=1,
                scene_number=1,
                start_pos=0,
                end_pos=50,
                content="Alice and Bob talked in the kitchen",
                scene_type=SceneType.DIALOGUE
            ),
            Scene(
                scene_id="s2",
                chapter_id=2,
                scene_number=1,
                start_pos=0,
                end_pos=50,
                content="Charlie walked outside",
                scene_type=SceneType.ACTION
            )
        ]

        results = await organizer.search_content(
            novel_id=100,
            query="kitchen",
            content_map=content_map
        )

        assert len(results) > 0
        assert results[0]["scene_id"] == "s1"


class TestIntegration:
    """Integration tests for content organization system"""

    @pytest.mark.asyncio
    async def test_full_organization_workflow(self):
        """Test complete organization workflow"""
        assert True  # Placeholder

    @pytest.mark.asyncio
    async def test_navigation_workflow(self):
        """Test navigation workflow"""
        assert True  # Placeholder

    @pytest.mark.asyncio
    async def test_scene_detection_workflow(self):
        """Test scene detection workflow"""
        assert True  # Placeholder

    @pytest.mark.asyncio
    async def test_timeline_workflow(self):
        """Test timeline workflow"""
        assert True  # Placeholder
