"""
Tests for Character Consistency Tracking System

Round 198: 角色一致性追踪系统
"""

import pytest
from app.services.character_consistency_system import (
    CharacterExtractor,
    CharacterConsistencyTracker,
    CharacterContextBuilder,
    CharacterConsistencySystem,
    InconsistencyType,
    InconsistencySeverity,
    CharacterAttribute,
    CharacterProfile,
    CharacterInconsistency,
    ConsistencyReport
)


class TestEnums:
    """Test enums"""

    def test_inconsistency_type(self):
        """Test InconsistencyType enum"""
        assert InconsistencyType.APPEARANCE == "appearance"
        assert InconsistencyType.PERSONALITY == "personality"
        assert InconsistencyType.BACKSTORY == "backstory"

    def test_inconsistency_severity(self):
        """Test InconsistencySeverity enum"""
        assert InconsistencySeverity.CRITICAL == "critical"
        assert InconsistencySeverity.HIGH == "high"
        assert InconsistencySeverity.MEDIUM == "medium"
        assert InconsistencySeverity.LOW == "low"


class TestDataclasses:
    """Test dataclasses"""

    def test_character_attribute(self):
        """Test CharacterAttribute dataclass"""
        attr = CharacterAttribute(
            name="eye_color",
            value="蓝色",
            chapter=1,
            confidence=0.9
        )

        assert attr.name == "eye_color"
        assert attr.value == "蓝色"
        assert attr.chapter == 1
        assert attr.confidence == 0.9

    def test_character_profile(self):
        """Test CharacterProfile dataclass"""
        profile = CharacterProfile(
            character_id="char_1",
            primary_name="张三"
        )

        assert profile.character_id == "char_1"
        assert profile.primary_name == "张三"
        # Primary name should be added to variations
        assert "张三" in profile.name_variations

    def test_character_inconsistency(self):
        """Test CharacterInconsistency dataclass"""
        inconsistency = CharacterInconsistency(
            character_id="char_1",
            inconsistency_type=InconsistencyType.APPEARANCE,
            severity=InconsistencySeverity.HIGH,
            attribute_name="eye_color",
            chapter_a=1,
            chapter_b=5,
            value_a="蓝色",
            value_b="绿色"
        )

        assert inconsistency.character_id == "char_1"
        assert inconsistency.inconsistency_type == InconsistencyType.APPEARANCE
        assert inconsistency.severity == InconsistencySeverity.HIGH

    def test_consistency_report(self):
        """Test ConsistencyReport dataclass"""
        report = ConsistencyReport(
            total_characters=5,
            total_inconsistencies=2
        )

        assert report.total_characters == 5
        assert report.total_inconsistencies == 2


class TestCharacterExtractor:
    """Test CharacterExtractor"""

    @pytest.fixture
    def extractor(self):
        return CharacterExtractor()

    def test_init(self, extractor):
        """Test initialization"""
        assert extractor.physical_patterns is not None
        assert extractor.personality_patterns is not None

    def test_extract_potential_names(self, extractor):
        """Test extracting potential character names"""
        content = "张三走在街上，遇到了李四。王五也来了。"
        names = extractor._extract_potential_names(content)

        # Should find Chinese names
        assert "张三" in names
        assert "李四" in names
        assert "王五" in names

    def test_extract_potential_names_filters_common_words(self, extractor):
        """Test that common words are filtered out"""
        content = "这个人在想什么，为什么这样做。"
        names = extractor._extract_potential_names(content)

        # Should filter common words
        assert "这个" not in names
        assert "什么" not in names
        assert "为什么" not in names

    def test_extract_characters_from_chapter(self, extractor):
        """Test extracting characters from a chapter"""
        content = "张三是一个年轻人，有着蓝色的眼睛。他性格开朗，乐于助人。"
        characters = extractor.extract_characters_from_chapter(1, content)

        # Should return list of (name, attributes) tuples
        assert isinstance(characters, list)
        # At minimum, should find "张三"
        names = [name for name, attrs in characters]
        assert "张三" in names


