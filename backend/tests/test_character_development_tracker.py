"""
Tests for Character Development Arc Tracking System

Round 210: 角色成长弧线追踪系统
"""

import pytest
from app.services.character_development_tracker import (
    CharacterStateExtractor,
    GrowthAnalyzer,
    ArcQualityScorer,
    CharacterDevelopmentTracker
)


class TestCharacterStateExtractor:
    """Test CharacterStateExtractor"""

    @pytest.fixture
    def extractor(self):
        return CharacterStateExtractor()

    def test_init(self, extractor):
        """Test initialization"""
        assert extractor.power_keywords is not None

    def test_extract_state_basic(self, extractor):
        """Test basic state extraction"""
        content = "主角张三是一个强大的战士，他充满自信。"
        state = extractor.extract_state(content, "张三", 1, "novel1")
        assert state is not None
        assert state.character_name == "张三"

    def test_extract_state_character_not_present(self, extractor):
        """Test extraction when character not in content"""
        content = "这是关于李四的内容。"
        state = extractor.extract_state(content, "张三", 1, "novel1")
        assert state is None

    def test_extract_power_level_high(self, extractor):
        """Test extracting high power level"""
        content = "主角非常强大，达到了无敌的境界。"
        power = extractor._extract_power_level(content)
        assert power > 0.7

    def test_extract_confidence(self, extractor):
        """Test extracting confidence"""
        content = "他非常自信和坚定。"
        confidence = extractor._extract_confidence(content)
        assert confidence > 0.6

    def test_extract_moral_alignment_good(self, extractor):
        """Test extracting good alignment"""
        content = "他是一个善良正义的人，总是保护弱小。"
        alignment = extractor._extract_moral_alignment(content)
        assert alignment == "good"

    def test_check_if_alive_true(self, extractor):
        """Test checking if character is alive"""
        content = "张三继续他的旅程。"
        is_alive = extractor._check_if_alive(content, "张三")
        assert is_alive is True

    def test_check_if_alive_false(self, extractor):
        """Test checking if character is dead"""
        content = "张三在战斗中牺牲了。"
        is_alive = extractor._check_if_alive(content, "张三")
        assert is_alive is False


class TestGrowthAnalyzer:
    """Test GrowthAnalyzer"""

    @pytest.fixture
    def analyzer(self):
        return GrowthAnalyzer()

    def test_init(self, analyzer):
        """Test initialization"""
        assert analyzer is not None

    def test_analyze_growth_no_changes(self, analyzer):
        """Test growth analysis with no changes"""
        total_growth, growth_by_dim = analyzer.analyze_growth([])
        assert total_growth == 0.0
        assert len(growth_by_dim) == 0


class TestArcQualityScorer:
    """Test ArcQualityScorer"""

    @pytest.fixture
    def scorer(self):
        return ArcQualityScorer()

    def test_init(self, scorer):
        """Test initialization"""
        assert scorer is not None


class TestCharacterDevelopmentTracker:
    """Test CharacterDevelopmentTracker"""

    @pytest.fixture
    def tracker(self):
        return CharacterDevelopmentTracker()

    def test_init(self, tracker):
        """Test initialization"""
        assert tracker.state_extractor is not None

    def test_track_chapter(self, tracker):
        """Test tracking a chapter"""
        result = tracker.track_chapter(
            novel_id="novel1",
            chapter_content="主角张三是一个强大的战士。",
            chapter_num=1,
            characters=["张三"]
        )
        assert result['states_extracted'] == 1
        assert "张三" in result['tracked_characters']

    def test_track_chapter_multiple_characters(self, tracker):
        """Test tracking multiple characters"""
        result = tracker.track_chapter(
            novel_id="novel1",
            chapter_content="张三和李四都是强大的战士。",
            chapter_num=1,
            characters=["张三", "李四"]
        )
        assert result['states_extracted'] >= 1

    def test_analyze_character_arc_insufficient_data(self, tracker):
        """Test analyzing arc with insufficient data"""
        arc = tracker.analyze_character_arc(
            character_id="novel1_张三",
            character_name="张三",
            novel_id="novel1",
            total_chapters=100
        )
        assert arc is None

    def test_get_report(self, tracker):
        """Test getting comprehensive report"""
        # Track some chapters
        for i in range(1, 6):
            tracker.track_chapter(
                novel_id="novel1",
                chapter_content=f"第{i}章内容。",
                chapter_num=i,
                characters=["张三", "李四"]
            )

        report = tracker.get_report("novel1", ["张三", "李四"])

        assert 'characters' in report
        assert 'overall_metrics' in report


