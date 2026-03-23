"""Tests for Quality Scorer Service"""

import pytest
from app.services.quality_scorer import (
    QualityScorer,
    QualityMetrics
)


class TestQualityScorer:
    """Test QualityScorer class"""

    def test_init(self):
        """Test initialization"""
        scorer = QualityScorer()
        assert scorer.chinese_stopwords is not None
        assert isinstance(scorer.chinese_stopwords, list)

    def test_score_all_empty_text(self):
        """Test scoring empty text"""
        scorer = QualityScorer()
        scores = scorer.score_all("")

        assert "coherence" in scores
        assert "creativity" in scores
        assert "chinese_fluency" in scores
        assert "vocabulary_richness" in scores
        assert "sentence_variety" in scores
        assert "overall" in scores

    def test_score_all_normal_text(self):
        """Test scoring normal Chinese text"""
        scorer = QualityScorer()
        text = "这是一个测试文本。因此，我们应该认真对待。首先，我们需要分析问题。"
        scores = scorer.score_all(text)

        assert scores["coherence"] >= 0.0
        assert scores["creativity"] >= 0.0
        assert scores["chinese_fluency"] >= 0.0

    def test_score_coherence_empty(self):
        """Test coherence scoring with empty text"""
        scorer = QualityScorer()
        score = scorer.score_coherence("")
        assert score == 0.0

    def test_score_coherence_with_markers(self):
        """Test coherence scoring with coherence markers"""
        scorer = QualityScorer()
        text = "首先，我们需要准备。然后，我们开始执行。最后，我们完成目标。"
        score = scorer.score_coherence(text)

        assert score > 0.5  # Should have high coherence

    def test_score_coherence_without_markers(self):
        """Test coherence scoring without markers"""
        scorer = QualityScorer()
        text = "这是一些文本。另一些文本在这里。还有更多内容。"
        score = scorer.score_coherence(text)

        assert score >= 0.0
        assert score <= 1.0

    def test_score_creativity_empty(self):
        """Test creativity scoring with empty text"""
        scorer = QualityScorer()
        score = scorer.score_creativity("")
        assert score == 0.0

    def test_score_creativity_with_metaphors(self):
        """Test creativity scoring with metaphors"""
        scorer = QualityScorer()
        text = "他的眼睛犹如繁星般闪烁。她的笑容宛如春风拂面。"
        score = scorer.score_creativity(text)

        assert score > 0.5  # Should have higher creativity

    def test_score_creativity_plain_text(self):
        """Test creativity scoring with plain text"""
        scorer = QualityScorer()
        text = "这是普通的文本内容。没有特别的表达方式。"
        score = scorer.score_creativity(text)

        assert score >= 0.0
        assert score <= 1.0

    def test_score_chinese_fluency_empty(self):
        """Test Chinese fluency scoring with empty text"""
        scorer = QualityScorer()
        score = scorer.score_chinese_fluency("")
        assert score == 0.0

    def test_score_chinese_fluency_natural_phrases(self):
        """Test Chinese fluency with natural phrases"""
        scorer = QualityScorer()
        text = "他若有所思地看着远方，心中有所感触。刹那间，他恍然大悟。"
        score = scorer.score_chinese_fluency(text)

        assert score > 0.5  # Should have high fluency

    def test_score_chinese_fluency_mechanical_text(self):
        """Test Chinese fluency with mechanical text"""
        scorer = QualityScorer()
        text = "这是。一个。测试。文本。每个。句子。都很。短。"
        score = scorer.score_chinese_fluency(text)

        assert score >= 0.0
        assert score <= 1.0

    def test_score_vocabulary_richness_empty(self):
        """Test vocabulary richness with empty text"""
        scorer = QualityScorer()
        score = scorer._score_vocabulary_richness("")
        assert score == 0.0

    def test_score_vocabulary_richness_repetitive(self):
        """Test vocabulary richness with repetitive text"""
        scorer = QualityScorer()
        text = "测试 测试 测试 测试 测试"
        score = scorer._score_vocabulary_richness(text)

        assert score < 0.5  # Should have low richness

    def test_score_vocabulary_richness_diverse(self):
        """Test vocabulary richness with diverse vocabulary"""
        scorer = QualityScorer()
        text = "美丽 宏伟 壮丽 绚烂 优秀 卓越 杰出 精彩"
        score = scorer._score_vocabulary_richness(text)

        assert score > 0.8  # Should have high richness

    def test_score_sentence_variety_empty(self):
        """Test sentence variety with empty text"""
        scorer = QualityScorer()
        score = scorer._score_sentence_variety("")
        assert score == 0.5

    def test_score_sentence_variety_uniform(self):
        """Test sentence variety with uniform sentences"""
        scorer = QualityScorer()
        text = "这是句子。这是句子。这是句子。这是句子。"
        score = scorer._score_sentence_variety(text)

        assert score >= 0.0
        assert score <= 1.0

    def test_score_sentence_variety_varied(self):
        """Test sentence variety with varied sentences"""
        scorer = QualityScorer()
        text = "短句。这是一个中等长度的句子，包含了一些内容。最后这是一个非常长的句子，它包含了很多的描述性和详细的信息，用来展示长句的效果。"
        score = scorer._score_sentence_variety(text)

        assert score >= 0.0
        assert score <= 1.0

    def test_load_chinese_stopwords(self):
        """Test loading Chinese stopwords"""
        scorer = QualityScorer()
        stopwords = scorer.chinese_stopwords

        assert "的" in stopwords
        assert "了" in stopwords
        assert "是" in stopwords
        assert len(stopwords) > 0