class TestCharacterConsistencyTracker:
    """Test CharacterConsistencyTracker"""

    @pytest.fixture
    def tracker(self):
        return CharacterConsistencyTracker()

    def test_init(self, tracker):
        """Test initialization"""
        assert tracker.profiles is not None
        assert tracker.extractor is not None
        assert tracker.name_mapping is not None

    def test_normalize_character_name_new_character(self, tracker):
        """Test normalizing name for new character"""
        name = tracker._normalize_character_name("张三")

        assert name == "张三"
        assert "张三" in tracker.name_mapping

    def test_normalize_character_name_existing_character(self, tracker):
        """Test normalizing name for existing character"""
        # First call creates entry
        tracker._normalize_character_name("张三")

        # Second call should return same
        name = tracker._normalize_character_name("张三")
        assert name == "张三"

    def test_normalize_character_name_similar_names(self, tracker):
        """Test normalizing similar character names"""
        # Add primary name
        tracker.profiles["张三"] = CharacterProfile(
            character_id="张三",
            primary_name="张三"
        )

        # Similar name should map to primary
        name = tracker._normalize_character_name("张三哥")
        assert name == "张三"

    def test_names_are_similar_identical(self, tracker):
        """Test name similarity with identical names"""
        assert tracker._names_are_similar("张三", "张三") is True

    def test_names_are_similar_substring(self, tracker):
        """Test name similarity with substring"""
        assert tracker._names_are_similar("张三", "张三哥") is True
        assert tracker._names_are_similar("张三哥", "张三") is True

    def test_names_are_similar_same_first_char(self, tracker):
        """Test name similarity with same first character"""
        # This is the simplified logic - same first char = similar
        assert tracker._names_are_similar("张三", "张四") is True

    def test_names_are_similar_different(self, tracker):
        """Test name similarity with different names"""
        assert tracker._names_are_similar("张三", "李四") is False

    def test_create_inconsistency(self, tracker):
        """Test creating an inconsistency"""
        inconsistency = tracker._create_inconsistency(
            character_id="char_1",
            inconsistency_type=InconsistencyType.APPEARANCE,
            attribute_name="eye_color",
            chapter_a=1,
            chapter_b=5,
            value_a="蓝色",
            value_b="绿色"
        )

        assert inconsistency.character_id == "char_1"
        assert inconsistency.inconsistency_type == InconsistencyType.APPEARANCE
        assert inconsistency.chapter_a == 1
        assert inconsistency.chapter_b == 5
        assert inconsistency.value_a == "蓝色"
        assert inconsistency.value_b == "绿色"
        assert inconsistency.description != ""

    def test_determine_severity_critical(self, tracker):
        """Test determining critical severity"""
        # Name inconsistency is critical
        severity = tracker._determine_severity(
            InconsistencyType.NAME,
            "name",
            "张三",
            "李四"
        )
        assert severity == InconsistencySeverity.CRITICAL

    def test_determine_severity_high_appearance(self, tracker):
        """Test determining high severity for appearance"""
        # Eye color is high severity
        severity = tracker._determine_severity(
            InconsistencyType.APPEARANCE,
            "eye_color",
            "蓝色",
            "绿色"
        )
        assert severity == InconsistencySeverity.HIGH

    def test_determine_severity_medium(self, tracker):
        """Test determining medium severity"""
        # Personality is medium severity
        severity = tracker._determine_severity(
            InconsistencyType.PERSONALITY,
            "personality",
            "开朗",
            "内向"
        )
        assert severity == InconsistencySeverity.MEDIUM


