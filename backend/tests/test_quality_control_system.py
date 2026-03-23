"""
Tests for Intelligent Quality Control System

Round 182: 智能质量控制系统
"""

import pytest
from app.services.quality_control_system import (
    IntelligentQualityControl,
    QualityDimension,
    ContentSafetyLevel,
    QualityIssue,
    OverallQualityAssessment,
    QualityScore
)


class TestQualityDimension:
    """Test QualityDimension enum"""

    def test_all_dimensions(self):
        """Test all quality dimensions are defined"""
        assert QualityDimension.COHERENCE == "coherence"
        assert QualityDimension.CREATIVITY == "creativity"
        assert QualityDimension.FLUENCY == "fluency"
        assert QualityDimension.VOCABULARY == "vocabulary"
        assert QualityDimension.ENGAGEMENT == "engagement"


class TestContentSafetyLevel:
    """Test ContentSafetyLevel enum"""

    def test_all_levels(self):
        """Test all safety levels"""
        assert ContentSafetyLevel.SAFE == "safe"
        assert ContentSafetyLevel.LOW_RISK == "low_risk"
        assert ContentSafetyLevel.MEDIUM_RISK == "medium_risk"
        assert ContentSafetyLevel.HIGH_RISK == "high_risk"
        assert ContentSafetyLevel.VIOLATING == "violating"


class TestQualityIssue:
    """Test QualityIssue enum"""

    def test_all_issue_types(self):
        """Test all issue types are defined"""
        assert QualityIssue.REPETITIVE == "repetitive"
        assert QualityIssue.INCOHERENT == "incoherent"
        assert QualityIssue.POOR_LANGUAGE == "poor_language"
        assert QualityIssue.PLOT_HOLE == "plot_hole"


class TestIntelligentQualityControl:
    """Test IntelligentQualityControl"""

    @pytest.fixture
    def qc(self):
        return IntelligentQualityControl()

    def test_init(self, qc):
        """Test initialization"""
        assert qc.sensitive_patterns is not None
        assert qc.quality_thresholds is not None
        assert qc.quality_thresholds["overall"] == 0.6

    def test_assess_high_quality_content(self, qc):
        """Test assessing high quality content"""
        content = """
        张三在这个神秘的世界中开始了他的冒险之旅。他遇到了很多挑战，
        但凭借着智慧和勇气，他成功地克服了一个又一个困难。在这个过程中，
        他结识了许多志同道合的伙伴，他们一起成长，一起战斗。
        突然间，一道光芒闪过，奇迹发生了！
        """

        assessment = qc.assess_content_quality(content)

        assert assessment.overall_score > 0.5
        assert assessment.safety_level == ContentSafetyLevel.SAFE
        assert assessment.should_regenerate is False

    def test_assess_low_quality_content(self, qc):
        """Test assessing low quality content"""
        # Repetitive content
        content = "张三 张三 张三 张三 张三 张三 张三"

        assessment = qc.assess_content_quality(content)

        assert assessment.overall_score < 0.5
        assert QualityIssue.REPETITIVE in assessment.issues
        assert assessment.should_regenerate is True

    def test_assess_unsafe_content(self, qc):
        """Test assessing unsafe content"""
        content = "这是一个包含暴力和血腥内容的故事"

        assessment = qc.assess_content_quality(content)

        assert assessment.safety_level != ContentSafetyLevel.SAFE

    def test_assess_with_genre(self, qc):
        """Test assessment with genre context"""
        content = "张三开始了修真之路"

        assessment = qc.assess_content_quality(
            content,
            genre="xianxia"
        )

        assert assessment is not None

    def test_batch_assess(self, qc):
        """Test batch assessment"""
        contents = [
            "内容1：张三开始了冒险",
            "内容2：李四继续探索",
            "内容3：王五获得了宝藏"
        ]

        assessments = qc.batch_assess_content(contents)

        assert len(assessments) == 3

    def test_get_quality_summary(self, qc):
        """Test getting quality summary"""
        contents = [
            "高质量内容" * 100,
            "低质量内容" * 10,
            "中等质量内容" * 50
        ]

        assessments = qc.batch_assess_content(contents)
        summary = qc.get_quality_summary(assessments)

        assert "average_score" in summary
        assert "total_assessed" in summary
        assert summary["total_assessed"] == 3

    def test_set_quality_threshold(self, qc):
        """Test setting quality threshold"""
        success = qc.set_quality_threshold("overall", 0.7)

        assert success is True
        assert qc.quality_thresholds["overall"] == 0.7

    def test_set_invalid_threshold(self, qc):
        """Test setting invalid threshold"""
        success = qc.set_quality_threshold("invalid", 0.5)

        assert success is False

    def test_dimension_scores(self, qc):
        """Test dimension scores are calculated"""
        content = "张三在这里遇到了困难。经过思考，他找到了解决办法。"

        assessment = qc.assess_content_quality(content)

        assert QualityDimension.COHERENCE in assessment.dimension_scores
        assert QualityDimension.FLUENCY in assessment.dimension_scores

    def test_improvement_suggestions(self, qc):
        """Test improvement suggestions are generated"""
        content = "张三 张三 张三"  # Repetitive

        assessment = qc.assess_content_quality(content)

        assert len(assessment.improvement_suggestions) > 0

    def test_strengths_identification(self, qc):
        """Test strengths are identified"""
        content = "这是一段非常流畅、有创意、逻辑清晰且吸引人的内容。"

        assessment = qc.assess_content_quality(content)

        assert len(assessment.strengths) > 0

    def test_should_regenerate_logic(self, qc):
        """Test regeneration decision logic"""
        # Test various quality levels
        low_quality = "张三 张三 张三"  # Repetitive, low quality
        assessment_low = qc.assess_content_quality(low_quality)
        assert assessment_low.should_regenerate is True

        high_quality = "这是高质量内容，逻辑清晰，语言流畅。"
        assessment_high = qc.assess_content_quality(high_quality)
        assert assessment_high.should_regenerate is False


class TestIntegration:
    """Integration tests for quality control"""

    def test_complete_quality_workflow(self):
        """Test complete quality control workflow"""
        qc = IntelligentQualityControl()

        # Generate content
        content = "张三开始了他的修真之路。虽然遇到了很多困难，但他凭借着坚韧不拔的意志，一步步提升实力。"

        # Assess quality
        assessment = qc.assess_content_quality(content)

        # Check if meets threshold
        if assessment.should_regenerate:
            # Would regenerate
            pass
        else:
            # Accept content
            assert assessment.overall_score >= qc.quality_thresholds["overall"]

    def test_multiple_chapters_quality_control(self):
        """Test quality control across multiple chapters"""
        qc = IntelligentQualityControl()

        chapters = [
            f"第{i}章内容" for i in range(1, 6)
        ]

        assessments = qc.batch_assess_content(chapters)

        # Get summary
        summary = qc.get_quality_summary(assessments)

        assert summary["total_assessed"] == 5
        assert "average_score" in summary

    def test_quality_based_filtering(self):
        """Test filtering based on quality"""
        qc = IntelligentQualityControl()

        contents = {
            "high": "张三开始了冒险，遇到了困难，经过思考找到了解决办法。因此他成功了！",
            "low": "张三 张三 张三",
            "medium": "这是一个故事，讲述了一个人的经历"
        }

        assessments = {}
        for key, content in contents.items():
            assessments[key] = qc.assess_content_quality(content)

        # Filter by quality (use should_regenerate flag instead of raw score)
        high_quality = {k: v for k, v in assessments.items() if not v.should_regenerate}

        assert "high" in high_quality
        assert "low" not in high_quality


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
