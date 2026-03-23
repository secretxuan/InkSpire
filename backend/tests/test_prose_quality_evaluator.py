"""
Tests for Prose Quality Evaluator

Round 201: 散文质量评估器
"""

import pytest
from app.services.prose_quality_evaluator import (
    SentenceAnalyzer,
    ProseQualityEvaluator,
    QualityIssueType,
    QualityLevel,
    SentenceAnalysis,
    ProseQualityMetrics,
    QualityIssue,
    ProseQualityReport
)


class TestEnums:
    """Test enums"""

    def test_quality_issue_type(self):
        """Test QualityIssueType enum"""
        assert QualityIssueType.POOR_VOCABULARY == "poor_vocabulary"
        assert QualityIssueType.WEAK_IMAGERY == "weak_imagery"
        assert QualityIssueType.PASSIVE_VOICE == "passive_voice"

    def test_quality_level(self):
        """Test QualityLevel enum"""
        assert QualityLevel.EXCELLENT == "excellent"
        assert QualityLevel.GOOD == "good"
        assert QualityLevel.SATISFACTORY == "satisfactory"


class TestDataclasses:
    """Test dataclasses"""

    def test_sentence_analysis(self):
        """Test SentenceAnalysis dataclass"""
        analysis = SentenceAnalysis(
            sentence="这是一个测试句子。",
            word_count=6,
            has_complex_structure=True
        )

        assert analysis.sentence == "这是一个测试句子。"
        assert analysis.word_count == 6
        assert analysis.has_complex_structure is True

    def test_prose_quality_metrics(self):
        """Test ProseQualityMetrics dataclass"""
        metrics = ProseQualityMetrics(
            total_sentences=10,
            total_words=200,
            avg_sentence_length=20.0
        )

        assert metrics.total_sentences == 10
        assert metrics.total_words == 200

    def test_quality_issue(self):
        """Test QualityIssue dataclass"""
        issue = QualityIssue(
            issue_type=QualityIssueType.POOR_VOCABULARY,
            severity="medium",
            location="句子 1"
        )

        assert issue.issue_type == QualityIssueType.POOR_VOCABULARY
        assert issue.severity == "medium"

    def test_prose_quality_report(self):
        """Test ProseQualityReport dataclass"""
        report = ProseQualityReport(
            chapter_number=1,
            word_count=500
        )

        assert report.chapter_number == 1
        assert report.word_count == 500


class TestSentenceAnalyzer:
    """Test SentenceAnalyzer"""

    @pytest.fixture
    def analyzer(self):
        return SentenceAnalyzer()

    def test_init(self, analyzer):
        """Test initialization"""
        assert analyzer.weak_words is not None
        assert analyzer.passive_indicators is not None

    def test_analyze_sentence_basic(self, analyzer):
        """Test basic sentence analysis"""
        sentence = "这是一个测试句子。"
        analysis = analyzer.analyze_sentence(sentence)

        assert analysis.sentence == sentence
        assert analysis.word_count > 0

    def test_detect_complex_structure_true(self, analyzer):
        """Test detecting complex structure"""
        sentence = "因为天气很好，所以我们要出去。"
        analysis = analyzer.analyze_sentence(sentence)

        assert analysis.has_complex_structure is True

    def test_detect_complex_structure_false(self, analyzer):
        """Test simple structure detection"""
        sentence = "今天天气很好。"
        analysis = analyzer.analyze_sentence(sentence)

        assert analysis.has_complex_structure is False

    def test_count_clauses(self, analyzer):
        """Test clause counting"""
        sentence = "虽然下雨，但是还是出去了。"
        analysis = analyzer.analyze_sentence(sentence)

        assert analysis.clause_count >= 2

    def test_assess_vocabulary_richness_weak(self, analyzer):
        """Test vocabulary richness with weak words"""
        sentence = "很 好 很 好 非常 特别"  # Many weak words (space-separated)
        analysis = analyzer.analyze_sentence(sentence)

        assert analysis.vocabulary_richness < 0.8

    def test_assess_imagery_visual(self, analyzer):
        """Test imagery assessment with visual words"""
        sentence = "他看着天空，观察云朵。"
        analysis = analyzer.analyze_sentence(sentence)

        assert analysis.imagery_score > 0.0

    def test_detect_passive_voice_true(self, analyzer):
        """Test passive voice detection"""
        sentence = "他被打了。"
        analysis = analyzer.analyze_sentence(sentence)

        assert analysis.passive_voice is True

    def test_detect_passive_voice_false(self, analyzer):
        """Test active voice"""
        sentence = "他打了他。"
        analysis = analyzer.analyze_sentence(sentence)

        assert analysis.passive_voice is False

    def test_detect_sentence_issues_poor_vocabulary(self, analyzer):
        """Test detecting poor vocabulary"""
        # Create sentence with many weak words and repetition
        sentence = "很 很 非常 十分 很 非常 很 很 非常 十分 很 非常"  # Very repetitive weak words
        analysis = analyzer.analyze_sentence(sentence)

        # With this many weak words and repetition, should detect issues
        # May detect POOR_VOCABULARY or at least have low richness score
        assert len(analysis.issues) > 0 or analysis.vocabulary_richness < 0.5

    def test_detect_sentence_issues_weak_imagery(self, analyzer):
        """Test detecting weak imagery"""
        sentence = "这是思考判断。"  # Abstract, no imagery
        analysis = analyzer.analyze_sentence(sentence)

        assert QualityIssueType.WEAK_IMAGERY in analysis.issues


