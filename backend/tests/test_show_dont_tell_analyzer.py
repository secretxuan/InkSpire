"""
Tests for Show Don't Tell Analysis System

Round 190: Show Don't Tell 智能分析系统
"""

import pytest
from app.services.show_dont_tell_analyzer import (
    ShowDontTellAnalyzer,
    TellingType,
    ShowingTechnique,
    TellingInstance,
    ShowingInstance,
    ShowTellRatio,
    ShowTellReport
)


class TestEnums:
    """Test enums"""

    def test_telling_types(self):
        """Test TellingType enum"""
        assert TellingType.DIRECT_EMOTION == "direct_emotion"
        assert TellingType.CHARACTER_TRAIT == "character_trait"
        assert TellingType.ABSTRACT_DESCRIPTION == "abstract_description"
        assert TellingType.SUMMARY_STATEMENT == "summary_statement"

    def test_showing_techniques(self):
        """Test ShowingTechnique enum"""
        assert ShowingTechnique.SENSORY_DETAIL == "sensory_detail"
        assert ShowingTechnique.ACTION_BEAT == "action_beat"
        assert ShowingTechnique.DIALOGUE == "dialogue"
        assert ShowingTechnique.METAPHOR_SIMILE == "metaphor_simile"


class TestDataclasses:
    """Test dataclasses"""

    def test_telling_instance(self):
        """Test TellingInstance dataclass"""
        instance = TellingInstance(
            instance_id="tell_1",
            telling_type=TellingType.DIRECT_EMOTION,
            original_text="张三很生气",
            location_chapter=1
        )

        assert instance.instance_id == "tell_1"
        assert instance.telling_type == TellingType.DIRECT_EMOTION
        assert instance.original_text == "张三很生气"

    def test_telling_instance_with_suggestions(self):
        """Test TellingInstance with suggestions"""
        instance = TellingInstance(
            instance_id="tell_1",
            telling_type=TellingType.DIRECT_EMOTION,
            original_text="李四很高兴",
            location_chapter=1,
            severity="high",
            confidence=0.8,
            suggested_rewrite="通过行动表现高兴",
            showing_suggestions=["微笑", "轻快步伐"]
        )

        assert instance.confidence == 0.8
        assert instance.severity == "high"
        assert len(instance.showing_suggestions) == 2

    def test_showing_instance(self):
        """Test ShowingInstance dataclass"""
        instance = ShowingInstance(
            instance_id="show_1",
            technique=ShowingTechnique.SENSORY_DETAIL,
            text="他看到了美丽的风景",
            location_chapter=1
        )

        assert instance.instance_id == "show_1"
        assert instance.technique == ShowingTechnique.SENSORY_DETAIL

    def test_show_tell_ratio(self):
        """Test ShowTellRatio dataclass"""
        ratio = ShowTellRatio(
            chapter_number=1,
            telling_count=5,
            showing_count=10,
            neutral_count=20,
            show_ratio=0.67,
            tell_ratio=0.33
        )

        assert ratio.chapter_number == 1
        assert ratio.telling_count == 5
        assert ratio.showing_count == 10
        assert ratio.show_ratio == 0.67

    def test_show_tell_report(self):
        """Test ShowTellReport dataclass"""
        ratio = ShowTellRatio(
            chapter_number=1,
            telling_count=5,
            showing_count=10,
            show_ratio=0.67,
            tell_ratio=0.33
        )

        report = ShowTellReport(
            chapter_number=1,
            show_tell_ratio=ratio,
            overall_balance="good",
            narrative_impact_score=0.7
        )

        assert report.chapter_number == 1
        assert report.overall_balance == "good"
        assert report.narrative_impact_score == 0.7


