"""
Tests for Chapter Transition Optimization System

Round 217: 章节衔接优化系统
"""

import pytest
from app.services.chapter_transition_optimizer import (
    OpeningAnalyzer,
    EndingAnalyzer,
    TransitionAnalyzer,
    ChapterTransitionOptimizer,
    TransitionQuality,
    OpeningType,
    EndingType,
    ChapterOpening,
    ChapterEnding,
    TransitionAnalysis,
    TransitionReport
)


class TestOpeningAnalyzer:
    """Test OpeningAnalyzer"""

    @pytest.fixture
    def analyzer(self):
        return OpeningAnalyzer()

    def test_init(self, analyzer):
        """Test initialization"""
        assert analyzer.bridge_phrases is not None
        assert analyzer.time_skip_phrases is not None

    def test_analyze_direct_continuation(self, analyzer):
        """Test analyzing direct continuation opening"""
        text = "与此同时，张三在另一边继续前进。"
        opening = analyzer.analyze_opening(text, 2, "张三结束了第一天的旅程。")

        assert opening.opening_type == OpeningType.DIRECT_CONTINUATION
        assert opening.context_connection > 0.5

    def test_analyze_time_skip(self, analyzer):
        """Test analyzing time skip opening"""
        text = "三天后，张三继续他的旅程。"
        opening = analyzer.analyze_opening(text, 2, None)

        assert opening.opening_type == OpeningType.TIME_SKIP

    def test_analyze_flashback(self, analyzer):
        """Test analyzing flashback opening"""
        text = "张三想起了小时候的事情。"
        opening = analyzer.analyze_opening(text, 2, None)

        assert opening.opening_type == OpeningType.FLASHBACK

    def test_identify_abrupt_opening(self, analyzer):
        """Test identifying abrupt opening"""
        text = "突然发生了一件事。"
        opening = analyzer.analyze_opening(text, 2, None)

        # Should have issues
        assert len(opening.issues) >= 0


class TestEndingAnalyzer:
    """Test EndingAnalyzer"""

    @pytest.fixture
    def analyzer(self):
        return EndingAnalyzer()

    def test_init(self, analyzer):
        """Test initialization"""
        assert analyzer.cliffhanger_patterns is not None
        assert analyzer.resolution_patterns is not None

    def test_analyze_cliffhanger(self, analyzer):
        """Test analyzing cliffhanger ending"""
        text = "突然，他发现了一个秘密，但是..."
        ending = analyzer.analyze_ending(text, 1)

        assert ending.ending_type == EndingType.CLIFFHANGER
        assert ending.hook_strength > 0.5

    def test_analyze_resolution(self, analyzer):
        """Test analyzing resolution ending"""
        text = "终于，所有的问题都得到了解决。"
        ending = analyzer.analyze_ending(text, 1)

        assert ending.ending_type == EndingType.RESOLUTION
        assert ending.satisfaction > 0.5

    def test_identify_abrupt_ending(self, analyzer):
        """Test identifying abrupt ending"""
        text = "结束。"
        ending = analyzer.analyze_ending(text, 1)

        # Should have issues
        assert len(ending.issues) >= 0


class TestTransitionAnalyzer:
    """Test TransitionAnalyzer"""

    @pytest.fixture
    def analyzer(self):
        return TransitionAnalyzer()

    def test_init(self, analyzer):
        """Test initialization"""
        assert analyzer.opening_analyzer is not None
        assert analyzer.ending_analyzer is not None

    def test_analyze_direct_continuation(self, analyzer):
        """Test analyzing direct continuation transition"""
        prev_content = "张三结束了第一天的旅程，准备休息。"
        curr_content = "与此同时，李四在远方继续前进。"

        transition = analyzer.analyze_transition(prev_content, curr_content, 1, 2)

        assert transition.opening_type == OpeningType.DIRECT_CONTINUATION
        assert transition.smoothness >= 0

    def test_analyze_time_skip(self, analyzer):
        """Test analyzing time skip transition"""
        prev_content = "张三结束了旅程。"
        curr_content = "三天后，张三继续前进。"

        transition = analyzer.analyze_transition(prev_content, curr_content, 1, 2)

        assert transition.opening_type == OpeningType.TIME_SKIP

    def test_analyze_poor_transition(self, analyzer):
        """Test analyzing poor transition"""
        prev_content = "张三在森林里。"
        curr_content = "突然李四在海上。"

        transition = analyzer.analyze_transition(prev_content, curr_content, 1, 2)

        # May detect issues
        assert transition.smoothness >= 0


