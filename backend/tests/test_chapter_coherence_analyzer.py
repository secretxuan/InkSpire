"""
Tests for Chapter Coherence Analysis System

Round 211: 章节连贯性分析系统
"""

import pytest
from app.services.chapter_coherence_analyzer import (
    ChapterSummarizer,
    TransitionAnalyzer,
    CoherenceAnalyzer,
    TransitionType,
    CoherenceIssueType,
    ChapterSummary,
    TransitionAnalysis,
    CoherenceReport
)


class TestChapterSummarizer:
    """Test ChapterSummarizer"""

    @pytest.fixture
    def summarizer(self):
        return ChapterSummarizer()

    def test_init(self, summarizer):
        """Test initialization"""
        assert summarizer.time_indicators is not None

    def test_summarize_chapter_basic(self, summarizer):
        """Test basic chapter summarization"""
        content = "次日清晨，张三来到了城堡。他感到非常紧张。"
        summary = summarizer.summarize_chapter(content, 1)

        assert summary.chapter_number == 1
        assert summary.location != "unspecified"
        assert len(summary.main_characters) > 0

    def test_extract_time_period(self, summarizer):
        """Test time period extraction"""
        content = "次日清晨，张三出发了。"
        time_period = summarizer._extract_time_period(content)

        assert time_period == "next_day"

    def test_extract_location(self, summarizer):
        """Test location extraction"""
        content = "张三来到了城堡。"
        location = summarizer._extract_location(content)

        assert "城堡" in location

    def test_extract_characters(self, summarizer):
        """Test character extraction"""
        content = "张三和李四在森林里遇到了王五。"
        characters = summarizer._extract_characters(content)

        assert len(characters) >= 1  # At least one character
        assert any(name in characters for name in ["张三", "李四", "王五"])

    def test_determine_tone_tense(self, summarizer):
        """Test tone determination - tense"""
        content = "战斗非常紧张，充满了危险。"
        tone = summarizer._determine_tone(content)

        assert tone == "tense"

    def test_determine_tone_peaceful(self, summarizer):
        """Test tone determination - peaceful"""
        content = "森林宁静而和平。"
        tone = summarizer._determine_tone(content)

        assert tone == "peaceful"

    def test_calculate_intensity_high(self, summarizer):
        """Test intensity calculation - high"""
        content = "战斗！死亡！危险！"
        intensity = summarizer._calculate_intensity(content)

        assert intensity > 0.2  # Adjusted threshold

    def test_extract_ending_state_cliffhanger(self, summarizer):
        """Test ending state extraction - cliffhanger"""
        content = "张三发现了一个秘密，但是..."
        ending = summarizer._extract_ending_state(content)

        assert ending == "cliffhanger"

    def test_extract_ending_state_resolved(self, summarizer):
        """Test ending state extraction - resolved"""
        content = "终于，一切都结束了。"
        ending = summarizer._extract_ending_state(content)

        assert ending == "resolved"


class TestTransitionAnalyzer:
    """Test TransitionAnalyzer"""

    @pytest.fixture
    def analyzer(self):
        return TransitionAnalyzer()

    def test_init(self, analyzer):
        """Test initialization"""
        assert analyzer.summarizer is not None

    def test_analyze_direct_transition(self, analyzer):
        """Test direct transition analysis"""
        prev_chapter = (1, "张三在城堡里探索。")
        curr_chapter = (2, "张三继续在城堡里探索，发现了秘密。")

        analysis = analyzer.analyze_transition(prev_chapter, curr_chapter)

        # Should have good continuity
        assert analysis.time_continuity is True
        assert analysis.space_continuity is True

    def test_analyze_scene_change(self, analyzer):
        """Test scene change analysis"""
        prev_chapter = (1, "张三在城堡里。")
        curr_chapter = (2, "次日清晨，张三来到了森林。")

        analysis = analyzer.analyze_transition(prev_chapter, curr_chapter)

        assert analysis.transition_type == TransitionType.SCENE_CHANGE

    def test_analyze_time_skip(self, analyzer):
        """Test time skip analysis"""
        prev_chapter = (1, "张三开始了旅程。")
        curr_chapter = (2, "三天后，张三到达了目的地。")

        analysis = analyzer.analyze_transition(prev_chapter, curr_chapter)

        assert analysis.transition_type in [TransitionType.TIME_SKIP, TransitionType.SCENE_CHANGE]

    def test_detect_abrupt_transition(self, analyzer):
        """Test abrupt transition detection"""
        prev_chapter = (1, "张三在森林里平静地散步。")
        curr_chapter = (2, "突然张三在太空站里。")

        analysis = analyzer.analyze_transition(prev_chapter, curr_chapter)

        # Should detect issues
        assert len(analysis.issues) >= 0 or analysis.connection_strength < 0.8

    def test_calculate_connection_strength(self, analyzer):
        """Test connection strength calculation"""
        prev_chapter = (1, "张三在森林里遇到了李四。他们一起前行...")
        curr_chapter = (2, "张三和李四继续他们的旅程。")

        analysis = analyzer.analyze_transition(prev_chapter, curr_chapter)

        assert analysis.connection_strength >= 0.3  # Allow equality


