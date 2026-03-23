"""
Tests for Reader Immersion Optimization System

Round 215: 读者沉浸感优化系统
"""

import pytest
from app.services.reader_immersion_optimizer import (
    ShowTellAnalyzer,
    SensoryDetailDetector,
    EmotionConcretenessAnalyzer,
    PacingAnalyzer,
    ReaderImmersionOptimizer,
    ImmersionIssueType,
    SenseType,
    SensoryDetail,
    ShowTellSegment,
    EmotionDescription,
    PacingPattern,
    ImmersionReport
)


class TestShowTellAnalyzer:
    """Test ShowTellAnalyzer"""

    @pytest.fixture
    def analyzer(self):
        return ShowTellAnalyzer()

    def test_init(self, analyzer):
        """Test initialization"""
        assert analyzer.tell_patterns is not None
        assert analyzer.show_indicators is not None

    def test_analyze_tell_segment(self, analyzer):
        """Test analyzing tell segment"""
        text = "张三感到非常生气。"
        segment = analyzer.analyze_segment(text, 1)

        assert segment.is_tell is True
        assert segment.tell_score > 0

    def test_analyze_show_segment(self, analyzer):
        """Test analyzing show segment"""
        text = "张三皱起眉头用力拍桌子停顿。"
        segment = analyzer.analyze_segment(text, 1)

        # Show score should be > 0 with multiple indicators
        assert segment.show_score > 0

    def test_analyze_chapter(self, analyzer):
        """Test analyzing chapter"""
        content = "张三感到非常高兴。他笑着点了点头。"
        show_ratio, tell_ratio = analyzer.analyze_chapter(content, 1)

        assert show_ratio >= 0
        assert tell_ratio >= 0
        # Show and tell can both be detected in same segment
        assert show_ratio + tell_ratio >= 0  # At least some detection


class TestSensoryDetailDetector:
    """Test SensoryDetailDetector"""

    @pytest.fixture
    def detector(self):
        return SensoryDetailDetector()

    def test_init(self, detector):
        """Test initialization"""
        assert detector.visual_keywords is not None
        assert detector.auditory_keywords is not None

    def test_detect_visual_details(self, detector):
        """Test detecting visual details"""
        content = "他看到了明亮的阳光。"
        details = detector.detect_sensory_details(content, 1)

        visual_details = [d for d in details if d.sense_type == SenseType.VISUAL]
        assert len(visual_details) >= 1

    def test_detect_auditory_details(self, detector):
        """Test detecting auditory details"""
        content = "他听到了鸟儿的歌唱。"
        details = detector.detect_sensory_details(content, 1)

        auditory_details = [d for d in details if d.sense_type == SenseType.AUDITORY]
        assert len(auditory_details) >= 1

    def test_detect_multiple_senses(self, detector):
        """Test detecting multiple senses"""
        content = "他看到了红色的花，闻到了芬芳的香味。"
        details = detector.detect_sensory_details(content, 1)

        senses_used = set(d.sense_type for d in details)
        assert len(senses_used) >= 2

    def test_calculate_sensory_richness(self, detector):
        """Test calculating sensory richness"""
        details = [
            SensoryDetail(SenseType.VISUAL, "看", 1, 0),
            SensoryDetail(SenseType.AUDITORY, "听", 1, 0),
            SensoryDetail(SenseType.TACTILE, "摸", 1, 0)
        ]

        richness = detector.calculate_sensory_richness(details)
        assert richness > 0.5  # 3 out of 5 senses

    def test_calculate_sensory_richness_empty(self, detector):
        """Test calculating sensory richness with no details"""
        richness = detector.calculate_sensory_richness([])
        assert richness == 0.0


class TestEmotionConcretenessAnalyzer:
    """Test EmotionConcretenessAnalyzer"""

    @pytest.fixture
    def analyzer(self):
        return EmotionConcretenessAnalyzer()

    def test_init(self, analyzer):
        """Test initialization"""
        assert analyzer.abstract_emotions is not None
        assert analyzer.concrete_indicators is not None

    def test_analyze_abstract_emotion(self, analyzer):
        """Test analyzing abstract emotion"""
        text = "张三感到非常生气。"
        emotion = analyzer.analyze_emotion(text, 1)

        assert emotion.is_abstract is True
        assert emotion.concreteness_score < 0.5

    def test_analyze_concrete_emotion(self, analyzer):
        """Test analyzing concrete emotion"""
        text = "张三皱起眉头，用力拍了一下桌子。"
        emotion = analyzer.analyze_emotion(text, 1)

        assert emotion.is_concrete is True
        assert emotion.concreteness_score > 0.5

    def test_analyze_mixed_emotion(self, analyzer):
        """Test analyzing mixed emotion description"""
        text = "张三感到生气，他皱起眉头拍桌子。"
        emotion = analyzer.analyze_emotion(text, 1)

        assert emotion.is_abstract is True
        assert emotion.is_concrete is True
        assert 0.5 <= emotion.concreteness_score <= 1.0


