"""
Tests for Multi-Dimensional Quality Scoring System

Round 202: 多维度质量评分系统
"""

import pytest
from app.services.multidimensional_quality_scorer import (
    MultiDimensionalScorer,
    ScoreDimension,
    QualityTier,
    DimensionScore,
    ChapterScore,
    OverallQualityReport
)


class TestEnums:
    """Test enums"""

    def test_score_dimension(self):
        """Test ScoreDimension enum"""
        assert ScoreDimension.CHURN_RETENTION == "churn_retention"
        assert ScoreDimension.CHARACTER_CONSISTENCY == "character_consistency"
        assert ScoreDimension.EMOTIONAL_ARC == "emotional_arc"

    def test_quality_tier(self):
        """Test QualityTier enum"""
        assert QualityTier.EXCEPTIONAL == "exceptional"
        assert QualityTier.EXCELLENT == "excellent"
        assert QualityTier.GOOD == "good"


class TestDataclasses:
    """Test dataclasses"""

    def test_dimension_score(self):
        """Test DimensionScore dataclass"""
        score = DimensionScore(
            dimension=ScoreDimension.CHURN_RETENTION,
            score=85.0,
            weight=0.2
        )

        assert score.dimension == ScoreDimension.CHURN_RETENTION
        assert score.score == 85.0
        assert score.weight == 0.2

    def test_chapter_score(self):
        """Test ChapterScore dataclass"""
        score = ChapterScore(
            chapter_number=1,
            overall_score=75.0,
            tier=QualityTier.GOOD
        )

        assert score.chapter_number == 1
        assert score.overall_score == 75.0

    def test_overall_quality_report(self):
        """Test OverallQualityReport dataclass"""
        report = OverallQualityReport(
            total_chapters=10,
            overall_score=80.0
        )

        assert report.total_chapters == 10
        assert report.overall_score == 80.0


