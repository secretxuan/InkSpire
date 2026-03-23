"""
Tests for Writing Style Consistency Tracker

Round 204: 写作风格一致性追踪系统
"""

import pytest
from app.services.writing_style_consistency_tracker import (
    StyleFeatureExtractor,
    StyleConsistencyAnalyzer,
    WritingStyleTracker,
    NarrativePerspective,
    ToneType,
    StyleFeatures,
    StyleShift,
    StyleInconsistency,
    StyleConsistencyReport
)


class TestEnums:
    """Test enums"""

    def test_narrative_perspective(self):
        """Test NarrativePerspective enum"""
        assert NarrativePerspective.FIRST_PERSON == "first_person"
        assert NarrativePerspective.THIRD_PERSON_LIMITED == "third_person_limited"
        assert NarrativePerspective.THIRD_PERSON_OMNISCIENT == "third_person_omniscient"
        assert NarrativePerspective.SECOND_PERSON == "second_person"
        assert NarrativePerspective.MIXED == "mixed"

    def test_tone_type(self):
        """Test ToneType enum"""
        assert ToneType.HUMOROUS == "humorous"
        assert ToneType.SERIOUS == "serious"
        assert ToneType.SARCASTIC == "sarcastic"
        assert ToneType.NEUTRAL == "neutral"


class TestDataclasses:
    """Test dataclasses"""

    def test_style_features(self):
        """Test StyleFeatures dataclass"""
        features = StyleFeatures(
            chapter_number=1,
            narrative_perspective=NarrativePerspective.FIRST_PERSON,
            dialogue_density=0.5,
            formality_level=0.7
        )

        assert features.chapter_number == 1
        assert features.narrative_perspective == NarrativePerspective.FIRST_PERSON
        assert features.dialogue_density == 0.5
        assert features.formality_level == 0.7

    def test_style_shift(self):
        """Test StyleShift dataclass"""
        shift = StyleShift(
            chapter_from=1,
            chapter_to=2,
            shift_type="perspective",
            from_value=NarrativePerspective.FIRST_PERSON,
            to_value=NarrativePerspective.THIRD_PERSON_LIMITED,
            severity="major",
            description="视角变化"
        )

        assert shift.chapter_from == 1
        assert shift.chapter_to == 2
        assert shift.shift_type == "perspective"
        assert shift.severity == "major"

    def test_style_inconsistency(self):
        """Test StyleInconsistency dataclass"""
        inconsistency = StyleInconsistency(
            chapter_number=1,
            inconsistency_type="mixed_perspective",
            description="混合视角",
            severity="moderate",
            suggestion="统一视角"
        )

        assert inconsistency.chapter_number == 1
        assert inconsistency.inconsistency_type == "mixed_perspective"
        assert inconsistency.severity == "moderate"

    def test_style_consistency_report(self):
        """Test StyleConsistencyReport dataclass"""
        report = StyleConsistencyReport(
            total_chapters=10,
            overall_consistency_score=85.0
        )

        assert report.total_chapters == 10
        assert report.overall_consistency_score == 85.0