class TestIntegration:
    """Integration tests for character development tracking"""

    def test_complete_character_development_workflow(self):
        """Test complete character development workflow"""
        tracker = CharacterDevelopmentTracker()

        # Track character across multiple chapters
        chapters = {
            1: "主角张三是一个弱小但充满梦想的少年。",
            3: "张三经过训练，实力有所提升，更加自信了。",
            5: "张三成为了强大的战士，实现了自己的梦想。",
            7: "张三继续成长，现在已经是无敌的存在。"
        }

        for chapter_num, content in chapters.items():
            tracker.track_chapter("novel1", content, chapter_num, ["张三"])

        # Analyze arc
        arc = tracker.analyze_character_arc("novel1_张三", "张三", "novel1", 10)

        assert arc is not None
        assert arc.total_growth >= 0
        assert len(arc.state_changes) > 0

    def test_multiple_characters_arcs(self):
        """Test tracking multiple characters"""
        tracker = CharacterDevelopmentTracker()

        # Track protagonist and antagonist
        chapters = {
            1: "主角张三和反派李四展开了战斗。",
            5: "张三变得更强大了，而李四开始反思自己的道路。",
            10: "张三战胜了李四，李四意识到自己的错误并赎罪。"
        }

        for chapter_num, content in chapters.items():
            tracker.track_chapter("novel1", content, chapter_num, ["张三", "李四"])

        # Analyze both arcs
        arc1 = tracker.analyze_character_arc("novel1_张三", "张三", "novel1", 10)
        arc2 = tracker.analyze_character_arc("novel1_李四", "李四", "novel1", 10)

        assert arc1 is not None
        assert arc2 is not None

    def test_character_death_tracking(self):
        """Test tracking character death"""
        tracker = CharacterDevelopmentTracker()

        # Character appears and then dies
        tracker.track_chapter("novel1", "配角王五加入了队伍。", 1, ["王五"])
        tracker.track_chapter("novel1", "王五在战斗中牺牲了。", 5, ["王五"])

        arc = tracker.analyze_character_arc("novel1_王五", "王五", "novel1", 10)

        assert arc is not None
        assert arc.final_state.is_alive is False

    def test_moral_transformation_tracking(self):
        """Test tracking moral transformation"""
        tracker = CharacterDevelopmentTracker()

        # Character changes from evil to good
        chapters = {
            1: "赵六是一个残忍的反派。",
            5: "赵六开始质疑自己的行为。",
            10: "赵六最终改邪归正，成为了英雄。"
        }

        for chapter_num, content in chapters.items():
            tracker.track_chapter("novel1", content, chapter_num, ["赵六"])

        arc = tracker.analyze_character_arc("novel1_赵六", "赵六", "novel1", 10)

        assert arc is not None

    def test_comprehensive_report_generation(self):
        """Test generating comprehensive report"""
        tracker = CharacterDevelopmentTracker()

        # Track multiple characters
        for i in range(1, 11):
            content = f"第{i}章：张三和李四的故事。"
            tracker.track_chapter("novel1", content, i, ["张三", "李四"])

        # Analyze
        tracker.analyze_character_arc("novel1_张三", "张三", "novel1", 10)
        tracker.analyze_character_arc("novel1_李四", "李四", "novel1", 10)

        report = tracker.get_report("novel1", ["张三", "李四"])

        assert report['overall_metrics']['total_characters'] == 2


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