class TestMultiDimensionalScorer:
    """Test MultiDimensionalScorer"""

    @pytest.fixture
    def scorer(self):
        return MultiDimensionalScorer()

    def test_init(self, scorer):
        """Test initialization"""
        assert scorer.dimension_weights is not None
        assert scorer.score_adapters is not None

    def test_dimension_weights_configured(self, scorer):
        """Test dimension weights are configured"""
        # All dimensions should have weights
        for dimension in ScoreDimension:
            assert dimension in scorer.dimension_weights
            assert 0.0 <= scorer.dimension_weights[dimension] <= 1.0

    def test_weights_sum_to_one(self, scorer):
        """Test weights sum to approximately 1.0"""
        total_weight = sum(scorer.dimension_weights.values())
        # Allow small floating point error
        assert abs(total_weight - 1.0) < 0.01

    def test_extract_chapter_count_from_churn(self, scorer):
        """Test extracting chapter count from churn analysis"""
        # Mock churn analysis result
        analysis_results = {
            "churn_analysis": type('Report', (), {'total_chapters': 10})()
        }

        count = scorer._extract_chapter_count(analysis_results)
        assert count == 10

    def test_extract_chapter_count_from_scene(self, scorer):
        """Test extracting chapter count from scene continuity"""
        analysis_results = {
            "scene_continuity": type('Report', (), {'total_chapters': 5})()
        }

        count = scorer._extract_chapter_count(analysis_results)
        assert count == 5

    def test_extract_chapter_count_from_prose(self, scorer):
        """Test extracting chapter count from prose quality"""
        analysis_results = {
            "prose_quality": {1: None, 2: None, 3: None}
        }

        count = scorer._extract_chapter_count(analysis_results)
        assert count == 3

    def test_extract_chapter_count_no_data(self, scorer):
        """Test extracting chapter count with no data"""
        count = scorer._extract_chapter_count({})
        assert count == 0

    def test_determine_tier_exceptional(self, scorer):
        """Test exceptional tier"""
        tier = scorer._determine_tier(97.0)
        assert tier == QualityTier.EXCEPTIONAL

    def test_determine_tier_excellent(self, scorer):
        """Test excellent tier"""
        tier = scorer._determine_tier(88.0)
        assert tier == QualityTier.EXCELLENT

    def test_determine_tier_good(self, scorer):
        """Test good tier"""
        tier = scorer._determine_tier(78.0)
        assert tier == QualityTier.GOOD

    def test_determine_tier_satisfactory(self, scorer):
        """Test satisfactory tier"""
        tier = scorer._determine_tier(68.0)
        assert tier == QualityTier.SATISFACTORY

    def test_determine_tier_needs_work(self, scorer):
        """Test needs work tier"""
        tier = scorer._determine_tier(55.0)
        assert tier == QualityTier.NEEDS_WORK

    def test_determine_tier_poor(self, scorer):
        """Test poor tier"""
        tier = scorer._determine_tier(30.0)
        assert tier == QualityTier.POOR

    def test_rank_chapters(self, scorer):
        """Test chapter ranking"""
        chapter_scores = {
            1: ChapterScore(1, overall_score=60.0),
            2: ChapterScore(2, overall_score=90.0),
            3: ChapterScore(3, overall_score=75.0),
        }

        best, worst = scorer._rank_chapters(chapter_scores)

        # Best should be chapter 2 (90.0)
        assert 2 in best
        # Worst should be chapter 1 (60.0)
        assert 1 in worst

    def test_analyze_quality_trend_improving(self, scorer):
        """Test improving trend detection"""
        chapter_scores = {
            1: ChapterScore(1, overall_score=60.0),
            2: ChapterScore(2, overall_score=70.0),
            3: ChapterScore(3, overall_score=80.0),
            4: ChapterScore(4, overall_score=85.0),
            5: ChapterScore(5, overall_score=90.0),
        }

        trend, strength = scorer._analyze_quality_trend(chapter_scores)

        assert trend == "improving"
        assert strength > 0.0

    def test_analyze_quality_trend_declining(self, scorer):
        """Test declining trend detection"""
        chapter_scores = {
            1: ChapterScore(1, overall_score=90.0),
            2: ChapterScore(2, overall_score=80.0),
            3: ChapterScore(3, overall_score=70.0),
            4: ChapterScore(4, overall_score=60.0),
        }

        trend, strength = scorer._analyze_quality_trend(chapter_scores)

        assert trend == "declining"
        assert strength > 0.0

    def test_analyze_quality_trend_stable(self, scorer):
        """Test stable trend detection"""
        chapter_scores = {
            1: ChapterScore(1, overall_score=75.0),
            2: ChapterScore(2, overall_score=76.0),
            3: ChapterScore(3, overall_score=75.0),
            4: ChapterScore(4, overall_score=74.0),
        }

        trend, strength = scorer._analyze_quality_trend(chapter_scores)

        assert trend == "stable"

    def test_analyze_quality_trend_variable(self, scorer):
        """Test variable trend detection"""
        chapter_scores = {
            1: ChapterScore(1, overall_score=50.0),
            2: ChapterScore(2, overall_score=90.0),
            3: ChapterScore(3, overall_score=40.0),
            4: ChapterScore(4, overall_score=85.0),
            5: ChapterScore(5, overall_score=45.0),
        }

        trend, strength = scorer._analyze_quality_trend(chapter_scores)

        assert trend == "variable"
        assert strength > 0.0

    def test_prioritize_improvements(self, scorer):
        """Test improvement prioritization"""
        dimension_scores = {
            ScoreDimension.CHURN_RETENTION: DimensionScore(
                ScoreDimension.CHURN_RETENTION,
                score=50.0,  # Low score
                weight=0.2   # High weight
            ),
            ScoreDimension.PROSE_QUALITY: DimensionScore(
                ScoreDimension.PROSE_QUALITY,
                score=80.0,  # High score
                weight=0.1
            ),
        }

        priorities = scorer._prioritize_improvements(dimension_scores)

        # Churn retention should be prioritized (low score + high weight)
        assert len(priorities) > 0
        assert priorities[0][0] == ScoreDimension.CHURN_RETENTION

    def test_calculate_improvement_potential(self, scorer):
        """Test improvement potential calculation"""
        dimension_scores = {
            ScoreDimension.CHURN_RETENTION: DimensionScore(
                ScoreDimension.CHURN_RETENTION,
                score=60.0,
                weight=0.2
            ),
            ScoreDimension.PROSE_QUALITY: DimensionScore(
                ScoreDimension.PROSE_QUALITY,
                score=80.0,
                weight=0.1
            ),
        }

        potential = scorer._calculate_improvement_potential(dimension_scores)

        # Should be between 0 and 100
        assert 0.0 <= potential <= 100.0
        # With scores 60 and 80, potential should be positive
        assert potential > 0.0

    def test_calculate_improvement_potential_perfect(self, scorer):
        """Test improvement potential with perfect scores"""
        dimension_scores = {
            ScoreDimension.CHURN_RETENTION: DimensionScore(
                ScoreDimension.CHURN_RETENTION,
                score=100.0,
                weight=0.2
            ),
        }

        potential = scorer._calculate_improvement_potential(dimension_scores)

        # Perfect score = no improvement potential
        assert potential == 0.0