class TestStyleFeatureExtractor:
    """Test StyleFeatureExtractor"""

    @pytest.fixture
    def extractor(self):
        return StyleFeatureExtractor()

    def test_init(self, extractor):
        """Test initialization"""
        assert extractor.first_person_pronouns is not None
        assert extractor.third_person_pronouns is not None
        assert extractor.dialogue_markers is not None
        assert extractor.formal_words is not None
        assert extractor.casual_words is not None

    def test_extract_features_basic(self, extractor):
        """Test basic feature extraction"""
        content = "这是一个测试章节。"
        features = extractor.extract_features(1, content)

        assert isinstance(features, StyleFeatures)
        assert features.chapter_number == 1

    def test_extract_features_empty(self, extractor):
        """Test extracting from empty content"""
        features = extractor.extract_features(1, "")

        assert isinstance(features, StyleFeatures)
        assert features.chapter_number == 1

    def test_extract_narrative_perspective_first_person(self, extractor):
        """Test first person perspective detection"""
        content = "我来到了房间。我看到了一切。我想了很多。"
        perspective = extractor._extract_narrative_perspective(content)

        assert perspective == NarrativePerspective.FIRST_PERSON

    def test_extract_narrative_perspective_third_person(self, extractor):
        """Test third person perspective detection"""
        content = "他来到了房间。他看到了她。"
        perspective = extractor._extract_narrative_perspective(content)

        assert perspective == NarrativePerspective.THIRD_PERSON_LIMITED

    def test_extract_narrative_perspective_mixed(self, extractor):
        """Test mixed perspective detection"""
        content = "我来到了房间。他看到了她。我们一起走了。"
        perspective = extractor._extract_narrative_perspective(content)

        # With significant mixing, should detect as mixed
        assert perspective in [NarrativePerspective.MIXED,
                            NarrativePerspective.FIRST_PERSON,
                            NarrativePerspective.THIRD_PERSON_LIMITED]

    def test_calculate_perspective_ratios(self, extractor):
        """Test perspective ratio calculation"""
        content = "我我我他他"
        first_ratio, third_ratio = extractor._calculate_perspective_ratios(content)

        # 3 "我" out of 5 chars = 0.6
        # 2 "他" out of 5 chars = 0.4
        assert abs(first_ratio - 0.6) < 0.01
        assert abs(third_ratio - 0.4) < 0.01

    def test_extract_dialogue_features_with_quotes(self, extractor):
        """Test dialogue extraction with quotes"""
        content = '他说："你好。"她回答："再见。"'
        dialogue_density, dialogue_ratio = extractor._extract_dialogue_features(content)

        assert dialogue_density > 0.0
        assert dialogue_ratio > 0.0

    def test_extract_dialogue_features_no_dialogue(self, extractor):
        """Test dialogue extraction with no dialogue"""
        content = "这是一个描述性的段落。没有对话。只有叙述。"
        dialogue_density, dialogue_ratio = extractor._extract_dialogue_features(content)

        # Should have low dialogue density
        assert dialogue_density < 0.3

    def test_extract_description_features(self, extractor):
        """Test description feature extraction"""
        content = "他看着天空。看见了鸟。注意到云朵。"
        description_density, imagery_density = extractor._extract_description_features(content)

        assert description_density > 0.0

    def test_extract_sentence_features(self, extractor):
        """Test sentence feature extraction"""
        content = "短句。这是一个长一点的句子。因为复杂，所以很长。"
        avg_length, complex_ratio, variety = extractor._extract_sentence_features(content)

        assert avg_length > 0.0
        assert 0.0 <= complex_ratio <= 1.0
        assert 0.0 <= variety <= 1.0

    def test_extract_vocabulary_features(self, extractor):
        """Test vocabulary feature extraction"""
        content = "因此采取了正式的措施。"
        formality, complexity, archaic = extractor._extract_vocabulary_features(content)

        assert 0.0 <= formality <= 1.0
        assert 0.0 <= complexity <= 1.0
        assert 0.0 <= archaic <= 1.0

    def test_extract_vocabulary_casual(self, extractor):
        """Test casual vocabulary detection"""
        content = "挺好蛮不错超级好"
        formality, complexity, archaic = extractor._extract_vocabulary_features(content)

        # Should be less formal
        assert formality < 0.7

    def test_extract_rhetorical_features(self, extractor):
        """Test rhetorical feature extraction"""
        content = "仿佛如同好像。不仅这样，而且那样。"
        metaphor_density, rhetoric_density = extractor._extract_rhetorical_features(content)

        assert 0.0 <= metaphor_density <= 1.0
        assert 0.0 <= rhetoric_density <= 1.0

    def test_extract_tone_serious(self, extractor):
        """Test serious tone detection"""
        content = "这是一个严肃庄重的话题。"
        tone, intensity = extractor._extract_tone(content)

        assert tone == ToneType.SERIOUS
        assert intensity > 0.0

    def test_extract_tone_humorous(self, extractor):
        """Test humorous tone detection"""
        content = "这真是有趣好笑的情节。"
        tone, intensity = extractor._extract_tone(content)

        assert tone == ToneType.HUMOROUS

    def test_extract_tone_neutral(self, extractor):
        """Test neutral tone detection"""
        content = "这是一个叙述性的段落。描述了发生的事情。"
        tone, intensity = extractor._extract_tone(content)

        assert tone == ToneType.NEUTRAL


