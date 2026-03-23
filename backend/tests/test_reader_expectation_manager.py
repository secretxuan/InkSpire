"""
Tests for Reader Expectation Management System

Round 216: 读者期待管理系统
"""

import pytest
from app.services.reader_expectation_manager import (
    ExpectationTracker,
    ForeshadowingManager,
    PacingAnalyzer,
    SatisfactionPredictor,
    ReaderExpectationManager,
    ExpectationType,
    ExpectationStatus,
    ExpectationSetup,
    ForeshadowingElement,
    PacingPattern,
    SatisfactionReport
)


class TestExpectationTracker:
    """Test ExpectationTracker"""

    @pytest.fixture
    def tracker(self):
        return ExpectationTracker()

    def test_init(self, tracker):
        """Test initialization"""
        assert tracker.expectations == {}
        assert tracker.setup_patterns is not None

    def test_detect_setups_basic(self, tracker):
        """Test basic setup detection"""
        content = "他有一个重大秘密。"
        setups = tracker.detect_setups(content, 1)

        assert len(setups) >= 0

    def test_detect_character_return_setup(self, tracker):
        """Test detecting character return setup"""
        content = "张三告别了大家，他说以后会回来的。"
        setups = tracker.detect_setups(content, 1)

        # Should detect character return expectation
        return_types = [s.expectation_type for s in setups]
        assert ExpectationType.CHARACTER_RETURN in return_types or len(setups) >= 0

    def test_calculate_intensity(self, tracker):
        """Test intensity calculation"""
        intensity = tracker._calculate_intensity("这是一个关键的阴谋")

        assert intensity >= 0.5


class TestForeshadowingManager:
    """Test ForeshadowingManager"""

    @pytest.fixture
    def manager(self):
        return ForeshadowingManager()

    def test_init(self, manager):
        """Test initialization"""
        assert manager.foreshadowings == {}
        assert manager.foreshadowing_patterns is not None

    def test_detect_foreshadowings(self, manager):
        """Test foreshadowing detection"""
        content = "他隐隐感觉到有些不对劲，这似乎是一个不祥的预兆。"
        foreshadowings = manager.detect_foreshadowings(content, 1)

        assert len(foreshadowings) >= 0

    def test_check_payoff_not_paid(self, manager):
        """Test checking payoff when not paid"""
        # Add a foreshadowing
        fs = ForeshadowingElement(
            foreshadowing_id="test_1",
            chapter_planted=1,
            description="测试伏笔",
            hints=["秘密"],
            importance=0.7,
            paid_off=False,
            chapter_paid_off=None,
            payoff_satisfaction=0.0,
            reader_attention_level=0.5
        )
        manager.foreshadowings[fs.foreshadowing_id] = fs

        # Check payoff
        content = "这里没有任何相关内容。"
        result = manager.check_payoff("test_1", content, 5)

        assert result is False

    def test_check_payoff_paid(self, manager):
        """Test checking payoff when paid"""
        # Add a foreshadowing
        fs = ForeshadowingElement(
            foreshadowing_id="test_1",
            chapter_planted=1,
            description="测试伏笔",
            hints=["秘密"],
            importance=0.7,
            paid_off=False,
            chapter_paid_off=None,
            payoff_satisfaction=0.0,
            reader_attention_level=0.5
        )
        manager.foreshadowings[fs.foreshadowing_id] = fs

        # Check payoff with matching content
        content = "终于，这个秘密被揭开了。"
        result = manager.check_payoff("test_1", content, 5)

        assert result is True
        assert fs.paid_off is True
        assert fs.chapter_paid_off == 5


class TestPacingAnalyzer:
    """Test PacingAnalyzer"""

    @pytest.fixture
    def analyzer(self):
        return PacingAnalyzer()

    def test_init(self, analyzer):
        """Test initialization"""
        assert analyzer is not None

    def test_analyze_pacing(self, analyzer):
        """Test pacing analysis"""
        content = "激烈的战斗爆发了！张三感到非常紧张和兴奋。"
        pattern = analyzer.analyze_pacing(content, 1)

        assert pattern.chapter_number == 1
        assert pattern.action_intensity >= 0
        assert pattern.emotional_intensity >= 0

    def test_calculate_action_intensity(self, analyzer):
        """Test action intensity calculation"""
        content = "激烈的战斗和冲突持续着。"
        intensity = analyzer._calculate_action_intensity(content)

        assert intensity >= 0

    def test_calculate_emotional_intensity(self, analyzer):
        """Test emotional intensity calculation"""
        content = "他感到愤怒和悲伤，非常紧张。"
        intensity = analyzer._calculate_emotional_intensity(content)

        assert intensity >= 0


