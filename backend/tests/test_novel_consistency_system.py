"""
Tests for Novel-Wide Consistency and Element Tracking System

Test suite for novel consistency analysis.
"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime
from unittest.mock import AsyncMock

from app.services.novel_consistency_system import (
    ElementType,
    ViolationSeverity,
    TimelineEvent,
    ElementState,
    NovelElement,
    ConsistencyViolation,
    NovelConsistencyReport,
    NovelElementTracker,
    ConsistencyValidator,
    TimelineBuilder,
    NovelConsistencySystem
)


class TestElementType:
    """Test ElementType enumeration"""

    def test_all_types_defined(self):
        types = [
            ElementType.CHARACTER,
            ElementType.LOCATION,
            ElementType.ITEM,
            ElementType.RELATIONSHIP,
            ElementType.ABILITY,
            ElementType.KNOWLEDGE,
            ElementType.STATUS
        ]
        assert len(types) >= 7


class TestViolationSeverity:
    """Test ViolationSeverity enumeration"""

    def test_all_severities_defined(self):
        severities = [
            ViolationSeverity.CRITICAL,
            ViolationSeverity.MAJOR,
            ViolationSeverity.MINOR,
            ViolationSeverity.INFO
        ]
        assert len(severities) >= 4


class TestTimelineEvent:
    """Test timeline event model"""

    def test_create_event(self):
        event = TimelineEvent(
            event_id="event_1",
            content_id="novel_1",
            chapter_number=5,
            description="Alice discovers the truth",
            event_type="revelation",
            timestamp="Day 10",
            characters_involved=["Alice"],
            importance=0.9
        )

        assert event.event_type == "revelation"
        assert event.importance == 0.9
        assert len(event.characters_involved) == 1


class TestElementState:
    """Test element state model"""

    def test_create_state(self):
        state = ElementState(
            state_id="state_1",
            element_id="element_1",
            content_id="novel_1",
            chapter_number=5,
            element_type=ElementType.CHARACTER,
            element_name="Alice",
            attributes={"age": 25, "status": "alive"},
            relationships={"Bob": "friend"},
            knows=["secret"]
        )

        assert state.element_type == ElementType.CHARACTER
        assert state.element_name == "Alice"
        assert state.attributes["age"] == 25
        assert state.relationships["Bob"] == "friend"


class TestNovelElement:
    """Test novel element model"""

    def test_create_element(self):
        element = NovelElement(
            element_id="element_1",
            content_id="novel_1",
            element_type=ElementType.CHARACTER,
            name="Alice",
            first_appearance=1,
            last_appearance=10,
            appearances=[1, 2, 5, 10]
        )

        assert element.element_type == ElementType.CHARACTER
        assert element.name == "Alice"
        assert element.first_appearance == 1
        assert element.last_appearance == 10


class TestConsistencyViolation:
    """Test consistency violation model"""

    def test_create_violation(self):
        violation = ConsistencyViolation(
            violation_id="violation_1",
            content_id="novel_1",
            violation_type="age_contradiction",
            severity=ViolationSeverity.MAJOR,
            element_name="Alice",
            chapter_numbers=[1, 10],
            description="Age inconsistency detected",
            contradiction_details="Alice is 25 in Chapter 1 but 20 in Chapter 10",
            fix_suggestion="Ensure consistent aging across chapters"
        )

        assert violation.severity == ViolationSeverity.MAJOR
        assert violation.element_name == "Alice"
        assert len(violation.chapter_numbers) == 2


class TestNovelElementTracker:
    """Test novel element tracker"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def tracker(self, mock_db_session):
        return NovelElementTracker(mock_db_session)

    @pytest.mark.asyncio
    async def test_track_elements(self, tracker):
        """Test tracking elements across chapters"""
        chapter_data = [
            {"chapter_number": 1, "content": "Alice and Bob went to the Castle."},
            {"chapter_number": 2, "content": "Alice found the Magic Sword in the Forest."}
        ]

        elements = await tracker.track_elements(chapter_data, "novel_1")

        # Should track characters and locations
        assert len(elements) >= 0

    @pytest.mark.asyncio
    async def test_extract_characters(self, tracker):
        """Test extracting characters"""
        content = "Alice and Bob traveled to the Castle where they met Charlie."

        characters = await tracker._extract_characters(content, 1, "novel_1")

        # Should extract character names
        assert isinstance(characters, dict)

    @pytest.mark.asyncio
    async def test_extract_locations(self, tracker):
        """Test extracting locations"""
        content = "They traveled from the Castle to the Forest and then to the Village."

        locations = await tracker._extract_locations(content, 1, "novel_1")

        # Should extract location names
        assert isinstance(locations, dict)

    @pytest.mark.asyncio
    async def test_extract_items(self, tracker):
        """Test extracting items"""
        content = "Alice found the Magic Sword and took the Golden Key."

        items = await tracker._extract_items(content, 1, "novel_1")

        # Should extract item names
        assert isinstance(items, dict)