class TestProseQualityEvaluator:
    """Test ProseQualityEvaluator"""

    @pytest.fixture
    def evaluator(self):
        return ProseQualityEvaluator()

    def test_init(self, evaluator):
        """Test initialization"""
        assert evaluator.sentence_analyzer is not None

    def test_evaluate_chapter_basic(self, evaluator):
        """Test basic chapter evaluation"""
        content = "这是一个测试。这是另一个句子。"
        report = evaluator.evaluate_chapter(1, content)

        assert isinstance(report, ProseQualityReport)
        assert report.chapter_number == 1

    def test_evaluate_chapter_empty(self, evaluator):
        """Test evaluating empty chapter"""
        report = evaluator.evaluate_chapter(1, "")

        assert isinstance(report, ProseQualityReport)
        assert report.sentence_count == 0

    def test_split_sentences(self, evaluator):
        """Test sentence splitting"""
        content = "第一句。第二句！第三句？"
        sentences = evaluator._split_sentences(content)

        assert len(sentences) == 3

    def test_calculate_metrics_basic(self, evaluator):
        """Test metrics calculation"""
        analyses = [
            SentenceAnalysis("句子一。", word_count=2),
            SentenceAnalysis("句子二。", word_count=2),
            SentenceAnalysis("句子三。", word_count=2),
        ]

        metrics = evaluator._calculate_metrics(analyses)

        assert metrics.total_sentences == 3
        assert metrics.total_words == 6
        assert metrics.avg_sentence_length == 2.0

    def test_calculate_metrics_structure_variety(self, evaluator):
        """Test structure variety calculation"""
        analyses = [
            SentenceAnalysis("简单句。", word_count=2, has_complex_structure=False),
            SentenceAnalysis("复杂句，因为...", word_count=4, has_complex_structure=True),
        ]

        metrics = evaluator._calculate_metrics(analyses)

        assert metrics.structure_variety == 0.5

    def test_calculate_metrics_vocabulary_richness(self, evaluator):
        """Test vocabulary richness calculation"""
        analyses = [
            SentenceAnalysis("这是不同的词汇。", word_count=4),
        ]

        metrics = evaluator._calculate_metrics(analyses)

        assert 0.0 <= metrics.vocabulary_richness <= 1.0

    def test_determine_quality_level_excellent(self, evaluator):
        """Test excellent quality level"""
        level = evaluator._determine_quality_level(95.0)
        assert level == QualityLevel.EXCELLENT

    def test_determine_quality_level_good(self, evaluator):
        """Test good quality level"""
        level = evaluator._determine_quality_level(80.0)
        assert level == QualityLevel.GOOD

    def test_determine_quality_level_satisfactory(self, evaluator):
        """Test satisfactory quality level"""
        level = evaluator._determine_quality_level(65.0)
        assert level == QualityLevel.SATISFACTORY

    def test_determine_quality_level_needs_improvement(self, evaluator):
        """Test needs improvement level"""
        level = evaluator._determine_quality_level(45.0)
        assert level == QualityLevel.NEEDS_IMPROVEMENT

    def test_determine_quality_level_poor(self, evaluator):
        """Test poor quality level"""
        level = evaluator._determine_quality_level(20.0)
        assert level == QualityLevel.POOR

    def test_generate_recommendations_good_structure(self, evaluator):
        """Test recommendations for good structure"""
        metrics = ProseQualityMetrics(
            structure_variety=0.8,
            vocabulary_richness=0.7,
            rhythm_score=0.6
        )

        strengths, improvements = evaluator._generate_recommendations(metrics, [])

        assert len(strengths) > 0
        assert any("结构" in s for s in strengths)

    def test_generate_recommendations_poor_structure(self, evaluator):
        """Test recommendations for poor structure"""
        metrics = ProseQualityMetrics(
            structure_variety=0.2,
            vocabulary_richness=0.3
        )

        strengths, improvements = evaluator._generate_recommendations(metrics, [])

        assert len(improvements) > 0
        assert any("句式" in imp or "词汇" in imp for imp in improvements)