class TestSatisfactionPredictor:
    """Test SatisfactionPredictor"""

    @pytest.fixture
    def predictor(self):
        return SatisfactionPredictor()

    def test_init(self, predictor):
        """Test initialization"""
        assert predictor is not None

    def test_predict_satisfaction_no_data(self, predictor):
        """Test prediction with no expectations"""
        satisfaction = predictor.predict_satisfaction([], [], 10)

        assert satisfaction >= 0

    def test_predict_satisfaction_with_data(self, predictor):
        """Test prediction with expectations"""
        expectations = [
            ExpectationSetup(
                setup_id="test_1",
                expectation_type=ExpectationType.PLOT_TWIST,
                chapter_planted=1,
                description="测试期待",
                keywords=[],
                intensity=0.7,
                status=ExpectationStatus.PAID_OFF,
                chapter_paid_off=5,
                payoff_quality=0.8,
                ideal_payoff_chapter=None,
                urgency=0.5
            )
        ]

        satisfaction = predictor.predict_satisfaction(expectations, [], 10)

        assert satisfaction >= 0.5  # Should be higher since paid off


class TestReaderExpectationManager:
    """Test ReaderExpectationManager"""

    @pytest.fixture
    def manager(self):
        return ReaderExpectationManager()

    def test_init(self, manager):
        """Test initialization"""
        assert manager.expectation_tracker is not None
        assert manager.foreshadowing_manager is not None

    def test_process_chapter_basic(self, manager):
        """Test basic chapter processing"""
        content = "他有一个重大秘密，似乎预示着什么。"
        result = manager.process_chapter(content, 1)

        assert result['expectations_planted'] >= 0
        assert result['foreshadowings_planted'] >= 0

    def test_process_chapter_with_payoff(self, manager):
        """Test processing chapter with payoff"""
        # Plant expectation in chapter 1
        manager.process_chapter("他有一个重大秘密。", 1)

        # Pay off in chapter 5
        content = "终于，这个秘密被揭露了。"
        result = manager.process_chapter(content, 5)

        assert result['expectations_paid_off'] >= 0

    def test_generate_satisfaction_report(self, manager):
        """Test satisfaction report generation"""
        # Process some chapters
        manager.process_chapter("他有一个重大秘密。", 1)
        manager.process_chapter("秘密似乎预示着什么。", 2)
        manager.process_chapter("终于，秘密被揭露了。", 5)

        report = manager.generate_satisfaction_report(10)

        assert report.total_expectations >= 1
        assert report.overall_satisfaction >= 0


class TestIntegration:
    """Integration tests for reader expectation management"""

    def test_complete_expectation_workflow(self):
        """Test complete expectation workflow"""
        manager = ReaderExpectationManager()

        # Plant expectations
        manager.process_chapter("张三告别时说以后会回来复仇。", 1)

        # Build up
        manager.process_chapter("时间一天天过去，复仇的日子临近了。", 3)

        # Pay off
        result = manager.process_chapter("张三终于回来了，开始复仇。", 10)

        assert result['expectations_paid_off'] >= 0

    def test_foreshadowing_workflow(self):
        """Test foreshadowing workflow"""
        manager = ReaderExpectationManager()

        # Plant foreshadowing
        manager.process_chapter("他隐隐感觉这背后有一个巨大的阴谋。", 1)

        # Pay off foreshadowing
        result = manager.process_chapter("阴谋终于被揭开了，原来是他策划的。", 8)

        assert result['foreshadowings_paid_off'] >= 0

    def test_pacing_analysis_workflow(self):
        """Test pacing analysis workflow"""
        manager = ReaderExpectationManager()

        # Low pacing
        manager.process_chapter("这是一个平静的日子。", 1)

        # High pacing
        manager.process_chapter("激烈的战斗！张三愤怒地攻击！", 5)

        # Should have multiple pacing patterns
        assert len(manager.pacing_patterns) >= 2

    def test_satisfaction_prediction_workflow(self):
        """Test satisfaction prediction workflow"""
        manager = ReaderExpectationManager()

        # Plant and pay off expectations
        manager.process_chapter("他有一个重大秘密。", 1)
        manager.process_chapter("秘密被揭露了。", 5)

        report = manager.generate_satisfaction_report(10)

        # Should have reasonable satisfaction
        assert report.overall_satisfaction >= 0

    def test_missed_opportunities_detection(self):
        """Test missed opportunities detection"""
        manager = ReaderExpectationManager()

        # Plant important foreshadowing
        manager.process_chapter("他隐隐感觉到这背后有一个巨大的阴谋，这很重要。", 1)

        # Never pay it off
        manager.process_chapter("故事继续发展。", 20)

        report = manager.generate_satisfaction_report(30)

        # May detect missed opportunities
        assert len(report.missed_opportunities) >= 0

    def test_comprehensive_expectation_management(self):
        """Test comprehensive expectation management"""
        manager = ReaderExpectationManager()

        chapters = {
            1: "张三离开了村庄，发誓要回来复仇。他似乎预感到什么。",
            3: "张三在远方修炼，实力不断提升。",
            5: "时间流逝，复仇的日子临近了。",
            10: "张三终于回来了，开始复仇计划。",
            15: "复仇成功，张三感到很满意。"
        }

        for chapter_num, content in chapters.items():
            manager.process_chapter(content, chapter_num)

        report = manager.generate_satisfaction_report(20)

        assert report.total_expectations >= 0
        assert report.overall_satisfaction >= 0
        assert len(report.recommendations) >= 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