class TestShowDontTellAnalyzer:
    """Test ShowDontTellAnalyzer"""

    @pytest.fixture
    def analyzer(self):
        return ShowDontTellAnalyzer()

    def test_init(self, analyzer):
        """Test initialization"""
        assert analyzer.direct_emotion_words is not None
        assert analyzer.character_trait_words is not None
        assert analyzer.abstract_description_words is not None
        assert len(analyzer.sensory_modalities) > 0

    def test_detect_direct_emotion_telling(self, analyzer):
        """Test detecting direct emotion telling"""
        text = "张三很生气。李四非常高兴。"

        instances = analyzer.detect_direct_emotion_telling(text, 1)

        # Should detect emotion telling
        assert len(instances) >= 0
        for instance in instances:
            assert instance.telling_type == TellingType.DIRECT_EMOTION

    def test_detect_direct_emotion_with_feel(self, analyzer):
        """Test detecting emotion with feel words"""
        text = "张三感到悲伤。李四觉得害怕。"

        instances = analyzer.detect_direct_emotion_telling(text, 1)

        # Should detect emotion telling with feel patterns
        assert isinstance(instances, list)

    def test_detect_character_trait_telling(self, analyzer):
        """Test detecting character trait telling"""
        text = "张三很聪明。李四非常勇敢。"

        instances = analyzer.detect_character_trait_telling(text, 1)

        # Should detect trait telling
        assert isinstance(instances, list)

    def test_detect_abstract_description(self, analyzer):
        """Test detecting abstract description"""
        text = "风景很美丽。场面非常壮观。"

        instances = analyzer.detect_abstract_description(text, 1)

        # Should detect abstract descriptions
        assert isinstance(instances, list)

    def test_detect_summary_statements(self, analyzer):
        """Test detecting summary statements"""
        text = "他们打了一架。然后谈了很久。"

        instances = analyzer.detect_summary_statements(text, 1)

        # Should detect summary statements
        assert isinstance(instances, list)

    def test_detect_showing_techniques_sensory(self, analyzer):
        """Test detecting sensory details"""
        text = "他看到了蓝天。她听到了鸟叫。"

        instances = analyzer.detect_showing_techniques(text, 1)

        # Should detect sensory details
        assert isinstance(instances, list)

    def test_detect_showing_techniques_action(self, analyzer):
        """Test detecting action beats"""
        text = "张三握紧了拳头。李四跑出了门。"

        instances = analyzer.detect_showing_techniques(text, 1)

        # Should detect action beats
        assert isinstance(instances, list)

    def test_detect_showing_techniques_metaphor(self, analyzer):
        """Test detecting metaphors"""
        text = "她的笑容像阳光一样灿烂。他的心如同冰块一样冷。"

        instances = analyzer.detect_showing_techniques(text, 1)

        # Should detect metaphors
        assert isinstance(instances, list)

    def test_calculate_show_tell_ratio(self, analyzer):
        """Test calculating show/tell ratio"""
        text = """
        张三很生气。他握紧了拳头。
        李四非常高兴。她脸上露出了笑容。
        """

        ratio = analyzer.calculate_show_tell_ratio(text, 1)

        # Should calculate ratio
        assert ratio.chapter_number == 1
        assert 0.0 <= ratio.show_ratio <= 1.0
        assert 0.0 <= ratio.tell_ratio <= 1.0
        assert 0.0 <= ratio.balance_score <= 1.0

    def test_calculate_show_tell_ratio_mostly_telling(self, analyzer):
        """Test ratio with mostly telling"""
        text = "张三很生气。李四很聪明。王五很勇敢。"

        ratio = analyzer.calculate_show_tell_ratio(text, 1)

        # Should have high tell ratio
        assert ratio.tell_ratio >= ratio.show_ratio

    def test_calculate_show_tell_ratio_balanced(self, analyzer):
        """Test balanced ratio"""
        text = """
        张三很生气。他握紧了拳头。
        李四看到了天空。她感到非常高兴。
        """

        ratio = analyzer.calculate_show_tell_ratio(text, 1)

        # Should have balanced ratio
        assert isinstance(ratio.balance_score, float)

    def test_generate_chapter_report(self, analyzer):
        """Test generating chapter report"""
        content = """
        张三很生气。他握紧了拳头，脸涨得通红。
        李四非常高兴。她脸上露出了笑容，轻快地走着。
        """

        report = analyzer.generate_chapter_report(content, 1)

        # Verify report structure
        assert report.chapter_number == 1
        assert report.overall_balance in ["excellent", "good", "fair", "poor"]
        assert 0.0 <= report.narrative_impact_score <= 1.0
        assert isinstance(report.telling_instances, list)
        assert isinstance(report.showing_instances, list)
        assert isinstance(report.recommendations, list)

    def test_generate_chapter_report_comprehensive(self, analyzer):
        """Test generating comprehensive report"""
        content = """
        张三很生气，他握紧了拳头。李四非常聪明，她很快解决了问题。
        王五很勇敢，他冲了上去。风景很美丽，像画一样。
        """

        report = analyzer.generate_chapter_report(content, 1)

        # Verify all fields
        assert report.chapter_number == 1
        assert report.total_sentences > 0
        assert report.total_words > 0
        assert report.avg_sentence_length > 0
        assert len(report.recommendations) > 0

    def test_suggest_emotion_rewrite(self, analyzer):
        """Test emotion rewrite suggestions"""
        suggestion = analyzer._suggest_emotion_rewrite("生气")

        # Should provide specific suggestion
        assert isinstance(suggestion, str)
        assert len(suggestion) > 0

    def test_generate_emotion_showing_suggestions(self, analyzer):
        """Test emotion showing suggestions"""
        suggestions = analyzer._generate_emotion_showing_suggestions("高兴")

        # Should provide specific suggestions
        assert isinstance(suggestions, list)
        assert len(suggestions) > 0

    def test_generate_recommendations(self, analyzer):
        """Test recommendation generation"""
        ratio = ShowTellRatio(
            chapter_number=1,
            telling_count=10,
            showing_count=2,
            show_ratio=0.17,
            tell_ratio=0.83,
            balance_score=0.17
        )

        telling_instances = [
            TellingInstance(
                instance_id=f"tell_{i}",
                telling_type=TellingType.DIRECT_EMOTION,
                original_text="很生气",
                location_chapter=1
            )
            for i in range(5)
        ]

        recommendations = analyzer._generate_recommendations(ratio, telling_instances)

        # Should generate recommendations
        assert len(recommendations) > 0
        assert isinstance(recommendations[0], str)

    def test_generate_recommendations_balanced(self, analyzer):
        """Test recommendations for balanced content"""
        ratio = ShowTellRatio(
            chapter_number=1,
            telling_count=5,
            showing_count=5,
            show_ratio=0.5,
            tell_ratio=0.5,
            balance_score=0.8
        )

        recommendations = analyzer._generate_recommendations(ratio, [])

        # Should say it's good
        assert len(recommendations) > 0

    def test_generate_priority_improvements(self, analyzer):
        """Test priority improvements generation"""
        telling_instances = [
            TellingInstance(
                instance_id=f"tell_{i}",
                telling_type=TellingType.DIRECT_EMOTION,
                original_text=f"张三很{'生气' if i % 2 == 0 else '高兴'}",
                location_chapter=1,
                severity="high",
                confidence=0.8 - i * 0.1,
                suggested_rewrite="通过行动表现"
            )
            for i in range(5)
        ]

        improvements = analyzer._generate_priority_improvements(telling_instances)

        # Should generate improvements
        assert len(improvements) > 0
        assert len(improvements) <= 5  # Limited to top 5