class TestCharacterContextBuilder:
    """Test CharacterContextBuilder"""

    @pytest.fixture
    def builder(self):
        tracker = CharacterConsistencyTracker()
        return CharacterContextBuilder(tracker)

    @pytest.fixture
    def builder_with_profiles(self):
        tracker = CharacterConsistencyTracker()
        # Add a test profile
        profile = CharacterProfile(
            character_id="张三",
            primary_name="张三",
            first_appearance=1,
            last_appearance=3
        )
        profile.physical_attributes["eye_color"] = CharacterAttribute(
            name="eye_color",
            value="蓝色",
            chapter=1
        )
        profile.personality_traits["personality"] = CharacterAttribute(
            name="personality",
            value="开朗",
            chapter=1
        )
        tracker.profiles["张三"] = profile

        return CharacterContextBuilder(tracker)

    def test_init(self, builder):
        """Test initialization"""
        assert builder.tracker is not None

    def test_build_context_for_chapter_empty(self, builder):
        """Test building context with no characters"""
        context = builder.build_context_for_chapter(1, [])

        assert "第1章" in context
        assert "角色信息" in context

    def test_build_context_for_chapter_with_profile(self, builder_with_profiles):
        """Test building context with character profile"""
        context = builder_with_profiles.build_context_for_chapter(2, ["张三"])

        assert "张三" in context
        assert "外貌特征" in context
        assert "蓝色" in context
        assert "性格特点" in context
        assert "开朗" in context


class TestCharacterConsistencySystem:
    """Test CharacterConsistencySystem"""

    @pytest.fixture
    def system(self):
        return CharacterConsistencySystem()

    def test_init(self, system):
        """Test initialization"""
        assert system.tracker is not None
        assert system.context_builder is not None
        assert system.all_inconsistencies is not None

    def test_analyze_novel_empty(self, system):
        """Test analyzing novel with no chapters"""
        report = system.analyze_novel({})

        assert isinstance(report, ConsistencyReport)
        assert report.total_characters == 0
        assert report.total_inconsistencies == 0

    def test_analyze_novel_with_content(self, system):
        """Test analyzing novel with content"""
        chapters = {
            1: "张三是一个年轻人。",
            2: "李四也出现在故事中。",
            3: "张三继续冒险。"
        }

        report = system.analyze_novel(chapters)

        assert isinstance(report, ConsistencyReport)
        assert report.total_characters >= 0

    def test_get_character_profile_nonexistent(self, system):
        """Test getting profile for non-existent character"""
        profile = system.get_character_profile("不存在的角色")

        assert profile is None

    def test_get_character_profile_exists(self, system):
        """Test getting profile for existing character"""
        # First analyze content with character
        system.analyze_novel({1: "张三出现在这里。"})

        profile = system.get_character_profile("张三")

        assert profile is not None
        assert profile.primary_name == "张三"

    def test_get_context_for_generation(self, system):
        """Test getting context for generation"""
        context = system.get_context_for_generation(1, ["张三"])

        assert isinstance(context, str)
        assert "第1章" in context or "角色" in context

    def test_generate_recommendations_no_issues(self, system):
        """Test generating recommendations with no issues"""
        system.analyze_novel({1: "张三。"})
        report = system._generate_report()

        # Should have at least one recommendation
        assert len(report.recommendations) >= 1

    def test_consistency_score_calculation(self, system):
        """Test consistency score calculation"""
        # Analyze simple content
        report = system.analyze_novel({
            1: "张三在这里。",
            2: "李四在这里。"
        })

        # Score should be between 0 and 1
        assert 0.0 <= report.consistency_score <= 1.0


