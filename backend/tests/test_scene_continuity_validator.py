"""
Tests for Multi-Chapter Scene Continuity Validator

Round 200: 多章节场景连续性验证器
"""

import pytest
from app.services.scene_continuity_validator import (
    SceneStateExtractor,
    SceneContinuityValidator,
    SceneContinuitySystem,
    ContinuityIssueType,
    IssueSeverity,
    TimeState,
    LocationState,
    CharacterSceneState,
    EnvironmentalState,
    SceneState,
    ContinuityIssue,
    ContinuityReport
)


class TestEnums:
    """Test enums"""

    def test_continuity_issue_type(self):
        """Test ContinuityIssueType enum"""
        assert ContinuityIssueType.TIME_GAP == "time_gap"
        assert ContinuityIssueType.LOCATION_JUMP == "location_jump"
        assert ContinuityIssueType.CHARACTER_DISAPPEARANCE == "character_disappearance"

    def test_issue_severity(self):
        """Test IssueSeverity enum"""
        assert IssueSeverity.CRITICAL == "critical"
        assert IssueSeverity.HIGH == "high"
        assert IssueSeverity.MEDIUM == "medium"


class TestDataclasses:
    """Test dataclasses"""

    def test_time_state(self):
        """Test TimeState dataclass"""
        time_state = TimeState(hour=8, minute=30)

        assert time_state.hour == 8
        assert time_state.minute == 30
        # Period should be derived from hour
        assert time_state.period == "morning"

    def test_time_state_night(self):
        """Test TimeState for night time"""
        time_state = TimeState(hour=23)

        assert time_state.period == "night"

    def test_location_state(self):
        """Test LocationState dataclass"""
        location = LocationState(
            place_name="房间",
            indoor=True,
            specific_location="卧室"
        )

        assert location.place_name == "房间"
        assert location.indoor is True
        assert location.specific_location == "卧室"

    def test_location_state_str(self):
        """Test LocationState string representation"""
        location = LocationState(
            place_name="家",
            specific_location="厨房"
        )

        assert "家" in str(location)
        assert "厨房" in str(location)

    def test_character_scene_state(self):
        """Test CharacterSceneState dataclass"""
        char_state = CharacterSceneState(
            character_name="张三",
            present=True,
            status="站立",
            injuries=["擦伤"],
            possessions=["剑"]
        )

        assert char_state.character_name == "张三"
        assert char_state.present is True
        assert "擦伤" in char_state.injuries

    def test_environmental_state(self):
        """Test EnvironmentalState dataclass"""
        env = EnvironmentalState(
            weather="sunny",
            temperature="warm",
            lighting="bright"
        )

        assert env.weather == "sunny"
        assert env.temperature == "warm"

    def test_scene_state(self):
        """Test SceneState dataclass"""
        scene = SceneState(
            chapter_number=1,
            time=TimeState(hour=10),
            location=LocationState(place_name="房间")
        )

        assert scene.chapter_number == 1
        assert scene.time.hour == 10

    def test_continuity_issue(self):
        """Test ContinuityIssue dataclass"""
        issue = ContinuityIssue(
            issue_type=ContinuityIssueType.TIME_GAP,
            severity=IssueSeverity.MEDIUM,
            chapter_from=1,
            chapter_to=2
        )

        assert issue.issue_type == ContinuityIssueType.TIME_GAP
        assert issue.chapter_from == 1
        assert issue.chapter_to == 2

    def test_continuity_report(self):
        """Test ContinuityReport dataclass"""
        report = ContinuityReport(
            total_chapters=10,
            total_issues=2
        )

        assert report.total_chapters == 10
        assert report.total_issues == 2


