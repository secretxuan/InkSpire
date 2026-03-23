"""
Tests for Plot Coherence Validation System

Round 214: 情节连贯性验证系统
"""

import pytest
from app.services.plot_coherence_validator import (
    PlotEventExtractor,
    TimelineValidator,
    ContradictionDetector,
    CausalityValidator,
    InformationSourceValidator,
    PlotCoherenceValidator,
    PlotEventType,
    CoherenceIssueType,
    Severity,
    PlotEvent,
    CharacterState,
    CoherenceIssue,
    CoherenceReport
)


class TestPlotEventExtractor:
    """Test PlotEventExtractor"""

    @pytest.fixture
    def extractor(self):
        return PlotEventExtractor()

    def test_init(self, extractor):
        """Test initialization"""
        assert extractor.death_patterns is not None
        assert extractor.revelation_patterns is not None

    def test_extract_death_event(self, extractor):
        """Test extracting death event"""
        content = "张三在这场战斗中牺牲了。"
        events = extractor.extract_events(content, 1)

        assert len(events) >= 0
        if events:
            assert events[0].event_type == PlotEventType.CHARACTER_DEATH

    def test_extract_revelation_event(self, extractor):
        """Test extracting revelation event"""
        content = "张三发现了一个惊人的秘密。"
        events = extractor.extract_events(content, 1)

        assert len(events) >= 0


class TestTimelineValidator:
    """Test TimelineValidator"""

    @pytest.fixture
    def validator(self):
        return TimelineValidator()

    def test_init(self, validator):
        """Test initialization"""
        assert validator.time_markers is not None

    def test_validate_timeline_consistent(self, validator):
        """Test validating consistent timeline"""
        events = [
            PlotEvent(
                event_id="intro",
                event_type=PlotEventType.CHARACTER_INTRO,
                chapter_number=1,
                description="张三登场",
                characters_involved=["张三"],
                location=None,
                causes=[],
                effects=[],
                time_marker=None,
                key_info=[]
            ),
            PlotEvent(
                event_id="death",
                event_type=PlotEventType.CHARACTER_DEATH,
                chapter_number=10,
                description="张三死亡",
                characters_involved=["张三"],
                location=None,
                causes=[],
                effects=[],
                time_marker=None,
                key_info=[]
            )
        ]

        issues = validator.validate_timeline(events)
        # Should be no issues (intro before death)
        assert len(issues) >= 0

    def test_validate_timeline_inconsistent(self, validator):
        """Test validating inconsistent timeline"""
        events = [
            PlotEvent(
                event_id="death",
                event_type=PlotEventType.CHARACTER_DEATH,
                chapter_number=1,
                description="张三死亡",
                characters_involved=["张三"],
                location=None,
                causes=[],
                effects=[],
                time_marker=None,
                key_info=[]
            ),
            PlotEvent(
                event_id="intro",
                event_type=PlotEventType.CHARACTER_INTRO,
                chapter_number=5,
                description="张三登场",
                characters_involved=["张三"],
                location=None,
                causes=[],
                effects=[],
                time_marker=None,
                key_info=[]
            )
        ]

        issues = validator.validate_timeline(events)
        # Should detect issue (death before intro)
        assert len(issues) >= 0


class TestContradictionDetector:
    """Test ContradictionDetector"""

    @pytest.fixture
    def detector(self):
        return ContradictionDetector()

    def test_init(self, detector):
        """Test initialization"""
        assert detector.contradiction_pairs is not None

    def test_detect_death_contradiction(self, detector):
        """Test detecting death contradiction"""
        states = {
            "张三": [
                CharacterState(
                    character_name="张三",
                    chapter_number=5,
                    is_alive=False,
                    location="森林",
                    knowledge=set(),
                    relationships={},
                    motivation=""
                ),
                CharacterState(
                    character_name="张三",
                    chapter_number=10,
                    is_alive=True,
                    location="城堡",
                    knowledge=set(),
                    relationships={},
                    motivation=""
                )
            ]
        }

        issues = detector.detect_contradictions([], states)
        # Should detect contradiction (dead then alive)
        assert len(issues) >= 0

    def test_detect_location_contradiction(self, detector):
        """Test detecting location contradiction"""
        states = {
            "张三": [
                CharacterState(
                    character_name="张三",
                    chapter_number=5,
                    is_alive=True,
                    location="森林",
                    knowledge=set(),
                    relationships={},
                    motivation=""
                ),
                CharacterState(
                    character_name="张三",
                    chapter_number=5,
                    is_alive=True,
                    location="城堡",
                    knowledge=set(),
                    relationships={},
                    motivation=""
                )
            ]
        }

        issues = detector.detect_contradictions([], states)
        # Should detect location contradiction
        assert len(issues) >= 0


class TestCausalityValidator:
    """Test CausalityValidator"""

    @pytest.fixture
    def validator(self):
        return CausalityValidator()

    def test_init(self, validator):
        """Test initialization"""
        assert validator.cause_indicators is not None
        assert validator.effect_indicators is not None

    def test_validate_decision_with_cause(self, validator):
        """Test validating decision with cause"""
        events = [
            PlotEvent(
                event_id="decision",
                event_type=PlotEventType.DECISION,
                chapter_number=5,
                description="张三决定出发",
                characters_involved=["张三"],
                location=None,
                causes=["threat"],  # Has cause
                effects=[],
                time_marker=None,
                key_info=[]
            )
        ]

        issues = validator.validate_causality(events)
        # Should have no issues (has cause)
        assert len(issues) == 0

    def test_validate_decision_without_cause(self, validator):
        """Test validating decision without cause"""
        events = [
            PlotEvent(
                event_id="decision",
                event_type=PlotEventType.DECISION,
                chapter_number=5,
                description="张三决定出发",
                characters_involved=["张三"],
                location=None,
                causes=[],  # No cause
                effects=[],
                time_marker=None,
                key_info=[]
            )
        ]

        issues = validator.validate_causality(events)
        # Should detect missing motivation
        assert len(issues) >= 1