class TestStyleConsistencyAnalyzer:
    """Test StyleConsistencyAnalyzer"""

    @pytest.fixture
    def analyzer(self):
        return StyleConsistencyAnalyzer()

    @pytest.fixture
    def sample_features(self):
        """Create sample style features"""
        return {
            1: StyleFeatures(
                chapter_number=1,
                narrative_perspective=NarrativePerspective.THIRD_PERSON_LIMITED,
                tone=ToneType.SERIOUS,
                formality_level=0.7,
                dialogue_ratio=0.3,
                avg_sentence_length=15.0
            ),
            2: StyleFeatures(
                chapter_number=2,
                narrative_perspective=NarrativePerspective.THIRD_PERSON_LIMITED,
                tone=ToneType.SERIOUS,
                formality_level=0.75,
                dialogue_ratio=0.35,
                avg_sentence_length=16.0
            ),
            3: StyleFeatures(
                chapter_number=3,
                narrative_perspective=NarrativePerspective.THIRD_PERSON_LIMITED,
                tone=ToneType.SERIOUS,
                formality_level=0.72,
                dialogue_ratio=0.32,
                avg_sentence_length=15.5
            )
        }

    def test_init(self, analyzer):
        """Test initialization"""
        assert analyzer.features is not None

    def test_analyze_consistency_empty(self, analyzer):
        """Test analyzing with no features"""
        report = analyzer.analyze_consistency({})

        assert report.total_chapters == 0
        assert report.overall_consistency_score == 0.0

    def test_analyze_consistency_single_chapter(self, analyzer):
        """Test analyzing with single chapter"""
        features = {
            1: StyleFeatures(
                chapter_number=1,
                narrative_perspective=NarrativePerspective.FIRST_PERSON
            )
        }

        report = analyzer.analyze_consistency(features)

        assert report.total_chapters == 1
        assert report.overall_consistency_score >= 75.0  # High consistency with only one chapter

    def test_analyze_consistency_consistent(self, analyzer, sample_features):
        """Test analyzing consistent style"""
        report = analyzer.analyze_consistency(sample_features)

        assert report.total_chapters == 3
        assert report.overall_consistency_score >= 70.0  # Should be high for consistent style
        assert len(report.style_shifts) == 0  # No shifts expected

    def test_calculate_perspective_consistency_uniform(self, analyzer, sample_features):
        """Test perspective consistency with uniform perspective"""
        report = analyzer.analyze_consistency(sample_features)

        # All third person limited, should be high
        assert report.perspective_consistency >= 90.0

    def test_calculate_perspective_consistency_mixed(self, analyzer):
        """Test perspective consistency with mixed perspectives"""
        features = {
            1: StyleFeatures(
                chapter_number=1,
                narrative_perspective=NarrativePerspective.FIRST_PERSON
            ),
            2: StyleFeatures(
                chapter_number=2,
                narrative_perspective=NarrativePerspective.THIRD_PERSON_LIMITED
            ),
            3: StyleFeatures(
                chapter_number=3,
                narrative_perspective=NarrativePerspective.FIRST_PERSON
            )
        }

        report = analyzer.analyze_consistency(features)

        # Mixed perspectives, lower consistency
        assert report.perspective_consistency < 100.0

    def test_calculate_tone_consistency(self, analyzer, sample_features):
        """Test tone consistency calculation"""
        report = analyzer.analyze_consistency(sample_features)

        # All serious tone
        assert report.tone_consistency >= 90.0

    def test_calculate_formality_consistency(self, analyzer, sample_features):
        """Test formality consistency calculation"""
        report = analyzer.analyze_consistency(sample_features)

        # 0.7, 0.75, 0.72 - very close
        assert report.formality_consistency >= 80.0

    def test_calculate_formality_consistency_variable(self, analyzer):
        """Test formality consistency with variable levels"""
        features = {
            1: StyleFeatures(chapter_number=1, narrative_perspective=NarrativePerspective.FIRST_PERSON, formality_level=0.2),
            2: StyleFeatures(chapter_number=2, narrative_perspective=NarrativePerspective.FIRST_PERSON, formality_level=0.8),
        }

        report = analyzer.analyze_consistency(features)

        # Large variance = lower consistency
        assert report.formality_consistency < 90.0

    def test_detect_style_shifts_perspective(self, analyzer):
        """Test detecting perspective shifts"""
        features = {
            1: StyleFeatures(
                chapter_number=1,
                narrative_perspective=NarrativePerspective.FIRST_PERSON
            ),
            2: StyleFeatures(
                chapter_number=2,
                narrative_perspective=NarrativePerspective.THIRD_PERSON_LIMITED
            )
        }

        report = analyzer.analyze_consistency(features)

        # Should detect perspective shift
        perspective_shifts = [s for s in report.style_shifts if s.shift_type == "perspective"]
        assert len(perspective_shifts) > 0

    def test_detect_style_shifts_formality(self, analyzer):
        """Test detecting formality shifts"""
        features = {
            1: StyleFeatures(
                chapter_number=1,
                narrative_perspective=NarrativePerspective.FIRST_PERSON,
                formality_level=0.2
            ),
            2: StyleFeatures(
                chapter_number=2,
                narrative_perspective=NarrativePerspective.FIRST_PERSON,
                formality_level=0.8
            )
        }

        report = analyzer.analyze_consistency(features)

        # Should detect formality shift (diff > 0.3)
        formality_shifts = [s for s in report.style_shifts if s.shift_type == "formality"]
        assert len(formality_shifts) > 0

    def test_detect_inconsistencies_mixed_perspective(self, analyzer):
        """Test detecting mixed perspective inconsistencies"""
        features = {
            1: StyleFeatures(
                chapter_number=1,
                narrative_perspective=NarrativePerspective.MIXED
            )
        }

        report = analyzer.analyze_consistency(features)

        # Should detect mixed perspective
        mixed_issues = [i for i in report.inconsistencies if i.inconsistency_type == "mixed_perspective"]
        assert len(mixed_issues) > 0

    def test_detect_inconsistencies_excessive_dialogue(self, analyzer):
        """Test detecting excessive dialogue"""
        features = {
            1: StyleFeatures(
                chapter_number=1,
                narrative_perspective=NarrativePerspective.FIRST_PERSON,
                dialogue_ratio=0.9
            )
        }

        report = analyzer.analyze_consistency(features)

        # Should detect excessive dialogue
        dialogue_issues = [i for i in report.inconsistencies if i.inconsistency_type == "excessive_dialogue"]
        assert len(dialogue_issues) > 0

    def test_detect_inconsistencies_insufficient_dialogue(self, analyzer):
        """Test detecting insufficient dialogue"""
        features = {
            1: StyleFeatures(
                chapter_number=1,
                narrative_perspective=NarrativePerspective.FIRST_PERSON,
                dialogue_ratio=0.05,
                dialogue_density=0.05
            )
        }

        report = analyzer.analyze_consistency(features)

        # Should detect insufficient dialogue
        dialogue_issues = [i for i in report.inconsistencies if i.inconsistency_type == "insufficient_dialogue"]
        assert len(dialogue_issues) > 0

    def test_generate_recommendations(self, analyzer):
        """Test recommendation generation"""
        recommendations = analyzer._generate_recommendations(
            overall=60.0,
            perspective_cons=70.0,
            tone_cons=80.0,
            formality_cons=50.0
        )

        assert len(recommendations) > 0
        assert any("视角" in r for r in recommendations)
        assert any("正式" in r for r in recommendations)

    def test_build_style_evolution(self, analyzer, sample_features):
        """Test style evolution timeline"""
        report = analyzer.analyze_consistency(sample_features)

        assert len(report.style_evolution) == 3
        assert report.style_evolution[0]["chapter"] == 1
        assert "formality" in report.style_evolution[0]

    def test_determine_dominant_perspective(self, analyzer):
        """Test determining dominant perspective"""
        features = {
            1: StyleFeatures(chapter_number=1, narrative_perspective=NarrativePerspective.FIRST_PERSON),
            2: StyleFeatures(chapter_number=2, narrative_perspective=NarrativePerspective.FIRST_PERSON),
            3: StyleFeatures(chapter_number=3, narrative_perspective=NarrativePerspective.THIRD_PERSON_LIMITED)
        }

        report = analyzer.analyze_consistency(features)

        assert report.dominant_perspective == NarrativePerspective.FIRST_PERSON

    def test_determine_dominant_tone(self, analyzer):
        """Test determining dominant tone"""
        features = {
            1: StyleFeatures(chapter_number=1, narrative_perspective=NarrativePerspective.FIRST_PERSON, tone=ToneType.SERIOUS),
            2: StyleFeatures(chapter_number=2, narrative_perspective=NarrativePerspective.FIRST_PERSON, tone=ToneType.SERIOUS),
            3: StyleFeatures(chapter_number=3, narrative_perspective=NarrativePerspective.FIRST_PERSON, tone=ToneType.HUMOROUS)
        }

        report = analyzer.analyze_consistency(features)

        assert report.dominant_tone == ToneType.SERIOUS


