"""
Tests for Reader Churn Point Intelligent Analysis System

Round 197: 读者流失点智能分析系统
"""

import pytest
from app.services.churn_analysis_system import (
    ReadingBehaviorCollector,
    ChurnPointAnalyzer,
    EngagementPredictor,
    ChurnAnalysisSystem,
    ChurnReason,
    EngagementLevel,
    ReadingBehaviorData,
    ChurnPoint,
    EngagementPrediction,
    ChapterQualityMetrics,
    ChurnAnalysisReport
)


class TestEnums:
    """Test enums"""

    def test_churn_reason(self):
        """Test ChurnReason enum"""
        assert ChurnReason.SLOW_PACING == "slow_pacing"
        assert ChurnReason.PLOT_DRAG == "plot_drag"
        assert ChurnReason.DULL_CONTENT == "dull_content"

    def test_engagement_level(self):
        """Test EngagementLevel enum"""
        assert EngagementLevel.VERY_HIGH == "very_high"
        assert EngagementLevel.HIGH == "high"
        assert EngagementLevel.CHURNED == "churned"


class TestDataclasses:
    """Test dataclasses"""

    def test_reading_behavior_data(self):
        """Test ReadingBehaviorData dataclass"""
        data = ReadingBehaviorData(
            chapter_number=1,
            total_readers=100,
            completed_readers=85
        )

        assert data.chapter_number == 1
        assert data.completion_rate == 0.85

    def test_churn_point(self):
        """Test ChurnPoint dataclass"""
        point = ChurnPoint(
            chapter_number=5,
            churn_rate=0.4,
            severity="high",
            primary_reason=ChurnReason.SLOW_PACING
        )

        assert point.chapter_number == 5
        assert point.severity == "high"

    def test_engagement_prediction(self):
        """Test EngagementPrediction dataclass"""
        prediction = EngagementPrediction(
            chapter_number=10,
            predicted_engagement=EngagementLevel.HIGH,
            confidence=0.8,
            churn_risk=0.2,
            risk_level="low"
        )

        assert prediction.chapter_number == 10

    def test_chapter_quality_metrics(self):
        """Test ChapterQualityMetrics dataclass"""
        metrics = ChapterQualityMetrics(
            chapter_number=1,
            length=3000,
            dialogue_ratio=0.3
        )

        assert metrics.chapter_number == 1

    def test_churn_analysis_report(self):
        """Test ChurnAnalysisReport dataclass"""
        report = ChurnAnalysisReport(
            total_chapters=10,
            total_readers=1000
        )

        assert report.total_chapters == 10