class TestScoreAdapters:
    """Test score adapters for different systems"""

    @pytest.fixture
    def scorer(self):
        return MultiDimensionalScorer()

    def test_adapt_churn_score_with_consistency(self, scorer):
        """Test adapting churn score with consistency_score"""
        mock_report = type('Report', (), {
            'consistency_score': 0.85,
            'total_chapters': 10
        })()

        result = scorer._adapt_churn_score({"churn_analysis": mock_report})

        assert result["score"] == 85.0

    def test_adapt_churn_score_with_churn_rate(self, scorer):
        """Test adapting churn score with churn_rate"""
        mock_report = type('Report', (), {
            'overall_churn_rate': 0.3,
            'total_chapters': 10
        })()

        result = scorer._adapt_churn_score({"churn_analysis": mock_report})

        # 30% churn rate = 70% retention score
        assert result["score"] == 70.0

    def test_adapt_character_score(self, scorer):
        """Test adapting character consistency score"""
        mock_report = type('Report', (), {
            'consistency_score': 0.9,
            'total_inconsistencies': 2
        })()

        result = scorer._adapt_character_score({"character_consistency": mock_report})

        assert result["score"] == 90.0

    def test_adapt_emotion_score(self, scorer):
        """Test adapting emotional arc score"""
        mock_report = type('Report', (), {
            'arc_quality_score': 0.75,
            'arc_type': 'rising'
        })()

        result = scorer._adapt_emotion_score({"emotional_arc": mock_report})

        assert result["score"] == 75.0

    def test_adapt_scene_score(self, scorer):
        """Test adapting scene continuity score"""
        mock_report = type('Report', (), {
            'continuity_score': 0.8,
            'total_issues': 3
        })()

        result = scorer._adapt_scene_score({"scene_continuity": mock_report})

        assert result["score"] == 80.0

    def test_adapt_prose_score_dict(self, scorer):
        """Test adapting prose quality score from dict"""
        mock_reports = {
            1: type('Report', (), {'quality_score': 85.0})(),
            2: type('Report', (), {'quality_score': 75.0})(),
        }

        result = scorer._adapt_prose_score({"prose_quality": mock_reports})

        # Should average to 80.0
        assert result["score"] == 80.0

    def test_adapt_missing_system(self, scorer):
        """Test adapting when system is missing"""
        result = scorer._adapt_churn_score({})

        # Should return default score
        assert result["score"] == 50.0