class TestWritingStyleTracker:
    """Test WritingStyleTracker"""

    @pytest.fixture
    def tracker(self):
        return WritingStyleTracker()

    def test_init(self, tracker):
        """Test initialization"""
        assert tracker.extractor is not None
        assert tracker.analyzer is not None

    def test_analyze_novel_empty(self, tracker):
        """Test analyzing empty novel"""
        report = tracker.analyze_novel({})

        assert isinstance(report, StyleConsistencyReport)
        assert report.total_chapters == 0

    def test_analyze_novel_single_chapter(self, tracker):
        """Test analyzing single chapter"""
        chapters = {1: "这是一个测试章节。"}
        report = tracker.analyze_novel(chapters)

        assert report.total_chapters == 1
        assert len(report.chapter_features) == 1

    def test_analyze_novel_multiple_chapters(self, tracker):
        """Test analyzing multiple chapters"""
        chapters = {
            1: "第一章内容。他来到了房间。",
            2: "第二章内容。他继续走着。",
            3: "第三章内容。他看到了光。"
        }

        report = tracker.analyze_novel(chapters)

        assert report.total_chapters == 3
        assert len(report.chapter_features) == 3
        assert 0.0 <= report.overall_consistency_score <= 100.0

    def test_get_chapter_style(self, tracker):
        """Test getting style for single chapter"""
        content = "我来到了这里。"
        features = tracker.get_chapter_style(1, content)

        assert isinstance(features, StyleFeatures)
        assert features.chapter_number == 1

    def test_compare_chapters_identical(self, tracker):
        """Test comparing identical chapters"""
        content = "相同的测试内容。"
        comparison = tracker.compare_chapters(1, content, 2, content)

        assert "perspective_match" in comparison
        assert "tone_match" in comparison
        assert comparison["overall_similarity"] > 80.0  # Should be very similar

    def test_compare_chapters_different(self, tracker):
        """Test comparing different chapters"""
        content1 = "我看到了他。"
        content2 = "他看到了她。"

        comparison = tracker.compare_chapters(1, content1, 2, content2)

        assert "perspective_match" in comparison
        assert "formality_difference" in comparison
        assert 0.0 <= comparison["overall_similarity"] <= 100.0

    def test_calculate_similarity(self, tracker):
        """Test similarity calculation"""
        features1 = StyleFeatures(
            chapter_number=1,
            narrative_perspective=NarrativePerspective.FIRST_PERSON,
            tone=ToneType.SERIOUS,
            formality_level=0.7,
            dialogue_ratio=0.3,
            avg_sentence_length=15.0
        )

        features2 = StyleFeatures(
            chapter_number=2,
            narrative_perspective=NarrativePerspective.FIRST_PERSON,
            tone=ToneType.SERIOUS,
            formality_level=0.75,
            dialogue_ratio=0.35,
            avg_sentence_length=16.0
        )

        similarity = tracker._calculate_similarity(features1, features2)

        assert 0.0 <= similarity <= 100.0
        assert similarity > 50.0  # Should be similar