class TestReadingBehaviorCollector:
    """Test ReadingBehaviorCollector"""

    @pytest.fixture
    def collector(self):
        return ReadingBehaviorCollector()

    def test_init(self, collector):
        """Test initialization"""
        assert collector.chapter_data is not None
        assert collector.reader_journeys is not None

    def test_record_chapter_read(self, collector):
        """Test recording chapter read"""
        collector.record_chapter_read(
            reader_id="reader_1",
            chapter_number=1,
            reading_time=300.0,
            completed=True
        )

        data = collector.chapter_data[1]

        assert data.total_readers == 1
        assert data.completed_readers == 1
        assert data.avg_reading_time == 300.0

    def test_record_chapter_read_not_completed(self, collector):
        """Test recording incomplete chapter read"""
        collector.record_chapter_read(
            reader_id="reader_1",
            chapter_number=1,
            reading_time=150.0,
            completed=False
        )

        data = collector.chapter_data[1]

        assert data.dropped_readers == 1
        assert data.completed_readers == 0

    def test_multiple_readers(self, collector):
        """Test multiple readers"""
        for i in range(5):
            collector.record_chapter_read(
                f"reader_{i}",
                1,
                200.0,
                completed=(i < 4)  # 4 complete, 1 drops
            )

        data = collector.chapter_data[1]

        assert data.total_readers == 5
        assert data.completed_readers == 4
        assert data.dropped_readers == 1

    def test_add_interaction(self, collector):
        """Test adding interaction data"""
        collector.record_chapter_read("reader_1", 1, 200.0, True)

        collector.add_interaction(1, "comment", 5)
        collector.add_interaction(1, "like", 10)

        data = collector.chapter_data[1]

        assert data.comment_count == 5
        assert data.like_count == 10

    def test_calculate_drop_off_rates(self, collector):
        """Test calculating drop-off rates"""
        # Chapter 1: 100 readers complete
        for i in range(100):
            collector.record_chapter_read(f"r{i}", 1, 200.0, True)

        # Chapter 2: 80 readers (20 dropped)
        for i in range(80):
            collector.record_chapter_read(f"r{i}", 2, 200.0, True)

        collector.calculate_drop_off_rates()

        data_ch1 = collector.chapter_data[1]
        data_ch2 = collector.chapter_data[2]

        assert data_ch1.completion_rate == 1.0
        assert abs(data_ch2.drop_off_rate - 0.2) < 0.01  # 20% dropped (allowing float error)

    def test_calculate_drop_off_rates_no_previous(self, collector):
        """Test drop-off rate for first chapter"""
        collector.record_chapter_read("r1", 1, 200.0, True)

        collector.calculate_drop_off_rates()

        data = collector.chapter_data[1]

        # First chapter has no drop-off rate (no previous)
        assert data.drop_off_rate == 0.0

    def test_detect_churn_spike(self, collector):
        """Test churn spike detection"""
        # Chapter 1-2: Low drop-off (5% each)
        for i in range(100):
            collector.record_chapter_read(f"r{i}", 1, 200.0, True)
            collector.record_chapter_read(f"r{i}", 2, 200.0, True)

        # Chapter 3: High drop-off (50%)
        for i in range(50):
            collector.record_chapter_read(f"r{i}", 3, 200.0, True)

        collector.calculate_drop_off_rates()

        data_ch3 = collector.chapter_data[3]

        # Should detect churn spike (50% >> 5%)
        assert data_ch3.churn_spike is True

    def test_reader_journey_tracking(self, collector):
        """Test reader journey tracking"""
        collector.record_chapter_read("reader_1", 1, 200.0, True)
        collector.record_chapter_read("reader_1", 2, 200.0, True)
        collector.record_chapter_read("reader_1", 3, 200.0, False)

        journey = collector.reader_journeys["reader_1"]

        assert journey == [1, 2, 3]