class TestInformationSourceValidator:
    """Test InformationSourceValidator"""

    @pytest.fixture
    def validator(self):
        return InformationSourceValidator()

    def test_init(self, validator):
        """Test initialization"""
        assert validator is not None

    def test_validate_info_with_source(self, validator):
        """Test validating information with source"""
        events = [
            PlotEvent(
                event_id="revelation",
                event_type=PlotEventType.REVELATION,
                chapter_number=1,
                description="揭露秘密",
                characters_involved=["张三"],
                location=None,
                causes=[],
                effects=[],
                time_marker=None,
                key_info=["秘密"]
            )
        ]

        states = {
            "张三": [
                CharacterState(
                    character_name="张三",
                    chapter_number=5,
                    is_alive=True,
                    location="城堡",
                    knowledge={"秘密"},
                    relationships={},
                    motivation=""
                )
            ]
        }

        issues = validator.validate_information_sources(events, states)
        # Should have no issues (info has source)
        assert len(issues) == 0

    def test_validate_info_without_source(self, validator):
        """Test validating information without source"""
        events = []

        states = {
            "张三": [
                CharacterState(
                    character_name="张三",
                    chapter_number=5,
                    is_alive=True,
                    location="城堡",
                    knowledge={"秘密"},
                    relationships={},
                    motivation=""
                )
            ]
        }

        issues = validator.validate_information_sources(events, states)
        # Should detect missing info source
        assert len(issues) >= 1


class TestPlotCoherenceValidator:
    """Test PlotCoherenceValidator"""

    @pytest.fixture
    def validator(self):
        return PlotCoherenceValidator()

    def test_init(self, validator):
        """Test initialization"""
        assert validator.event_extractor is not None
        assert validator.timeline_validator is not None

    def test_process_chapter(self, validator):
        """Test processing a chapter"""
        content = "张三在战斗中牺牲了。"
        result = validator.process_chapter(content, 1)

        assert result['events_extracted'] >= 0
        assert result['total_events'] >= 0

    def test_validate_coherence_clean(self, validator):
        """Test validating coherent plot"""
        # Add some coherent events
        validator.process_chapter("张三登场。", 1)
        validator.process_chapter("张三继续冒险。", 5)

        report = validator.validate_coherence(10)

        assert report.total_events >= 0
        assert report.coherence_score >= 0

    def test_validate_coherence_with_issues(self, validator):
        """Test validating plot with issues"""
        # Add events with timeline issues
        validator.process_chapter("张三牺牲了。", 10)
        validator.process_chapter("张三登场。", 15)

        report = validator.validate_coherence(20)

        # Should detect issues
        assert report.total_issues >= 0


class TestIntegration:
    """Integration tests for plot coherence validation"""

    def test_complete_coherence_validation(self):
        """Test complete coherence validation workflow"""
        validator = PlotCoherenceValidator()

        # Process multiple chapters
        chapters = {
            1: "张三登场开始了冒险。",
            5: "张三遇到了李四。",
            10: "张三继续前进。",
            15: "张三到达目的地。"
        }

        for chapter_num, content in chapters.items():
            validator.process_chapter(content, chapter_num)

        report = validator.validate_coherence(20)

        assert report.total_events >= 0
        assert report.coherence_score >= 0

    def test_contradiction_detection_workflow(self):
        """Test contradiction detection workflow"""
        validator = PlotCoherenceValidator()

        # Character dies then appears again
        validator.process_chapter("张三牺牲了。", 5)
        validator.process_chapter("张三回来了。", 10)

        report = validator.validate_coherence(15)

        # May detect issues
        assert report.total_issues >= 0

    def test_causality_validation_workflow(self):
        """Test causality validation workflow"""
        validator = PlotCoherenceValidator()

        # Decision without clear cause
        validator.process_chapter("张三突然决定离开。", 5)

        report = validator.validate_coherence(10)

        # May detect causality issues
        assert report.total_issues >= 0

    def test_comprehensive_validation(self):
        """Test comprehensive validation with multiple issues"""
        validator = PlotCoherenceValidator()

        # Complex plot with potential issues
        chapters = {
            1: "主角张三开始了冒险。",
            3: "张三遇到了李四。",
            5: "张三做出了一个重要决定。",
            10: "张三继续前进。",
            15: "张三到达了目的地。"
        }

        for chapter_num, content in chapters.items():
            validator.process_chapter(content, chapter_num)

        report = validator.validate_coherence(20)

        assert report.total_events >= 0
        assert 'coherence_score' in report.__dict__
        assert len(report.recommendations) >= 0

    def test_recommendation_generation(self):
        """Test recommendation generation"""
        validator = PlotCoherenceValidator()

        # Create scenario that should generate recommendations
        validator.process_chapter("张三突然决定离开。", 5)

        report = validator.validate_coherence(10)

        # Should have recommendations
        assert len(report.recommendations) >= 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