class TestQualityMetrics:
    """Test QualityMetrics class"""

    def test_calculate_ai_content_ratio_both_empty(self):
        """Test AI content ratio with both empty"""
        ratio = QualityMetrics.calculate_ai_content_ratio("", "")
        assert ratio == 0.0

    def test_calculate_ai_content_ratio_identical(self):
        """Test AI content ratio with identical texts"""
        original = "这是原始文本内容"
        edited = "这是原始文本内容"
        ratio = QualityMetrics.calculate_ai_content_ratio(original, edited)

        assert ratio == 1.0

    def test_calculate_ai_content_ratio_different(self):
        """Test AI content ratio with different texts"""
        original = "这是原始文本"
        edited = "这是完全不同的编辑文本"
        ratio = QualityMetrics.calculate_ai_content_ratio(original, edited)

        assert ratio >= 0.0
        assert ratio <= 1.0

    def test_calculate_ai_content_ratio_partial_overlap(self):
        """Test AI content ratio with partial overlap"""
        original = "原始 一些 关键词"
        edited = "原始 修改后 关键词"
        ratio = QualityMetrics.calculate_ai_content_ratio(original, edited)

        assert ratio > 0.0
        assert ratio < 1.0

    def test_calculate_edit_intensity_both_empty(self):
        """Test edit intensity with both empty"""
        intensity = QualityMetrics.calculate_edit_intensity("", "")
        assert intensity == 0.0

    def test_calculate_edit_intensity_no_change(self):
        """Test edit intensity with no changes"""
        original = "这是文本内容"
        edited = "这是文本内容"
        intensity = QualityMetrics.calculate_edit_intensity(original, edited)

        assert intensity == 0.0

    def test_calculate_edit_intensity_minor_change(self):
        """Test edit intensity with minor changes"""
        original = "这是原始文本"
        edited = "这是原始的文本"
        intensity = QualityMetrics.calculate_edit_intensity(original, edited)

        assert intensity > 0.0
        assert intensity < 0.5

    def test_calculate_edit_intensity_major_change(self):
        """Test edit intensity with major changes"""
        original = "文本"
        edited = "这是很长很长的编辑后的文本内容，添加了很多内容"
        intensity = QualityMetrics.calculate_edit_intensity(original, edited)

        assert intensity > 0.0

    def test_calculate_edit_intensity_shortening(self):
        """Test edit intensity when shortening text"""
        original = "这是一段很长的文本内容，包含了很多详细的描述和说明"
        edited = "短文本"
        intensity = QualityMetrics.calculate_edit_intensity(original, edited)

        assert intensity > 0.0


class TestQualityScorerIntegration:
    """Integration tests for QualityScorer"""

    def test_full_scoring_workflow(self):
        """Test complete scoring workflow"""
        scorer = QualityScorer()
        text = """
        首先，英雄踏上了旅程。途中，他遇到了各种挑战，仿佛命运在考验他。
        于是，他决定勇敢面对。刹那间，一道光芒照亮了前方。
        然而，困难并没有结束。但是，英雄并不害怕。
        最后，他终于成功了，心中充满喜悦。
        """

        scores = scorer.score_all(text)

        # All scores should be between 0 and 1
        for key, value in scores.items():
            assert 0.0 <= value <= 1.0, f"{key} score out of range: {value}"

        # Coherence should be high due to markers
        assert scores["coherence"] > 0.5

        # Creativity should be moderate due to metaphor
        assert scores["creativity"] > 0.4

    def test_low_quality_text(self):
        """Test scoring low quality text"""
        scorer = QualityScorer()
        text = "测试 测试 测试 测试 测试 测试 测试 测试 测试 测试"
        scores = scorer.score_all(text)

        # Vocabulary richness should be very low (all same word)
        assert scores["vocabulary_richness"] < 0.2

    def test_high_quality_text(self):
        """Test scoring high quality text"""
        scorer = QualityScorer()
        text = """
        宏伟的宫殿矗立在山巅，犹如仙境般瑰丽。英雄若有所思地凝视着远方，
        心有所感。刹那间，他恍然大悟，明白了命运的安排。
        因此，他毅然踏上征程。首先，他需要战胜内心的恐惧。
        接着，他要面对外界的挑战。最后，他终将实现自己的梦想。
        """

        scores = scorer.score_all(text)

        # All scores should be reasonably high
        assert scores["coherence"] > 0.5
        assert scores["creativity"] > 0.5
        assert scores["chinese_fluency"] > 0.5