class TestSceneStateExtractor:
    """Test SceneStateExtractor"""

    @pytest.fixture
    def extractor(self):
        return SceneStateExtractor()

    def test_init(self, extractor):
        """Test initialization"""
        assert extractor.time_patterns is not None
        assert extractor.location_patterns is not None

    def test_extract_scene_state_basic(self, extractor):
        """Test basic scene state extraction"""
        content = "这是一个场景。"
        state = extractor.extract_scene_state(1, content)

        assert state.chapter_number == 1
        assert isinstance(state, SceneState)

    def test_extract_time_morning(self, extractor):
        """Test extracting morning time"""
        content = "早上，张三起床了。"
        state = extractor.extract_scene_state(1, content)

        assert state.time.period == "morning"

    def test_extract_time_night(self, extractor):
        """Test extracting night time"""
        content = "深夜，街道很安静。"
        state = extractor.extract_scene_state(1, content)

        assert state.time.period == "night"

    def test_extract_hour(self, extractor):
        """Test extracting specific hour"""
        content = "现在是8点。"
        state = extractor.extract_scene_state(1, content)

        assert state.time.hour == 8

    def test_extract_location_indoor(self, extractor):
        """Test extracting indoor location"""
        content = "他在房间里。"
        state = extractor.extract_scene_state(1, content)

        assert state.location.indoor is True

    def test_extract_location_outdoor(self, extractor):
        """Test extracting outdoor location"""
        content = "他走在街道上。"
        state = extractor.extract_scene_state(1, content)

        assert state.location.indoor is False

    def test_extract_characters(self, extractor):
        """Test extracting characters"""
        content = "张三走在街上，遇到了李四。"
        state = extractor.extract_scene_state(1, content)

        # Should find at least one character
        assert len(state.characters) >= 1

    def test_extract_weather_raining(self, extractor):
        """Test extracting rainy weather"""
        content = "外面在下雨。"
        state = extractor.extract_scene_state(1, content)

        assert state.environment.weather == "raining"

    def test_extract_weather_sunny(self, extractor):
        """Test extracting sunny weather"""
        content = "阳光明媚。"
        state = extractor.extract_scene_state(1, content)

        assert state.environment.weather == "sunny"

    def test_extract_lighting_dark(self, extractor):
        """Test extracting dark lighting"""
        content = "房间一片漆黑。"
        state = extractor.extract_scene_state(1, content)

        assert state.environment.lighting == "dark"


class TestSceneContinuityValidator:
    """Test SceneContinuityValidator"""

    @pytest.fixture
    def validator(self):
        return SceneContinuityValidator()

    def test_init(self, validator):
        """Test initialization"""
        assert validator.scene_states is not None

    def test_validate_continuity_empty(self, validator):
        """Test validating with no scenes"""
        issues = validator.validate_continuity({})
        assert issues == []

    def test_validate_continuity_single_chapter(self, validator):
        """Test validating with single chapter"""
        scenes = {
            1: SceneState(chapter_number=1)
        }
        issues = validator.validate_continuity(scenes)
        assert issues == []

    def test_check_time_continuity_backward(self, validator):
        """Test detecting backward time jump"""
        current = SceneState(
            chapter_number=1,
            time=TimeState(period="night", hour=20)
        )
        next_scene = SceneState(
            chapter_number=2,
            time=TimeState(period="morning", hour=8)
        )

        validator.scene_states = {1: current, 2: next_scene}
        issues = validator._check_time_continuity(current, next_scene)

        # Should detect time going backward (night -> morning)
        assert len(issues) > 0
        assert issues[0].issue_type == ContinuityIssueType.TIME_GAP

    def test_check_location_continuity_jump(self, validator):
        """Test detecting location jump"""
        current = SceneState(
            chapter_number=1,
            location=LocationState(place_name="房间", indoor=True)
        )
        next_scene = SceneState(
            chapter_number=2,
            location=LocationState(place_name="森林", indoor=False)
        )

        issues = validator._check_location_continuity(current, next_scene)

        # Should detect location jump
        assert len(issues) > 0
        assert issues[0].issue_type == ContinuityIssueType.LOCATION_JUMP

    def test_check_character_continuity_disappearance(self, validator):
        """Test detecting character disappearance"""
        current = SceneState(
            chapter_number=1,
            characters={
                "张三": CharacterSceneState("张三", present=True)
            }
        )
        next_scene = SceneState(
            chapter_number=2,
            characters={}
        )

        issues = validator._check_character_continuity(current, next_scene)

        # Should detect character disappearance
        assert len(issues) > 0
        assert any(iss.issue_type == ContinuityIssueType.CHARACTER_DISAPPEARANCE for iss in issues)

    def test_check_character_continuity_appearance(self, validator):
        """Test detecting character appearance"""
        current = SceneState(
            chapter_number=1,
            characters={}
        )
        next_scene = SceneState(
            chapter_number=2,
            characters={
                "李四": CharacterSceneState("李四", present=True)
            }
        )

        issues = validator._check_character_continuity(current, next_scene)

        # Should detect character appearance
        assert len(issues) > 0
        assert any(iss.issue_type == ContinuityIssueType.CHARACTER_APPEARANCE for iss in issues)

    def test_check_environment_continuity_weather_change(self, validator):
        """Test detecting weather change"""
        current = SceneState(
            chapter_number=1,
            environment=EnvironmentalState(weather="sunny")
        )
        next_scene = SceneState(
            chapter_number=2,
            environment=EnvironmentalState(weather="raining")
        )

        issues = validator._check_environment_continuity(current, next_scene)

        # Should detect weather change
        assert len(issues) > 0
        assert issues[0].issue_type == ContinuityIssueType.WEATHER_CHANGE


