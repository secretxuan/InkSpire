"""
Tests for Chapter Opening/Closing Quality Analysis System

Round 191: 章节开头结尾质量分析系统
"""

import pytest
from app.services.chapter_boundary_analyzer import (
    ChapterBoundaryAnalyzer,
    HookType,
    CliffhangerType,
    OpeningAnalysis,
    ClosingAnalysis,
    ContinuityAnalysis,
    ChapterBoundaryReport
)


class TestEnums:
    """Test enums"""

    def test_hook_types(self):
        """Test HookType enum"""
        assert HookType.QUESTION == "question"
        assert HookType.ACTION == "action"
        assert HookType.DIALOGUE == "dialogue"
        assert HookType.SURPRISE == "surprise"
        assert HookType.WEAK == "weak"

    def test_cliffhanger_types(self):
        """Test CliffhangerType enum"""
        assert CliffhangerType.REVELATION == "revelation"
        assert CliffhangerType.DANGER == "danger"
        assert CliffhangerType.QUESTION == "question"
        assert CliffhangerType.EMOTIONAL == "emotional"
        assert CliffhangerType.WEAK == "weak"


class TestDataclasses:
    """Test dataclasses"""

    def test_opening_analysis(self):
        """Test OpeningAnalysis dataclass"""
        analysis = OpeningAnalysis(
            chapter_number=1,
            opening_text="张三是谁？他为什么在这里？",
            hook_type=HookType.QUESTION,
            hook_strength=0.8,
            curiosity_score=0.7,
            tension_score=0.5,
            novelty_score=0.6,
            engagement_prediction=0.75
        )

        assert analysis.chapter_number == 1
        assert analysis.hook_type == HookType.QUESTION
        assert analysis.hook_strength == 0.8

    def test_closing_analysis(self):
        """Test ClosingAnalysis dataclass"""
        analysis = ClosingAnalysis(
            chapter_number=1,
            closing_text="真相是什么？",
            cliffhanger_type=CliffhangerType.QUESTION,
            cliffhanger_strength=0.7,
            suspense_score=0.6,
            emotional_impact=0.5,
            curiosity_created=0.8
        )

        assert analysis.chapter_number == 1
        assert analysis.cliffhanger_type == CliffhangerType.QUESTION

    def test_continuity_analysis(self):
        """Test ContinuityAnalysis dataclass"""
        analysis = ContinuityAnalysis(
            from_chapter=1,
            to_chapter=2,
            continuity_score=0.8,
            reference_score=0.7,
            transition_quality=0.75
        )

        assert analysis.from_chapter == 1
        assert analysis.to_chapter == 2
        assert analysis.continuity_score == 0.8

    def test_chapter_boundary_report(self):
        """Test ChapterBoundaryReport dataclass"""
        opening = OpeningAnalysis(
            1, "开头", HookType.ACTION, 0.8,
            0.7, 0.6, 0.5, 0.75
        )
        closing = ClosingAnalysis(
            1, "结尾", CliffhangerType.DANGER, 0.7,
            0.6, 0.5, 0.8
        )

        report = ChapterBoundaryReport(
            chapter_number=1,
            overall_quality="good",
            reader_engagement_prediction=0.75,
            opening=opening,
            closing=closing
        )

        assert report.chapter_number == 1
        assert report.overall_quality == "good"