class TestChurnPointAnalyzer:
    """Test ChurnPointAnalyzer"""

    @pytest.fixture
    def analyzer(self):
        return ChurnPointAnalyzer()

    @pytest.fixture
    def sample_chapter_data(self):
        """Create sample chapter data"""
        data = {}

        # Chapter 1-2: Good retention
        data[1] = ReadingBehaviorData(
            chapter_number=1,
            total_readers=100,
            completed_readers=95,
            dropped_readers=5,
            completion_rate=0.95,
            drop_off_rate=0.05
        )

        data[2] = ReadingBehaviorData(
            chapter_number=2,
            total_readers=95,
            completed_readers=90,
            dropped_readers=5,
            completion_rate=0.95,
            drop_off_rate=0.05
        )

        # Chapter 3: Churn point
        data[3] = ReadingBehaviorData(
            chapter_number=3,
            total_readers=90,
            completed_readers=45,
            dropped_readers=45,
            completion_rate=0.5,
            drop_off_rate=0.5  # 50% drop-off
        )

        # Chapter 4: Recovery
        data[4] = ReadingBehaviorData(
            chapter_number=4,
            total_readers=45,
            completed_readers=43,
            dropped_readers=2,
            completion_rate=0.96,
            drop_off_rate=0.05
        )

        return data

    def test_init(self, analyzer):
        """Test initialization"""
        assert analyzer.quality_metrics is not None

    def test_analyze_churn_points(self, analyzer, sample_chapter_data):
        """Test analyzing churn points"""
        churn_points = analyzer.analyze_churn_points(sample_chapter_data)

        # Should detect Chapter 3 as churn point
        assert len(churn_points) > 0
        assert any(cp.chapter_number == 3 for cp in churn_points)

    def test_churn_point_severity(self, analyzer, sample_chapter_data):
        """Test churn point severity classification"""
        churn_points = analyzer.analyze_churn_points(sample_chapter_data)

        # Chapter 3 should be high or critical severity
        cp_ch3 = next((cp for cp in churn_points if cp.chapter_number == 3), None)

        assert cp_ch3 is not None
        assert cp_ch3.severity in ["high", "critical"]

    def test_analyze_churn_causes_slow_pacing(self, analyzer):
        """Test identifying slow pacing as churn cause"""
        # Create data with strong slow pacing indicators
        data = {
            3: ReadingBehaviorData(
                chapter_number=3,
                total_readers=100,
                completed_readers=50,
                dropped_readers=50,
                completion_rate=0.5,
                drop_off_rate=0.5,
                avg_engagement_score=0.6  # Not too low engagement
            )
        }

        quality_metrics = {
            3: ChapterQualityMetrics(
                chapter_number=3,
                pacing_type="slow",
                plot_advancement=0.1  # Very low advancement
            )
        }

        reason, confidence, factors = analyzer._analyze_churn_causes(
            3, data[3], quality_metrics
        )

        # Should identify slow pacing or plot drag
        assert reason in [ChurnReason.SLOW_PACING, ChurnReason.PLOT_DRAG]
        assert confidence > 0.0

    def test_analyze_churn_causes_info_dump(self, analyzer):
        """Test identifying info dump as churn cause"""
        data = {
            3: ReadingBehaviorData(
                chapter_number=3,
                total_readers=100,
                completed_readers=50,
                dropped_readers=50,
                completion_rate=0.5,
                drop_off_rate=0.5
            )
        }

        quality_metrics = {
            3: ChapterQualityMetrics(
                chapter_number=3,
                length=6000,
                dialogue_ratio=0.1,
                description_ratio=0.9
            )
        }

        reason, confidence, factors = analyzer._analyze_churn_causes(
            3, data[3], quality_metrics
        )

        # Should consider info dump
        assert "info_dump" in factors or reason == ChurnReason.INFO_DUMP

    def test_analyze_churn_causes_churn_spike(self, analyzer):
        """Test identifying churn spike causes"""
        data = {
            3: ReadingBehaviorData(
                chapter_number=3,
                total_readers=100,
                completed_readers=40,
                dropped_readers=60,
                completion_rate=0.4,
                drop_off_rate=0.6,
                churn_spike=True
            )
        }

        reason, confidence, factors = analyzer._analyze_churn_causes(
            3, data[3], {}
        )

        # Should identify abrupt transition
        assert ChurnReason.ABRUPT_TRANSITION in [
            reason
        ] or "churn_spike" in factors

    def test_generate_improvement_suggestions(self, analyzer):
        """Test generating improvement suggestions"""
        suggestions = analyzer._generate_improvement_suggestions(
            3, ChurnReason.SLOW_PACING, {"slow_pacing": 0.8}
        )

        assert len(suggestions) > 0
        assert any("节奏" in s for s in suggestions)