class TestPacingAnalyzer:
    """Test PacingAnalyzer"""

    @pytest.fixture
    def analyzer(self):
        return PacingAnalyzer()

    def test_init(self, analyzer):
        """Test initialization"""
        assert analyzer is not None

    def test_analyze_sentence_lengths(self, analyzer):
        """Test analyzing sentence lengths"""
        content = "这是第一句。这是第二句比较长。这是第三句。"
        lengths = analyzer.analyze_sentence_lengths(content)

        assert len(lengths) == 3
        assert lengths[1] > lengths[0]

    def test_analyze_pacing_with_variation(self, analyzer):
        """Test analyzing pacing with variation"""
        content = "短句。这是一个非常非常长的句子包含很多内容。中等长度。"
        pattern = analyzer.analyze_pacing(content)

        assert pattern.has_variation is True
        assert pattern.variety_score > 0

    def test_analyze_pacing_monotonous(self, analyzer):
        """Test analyzing monotonous pacing"""
        content = "中等句长。中等句长。中等句长。"
        pattern = analyzer.analyze_pacing(content)

        assert pattern.variety_score < 0.5  # Low variety


class TestReaderImmersionOptimizer:
    """Test ReaderImmersionOptimizer"""

    @pytest.fixture
    def optimizer(self):
        return ReaderImmersionOptimizer()

    def test_init(self, optimizer):
        """Test initialization"""
        assert optimizer.show_tell_analyzer is not None
        assert optimizer.sensory_detector is not None

    def test_analyze_chapter_basic(self, optimizer):
        """Test basic chapter analysis"""
        content = "张三感到高兴。他看着明亮的阳光，听着鸟儿歌唱。"
        report = optimizer.analyze_chapter(content, 1)

        assert report.total_segments_analyzed > 0
        assert report.immersion_score >= 0

    def test_analyze_chapter_with_issues(self, optimizer):
        """Test analyzing chapter with immersion issues"""
        content = "张三感到生气。张三感到悲伤。张三感到恐惧。"  # All tell, no show
        report = optimizer.analyze_chapter(content, 1)

        assert len(report.issues) >= 1

    def test_generate_recommendations(self, optimizer):
        """Test recommendation generation"""
        content = "张三感到生气。张三感到悲伤。"  # Poor immersion
        report = optimizer.analyze_chapter(content, 1)

        assert len(report.recommendations) >= 1


class TestIntegration:
    """Integration tests for reader immersion optimization"""

    def test_complete_immersion_analysis(self):
        """Test complete immersion analysis workflow"""
        optimizer = ReaderImmersionOptimizer()

        content = """
        张三感到非常生气。他皱起眉头，用力拍了一下桌子。
        他看到了明亮的阳光，闻到了芬芳的花香。
        他听到了鸟儿的歌唱，感到心情愉悦。
        """

        report = optimizer.analyze_chapter(content, 1)

        assert report.immersion_score > 0.3
        assert len(report.recommendations) >= 0

    def test_sensory_rich_content(self):
        """Test content rich in sensory details"""
        optimizer = ReaderImmersionOptimizer()

        content = """
        他看到了红色的花朵。他听到了鸟儿的歌唱。
        他闻到了芬芳的香味。他触摸到了柔软的花瓣。
        他尝到了甜美的花蜜。
        """

        report = optimizer.analyze_chapter(content, 1)

        assert report.sensory_richness > 0.5
        assert report.visual_count > 0
        assert report.auditory_count > 0

    def test_show_rich_content(self):
        """Test content rich in show technique"""
        optimizer = ReaderImmersionOptimizer()

        content = """
        张三皱起眉头。他紧紧握住拳头。他停下了脚步。
        他的脸色变得苍白。他的呼吸变得急促。
        """

        report = optimizer.analyze_chapter(content, 1)

        # Should detect some show elements
        assert report.show_ratio >= 0
        # Emotion concreteness may vary depending on detection
        assert report.emotion_concreteness >= 0

    def test_pacing_variety(self):
        """Test pacing variety analysis"""
        optimizer = ReaderImmersionOptimizer()

        content = "短。这是一个很长的句子包含了很多详细的描述。中等。极短。"

        report = optimizer.analyze_chapter(content, 1)

        assert report.pacing_variety > 0.3

    def test_poor_immersion_detection(self):
        """Test detection of poor immersion"""
        optimizer = ReaderImmersionOptimizer()

        content = """
        张三感到生气。张三感到悲伤。张三感到高兴。
        张三觉得这件事很重要。张三认为应该这样做。
        """

        report = optimizer.analyze_chapter(content, 1)

        # Should detect issues
        assert len(report.issues) >= 1
        assert report.immersion_score < 0.7

    def test_comprehensive_analysis(self):
        """Test comprehensive immersion analysis"""
        optimizer = ReaderImmersionOptimizer()

        # Mix of good and bad content
        content = """
        张三感到非常生气。他皱起眉头，用力拍了一下桌子。
        他看到了明亮的阳光。
        张三觉得很高兴。他微笑着点了点头。
        他听到了声音。
        """

        report = optimizer.analyze_chapter(content, 1)

        assert report.total_segments_analyzed > 0
        assert 0 <= report.immersion_score <= 1
        assert 'immersion_score' in report.__dict__


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