class TestIntegration:
    """Integration tests for multi-dimensional scoring"""

    def test_score_novel_minimal(self):
        """Test scoring with minimal data"""
        scorer = MultiDimensionalScorer()

        # Only provide prose quality
        analysis_results = {
            "prose_quality": {
                1: type('Report', (), {'quality_score': 75.0})(),
                2: type('Report', (), {'quality_score': 80.0})(),
            }
        }

        report = scorer.score_novel(analysis_results)

        assert isinstance(report, OverallQualityReport)
        assert report.total_chapters == 2

    def test_score_novel_comprehensive(self):
        """Test scoring with comprehensive data"""
        scorer = MultiDimensionalScorer()

        # Mock all systems
        analysis_results = {
            "churn_analysis": type('Report', (), {
                'total_chapters': 3,
                'consistency_score': 0.8,
                'overall_churn_rate': 0.2
            })(),
            "character_consistency": type('Report', (), {
                'consistency_score': 0.85,
                'total_inconsistencies': 1
            })(),
            "emotional_arc": type('Report', (), {
                'arc_quality_score': 0.75,
                'arc_type': 'rising'
            })(),
            "scene_continuity": type('Report', (), {
                'total_chapters': 3,
                'continuity_score': 0.9,
                'total_issues': 1
            })(),
            "prose_quality": {
                1: type('Report', (), {'quality_score': 70.0})(),
                2: type('Report', (), {'quality_score': 80.0})(),
                3: type('Report', (), {'quality_score': 75.0})(),
            }
        }

        report = scorer.score_novel(analysis_results)

        # Verify comprehensive analysis
        assert report.total_chapters == 3
        assert len(report.dimension_scores) > 0
        assert len(report.chapter_scores) == 3
        assert 0.0 <= report.weighted_score <= 100.0

    def test_chapter_scores_comparison(self):
        """Test chapter score comparisons"""
        scorer = MultiDimensionalScorer()

        analysis_results = {
            "prose_quality": {
                1: type('Report', (), {'quality_score': 60.0})(),
                2: type('Report', (), {'quality_score': 80.0})(),
                3: type('Report', (), {'quality_score': 70.0})(),
            }
        }

        report = scorer.score_novel(analysis_results)

        # Chapter 2 should be best
        assert 2 in report.best_chapters
        # Chapter 1 should be worst
        assert 1 in report.worst_chapters

    def test_recommendations_generated(self):
        """Test recommendations are generated"""
        scorer = MultiDimensionalScorer()

        # Low quality data
        analysis_results = {
            "churn_analysis": type('Report', (), {
                'total_chapters': 3,
                'consistency_score': 0.5,
                'overall_churn_rate': 0.5
            })(),
            "prose_quality": {
                1: type('Report', (), {'quality_score': 50.0})(),
            }
        }

        report = scorer.score_novel(analysis_results)

        # Should have recommendations
        assert len(report.top_recommendations) > 0 or len(report.quick_wins) > 0

    def test_quality_trend_detection(self):
        """Test quality trend is detected"""
        scorer = MultiDimensionalScorer()

        # Improving quality
        analysis_results = {
            "prose_quality": {
                1: type('Report', (), {'quality_score': 60.0})(),
                2: type('Report', (), {'quality_score': 70.0})(),
                3: type('Report', (), {'quality_score': 80.0})(),
                4: type('Report', (), {'quality_score': 90.0})(),
            }
        }

        report = scorer.score_novel(analysis_results)

        # Should detect improving trend
        assert report.quality_trend == "improving"

    def test_tier_classification(self):
        """Test quality tier classification"""
        scorer = MultiDimensionalScorer()

        # High quality data across all dimensions
        analysis_results = {
            "churn_analysis": type('Report', (), {
                'total_chapters': 2,
                'consistency_score': 0.95,
                'overall_churn_rate': 0.05
            })(),
            "character_consistency": type('Report', (), {
                'consistency_score': 0.92
            })(),
            "emotional_arc": type('Report', (), {
                'arc_quality_score': 0.88
            })(),
            "scene_continuity": type('Report', (), {
                'continuity_score': 0.90
            })(),
            "prose_quality": {
                1: type('Report', (), {'quality_score': 90.0})(),
                2: type('Report', (), {'quality_score': 85.0})(),
            }
        }

        report = scorer.score_novel(analysis_results)

        # With all high scores, should be at least good or excellent
        assert report.tier in [QualityTier.GOOD, QualityTier.EXCELLENT, QualityTier.EXCEPTIONAL]

    def test_empty_analysis_results(self):
        """Test handling empty analysis results"""
        scorer = MultiDimensionalScorer()

        report = scorer.score_novel({})

        # Should handle gracefully
        assert isinstance(report, OverallQualityReport)
        assert report.total_chapters == 0

    def test_dimension_scores_range(self):
        """Test all dimension scores are in valid range"""
        scorer = MultiDimensionalScorer()

        analysis_results = {
            "churn_analysis": type('Report', (), {'total_chapters': 1, 'consistency_score': 0.7})(),
            "character_consistency": type('Report', (), {'consistency_score': 0.8})(),
            "emotional_arc": type('Report', (), {'arc_quality_score': 0.75})(),
            "scene_continuity": type('Report', (), {'total_chapters': 1, 'continuity_score': 0.85})(),
            "prose_quality": {1: type('Report', (), {'quality_score': 72.0})()},
        }

        report = scorer.score_novel(analysis_results)

        # All dimension scores should be 0-100
        for dim_score in report.dimension_scores.values():
            assert 0.0 <= dim_score.score <= 100.0

    def test_weighted_vs_overall_score(self):
        """Test weighted score differs from simple average"""
        scorer = MultiDimensionalScorer()

        analysis_results = {
            "churn_analysis": type('Report', (), {
                'total_chapters': 1,
                'consistency_score': 0.9
            })(),
            "prose_quality": {1: type('Report', (), {'quality_score': 60.0})()},
        }

        report = scorer.score_novel(analysis_results)

        # Should have both scores
        assert 0.0 <= report.overall_score <= 100.0
        assert 0.0 <= report.weighted_score <= 100.0

    def test_improvement_potential_calculation(self):
        """Test improvement potential is calculated"""
        scorer = MultiDimensionalScorer()

        # Low quality = high improvement potential
        analysis_results = {
            "churn_analysis": type('Report', (), {
                'total_chapters': 1,
                'consistency_score': 0.5
            })(),
            "prose_quality": {1: type('Report', (), {'quality_score': 50.0})()},
        }

        report = scorer.score_novel(analysis_results)

        # Should have significant improvement potential
        assert report.improvement_potential > 20.0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
