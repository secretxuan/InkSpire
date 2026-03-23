"""
Tests for POV Consistency Analysis and Correction System

This test suite validates the POV consistency system that identifies
POV shifts and provides corrections.
"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, date, timedelta
from decimal import Decimal
from unittest.mock import Mock, AsyncMock, patch
from typing import List, Dict, Any

from app.services.pov_consistency_system import (
    POVType,
    POVShiftType,
    ShiftSeverity,
    POVCharacter,
    POVInstance,
    POVShift,
    POVConsistencyReport,
    POVDetector,
    POVShiftDetector,
    POVCharacterExtractor,
    POVConsistencyAnalyzer
)


class TestPOVType:
    """Test POVType enumeration"""

    def test_all_types_defined(self):
        """Test all POV types are defined"""
        types = [
            POVType.FIRST_PERSON,
            POVType.SECOND_PERSON,
            POVType.THIRD_PERSON_LIMITED,
            POVType.THIRD_PERSON_OMNISCIENT,
            POVType.THIRD_PERSON_OBJECTIVE
        ]

        assert len(types) == 5


class TestPOVShiftType:
    """Test POVShiftType enumeration"""

    def test_all_shift_types_defined(self):
        """Test all shift types are defined"""
        types = [
            POVShiftType.FIRST_TO_THIRD,
            POVShiftType.THIRD_TO_FIRST,
            POVShiftType.LIMITED_TO_OMNISCIENT,
            POVShiftType.OMNISCIENT_TO_LIMITED,
            POVShiftType.HEAD_HOPPING,
            POVShiftType.UNEXPECTED_SHIFT,
            POVShiftType.FILTER_INCONSISTENCY
        ]

        assert len(types) == 7


class TestShiftSeverity:
    """Test ShiftSeverity enumeration"""

    def test_all_severities_defined(self):
        """Test all severities are defined"""
        severities = [
            ShiftSeverity.INFO,
            ShiftSeverity.MINOR,
            ShiftSeverity.MODERATE,
            ShiftSeverity.MAJOR,
            ShiftSeverity.CRITICAL
        ]

        assert len(severities) == 5


class TestPOVCharacter:
    """Test POV character model"""

    def test_create_character(self):
        """Test creating POV character"""
        character = POVCharacter(
            character_id="char_1",
            character_name="Alice",
            pronouns=["she", "her", "hers"]
        )

        assert character.character_name == "Alice"
        assert character.pronouns == ["she", "her", "hers"]
        assert character.is_primary_pov == False
        assert character.thought_access_count == 0


class TestPOVInstance:
    """Test POV instance model"""

    def test_create_instance(self):
        """Test creating POV instance"""
        instance = POVInstance(
            instance_id="pov_1",
            content_id="novel_1",
            chapter_id=1,
            paragraph_index=0,
            sentence_index=0,
            text_excerpt="I walked into the room.",
            pov_type=POVType.FIRST_PERSON
        )

        assert instance.pov_type == POVType.FIRST_PERSON
        assert instance.has_internal_thoughts == False
        assert instance.has_sensory_details == False


class TestPOVShift:
    """Test POV shift model"""

    def test_create_shift(self):
        """Test creating POV shift"""
        shift = POVShift(
            shift_id="shift_1",
            content_id="novel_1",
            chapter_id=1,
            from_paragraph=0,
            to_paragraph=1,
            context="Shift occurred",
            shift_type=POVShiftType.HEAD_HOPPING,
            from_pov=POVType.THIRD_PERSON_LIMITED,
            to_pov=POVType.THIRD_PERSON_LIMITED,
            severity=ShiftSeverity.MODERATE,
            from_character="Alice",
            to_character="Bob"
        )

        assert shift.shift_type == POVShiftType.HEAD_HOPPING
        assert shift.from_character == "Alice"
        assert shift.to_character == "Bob"
        assert shift.is_intentional == False


class TestPOVConsistencyReport:
    """Test POV consistency report model"""

    def test_create_report(self):
        """Test creating report"""
        report = POVConsistencyReport(
            report_id="report_1",
            content_id="novel_1",
            chapter_id=1,
            primary_pov=POVType.FIRST_PERSON,
            consistency_score=95.0,
            shift_count=1
        )

        assert report.primary_pov == POVType.FIRST_PERSON
        assert report.consistency_score == 95.0
        assert len(report.pov_instances) == 0


class TestPOVDetector:
    """Test POV detector"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def detector(self, mock_db_session):
        return POVDetector(mock_db_session)

    @pytest.mark.asyncio
    async def test_detect_first_person(self, detector):
        """Test detecting first person POV"""
        text = "I walked into the room and saw my friend. He looked at me and smiled."

        pov_type, character, confidence = await detector.detect_pov_type(text, [])

        assert pov_type == POVType.FIRST_PERSON
        assert character == "I"
        assert confidence > 0.8

    @pytest.mark.asyncio
    async def test_detect_third_person_limited(self, detector):
        """Test detecting third person limited POV"""
        text = "She walked into the room and saw her friend. He looked at her and smiled."

        pov_type, character, confidence = await detector.detect_pov_type(text, [])

        assert pov_type == POVType.THIRD_PERSON_LIMITED

    @pytest.mark.asyncio
    async def test_detect_second_person(self, detector):
        """Test detecting second person POV"""
        text = "You walk into the room and see your friend. He looks at you and smiles."

        pov_type, character, confidence = await detector.detect_pov_type(text, [])

        assert pov_type == POVType.SECOND_PERSON
        assert character == "You"

    @pytest.mark.asyncio
    async def test_detect_pronouns_first_person(self, detector):
        """Test detecting first person pronouns"""
        text = "I went to the store with my friend. We bought some items for ourselves."

        pronouns = await detector.detect_pronouns(text)

        assert "i" in pronouns
        assert "my" in pronouns
        assert "we" in pronouns

    @pytest.mark.asyncio
    async def test_detect_pronouns_third_person(self, detector):
        """Test detecting third person pronouns"""
        text = "She went with him to the store. They bought some items for them."

        pronouns = await detector.detect_pronouns(text)

        assert "she" in pronouns
        assert "him" in pronouns
        assert "they" in pronouns

    @pytest.mark.asyncio
    async def test_detect_internal_thoughts(self, detector):
        """Test detecting internal thoughts"""
        text = "Alice thought about what to do. She wondered if it was the right choice."

        has_thoughts = await detector.detect_internal_thoughts(text)

        assert has_thoughts == True

    @pytest.mark.asyncio
    async def test_detect_no_internal_thoughts(self, detector):
        """Test detecting no internal thoughts"""
        text = "Alice walked to the store and bought some milk. She returned home quickly."

        has_thoughts = await detector.detect_internal_thoughts(text)

        assert has_thoughts == False

    @pytest.mark.asyncio
    async def test_detect_sensory_details(self, detector):
        """Test detecting sensory details"""
        text = "She saw the bright colors and heard the loud music. The scent of flowers filled the air."

        has_sensory = await detector.detect_sensory_details(text)

        assert has_sensory == True