class TestEngagementPredictor:
    """Test EngagementPredictor"""

    @pytest.fixture
    def predictor(self):
        return EngagementPredictor()

    @pytest.fixture
    def sample_historical_data(self):
        """Create sample historical data"""
        data = {
            1: ReadingBehaviorData(
                chapter_number=1,
                total_readers=100,
                completed_readers=90,
                completion_rate=0.9
            ),
            2: ReadingBehaviorData(
                chapter_number=2,
                total_readers=90,
                completed_readers=80,
                completion_rate=0.89
            ),
            3: ReadingBehaviorData(
                chapter_number=3,
                total_readers=80,
                completed_readers=70,
                completion_rate=0.875
            )
        }
        return data

    def test_init(self, predictor):
        """Test initialization"""
        assert predictor.historical_accuracy is not None

    def test_predict_engagement_high(self, predictor, sample_historical_data):
        """Test predicting high engagement"""
        prediction = predictor.predict_engagement(
            target_chapter=4,
            historical_data=sample_historical_data
        )

        assert prediction.chapter_number == 4
        assert prediction.predicted_engagement in [EngagementLevel.HIGH, EngagementLevel.VERY_HIGH]
        assert prediction.churn_risk < 0.3

    def test_predict_engagement_low(self, predictor):
        """Test predicting low engagement"""
        # Create declining data
        declining_data = {
            1: ReadingBehaviorData(1, completed_readers=90, completion_rate=0.9),
            2: ReadingBehaviorData(2, completed_readers=60, completion_rate=0.6),
            3: ReadingBehaviorData(3, completed_readers=40, completion_rate=0.5),
        }

        prediction = predictor.predict_engagement(
            target_chapter=4,
            historical_data=declining_data
        )

        assert prediction.predicted_engagement in [EngagementLevel.LOW, EngagementLevel.VERY_LOW]
        assert prediction.churn_risk > 0.5

    def test_predict_engagement_no_data(self, predictor):
        """Test prediction with no historical data"""
        prediction = predictor.predict_engagement(
            target_chapter=1,
            historical_data={}
        )

        # Should return moderate with low confidence
        assert prediction.predicted_engagement == EngagementLevel.MODERATE
        assert prediction.confidence == 0.0

    def test_confidence_calculation(self, predictor, sample_historical_data):
        """Test confidence calculation"""
        # Stable data
        prediction = predictor.predict_engagement(
            target_chapter=4,
            historical_data=sample_historical_data
        )

        # Should have reasonable confidence
        assert prediction.confidence >= 0.0

    def test_preventive_actions_high_risk(self, predictor):
        """Test preventive actions for high risk"""
        declining_data = {
            1: ReadingBehaviorData(1, completed_readers=60, completion_rate=0.6),
            2: ReadingBehaviorData(2, completed_readers=50, completion_rate=0.5),
        }

        prediction = predictor.predict_engagement(
            target_chapter=3,
            historical_data=declining_data
        )

        # Should suggest preventive actions
        if prediction.churn_risk > 0.5:
            assert len(prediction.preventive_actions) > 0


class TestChurnAnalysisSystem:
    """Test ChurnAnalysisSystem"""

    @pytest.fixture
    def system(self):
        return ChurnAnalysisSystem()

    @pytest.fixture
    def sample_reading_data(self):
        """Create sample reading data"""
        return {
            1: {
                "total_readers": 100,
                "completed_readers": 90,
                "dropped_readers": 10,
                "avg_reading_time": 250.0,
                "completion_rate": 0.9
            },
            2: {
                "total_readers": 90,
                "completed_readers": 80,
                "dropped_readers": 10,
                "avg_reading_time": 240.0,
                "completion_rate": 0.89
            },
            3: {
                "total_readers": 80,
                "completed_readers": 40,
                "dropped_readers": 40,
                "avg_reading_time": 180.0,
                "completion_rate": 0.5
            },
            4: {
                "total_readers": 40,
                "completed_readers": 38,
                "dropped_readers": 2,
                "avg_reading_time": 245.0,
                "completion_rate": 0.95
            }
        }

    def test_init(self, system):
        """Test initialization"""
        assert system.collector is not None
        assert system.analyzer is not None
        assert system.predictor is not None

    def test_analyze_novel(self, system, sample_reading_data):
        """Test comprehensive novel analysis"""
        report = system.analyze_novel(sample_reading_data)

        assert isinstance(report, ChurnAnalysisReport)
        assert report.total_chapters == 4
        assert report.total_readers == 100

    def test_analyze_novel_detects_churn_points(self, system, sample_reading_data):
        """Test that analysis detects churn points"""
        report = system.analyze_novel(sample_reading_data)

        # Should detect Chapter 3 as churn point
        assert len(report.churn_points) > 0
        assert any(cp.chapter_number == 3 for cp in report.churn_points)

    def test_analyze_novel_generates_predictions(self, system, sample_reading_data):
        """Test that analysis generates predictions"""
        report = system.analyze_novel(sample_reading_data)

        # Should generate predictions for future chapters
        assert len(report.predictions) > 0

    def test_get_chapter_insights(self, system, sample_reading_data):
        """Test getting chapter insights"""
        system.analyze_novel(sample_reading_data)

        insights = system.get_chapter_insights(3)

        assert insights is not None
        assert insights["chapter_number"] == 3
        assert "completion_rate" in insights

    def test_get_chapter_insights_nonexistent(self, system):
        """Test getting insights for non-existent chapter"""
        insights = system.get_chapter_insights(999)

        assert insights is None

    def test_generate_priority_improvements(self, system):
        """Test generating priority improvements"""
        # Create churn points
        system.analyzer.quality_metrics = {}

        report = system.analyze_novel({
            1: {"total_readers": 100, "completed_readers": 90, "dropped_readers": 10, "completion_rate": 0.9},
            2: {"total_readers": 90, "completed_readers": 70, "dropped_readers": 20, "completion_rate": 0.78},
            3: {"total_readers": 70, "completed_readers": 30, "dropped_readers": 40, "completion_rate": 0.43},
        })

        improvements = report.priority_improvements

        assert len(improvements) > 0
        assert "Priority" in improvements[0]

    def test_determine_engagement_level(self, system):
        """Test engagement level determination"""
        # Very high engagement
        data_high = ReadingBehaviorData(
            chapter_number=1,
            completion_rate=0.95
        )

        level = system._determine_engagement_level(data_high)

        assert level in [EngagementLevel.VERY_HIGH, EngagementLevel.HIGH]

        # Low engagement
        data_low = ReadingBehaviorData(
            chapter_number=1,
            completion_rate=0.4
        )

        level_low = system._determine_engagement_level(data_low)

        assert level_low in [EngagementLevel.LOW, EngagementLevel.VERY_LOW]