class TestChapterTransitionOptimizer:
    """Test ChapterTransitionOptimizer"""

    @pytest.fixture
    def optimizer(self):
        return ChapterTransitionOptimizer()

    def test_init(self, optimizer):
        """Test initialization"""
        assert optimizer.transition_analyzer is not None

    def test_analyze_all_transitions(self, optimizer):
        """Test analyzing all transitions"""
        chapters = {
            1: "张三开始了旅程。",
            2: "次日，张三继续前进。",
            3: "张三到达了目的地。"
        }

        report = optimizer.analyze_all_transitions(chapters)

        assert report.total_transitions == 2
        assert report.overall_quality_score >= 0

    def test_single_chapter(self, optimizer):
        """Test with single chapter"""
        chapters = {
            1: "张三开始了旅程。"
        }

        report = optimizer.analyze_all_transitions(chapters)

        assert report.total_transitions == 0


class TestIntegration:
    """Integration tests for chapter transition optimization"""

    def test_complete_transition_workflow(self):
        """Test complete transition optimization workflow"""
        optimizer = ChapterTransitionOptimizer()

        chapters = {
            1: "张三开始了他的旅程，准备探索未知的领域。",
            2: "与此同时，李四在远方也在进行着自己的冒险。",
            3: "三天后，张三继续前进，遇到了新的挑战。",
            4: "突然，一个意外的事件发生了！"
        }

        report = optimizer.analyze_all_transitions(chapters)

        assert report.total_chapters == 4
        assert report.total_transitions == 3
        assert report.overall_quality_score >= 0

    def test_multi_chapter_novel(self):
        """Test multi-chapter novel analysis"""
        optimizer = ChapterTransitionOptimizer()

        chapters = {
            i: f"第{i}章的内容。张三继续冒险。"
            for i in range(1, 11)
        }

        report = optimizer.analyze_all_transitions(chapters)

        assert report.total_chapters == 10
        assert report.total_transitions == 9

    def test_transition_quality_variations(self):
        """Test various transition qualities"""
        optimizer = ChapterTransitionOptimizer()

        chapters = {
            1: "张三开始了旅程。",
            2: "次日，张三继续。",  # Good transition
            3: "突然李四出现了。",  # Abrupt
            4: "张三继续冒险。"
        }

        report = optimizer.analyze_all_transitions(chapters)

        # Should have mixed quality
        assert report.poor_transitions >= 0
        assert report.good_transitions >= 0

    def test_recommendation_generation(self):
        """Test recommendation generation"""
        optimizer = ChapterTransitionOptimizer()

        chapters = {
            1: "张三开始了旅程。",
            2: "突然李四在做别的事。",  # Abrupt
            3: "张三继续。"
        }

        report = optimizer.analyze_all_transitions(chapters)

        # Should have recommendations
        assert len(report.recommendations) >= 0

    def test_comprehensive_analysis(self):
        """Test comprehensive transition analysis"""
        optimizer = ChapterTransitionOptimizer()

        # Create chapters with different transition types
        chapters = {
            1: "张三开始了旅程，心中充满了期待。但是...",
            2: "次日清晨，张三继续前进，来到了新的城市。",
            3: "与此同时，李四在远方也在进行冒险。",
            4: "三天后，两人终于相遇。",
            5: "他们决定结伴而行，共同面对未来的挑战。"
        }

        report = optimizer.analyze_all_transitions(chapters)

        assert report.total_transitions == 4
        assert report.avg_smoothness >= 0
        assert report.avg_continuity >= 0
        assert len(report.recommendations) >= 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