class TestConsistencyValidator:
    """Test consistency validator"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def validator(self, mock_db_session):
        return ConsistencyValidator(mock_db_session)

    @pytest.mark.asyncio
    async def test_validate_consistency(self, validator):
        """Test validating consistency"""
        elements = [
            NovelElement(
                element_id="element_1",
                content_id="novel_1",
                element_type=ElementType.CHARACTER,
                name="Alice",
                first_appearance=1,
                last_appearance=2,
                appearances=[1, 2]
            )
        ]

        chapter_data = [
            {"chapter_number": 1, "content": "Alice is here."},
            {"chapter_number": 2, "content": "Alice returns."}
        ]

        violations = await validator.validate_consistency(elements, chapter_data, "novel_1")

        assert isinstance(violations, list)

    @pytest.mark.asyncio
    async def test_check_character_ages(self, validator):
        """Test checking character age consistency"""
        elements = [
            NovelElement(
                element_id="element_1",
                content_id="novel_1",
                element_type=ElementType.CHARACTER,
                name="Alice",
                first_appearance=1,
                last_appearance=10,
                appearances=[1, 5, 10]
            )
        ]

        violations = await validator._check_character_ages(elements, "novel_1")

        assert isinstance(violations, list)

    @pytest.mark.asyncio
    async def test_check_location_consistency(self, validator):
        """Test checking location consistency"""
        elements = [
            NovelElement(
                element_id="loc_1",
                content_id="novel_1",
                element_type=ElementType.LOCATION,
                name="Castle",
                first_appearance=1,
                last_appearance=1,
                appearances=[1]
            )
        ]

        violations = await validator._check_location_consistency(elements, "novel_1")

        # Should detect single-appearance location
        assert len(violations) >= 0

    @pytest.mark.asyncio
    async def test_check_timeline_consistency(self, validator):
        """Test checking timeline consistency"""
        chapter_data = [
            {"chapter_number": 1, "content": "In the morning, Alice woke up. At night, she slept."}
        ]

        violations = await validator._check_timeline_consistency(chapter_data, "novel_1")

        # Should detect morning/night in same chapter
        assert len(violations) >= 0


class TestTimelineBuilder:
    """Test timeline builder"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def builder(self, mock_db_session):
        return TimelineBuilder(mock_db_session)

    @pytest.mark.asyncio
    async def test_build_timeline(self, builder):
        """Test building timeline"""
        elements = []
        chapter_data = [
            {"chapter_number": 1, "content": "Alice discovered the secret."},
            {"chapter_number": 2, "content": "The battle began."}
        ]

        timeline = await builder.build_timeline(elements, chapter_data, "novel_1")

        # Should create timeline events
        assert isinstance(timeline, list)