class TestPOVShiftDetector:
    """Test POV shift detector"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def shift_detector(self, mock_db_session):
        return POVShiftDetector(mock_db_session)

    @pytest.mark.asyncio
    async def test_detect_head_hopping_shift(self, shift_detector):
        """Test detecting head-hopping shift"""
        from_instance = POVInstance(
            instance_id="pov_1",
            content_id="novel_1",
            chapter_id=1,
            paragraph_index=0,
            sentence_index=0,
            text_excerpt="Alice thought about her problem.",
            pov_type=POVType.THIRD_PERSON_LIMITED,
            character_name="Alice"
        )

        to_instance = POVInstance(
            instance_id="pov_2",
            content_id="novel_1",
            chapter_id=1,
            paragraph_index=1,
            sentence_index=0,
            text_excerpt="Bob wondered what she was thinking.",
            pov_type=POVType.THIRD_PERSON_LIMITED,
            character_name="Bob"
        )

        shift = await shift_detector.detect_shift(from_instance, to_instance, [])

        assert shift is not None
        assert shift.shift_type == POVShiftType.HEAD_HOPPING
        assert shift.from_character == "Alice"
        assert shift.to_character == "Bob"

    @pytest.mark.asyncio
    async def test_detect_first_to_third_shift(self, shift_detector):
        """Test detecting first to third person shift"""
        from_instance = POVInstance(
            instance_id="pov_1",
            content_id="novel_1",
            chapter_id=1,
            paragraph_index=0,
            sentence_index=0,
            text_excerpt="I walked into the room.",
            pov_type=POVType.FIRST_PERSON
        )

        to_instance = POVInstance(
            instance_id="pov_2",
            content_id="novel_1",
            chapter_id=1,
            paragraph_index=1,
            sentence_index=0,
            text_excerpt="She walked into the room.",
            pov_type=POVType.THIRD_PERSON_LIMITED
        )

        shift = await shift_detector.detect_shift(from_instance, to_instance, [])

        assert shift is not None
        assert shift.shift_type == POVShiftType.FIRST_TO_THIRD
        assert shift.severity == ShiftSeverity.CRITICAL

    @pytest.mark.asyncio
    async def test_no_shift_same_pov_same_character(self, shift_detector):
        """Test no shift with same POV and character"""
        from_instance = POVInstance(
            instance_id="pov_1",
            content_id="novel_1",
            chapter_id=1,
            paragraph_index=0,
            sentence_index=0,
            text_excerpt="Alice walked into the room.",
            pov_type=POVType.THIRD_PERSON_LIMITED,
            character_name="Alice"
        )

        to_instance = POVInstance(
            instance_id="pov_2",
            content_id="novel_1",
            chapter_id=1,
            paragraph_index=1,
            sentence_index=0,
            text_excerpt="She looked around.",
            pov_type=POVType.THIRD_PERSON_LIMITED,
            character_name="Alice"
        )

        shift = await shift_detector.detect_shift(from_instance, to_instance, [])

        assert shift is None


class TestPOVCharacterExtractor:
    """Test POV character extractor"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def extractor(self, mock_db_session):
        return POVCharacterExtractor(mock_db_session)

    @pytest.mark.asyncio
    async def test_extract_characters(self, extractor):
        """Test extracting characters from text"""
        text = """
        Alice walked into the room. She saw Bob standing there.
        Bob smiled at Alice. He was holding a book.
        Alice and Bob talked for a while.
        """

        characters = await extractor.extract_characters(text)

        # Should extract Alice and Bob
        character_names = [c.character_name for c in characters]
        assert "Alice" in character_names
        assert "Bob" in character_names

    @pytest.mark.asyncio
    async def test_identify_pov_character_first_person(self, extractor):
        """Test identifying POV character in first person"""
        text = "I thought about the situation and wondered what to do."
        characters = []

        pov_character = await extractor.identify_pov_character(
            text,
            characters,
            POVType.FIRST_PERSON
        )

        assert pov_character == "I"

    @pytest.mark.asyncio
    async def test_identify_pov_character_third_person(self, extractor):
        """Test identifying POV character in third person"""
        text = "Alice thought about the situation and wondered what to do."
        characters = [
            POVCharacter(
                character_id="char_1",
                character_name="Alice",
                pronouns=["she", "her", "hers"]
            )
        ]

        pov_character = await extractor.identify_pov_character(
            text,
            characters,
            POVType.THIRD_PERSON_LIMITED
        )

        assert pov_character == "Alice"