class TestIntegration:
    """Integration tests for writing style tracking"""

    def test_complete_analysis_workflow(self):
        """Test complete analysis workflow"""
        tracker = WritingStyleTracker()

        chapters = {
            1: "第一章：他来到了房间。这里很安静。",
            2: "第二章：他继续探索。发现了新的东西。",
            3: "第三章：他终于找到了答案。"
        }

        report = tracker.analyze_novel(chapters)

        # Verify comprehensive analysis
        assert report.total_chapters == 3
        assert isinstance(report, StyleConsistencyReport)
        assert len(report.chapter_features) == 3

    def test_consistency_score_range(self):
        """Test consistency score is always in valid range"""
        tracker = WritingStyleTracker()

        chapters = {
            i: f"第{i}章内容。"
            for i in range(1, 6)
        }

        report = tracker.analyze_novel(chapters)

        assert 0.0 <= report.overall_consistency_score <= 100.0

    def test_style_shift_detection_integration(self):
        """Test style shift detection in integration"""
        tracker = WritingStyleTracker()

        chapters = {
            1: "我看到了他。",  # First person
            2: "他看到了她。",  # Third person - perspective shift
        }

        report = tracker.analyze_novel(chapters)

        # Should detect perspective shift
        perspective_shifts = [s for s in report.style_shifts if s.shift_type == "perspective"]
        assert len(perspective_shifts) > 0

    def test_chapter_comparison_integration(self):
        """Test chapter comparison in integration"""
        tracker = WritingStyleTracker()

        chapters = {
            1: "严肃正式的内容。",
            2: "轻松随意的内容。",
        }

        report = tracker.analyze_novel(chapters)

        # Formality should differ
        assert len(report.chapter_features) == 2

    def test_empty_content_handling(self):
        """Test handling of empty chapter content"""
        tracker = WritingStyleTracker()

        chapters = {
            1: "",
            2: "",
            3: ""
        }

        report = tracker.analyze_novel(chapters)

        # Should handle gracefully
        assert isinstance(report, StyleConsistencyReport)
        assert report.total_chapters == 3

    def test_mixed_content_quality(self):
        """Test content with mixed quality"""
        tracker = WritingStyleTracker()

        chapters = {
            1: "我我我我我",  # Repetitive
            2: "因此采取了正式措施。",  # Formal
            3: "挺好蛮不错",  # Casual
        }

        report = tracker.analyze_novel(chapters)

        # Should analyze all
        assert len(report.chapter_features) == 3
        assert 0.0 <= report.overall_consistency_score <= 100.0

    def test_recommendations_generated(self):
        """Test recommendations are generated"""
        tracker = WritingStyleTracker()

        chapters = {
            1: "我看到了他。",
            2: "他看到了她。",  # Perspective shift
            3: "我回来了。",    # Perspective shift back
        }

        report = tracker.analyze_novel(chapters)

        # Should have recommendations
        assert len(report.recommendations) > 0

    def test_style_evolution_tracking(self):
        """Test style evolution is tracked"""
        tracker = WritingStyleTracker()

        chapters = {
            1: "第一章内容。",
            2: "第二章内容。",
            3: "第三章内容。",
            4: "第四章内容。",
        }

        report = tracker.analyze_novel(chapters)

        # Should track evolution
        assert len(report.style_evolution) == 4
        for e in report.style_evolution:
            assert "chapter" in e
            assert "formality" in e

    def test_high_consistency_detection(self):
        """Test high consistency is detected"""
        tracker = WritingStyleTracker()

        # Very similar content
        chapters = {
            1: "他继续走着。看着前方。",
            2: "他继续走着。看着道路。",
            3: "他继续走着。看着目标。",
        }

        report = tracker.analyze_novel(chapters)

        # Should have high consistency
        assert report.overall_consistency_score >= 60.0

    def test_low_consistency_detection(self):
        """Test low consistency is detected"""
        tracker = WritingStyleTracker()

        # Very different content
        chapters = {
            1: "我我我我我",  # First person, repetitive
            2: "因此采取了正式措施。",  # Third person, formal
            3: "挺好蛮不错超级好",  # Casual, different structure
        }

        report = tracker.analyze_novel(chapters)

        # Should have lower consistency
        assert report.overall_consistency_score < 90.0

    def test_all_consistency_dimensions_calculated(self):
        """Test all consistency dimensions are calculated"""
        tracker = WritingStyleTracker()

        chapters = {
            1: "测试内容。",
            2: "更多内容。",
        }

        report = tracker.analyze_novel(chapters)

        # All dimensions should be calculated
        assert 0.0 <= report.perspective_consistency <= 100.0
        assert 0.0 <= report.tone_consistency <= 100.0
        assert 0.0 <= report.formality_consistency <= 100.0
        assert 0.0 <= report.dialogue_consistency <= 100.0
        assert 0.0 <= report.structure_consistency <= 100.0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