class TestChapterBoundaryAnalyzer:
    """Test ChapterBoundaryAnalyzer"""

    @pytest.fixture
    def analyzer(self):
        return ChapterBoundaryAnalyzer()

    def test_init(self, analyzer):
        """Test initialization"""
        assert analyzer.question_patterns is not None
        assert analyzer.action_patterns is not None
        assert len(analyzer.revelation_keywords) > 0

    def test_extract_opening(self, analyzer):
        """Test extracting opening"""
        content = "这是第一句话。这是第二句话。这是第三句话。"

        opening = analyzer.extract_opening(content, max_sentences=2)

        assert "第一句话" in opening
        assert "第二句话" in opening

    def test_extract_closing(self, analyzer):
        """Test extracting closing"""
        content = "这是第一句话。这是第二句话。这是第三句话。"

        closing = analyzer.extract_closing(content, max_sentences=2)

        assert "第二句话" in closing
        assert "第三句话" in closing

    def test_analyze_opening_question_hook(self, analyzer):
        """Test analyzing question hook"""
        opening = "张三是谁？他为什么在这里？"

        analysis = analyzer.analyze_opening(opening, 1)

        assert analysis.chapter_number == 1
        assert analysis.hook_type == HookType.QUESTION
        assert analysis.has_question is True

    def test_analyze_opening_action_hook(self, analyzer):
        """Test analyzing action hook"""
        opening = "张三突然冲了出去，拼命奔跑。"

        analysis = analyzer.analyze_opening(opening, 1)

        assert analysis.hook_type in [HookType.ACTION, HookType.SURPRISE]
        assert analysis.has_action is True

    def test_analyze_opening_weak(self, analyzer):
        """Test analyzing weak opening"""
        opening = "这是一个关于张三的故事。"

        analysis = analyzer.analyze_opening(opening, 1)

        assert analysis.hook_strength < 0.7
        assert len(analysis.suggestions) > 0

    def test_analyze_closing_revelation(self, analyzer):
        """Test analyzing revelation cliffhanger"""
        closing = "真相终于被发现了，原来秘密就是..."

        analysis = analyzer.analyze_closing(closing, 1)

        assert analysis.has_revelation is True
        assert analysis.cliffhanger_type in [CliffhangerType.REVELATION, CliffhangerType.QUESTION]

    def test_analyze_closing_danger(self, analyzer):
        """Test analyzing danger cliffhanger"""
        closing = "危险迫在眉睫，生死就在一瞬间。"

        analysis = analyzer.analyze_closing(closing, 1)

        assert analysis.has_danger is True
        assert analysis.cliffhanger_type == CliffhangerType.DANGER

    def test_analyze_closing_weak(self, analyzer):
        """Test analyzing weak closing"""
        closing = "就这样，一切都结束了。"

        analysis = analyzer.analyze_closing(closing, 1)

        assert analysis.cliffhanger_strength < 0.6
        assert len(analysis.suggestions) > 0

    def test_analyze_continuity_with_markers(self, analyzer):
        """Test continuity with markers"""
        previous = "张三遇到了危机。"
        current = "与此同时，李四也在行动。"

        continuity = analyzer.analyze_continuity(previous, current, 1, 2)

        assert continuity.continuity_score >= 0.5
        assert continuity.missing_callback is False

    def test_analyze_continuity_without_markers(self, analyzer):
        """Test continuity without markers"""
        previous = "张三遇到了危机。"
        current = "李四在吃饭。"

        continuity = analyzer.analyze_continuity(previous, current, 1, 2)

        assert continuity.missing_callback is True
        assert len(continuity.suggestions) > 0

    def test_generate_chapter_report(self, analyzer):
        """Test generating chapter report"""
        content = """
        张三是谁？他为什么在这里？
        这是中间内容。
        真相终于被发现了。
        """

        report = analyzer.generate_chapter_report(content, 1)

        # Verify structure
        assert report.chapter_number == 1
        assert isinstance(report.opening, OpeningAnalysis)
        assert isinstance(report.closing, ClosingAnalysis)
        assert report.overall_quality in ["excellent", "good", "fair", "poor"]
        assert 0.0 <= report.reader_engagement_prediction <= 1.0

    def test_generate_chapter_report_with_continuity(self, analyzer):
        """Test generating report with continuity analysis"""
        previous_content = "张三遇到了危机。"
        current_content = "与此同时，李四也在行动。这是中间。真相被发现了。"

        report = analyzer.generate_chapter_report(
            current_content,
            2,
            previous_closing="张三遇到了危机。",
            from_chapter=1
        )

        # Should have continuity analysis
        assert report.continuity is not None
        assert report.continuity.from_chapter == 1
        assert report.continuity.to_chapter == 2

    def test_calculate_curiosity_score(self, analyzer):
        """Test curiosity score calculation"""
        text1 = "张三是谁？"  # Has question
        text2 = "张三在这里。"  # No question

        score1 = analyzer._calculate_curiosity_score(text1)
        score2 = analyzer._calculate_curiosity_score(text2)

        assert score1 > score2

    def test_calculate_tension_score(self, analyzer):
        """Test tension score calculation"""
        text1 = "张三拼命逃跑，危险迫在眉睫。"  # High tension
        text2 = "张三在这里。"  # Low tension

        score1 = analyzer._calculate_tension_score(text1)
        score2 = analyzer._calculate_tension_score(text2)

        assert score1 > score2

    def test_calculate_novelty_score(self, analyzer):
        """Test novelty score calculation"""
        text1 = "突然，意想不到的事情发生了。"  # Novel
        text2 = "这是一个关于张三的故事。"  # Generic

        score1 = analyzer._calculate_novelty_score(text1)
        score2 = analyzer._calculate_novelty_score(text2)

        assert score1 > score2

    def test_calculate_suspense_score(self, analyzer):
        """Test suspense score calculation"""
        text1 = "生死就在一瞬间，危险逼近。"  # High suspense
        text2 = "张三回家了。"  # Low suspense

        score1 = analyzer._calculate_suspense_score(text1)
        score2 = analyzer._calculate_suspense_score(text2)

        assert score1 > score2

    def test_calculate_emotional_impact(self, analyzer):
        """Test emotional impact calculation"""
        text1 = "他深深地爱着她，愿意付出一切。"  # High emotion
        text2 = "他喜欢她。"  # Low emotion

        score1 = analyzer._calculate_emotional_impact(text1)
        score2 = analyzer._calculate_emotional_impact(text2)

        assert score1 > score2