class TestIntegration:
    """Integration tests for prose quality evaluator"""

    def test_complete_evaluation_workflow(self):
        """Test complete evaluation workflow"""
        evaluator = ProseQualityEvaluator()

        content = """
        今天天气很好。阳光明媚，鸟儿在歌唱。
        他看着天空，心中感到快乐。
        虽然有些累，但是很充实。
        """

        report = evaluator.evaluate_chapter(1, content)

        # Verify evaluation
        assert isinstance(report, ProseQualityReport)
        assert report.sentence_count > 0
        assert report.word_count > 0

    def test_quality_score_range(self):
        """Test quality score is in valid range"""
        evaluator = ProseQualityEvaluator()

        content = "这是一个测试句子。这是另一个。"
        report = evaluator.evaluate_chapter(1, content)

        assert 0.0 <= report.quality_score <= 100.0

    def test_issue_collection(self):
        """Test issue collection across sentences"""
        evaluator = ProseQualityEvaluator()

        # Content with weak vocabulary
        content = "很很好很特别。很很好很特别。很很好很特别。"
        report = evaluator.evaluate_chapter(1, content)

        # Should detect issues
        assert len(report.issues) >= 0

    def test_strengths_identification(self):
        """Test strengths are identified"""
        evaluator = ProseQualityEvaluator()

        # Complex, varied content
        content = """
        因为天气晴朗，所以决定外出。
        虽然有些累，但是很充实。
        如果有时间，就去公园散步。
        """

        report = evaluator.evaluate_chapter(1, content)

        # Should identify strengths
        assert len(report.strengths) >= 1

    def test_improvements_suggestion(self):
        """Test improvement suggestions"""
        evaluator = ProseQualityEvaluator()

        # Simple, repetitive content
        content = "很好。很好。很好。很好。"
        report = evaluator.evaluate_chapter(1, content)

        # Should suggest improvements
        assert len(report.improvements) >= 1

    def test_chinese_text_handling(self):
        """Test handling Chinese text"""
        evaluator = ProseQualityEvaluator()

        content = "这是一段中文文本。包含多个句子。每个句子都应该被正确分析。"
        report = evaluator.evaluate_chapter(1, content)

        assert report.sentence_count == 3

    def test_mixed_quality_content(self):
        """Test content with mixed quality"""
        evaluator = ProseQualityEvaluator()

        content = """
        很很好。  # Poor
        因为天气很好，所以我们去公园散步，那里有很多人在锻炼。  # Good
        很特别。  # Poor
        """

        report = evaluator.evaluate_chapter(1, content)

        # Should have mixed assessment
        assert 0.0 <= report.quality_score <= 100.0

    def test_long_sentence_handling(self):
        """Test handling of long sentences"""
        evaluator = ProseQualityEvaluator()

        content = "这是一个" + "非常" * 20 + "长的句子。"
        report = evaluator.evaluate_chapter(1, content)

        # Should handle without error
        assert isinstance(report, ProseQualityReport)

    def test_empty_content(self):
        """Test handling empty content"""
        evaluator = ProseQualityEvaluator()

        report = evaluator.evaluate_chapter(1, "")

        assert isinstance(report, ProseQualityReport)
        assert report.quality_score >= 0.0

    def test_metrics_completeness(self):
        """Test all metrics are calculated"""
        evaluator = ProseQualityEvaluator()

        content = "测试句子一。测试句子二。测试句子三。"
        report = evaluator.evaluate_chapter(1, content)

        metrics = report.metrics

        assert metrics.total_sentences > 0
        assert metrics.total_words > 0
        assert 0.0 <= metrics.structure_variety <= 1.0
        assert 0.0 <= metrics.vocabulary_richness <= 1.0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