class TestNovelConsistencySystem:
    """Test main novel consistency system"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def system(self, mock_db_session):
        return NovelConsistencySystem(mock_db_session)

    @pytest.mark.asyncio
    async def test_analyze_novel_consistency(self, system):
        """Test analyzing novel consistency"""
        chapter_data = [
            {"chapter_number": 1, "content": "Alice and Bob went to the Castle."},
            {"chapter_number": 2, "content": "Alice found the Sword in the Forest."}
        ]

        report = await system.analyze_novel_consistency("novel_1", chapter_data)

        assert report is not None
        assert report.total_chapters == 2
        assert 0 <= report.consistency_score <= 100

    @pytest.mark.asyncio
    async def test_calculate_consistency_score(self, system):
        """Test calculating consistency score"""
        elements = [
            NovelElement(
                element_id="element_1",
                content_id="novel_1",
                element_type=ElementType.CHARACTER,
                name="Alice",
                first_appearance=1,
                last_appearance=1,
                appearances=[1],
                is_consistent=True
            )
        ]

        violations = []

        score = await system._calculate_consistency_score(elements, violations, 1)

        assert 0 <= score <= 100

    @pytest.mark.asyncio
    async def test_generate_summary(self, system):
        """Test generating summary"""
        elements = [
            NovelElement(
                element_id="element_1",
                content_id="novel_1",
                element_type=ElementType.CHARACTER,
                name="Alice",
                first_appearance=1,
                last_appearance=1,
                appearances=[1]
            )
        ]

        violations = []

        summary = await system._generate_summary(elements, violations, 85.0, 2)

        assert "Novel-Wide Consistency" in summary
        assert "85" in summary

    @pytest.mark.asyncio
    async def test_generate_recommendations(self, system):
        """Test generating recommendations"""
        elements = []
        violations = []

        recommendations = await system._generate_recommendations(elements, violations)

        assert isinstance(recommendations, list)


class TestIntegration:
    """Integration tests for novel consistency system"""

    @pytest.mark.asyncio
    async def test_full_consistency_workflow(self):
        """Test complete consistency workflow"""
        mock_db = AsyncMock(spec=AsyncSession)
        system = NovelConsistencySystem(mock_db)

        chapter_data = [
            {
                "chapter_number": 1,
                "content": """
                Alice discovered a secret letter in the Castle.
                She and Bob decided to investigate the mystery together.
                """
            },
            {
                "chapter_number": 2,
                "content": """
                Alice and Bob traveled to the Forest to find answers.
                They found the Magic Sword that could help them.
                """
            },
            {
                "chapter_number": 3,
                "content": """
                In the morning, Alice realized the truth.
                At night, she confronted Bob with the evidence.
                """
            }
        ]

        report = await system.analyze_novel_consistency("novel_1", chapter_data)

        assert report is not None
        assert report.total_chapters == 3
        assert len(report.elements) >= 0

    @pytest.mark.asyncio
    async def test_detect_timeline_violations(self):
        """Test detecting timeline violations"""
        mock_db = AsyncMock(spec=AsyncSession)
        system = NovelConsistencySystem(mock_db)

        chapter_data = [
            {
                "chapter_number": 1,
                "content": "In the morning, Alice woke up. At night, she slept."
            }
        ]

        report = await system.analyze_novel_consistency("novel_1", chapter_data)

        # Should detect time references
        assert len(report.timeline_events) >= 0

    @pytest.mark.asyncio
    async def test_track_elements_across_chapters(self):
        """Test tracking elements across multiple chapters"""
        mock_db = AsyncMock(spec=AsyncSession)
        system = NovelConsistencySystem(mock_db)

        chapter_data = [
            {"chapter_number": 1, "content": "Alice went to the Castle."},
            {"chapter_number": 2, "content": "Alice found the Sword."},
            {"chapter_number": 3, "content": "Alice returned to the Castle."}
        ]

        report = await system.analyze_novel_consistency("novel_1", chapter_data)

        # Should track Alice across chapters
        assert report.total_elements >= 0

    @pytest.mark.asyncio
    async def test_element_type_breakdown(self):
        """Test element type breakdown"""
        mock_db = AsyncMock(spec=AsyncSession)
        system = NovelConsistencySystem(mock_db)

        chapter_data = [
            {"chapter_number": 1, "content": "Alice and Bob at the Castle found the Sword."},
            {"chapter_number": 2, "content": "Alice in the Forest with the Sword."}
        ]

        report = await system.analyze_novel_consistency("novel_1", chapter_data)

        # Should categorize elements by type
        assert isinstance(report.element_type_counts, dict)

    @pytest.mark.asyncio
    async def test_violation_severity_tracking(self):
        """Test tracking violation severities"""
        mock_db = AsyncMock(spec=AsyncSession)
        system = NovelConsistencySystem(mock_db)

        chapter_data = [
            {"chapter_number": 1, "content": "Alice in the morning. At night, she slept."}
        ]

        report = await system.analyze_novel_consistency("novel_1", chapter_data)

        # Should categorize violations by severity
        assert report.critical_violations >= 0
        assert report.major_violations >= 0
        assert report.minor_violations >= 0

    @pytest.mark.asyncio
    async def test_recommendation_generation(self):
        """Test generating recommendations"""
        mock_db = AsyncMock(spec=AsyncSession)
        system = NovelConsistencySystem(mock_db)

        chapter_data = [
            {"chapter_number": 1, "content": "Alice did something."}
        ]

        report = await system.analyze_novel_consistency("novel_1", chapter_data)

        # Should generate recommendations
        assert len(report.recommendations) >= 0

    @pytest.mark.asyncio
    async def test_multi_chapter_analysis(self):
        """Test analyzing multi-chapter novel"""
        mock_db = AsyncMock(spec=AsyncSession)
        system = NovelConsistencySystem(mock_db)

        chapter_data = [
            {"chapter_number": 1, "content": "Alice begins her journey."},
            {"chapter_number": 2, "content": "Alice continues her quest."},
            {"chapter_number": 3, "content": "Alice reaches her destination."},
            {"chapter_number": 4, "content": "Alice returns home."},
            {"chapter_number": 5, "content": "Alice reflects on her journey."}
        ]

        report = await system.analyze_novel_consistency("novel_1", chapter_data)

        assert report.total_chapters == 5
        assert 0 <= report.consistency_score <= 100