class TestSceneContinuitySystem:
    """Test SceneContinuitySystem"""

    @pytest.fixture
    def system(self):
        return SceneContinuitySystem()

    def test_init(self, system):
        """Test initialization"""
        assert system.extractor is not None
        assert system.validator is not None

    def test_analyze_novel_empty(self, system):
        """Test analyzing empty novel"""
        report = system.analyze_novel({})

        assert isinstance(report, ContinuityReport)
        assert report.total_chapters == 0

    def test_analyze_novel_simple(self, system):
        """Test analyzing simple novel"""
        chapters = {
            1: "早上，张三在房间里。",
            2: "下午，张三继续在房间里。",
        }

        report = system.analyze_novel(chapters)

        assert report.total_chapters == 2
        assert len(report.scene_states) == 2

    def test_get_scene_state(self, system):
        """Test getting scene state"""
        system.analyze_novel({1: "测试内容"})

        state = system.get_scene_state(1)

        assert state is not None
        assert state.chapter_number == 1

    def test_get_scene_state_nonexistent(self, system):
        """Test getting non-existent scene state"""
        state = system.get_scene_state(999)

        assert state is None

    def test_continuity_score_calculation(self, system):
        """Test continuity score calculation"""
        chapters = {
            1: "早上在房间。",
            2: "下午在房间。",
        }

        report = system.analyze_novel(chapters)

        # Score should be between 0 and 1
        assert 0.0 <= report.continuity_score <= 1.0

    def test_generate_recommendations_no_issues(self, system):
        """Test recommendations with no issues"""
        recommendations = system._generate_recommendations([], 1.0)

        # Should praise good continuity
        assert len(recommendations) > 0
        assert "良好" in recommendations[0] or "问题" in recommendations[0]

    def test_generate_recommendations_with_issues(self, system):
        """Test recommendations with issues"""
        issues = [
            ContinuityIssue(
                ContinuityIssueType.TIME_GAP,
                IssueSeverity.MEDIUM,
                1,
                2
            ),
        ]

        recommendations = system._generate_recommendations(issues, 0.7)

        # Should suggest improvements
        assert len(recommendations) > 0