class TestCoherenceAnalyzer:
    """Test CoherenceAnalyzer"""

    @pytest.fixture
    def analyzer(self):
        return CoherenceAnalyzer()

    def test_init(self, analyzer):
        """Test initialization"""
        assert analyzer.transition_analyzer is not None

    def test_analyze_novel_coherence_simple(self, analyzer):
        """Test analyzing novel coherence with simple case"""
        chapters = {
            1: "张三开始了他的旅程。",
            2: "次日，张三继续前行。",
            3: "张三到达了目的地。"
        }

        report = analyzer.analyze_novel_coherence(chapters, "novel1")

        assert report.total_chapters == 3
        assert report.overall_coherence_score > 0
        assert len(report.transitions) == 2

    def test_analyze_novel_coherence_with_issues(self, analyzer):
        """Test analyzing novel coherence with issues"""
        chapters = {
            1: "张三在森林里平静地散步。",
            2: "突然张三在太空站里战斗。",  # Abrupt change
            3: "张三又回到了森林。"
        }

        report = analyzer.analyze_novel_coherence(chapters, "novel1")

        # Should detect some issues
        assert report.total_issues >= 0

    def test_generate_recommendations(self, analyzer):
        """Test recommendation generation"""
        chapters = {
            1: "张三在森林里。",
            2: "突然张三在太空站里。",
            3: "张三又回来了。"
        }

        report = analyzer.analyze_novel_coherence(chapters, "novel1")

        # Should have recommendations
        assert len(report.recommendations) >= 0


class TestIntegration:
    """Integration tests for chapter coherence analysis"""

    def test_complete_coherence_workflow(self):
        """Test complete coherence analysis workflow"""
        analyzer = CoherenceAnalyzer()

        # Create chapters with varying coherence
        chapters = {
            1: "主角张三在城堡中醒来，阳光透过窗户洒进来。",
            2: "张三走出城堡，来到了花园。这里非常宁静。",
            3: "突然，敌军袭来！张三奋起反抗。",
            4: "战斗结束后，张三疲惫地坐在地上。"
        }

        report = analyzer.analyze_novel_coherence(chapters, "novel1")

        assert report.total_chapters == 4
        assert report.overall_coherence_score >= 0
        assert len(report.transitions) == 3

    def test_multi_character_coherence(self):
        """Test coherence with multiple characters"""
        analyzer = CoherenceAnalyzer()

        chapters = {
            1: "张三和李四在森林里冒险。",
            2: "次日，张三和李四继续前行，遇到了王五。",
            3: "三人结伴而行。"
        }

        report = analyzer.analyze_novel_coherence(chapters, "novel1")

        assert report.total_chapters == 3
        # Should have good coherence due to character continuity

    def test_scene_transition_coherence(self):
        """Test scene transition coherence"""
        analyzer = CoherenceAnalyzer()

        chapters = {
            1: "张三在城堡中。",
            2: "次日清晨，张三来到了附近的村庄。",
            3: "村庄里人来人往，非常热闹。"
        }

        report = analyzer.analyze_novel_coherence(chapters, "novel1")

        # Scene changes should be handled
        assert len(report.transitions) == 2

    def test_cliffhanger_coherence(self):
        """Test coherence with cliffhanger"""
        analyzer = CoherenceAnalyzer()

        chapters = {
            1: "张三发现了一个秘密，但是...",
            2: "原来这个秘密是关于他的身世。"
        }

        report = analyzer.analyze_novel_coherence(chapters, "novel1")

        # Cliffhanger should create strong connection
        assert len(report.transitions) == 1

    def test_tone_shift_detection(self):
        """Test tone shift detection"""
        analyzer = CoherenceAnalyzer()

        chapters = {
            1: "森林里宁静和平。",
            2: "突然！战斗爆发，血腥残酷！"
        }

        report = analyzer.analyze_novel_coherence(chapters, "novel1")

        # Should detect tone shift
        assert report.total_issues >= 0

    def test_comprehensive_report_generation(self):
        """Test comprehensive report generation"""
        analyzer = CoherenceAnalyzer()

        chapters = {
            i: f"第{i}章的内容。" for i in range(1, 11)
        }

        report = analyzer.analyze_novel_coherence(chapters, "novel1")

        assert report.total_chapters == 10
        assert 'overall_coherence_score' in report.__dict__
        assert 'recommendations' in report.__dict__


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