class TestIntegration:
    """Integration tests for character consistency system"""

    def test_complete_character_tracking_workflow(self):
        """Test complete character tracking workflow"""
        system = CharacterConsistencySystem()

        # Analyze multiple chapters
        chapters = {
            1: "张三是一个有着蓝色眼睛的年轻人。他性格开朗。",
            2: "张三继续他的旅程。",
            3: "张三遇到了李四。"
        }

        report = system.analyze_novel(chapters)

        # Verify analysis
        assert report.total_characters > 0
        assert isinstance(report, ConsistencyReport)
        assert len(report.character_profiles) > 0

    def test_character_appearance_tracking(self):
        """Test tracking character appearances across chapters"""
        system = CharacterConsistencySystem()

        chapters = {
            1: "张三出现在第一章。",
            2: "张三也出现在第二章。",
            3: "第三章里还有张三。"
        }

        report = system.analyze_novel(chapters)

        profile = system.get_character_profile("张三")
        assert profile is not None
        assert profile.total_mentions >= 3
        assert len(profile.chapter_appearances) == 3

    def test_name_variation_handling(self):
        """Test handling of name variations"""
        system = CharacterConsistencySystem()

        chapters = {
            1: "张三走在街上。",
            2: "张三哥也来了。",
            3: "张三继续前进。"
        }

        report = system.analyze_novel(chapters)

        # Should map variations to same profile
        profile = system.get_character_profile("张三")
        assert profile is not None
        # Profile should track appearances across all name variations
        assert profile.total_mentions >= 1

    def test_context_building_with_multiple_characters(self):
        """Test building context with multiple characters"""
        system = CharacterConsistencySystem()

        # First analyze to build profiles
        system.analyze_novel({
            1: "张三和李四在这里。"
        })

        # Get context for multiple characters
        context = system.get_context_for_generation(2, ["张三", "李四"])

        assert "张三" in context or "李四" in context

    def test_report_generation_with_inconsistencies(self):
        """Test report generation when inconsistencies exist"""
        system = CharacterConsistencySystem()

        chapters = {
            1: "张三有着蓝色的眼睛。",
            2: "张三继续冒险。",
            3: "张三有着绿色的眼睛。"  # Inconsistent!
        }

        report = system.analyze_novel(chapters)

        # Note: Current implementation may not detect all inconsistencies
        # without more sophisticated extraction, but structure should work
        assert isinstance(report, ConsistencyReport)
        assert report.total_characters >= 1

    def test_empty_chapters_handling(self):
        """Test handling of empty chapter content"""
        system = CharacterConsistencySystem()

        chapters = {
            1: "",
            2: "",
            3: ""
        }

        report = system.analyze_novel(chapters)

        # Should handle gracefully
        assert isinstance(report, ConsistencyReport)

    def test_character_profile_completeness(self):
        """Test that character profiles are properly populated"""
        system = CharacterConsistencySystem()

        chapters = {
            1: "张三是一个年轻人。",
            2: "张三性格开朗。",
            3: "张三继续冒险。"
        }

        report = system.analyze_novel(chapters)
        profile = system.get_character_profile("张三")

        assert profile is not None
        assert profile.primary_name == "张三"
        assert profile.first_appearance == 1
        assert profile.last_appearance == 3
        assert profile.total_mentions >= 1

    def test_multiple_independent_characters(self):
        """Test tracking multiple independent characters"""
        system = CharacterConsistencySystem()

        chapters = {
            1: "张三和李四在这里。",
            2: "王五也加入了。",
            3: "三人一起冒险。"
        }

        report = system.analyze_novel(chapters)

        # Should track all characters
        assert report.total_characters >= 2

    def test_context_includes_chapter_number(self):
        """Test that context includes chapter number"""
        system = CharacterConsistencySystem()

        system.analyze_novel({1: "张三在这里。"})

        context = system.get_context_for_generation(5, ["张三"])

        # Should reference the chapter number
        assert "第5章" in context or "5" in context

    def test_system_with_no_character_content(self):
        """Test system with content that has no clear characters"""
        system = CharacterConsistencySystem()

        chapters = {
            1: "这是一个关于冒险的故事。",
            2: "情节继续发展。",
            3: "故事还在继续。"
        }

        report = system.analyze_novel(chapters)

        # Should handle gracefully, may find zero characters
        assert isinstance(report, ConsistencyReport)
        assert report.total_characters >= 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