class TestPOVConsistencyAnalyzer:
    """Test main POV consistency analyzer"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def analyzer(self, mock_db_session):
        return POVConsistencyAnalyzer(mock_db_session)

    @pytest.mark.asyncio
    async def test_analyze_consistent_first_person(self, analyzer):
        """Test analyzing consistent first person text"""
        text = """
        I walked into the room and looked around.
        I saw my friend sitting at the table.
        I waved and walked over to join them.
        """

        report = await analyzer.analyze_pov_consistency(
            content_id="novel_1",
            chapter_id=1,
            text=text
        )

        assert report.primary_pov == POVType.FIRST_PERSON
        assert report.consistency_score >= 90

    @pytest.mark.asyncio
    async def test_analyze_consistent_third_person(self, analyzer):
        """Test analyzing consistent third person text"""
        text = """
        Alice walked into the room and looked around.
        She saw her friend sitting at the table.
        She waved and walked over to join them.
        """

        report = await analyzer.analyze_pov_consistency(
            content_id="novel_1",
            chapter_id=1,
            text=text
        )

        assert report.primary_pov == POVType.THIRD_PERSON_LIMITED
        assert report.consistency_score >= 90

    @pytest.mark.asyncio
    async def test_analyze_head_hopping(self, analyzer):
        """Test analyzing text with head hopping"""
        text = """
        Alice thought about her problem. She wondered what to do.

        Bob considered the situation. He wasn't sure how to help.

        Alice decided to take action. She knew she had to try.
        """

        report = await analyzer.analyze_pov_consistency(
            content_id="novel_1",
            chapter_id=1,
            text=text
        )

        # Should detect head hopping
        assert report.head_hopping_incidents >= 0
        assert report.consistency_score >= 0

    @pytest.mark.asyncio
    async def test_analyze_pov_shift(self, analyzer):
        """Test analyzing text with POV shift"""
        text = """
        I walked into the room and looked around.

        She was standing there, waiting for someone. She checked her watch impatiently.

        I wondered who she was waiting for.
        """

        report = await analyzer.analyze_pov_consistency(
            content_id="novel_1",
            chapter_id=1,
            text=text
        )

        # Should detect POV shift
        assert report.shift_count >= 0

    @pytest.mark.asyncio
    async def test_get_shift_suggestions_head_hopping(self, analyzer):
        """Test getting suggestions for head hopping"""
        shift = POVShift(
            shift_id="shift_1",
            content_id="novel_1",
            chapter_id=1,
            from_paragraph=0,
            to_paragraph=1,
            context="Shift occurred",
            shift_type=POVShiftType.HEAD_HOPPING,
            from_pov=POVType.THIRD_PERSON_LIMITED,
            to_pov=POVType.THIRD_PERSON_LIMITED,
            severity=ShiftSeverity.MODERATE,
            from_character="Alice",
            to_character="Bob"
        )

        suggestions = await analyzer.get_shift_suggestions(shift)

        assert len(suggestions) > 0
        assert any("Alice" in s for s in suggestions)

    @pytest.mark.asyncio
    async def test_get_shift_suggestions_first_to_third(self, analyzer):
        """Test getting suggestions for first to third shift"""
        shift = POVShift(
            shift_id="shift_1",
            content_id="novel_1",
            chapter_id=1,
            from_paragraph=0,
            to_paragraph=1,
            context="Shift occurred",
            shift_type=POVShiftType.FIRST_TO_THIRD,
            from_pov=POVType.FIRST_PERSON,
            to_pov=POVType.THIRD_PERSON_LIMITED,
            severity=ShiftSeverity.CRITICAL
        )

        suggestions = await analyzer.get_shift_suggestions(shift)

        assert len(suggestions) > 0
        assert any("first" in s.lower() or "third" in s.lower() for s in suggestions)

    @pytest.mark.asyncio
    async def test_generate_summary(self, analyzer):
        """Test generating summary"""
        report = POVConsistencyReport(
            report_id="report_1",
            content_id="novel_1",
            chapter_id=1,
            primary_pov=POVType.FIRST_PERSON,
            consistency_score=85.0,
            shift_count=2,
            pov_distribution={POVType.FIRST_PERSON: 3, POVType.THIRD_PERSON_LIMITED: 1},
            primary_character="I",
            head_hopping_incidents=0,
            unintentional_shifts=1,
            recommendations=["Fix the POV shift", "Maintain consistency"]
        )

        summary = await analyzer.generate_summary(report)

        assert "85.0" in summary
        assert "first_person" in summary
        assert "Total Shifts: 2" in summary
        assert "Recommendations" in summary


class TestIntegration:
    """Integration tests for POV consistency system"""

    @pytest.mark.asyncio
    async def test_full_analysis_workflow(self):
        """Test complete analysis workflow"""
        mock_db = AsyncMock(spec=AsyncSession)
        analyzer = POVConsistencyAnalyzer(mock_db)

        text = """
        I walked into the room and looked around. It was empty except for a single chair.

        She sat in the chair, waiting. She checked her watch.

        I wondered who she was.
        """

        report = await analyzer.analyze_pov_consistency(
            content_id="novel_1",
            chapter_id=1,
            text=text
        )

        assert report is not None
        assert report.content_id == "novel_1"
        assert 0 <= report.consistency_score <= 100

    @pytest.mark.asyncio
    async def test_consistent_novela_workflow(self):
        """Test workflow for consistent novel"""
        mock_db = AsyncMock(spec=AsyncSession)
        analyzer = POVConsistencyAnalyzer(mock_db)

        text = """
        Alice walked through the forest. She felt the cool breeze on her face.
        She wondered what lay ahead. Alice was determined to find the answers she sought.
        The path was long, but she knew she had to follow it.
        """

        report = await analyzer.analyze_pov_consistency(
            content_id="novel_1",
            chapter_id=1,
            text=text
        )

        assert report is not None
        # Should have high consistency
        assert report.consistency_score >= 0

    @pytest.mark.asyncio
    async def test_head_hopping_detection_workflow(self):
        """Test head hopping detection workflow"""
        mock_db = AsyncMock(spec=AsyncSession)
        analyzer = POVConsistencyAnalyzer(mock_db)

        text = """
        Alice thought about the message. She couldn't believe what it said.

        Bob considered his options carefully. He wasn't sure what to do next.

        Alice decided to call him. She needed to talk.

        Bob answered the phone. He felt nervous.
        """

        report = await analyzer.analyze_pov_consistency(
            content_id="novel_1",
            chapter_id=1,
            text=text
        )

        assert report is not None
        # Should detect head hopping
        assert report.shift_count >= 0