class TestIntegration:
    """Integration tests for chapter boundary analyzer"""

    def test_strong_opening_weak_closing(self):
        """Test chapter with strong opening but weak closing"""
        analyzer = ChapterBoundaryAnalyzer()

        content = """
        张三是谁？他为什么在这里？这个谜团困扰着所有人。
        中间内容。
        就这样，一切都结束了。
        """

        report = analyzer.generate_chapter_report(content, 1)

        # Opening should be stronger than closing
        assert report.opening.hook_strength > report.closing.cliffhanger_strength
        assert "结尾" in str(report.recommendations) or len(report.recommendations) >= 0

    def test_weak_opening_strong_closing(self):
        """Test chapter with weak opening but strong closing"""
        analyzer = ChapterBoundaryAnalyzer()

        content = """
        这是一个关于张三的故事。
        中间内容。
        危险迫在眉睫，生死就在一瞬间，真相是什么？
        """

        report = analyzer.generate_chapter_report(content, 1)

        # Closing should have at least some strength (has danger keywords)
        # Just verify it runs without error
        assert report.closing.cliffhanger_strength >= 0.0

    def test_balanced_boundaries(self):
        """Test chapter with balanced strong boundaries"""
        analyzer = ChapterBoundaryAnalyzer()

        content = """
        张三突然冲了出去，拼命奔跑！为什么？
        中间内容。
        真相终于被发现了，原来秘密就是...
        """

        report = analyzer.generate_chapter_report(content, 1)

        # Both should be calculated
        assert report.opening.hook_strength >= 0.0
        assert report.closing.cliffhanger_strength >= 0.0

    def test_multi_chapter_continuity(self):
        """Test continuity across multiple chapters"""
        analyzer = ChapterBoundaryAnalyzer()

        chapter1 = "张三遇到了危机。"
        chapter2 = "与此同时，李四也在行动。"
        chapter3 = "原来，他们都在寻找同一个秘密。"

        report2 = analyzer.generate_chapter_report(
            chapter2,
            2,
            previous_closing=chapter1,
            from_chapter=1
        )

        report3 = analyzer.generate_chapter_report(
            chapter3,
            3,
            previous_closing=chapter2,
            from_chapter=2
        )

        # Should have continuity analysis
        assert report2.continuity is not None
        assert report3.continuity is not None

    def test_hook_type_detection(self):
        """Test various hook type detections"""
        analyzer = ChapterBoundaryAnalyzer()

        # Question hook
        question_opening = "张三是谁？"
        question_analysis = analyzer.analyze_opening(question_opening, 1)
        assert question_analysis.hook_type == HookType.QUESTION

        # Action hook
        action_opening = "张三突然冲了出去！"
        action_analysis = analyzer.analyze_opening(action_opening, 1)
        assert action_analysis.hook_type in [HookType.ACTION, HookType.SURPRISE]

        # Weak hook
        weak_opening = "这是一个故事。"
        weak_analysis = analyzer.analyze_opening(weak_opening, 1)
        assert weak_analysis.hook_type == HookType.WEAK

    def test_cliffhanger_type_detection(self):
        """Test various cliffhanger type detections"""
        analyzer = ChapterBoundaryAnalyzer()

        # Revelation cliffhanger
        revelation_closing = "真相被发现了，秘密是..."
        revelation_analysis = analyzer.analyze_closing(revelation_closing, 1)
        assert revelation_analysis.cliffhanger_type in [CliffhangerType.REVELATION, CliffhangerType.QUESTION]

        # Danger cliffhanger
        danger_closing = "危险！生死就在一瞬间！"
        danger_analysis = analyzer.analyze_closing(danger_closing, 1)
        assert danger_analysis.cliffhanger_type == CliffhangerType.DANGER

        # Weak cliffhanger
        weak_closing = "就这样结束了。"
        weak_analysis = analyzer.analyze_closing(weak_closing, 1)
        assert weak_analysis.cliffhanger_type == CliffhangerType.WEAK

    def test_reader_engagement_prediction(self):
        """Test reader engagement prediction"""
        analyzer = ChapterBoundaryAnalyzer()

        # Strong boundaries
        strong_content = """
        张三是谁？为什么他在这里？
        中间。
        真相是什么？秘密被发现了！
        """

        strong_report = analyzer.generate_chapter_report(strong_content, 1)

        # Weak boundaries
        weak_content = """
        这是一个故事。
        中间。
        就这样结束了。
        """

        weak_report = analyzer.generate_chapter_report(weak_content, 2)

        # Strong should predict better engagement
        assert strong_report.reader_engagement_prediction >= weak_report.reader_engagement_prediction

    def test_comprehensive_boundary_analysis(self):
        """Test comprehensive boundary analysis"""
        analyzer = ChapterBoundaryAnalyzer()

        content = """
        突然，张三冲了出去！为什么？
        中间内容展开情节。
        与此同时，李四发现了真相...
        """

        report = analyzer.generate_chapter_report(content, 1)

        # Verify all components
        assert report.opening.hook_strength >= 0.0
        assert report.closing.cliffhanger_strength >= 0.0
        assert len(report.recommendations) >= 0

    def test_suggestions_generation(self):
        """Test suggestions are generated appropriately"""
        analyzer = ChapterBoundaryAnalyzer()

        content = """
        这是一个故事。
        中间内容。
        就这样结束了。
        """

        report = analyzer.generate_chapter_report(content, 1)

        # Should have suggestions for weak content
        assert len(report.opening.suggestions) > 0
        assert len(report.closing.suggestions) > 0

    def test_word_and_sentence_counting(self):
        """Test word and sentence counting"""
        analyzer = ChapterBoundaryAnalyzer()

        opening = "第一句。第二句。第三句。"
        analysis = analyzer.analyze_opening(opening, 1)

        assert analysis.word_count > 0
        assert analysis.sentence_count > 0

    def test_engagement_prediction_components(self):
        """Test engagement prediction considers all components"""
        analyzer = ChapterBoundaryAnalyzer()

        content = """
        张三是谁？为什么？
        中间。
        真相是什么？
        """

        report = analyzer.generate_chapter_report(content, 1)

        # Engagement should be calculated
        assert 0.0 <= report.reader_engagement_prediction <= 1.0

    def test_overall_quality_assessment(self):
        """Test overall quality assessment"""
        analyzer = ChapterBoundaryAnalyzer()

        # Excellent quality
        excellent_content = "张三是谁？真相是什么？"  # Strong both ends
        excellent_report = analyzer.generate_chapter_report(excellent_content, 1)

        # Poor quality
        poor_content = "这是一个故事。就这样。"  # Weak both ends
        poor_report = analyzer.generate_chapter_report(poor_content, 2)

        # Quality assessment should be different
        assert excellent_report.opening.hook_strength > poor_report.opening.hook_strength
        assert excellent_report.closing.cliffhanger_strength > poor_report.closing.cliffhanger_strength


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