class TestIntegration:
    """Integration tests for churn analysis system"""

    def test_complete_churn_analysis_workflow(self):
        """Test complete churn analysis workflow"""
        system = ChurnAnalysisSystem()

        reading_data = {
            1: {"total_readers": 100, "completed_readers": 95, "dropped_readers": 5, "completion_rate": 0.95},
            2: {"total_readers": 95, "completed_readers": 85, "dropped_readers": 10, "completion_rate": 0.89},
            3: {"total_readers": 85, "completed_readers": 50, "dropped_readers": 35, "completion_rate": 0.59},
            4: {"total_readers": 50, "completed_readers": 45, "dropped_readers": 5, "completion_rate": 0.9},
            5: {"total_readers": 45, "completed_readers": 40, "dropped_readers": 5, "completion_rate": 0.89},
        }

        quality_metrics = {
            3: ChapterQualityMetrics(
                chapter_number=3,
                pacing_type="slow",
                plot_advancement=0.2
            )
        }

        report = system.analyze_novel(reading_data, quality_metrics)

        # Verify analysis
        assert report.total_chapters == 5
        assert len(report.churn_points) > 0
        assert len(report.predictions) > 0

    def test_multi_churn_point_detection(self):
        """Test detecting multiple churn points"""
        system = ChurnAnalysisSystem()

        reading_data = {
            1: {"total_readers": 100, "completed_readers": 90, "dropped_readers": 10, "completion_rate": 0.9},
            2: {"total_readers": 90, "completed_readers": 45, "dropped_readers": 45, "completion_rate": 0.5},
            3: {"total_readers": 45, "completed_readers": 30, "dropped_readers": 15, "completion_rate": 0.67},
            4: {"total_readers": 30, "completed_readers": 15, "dropped_readers": 15, "completion_rate": 0.5},
            5: {"total_readers": 15, "completed_readers": 10, "dropped_readers": 5, "completion_rate": 0.67},
        }

        report = system.analyze_novel(reading_data)

        # Should detect multiple churn points
        critical_points = [cp for cp in report.churn_points if cp.severity in ["critical", "high"]]
        assert len(critical_points) >= 1

    def test_churn_reason_variety(self):
        """Test different churn reasons are identified"""
        system = ChurnAnalysisSystem()

        reading_data = {
            1: {"total_readers": 100, "completed_readers": 60, "dropped_readers": 40, "completion_rate": 0.6},
        }

        # Slow pacing
        quality_slow = {
            1: ChapterQualityMetrics(chapter_number=1, pacing_type="slow", plot_advancement=0.3)
        }

        report_slow = system.analyze_novel(reading_data, quality_slow)

        # Should identify a reason
        if report_slow.churn_points:
            assert report_slow.churn_points[0].primary_reason != ChurnReason.UNKNOWN

    def test_engagement_prediction_accuracy(self):
        """Test engagement prediction with good data"""
        system = ChurnAnalysisSystem()

        # Consistent high engagement
        reading_data = {
            i: {"total_readers": 100, "completed_readers": 95, "completion_rate": 0.95}
            for i in range(1, 6)
        }

        report = system.analyze_novel(reading_data)

        # Next chapter prediction should be optimistic
        next_prediction = next((p for p in report.predictions if p.chapter_number == 6), None)

        assert next_prediction is not None
        assert next_prediction.predicted_engagement in [EngagementLevel.HIGH, EngagementLevel.VERY_HIGH]
        assert next_prediction.churn_risk < 0.3

    def test_recommendations_actionability(self):
        """Test that recommendations are actionable"""
        system = ChurnAnalysisSystem()

        reading_data = {
            1: {"total_readers": 100, "completed_readers": 95, "dropped_readers": 5, "completion_rate": 0.95},
            2: {"total_readers": 95, "completed_readers": 50, "dropped_readers": 45, "completion_rate": 0.53},
            3: {"total_readers": 50, "completed_readers": 45, "dropped_readers": 5, "completion_rate": 0.9},
        }

        quality_metrics = {
            2: ChapterQualityMetrics(chapter_number=2, pacing_type="slow", plot_advancement=0.2)
        }

        report = system.analyze_novel(reading_data, quality_metrics)

        # Should have recommendations
        assert len(report.priority_improvements) > 0

        # Recommendations should be actionable
        improvements_text = " ".join(report.priority_improvements)
        assert "建议" in improvements_text or "Suggested" in improvements_text or "Reason:" in improvements_text

    def test_cumulative_impact_tracking(self):
        """Test tracking cumulative impact of churn"""
        system = ChurnAnalysisSystem()

        reading_data = {
            1: {"total_readers": 100, "completed_readers": 90, "dropped_readers": 10, "completion_rate": 0.9},
            2: {"total_readers": 90, "completed_readers": 70, "dropped_readers": 20, "completion_rate": 0.78},
            3: {"total_readers": 70, "completed_readers": 50, "dropped_readers": 20, "completion_rate": 0.71},
        }

        report = system.analyze_novel(reading_data)

        # Check cumulative impact
        for cp in report.churn_points:
            assert cp.cumulative_lost >= cp.readers_lost
            if cp.chapter_number > 1:
                # Cumulative should be >= current
                assert cp.cumulative_lost >= 10  # At least some previous churn

    def test_overall_churn_rate_calculation(self):
        """Test overall churn rate calculation"""
        system = ChurnAnalysisSystem()

        reading_data = {
            1: {"total_readers": 100, "completed_readers": 80, "dropped_readers": 20, "completion_rate": 0.8},
            2: {"total_readers": 80, "completed_readers": 60, "dropped_readers": 20, "completion_rate": 0.75},
        }

        report = system.analyze_novel(reading_data)

        # Should calculate overall churn rate
        assert report.overall_churn_rate >= 0.0
        assert report.overall_churn_rate <= 1.0

    def test_risk_level_assessment(self):
        """Test risk level assessment"""
        system = ChurnAnalysisSystem()

        # High completion (low risk)
        good_data = {
            i: {"total_readers": 100, "completed_readers": 95, "completion_rate": 0.95}
            for i in range(1, 4)
        }

        report_good = system.analyze_novel(good_data)

        next_pred_good = next((p for p in report_good.predictions), None)
        if next_pred_good:
            assert next_pred_good.risk_level in ["low", "medium"]

        # Low completion (high risk)
        bad_data = {
            i: {"total_readers": 100, "completed_readers": 40, "completion_rate": 0.4}
            for i in range(1, 4)
        }

        report_bad = system.analyze_novel(bad_data)

        next_pred_bad = next((p for p in report_bad.predictions), None)
        if next_pred_bad:
            assert next_pred_bad.risk_level in ["high", "critical"]


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