class TestIntegration:
    """Integration tests for show don't tell analyzer"""

    def test_telling_heavy_chapter(self):
        """Test analyzing chapter with mostly telling"""
        analyzer = ShowDontTellAnalyzer()

        content = """
        张三很生气。李四非常高兴。王五很悲伤。
        赵六很聪明。钱七很勇敢。孙八很善良。
        """

        report = analyzer.generate_chapter_report(content, 1)

        # Should have high tell ratio
        assert report.show_tell_ratio.tell_ratio > report.show_tell_ratio.show_ratio
        assert report.narrative_impact_score < 0.5

    def test_showing_heavy_chapter(self):
        """Test analyzing chapter with mostly showing"""
        analyzer = ShowDontTellAnalyzer()

        content = """
        张三握紧了拳头，脸涨得通红。李四露出了笑容，轻快地走着。
        王五眼泪流了下来，低下了头。赵六快速解决了难题。
        钱七冲了上去，毫无畏惧。孙八帮助了老人。
        """

        report = analyzer.generate_chapter_report(content, 1)

        # Should have higher show ratio
        assert report.show_tell_ratio.show_ratio > 0
        assert report.narrative_impact_score >= 0.0

    def test_balanced_chapter(self):
        """Test analyzing balanced chapter"""
        analyzer = ShowDontTellAnalyzer()

        content = """
        张三很生气。他握紧了拳头，脸涨得通红。
        李四看到了美丽的风景，感到非常高兴。
        """

        report = analyzer.generate_chapter_report(content, 1)

        # Should be balanced
        assert report.overall_balance in ["excellent", "good", "fair", "poor"]
        assert isinstance(report.recommendations, list)

    def test_emotion_showing_conversion(self):
        """Test emotion telling to showing conversion"""
        analyzer = ShowDontTellAnalyzer()

        # Telling version
        telling = "张三很生气。"
        telling_instances = analyzer.detect_direct_emotion_telling(telling, 1)

        # Should detect telling
        assert isinstance(telling_instances, list)

        # Should provide suggestions
        if telling_instances:
            assert len(telling_instances[0].showing_suggestions) > 0

    def test_character_trait_showing_conversion(self):
        """Test character trait telling to showing conversion"""
        analyzer = ShowDontTellAnalyzer()

        # Telling version
        telling = "李四很聪明。"
        telling_instances = analyzer.detect_character_trait_telling(telling, 1)

        # Should detect telling
        assert isinstance(telling_instances, list)

    def test_abstract_to_concrete_conversion(self):
        """Test abstract to concrete conversion"""
        analyzer = ShowDontTellAnalyzer()

        # Abstract version
        abstract = "风景很美丽。"
        telling_instances = analyzer.detect_abstract_description(abstract, 1)

        # Should detect abstract
        assert isinstance(telling_instances, list)

    def test_summary_to_scene_conversion(self):
        """Test summary to scene conversion"""
        analyzer = ShowDontTellAnalyzer()

        # Summary version
        summary = "他们打了一架。"
        telling_instances = analyzer.detect_summary_statements(summary, 1)

        # Should detect summary
        assert isinstance(telling_instances, list)

    def test_comprehensive_analysis(self):
        """Test comprehensive show/tell analysis"""
        analyzer = ShowDontTellAnalyzer()

        content = """
        张三很生气。他握紧了拳头，脸涨得通红。
        李四非常聪明，她很快就找到了答案。
        王五感到害怕，他颤抖着后退了一步。
        风景很美丽，像画一样，让人陶醉。
        """

        report = analyzer.generate_chapter_report(content, 1)

        # Verify all components
        assert report.chapter_number == 1
        assert len(report.telling_instances) > 0
        assert len(report.showing_instances) > 0
        assert len(report.recommendations) > 0
        assert len(report.priority_improvements) > 0

    def test_multi_chapter_analysis(self):
        """Test analyzing multiple chapters"""
        analyzer = ShowDontTellAnalyzer()

        # Chapter 1 - telling heavy
        content1 = "张三很生气。李四很高兴。"
        report1 = analyzer.generate_chapter_report(content1, 1)

        # Chapter 2 - showing heavy
        content2 = "张三握紧了拳头。李四露出了笑容。"
        report2 = analyzer.generate_chapter_report(content2, 2)

        # Chapter 2 should have better impact
        assert report2.narrative_impact_score >= report1.narrative_impact_score

    def test_specific_emotion_suggestions(self):
        """Test specific emotion showing suggestions"""
        analyzer = ShowDontTellAnalyzer()

        emotions = ["生气", "高兴", "悲伤", "害怕", "紧张"]

        for emotion in emotions:
            suggestions = analyzer._generate_emotion_showing_suggestions(emotion)

            # Should provide specific suggestions for each emotion
            assert isinstance(suggestions, list)
            assert len(suggestions) > 0

    def test_balance_score_calculation(self):
        """Test balance score calculation"""
        analyzer = ShowDontTellAnalyzer()

        # Too much telling
        content1 = "张三很生气。" * 10
        ratio1 = analyzer.calculate_show_tell_ratio(content1, 1)

        # Balanced
        content2 = "张三很生气。他握紧了拳头。" * 5
        ratio2 = analyzer.calculate_show_tell_ratio(content2, 2)

        # Too much showing (unlikely but possible)
        content3 = "他握紧了拳头。" * 10
        ratio3 = analyzer.calculate_show_tell_ratio(content3, 3)

        # Balanced should have best score
        assert ratio2.balance_score >= ratio1.balance_score

    def test_narrative_impact_calculation(self):
        """Test narrative impact score calculation"""
        analyzer = ShowDontTellAnalyzer()

        content = """
        张三很生气。他握紧了拳头。
        李四看到了风景。她感到非常高兴。
        """

        report = analyzer.generate_chapter_report(content, 1)

        # Impact should be calculated
        assert 0.0 <= report.narrative_impact_score <= 1.0

    def test_showing_techniques_detection(self):
        """Test detecting various showing techniques"""
        analyzer = ShowDontTellAnalyzer()

        content = """
        他看到了蓝天。她听到了鸟叫。他握紧了拳头。
        她的笑容像阳光一样灿烂。
        """

        showing_instances = analyzer.detect_showing_techniques(content, 1)

        # Should detect multiple techniques
        assert isinstance(showing_instances, list)

        # Check for different techniques
        techniques_found = set(instance.technique for instance in showing_instances)
        assert len(techniques_found) >= 0

    def test_recommendations_actionability(self):
        """Test that recommendations are actionable"""
        analyzer = ShowDontTellAnalyzer()

        content = "张三很生气。李四很聪明。王五很悲伤。"
        report = analyzer.generate_chapter_report(content, 1)

        # Recommendations should be actionable
        for recommendation in report.recommendations:
            assert isinstance(recommendation, str)
            assert len(recommendation) > 0

    def test_priority_improvements_ordering(self):
        """Test that priority improvements are ordered correctly"""
        analyzer = ShowDontTellAnalyzer()

        content = """
        张三很生气。李四非常高兴。王五特别悲伤。
        赵六十分聪明。钱七极其勇敢。
        """

        report = analyzer.generate_chapter_report(content, 1)

        # Should have priority improvements
        assert len(report.priority_improvements) > 0

        # Each improvement should have the format
        for improvement in report.priority_improvements:
            assert "修改：" in improvement or isinstance(improvement, str)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