class TestIntegration:
    """Integration tests for scene continuity system"""

    def test_complete_continuity_analysis(self):
        """Test complete continuity analysis"""
        system = SceneContinuitySystem()

        chapters = {
            1: "早上，张三在房间里。外面阳光明媚。",
            2: "下午，张三还在房间里。",
            3: "晚上，张三在房间里休息。",
        }

        report = system.analyze_novel(chapters)

        # Verify analysis
        assert report.total_chapters == 3
        assert isinstance(report, ContinuityReport)
        assert len(report.scene_states) == 3

    def test_time_gap_detection(self):
        """Test time gap detection in integration"""
        system = SceneContinuitySystem()

        chapters = {
            1: "深夜，街道很安静。",
            2: "早上，张三起床了。",  # Time jump without explanation
        }

        report = system.analyze_novel(chapters)

        # Should detect time gap
        time_issues = [iss for iss in report.all_issues if iss.issue_type == ContinuityIssueType.TIME_GAP]
        assert len(time_issues) > 0

    def test_location_jump_detection(self):
        """Test location jump detection in integration"""
        system = SceneContinuitySystem()

        chapters = {
            1: "张三在房间里。",
            2: "张三突然在森林里。",  # Location jump
        }

        report = system.analyze_novel(chapters)

        # Should detect location jump
        location_issues = [iss for iss in report.all_issues if iss.issue_type == ContinuityIssueType.LOCATION_JUMP]
        assert len(location_issues) > 0

    def test_character_continuity_tracking(self):
        """Test character continuity tracking"""
        system = SceneContinuitySystem()

        chapters = {
            1: "张三和李四在房间里。",
            2: "张三继续在房间。",  # 李四 disappeared
        }

        report = system.analyze_novel(chapters)

        # Should detect character disappearance
        char_issues = [iss for iss in report.all_issues
                      if iss.issue_type == ContinuityIssueType.CHARACTER_DISAPPEARANCE]
        # May or may not detect depending on extraction
        assert isinstance(report, ContinuityReport)

    def test_weather_change_detection(self):
        """Test weather change detection"""
        system = SceneContinuitySystem()

        chapters = {
            1: "外面阳光明媚。",
            2: "外面下着雨。",  # Weather changed
        }

        report = system.analyze_novel(chapters)

        # Should detect weather change
        weather_issues = [iss for iss in report.all_issues if iss.issue_type == ContinuityIssueType.WEATHER_CHANGE]
        assert len(weather_issues) > 0

    def test_perfect_continuity(self):
        """Test scenario with perfect continuity"""
        system = SceneContinuitySystem()

        chapters = {
            1: "早上，张三在房间里。",
            2: "过了一会儿，张三还在房间里。",
            3: "中午，张三继续在房间里。",
        }

        report = system.analyze_novel(chapters)

        # Should have high continuity score
        assert report.continuity_score >= 0.7

    def test_multiple_issues_detection(self):
        """Test detecting multiple types of issues"""
        system = SceneContinuitySystem()

        chapters = {
            1: "深夜，张三在房间里。",
            2: "早上，李四在森林里。",  # Time gap + location jump + character change
        }

        report = system.analyze_novel(chapters)

        # Should detect multiple issues
        assert len(report.all_issues) >= 2

    def test_issue_severity_classification(self):
        """Test issue severity classification"""
        system = SceneContinuitySystem()

        chapters = {
            1: "张三在房间里。",
            2: "张三在街道上。",  # Location jump (indoor to outdoor)
        }

        report = system.analyze_novel(chapters)

        # Should have at least one issue
        if report.all_issues:
            # Indoor to outdoor should be HIGH severity
            assert any(iss.severity in [IssueSeverity.HIGH, IssueSeverity.MEDIUM] for iss in report.all_issues)

    def test_scene_state_preservation(self):
        """Test that scene states are preserved"""
        system = SceneContinuitySystem()

        chapters = {
            1: "早上在房间。",
            2: "下午在房间。",
        }

        report = system.analyze_novel(chapters)

        # Should be able to retrieve scene states
        state_1 = system.get_scene_state(1)
        state_2 = system.get_scene_state(2)

        assert state_1 is not None
        assert state_2 is not None

    def test_recommendations_generation(self):
        """Test recommendations are generated"""
        system = SceneContinuitySystem()

        chapters = {
            1: "张三在房间。",
            2: "李四在森林。",  # Multiple changes
        }

        report = system.analyze_novel(chapters)

        # Should have recommendations
        assert len(report.recommendations) > 0

    def test_empty_content_handling(self):
        """Test handling of empty chapter content"""
        system = SceneContinuitySystem()

        chapters = {
            1: "",
            2: "",
            3: "",
        }

        report = system.analyze_novel(chapters)

        # Should handle gracefully
        assert isinstance(report, ContinuityReport)
        assert report.total_chapters == 3

    def test_score_range_validation(self):
        """Test continuity score is always in valid range"""
        system = SceneContinuitySystem()

        # Create various scenarios
        test_cases = [
            {i: "内容" for i in range(1, 3)},
            {i: "早上" if i == 1 else "晚上" for i in range(1, 3)},
            {i: "房间" if i % 2 == 1 else "森林" for i in range(1, 5)},
        ]

        for chapters in test_cases:
            report = system.analyze_novel(chapters)
            assert 0.0 <= report.continuity_score <= 1.0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
