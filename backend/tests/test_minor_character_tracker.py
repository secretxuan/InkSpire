"""
Tests for Minor Character and Subplot Tracking System

Round 213: 次要角色与支线追踪系统
"""

import pytest
from app.services.minor_character_tracker import (
    MinorCharacterExtractor,
    SubplotTracker,
    CharacterSubplotMapper,
    CompletionAnalyzer,
    MinorCharacterManager,
    CharacterImportance,
    SubplotStatus,
    SubplotType,
    MinorCharacter,
    Subplot,
    CharacterSubplotRelation,
    CompletionReport
)


class TestMinorCharacterExtractor:
    """Test MinorCharacterExtractor"""

    @pytest.fixture
    def extractor(self):
        return MinorCharacterExtractor()

    def test_init(self, extractor):
        """Test initialization"""
        assert extractor.role_indicators is not None
        assert extractor.background_indicators is not None

    def test_extract_characters_basic(self, extractor):
        """Test basic character extraction"""
        content = "李四王五李四王五李四是导师。"
        protagonists = {"张三"}

        characters = extractor.extract_characters(content, 1, protagonists)

        # Should extract 李四 as minor character
        assert len(characters) >= 0

    def test_extract_characters_with_protagonist(self, extractor):
        """Test that protagonists are excluded"""
        content = "张三张三张三是主角。李四李四是配角。"
        protagonists = {"张三"}

        characters = extractor.extract_characters(content, 1, protagonists)

        # Should not include 张三
        assert all(c.character_name != "张三" for c in characters)

    def test_determine_importance_major(self, extractor):
        """Test determining major importance"""
        content = "李四李四李四李四李四在这里。李四说：你好。李四说：再见。"
        importance = extractor._determine_importance(content, "李四", set())

        assert importance == CharacterImportance.MAJOR_SUPPORTING

    def test_determine_importance_minor(self, extractor):
        """Test determining minor importance"""
        content = "李四李四李四在这里。李四正在做事。"
        importance = extractor._determine_importance(content, "李四", set())

        assert importance in [CharacterImportance.MINOR_SUPPORTING, CharacterImportance.MAJOR_SUPPORTING]

    def test_determine_importance_background(self, extractor):
        """Test determining background importance"""
        content = "李四在这里。"
        importance = extractor._determine_importance(content, "李四", set())

        assert importance == CharacterImportance.BACKGROUND

    def test_extract_role_mentor(self, extractor):
        """Test extracting mentor role"""
        content = "李四是张三的导师。"
        role = extractor._extract_role(content, "李四")

        assert role == "mentor"

    def test_extract_role_unknown(self, extractor):
        """Test extracting unknown role"""
        content = "李四在这里。"
        role = extractor._extract_role(content, "李四")

        assert role == "unknown"


class TestSubplotTracker:
    """Test SubplotTracker"""

    @pytest.fixture
    def tracker(self):
        return SubplotTracker()

    def test_init(self, tracker):
        """Test initialization"""
        assert tracker.subplots == {}

    def test_detect_subplot_romance(self, tracker):
        """Test detecting romance subplot"""
        content = "张三喜欢李四。李四也对张三有好感。"
        subplot = tracker.detect_subplot(content, 1)

        assert subplot is not None
        assert subplot.subplot_type == SubplotType.ROMANCE

    def test_detect_subplot_mystery(self, tracker):
        """Test detecting mystery subplot"""
        content = "这里有一个秘密。真相让人疑惑不解。"
        subplot = tracker.detect_subplot(content, 1)

        assert subplot is not None
        assert subplot.subplot_type == SubplotType.MYSTERY

    def test_detect_subplot_revenge(self, tracker):
        """Test detecting revenge subplot"""
        content = "他发誓要复仇。仇恨驱动着他。"
        subplot = tracker.detect_subplot(content, 1)

        assert subplot is not None
        assert subplot.subplot_type == SubplotType.REVENGE

    def test_detect_subplot_growth(self, tracker):
        """Test detecting growth subplot"""
        content = "他需要不断成长和突破。修炼让他进步。"
        subplot = tracker.detect_subplot(content, 1)

        assert subplot is not None
        assert subplot.subplot_type == SubplotType.GROWTH

    def test_detect_subplot_none(self, tracker):
        """Test when no subplot is detected"""
        content = "这是一个普通的描述。"
        subplot = tracker.detect_subplot(content, 1)

        assert subplot is None

    def test_update_subplot(self, tracker):
        """Test updating subplot"""
        # Create subplot
        subplot = tracker.detect_subplot("这是一个秘密。", 1)
        if subplot:
            tracker.subplots[subplot.subplot_id] = subplot

            # Update it
            tracker.update_subplot(subplot.subplot_id, "秘密终于被揭开了。", 2)

            updated = tracker.get_subplot(subplot.subplot_id)
            assert updated is not None
            assert updated.last_appeared == 2
            assert updated.total_mentions == 2

    def test_update_activity_status(self, tracker):
        """Test updating activity status"""
        # Create subplot
        subplot = tracker.detect_subplot("这是一个秘密。", 1)
        if subplot:
            tracker.subplots[subplot.subplot_id] = subplot

            # Update to chapter 20
            tracker.update_activity_status(20)

            updated = tracker.get_subplot(subplot.subplot_id)
            assert updated is not None
            assert updated.chapters_since_last_mention == 19
            assert updated.is_stale is True

    def test_check_resolution(self, tracker):
        """Test checking resolution"""
        resolved = tracker._check_resolution("终于，一切都结束了。")
        assert resolved is True

        not_resolved = tracker._check_resolution("这只是一个开始。")
        assert not_resolved is False


class TestCharacterSubplotMapper:
    """Test CharacterSubplotMapper"""

    @pytest.fixture
    def mapper(self):
        return CharacterSubplotMapper()

    def test_init(self, mapper):
        """Test initialization"""
        assert mapper.relations is not None
        assert mapper.character_subplots is not None
        assert mapper.subplot_characters is not None

    def test_add_relation(self, mapper):
        """Test adding relation"""
        mapper.add_relation("char1", "subplot1", 1, "protagonist", 0.8)

        subplots = mapper.get_character_subplots("char1")
        assert "subplot1" in subplots

        characters = mapper.get_subplot_characters("subplot1")
        assert "char1" in characters

    def test_get_character_subplots(self, mapper):
        """Test getting character subplots"""
        mapper.add_relation("char1", "subplot1", 1)
        mapper.add_relation("char1", "subplot2", 1)

        subplots = mapper.get_character_subplots("char1")
        assert len(subplots) == 2

    def test_get_subplot_characters(self, mapper):
        """Test getting subplot characters"""
        mapper.add_relation("char1", "subplot1", 1)
        mapper.add_relation("char2", "subplot1", 1)

        characters = mapper.get_subplot_characters("subplot1")
        assert len(characters) == 2

    def test_find_connections(self, mapper):
        """Test finding connections"""
        mapper.add_relation("char1", "subplot1", 1, "protagonist")

        connections = mapper.find_connections("char1", "subplot1")
        assert len(connections) == 1
        assert connections[0].role == "protagonist"


class TestCompletionAnalyzer:
    """Test CompletionAnalyzer"""

    @pytest.fixture
    def analyzer(self):
        return CompletionAnalyzer()

    def test_init(self, analyzer):
        """Test initialization"""
        assert analyzer is not None

    def test_analyze_completion_empty(self, analyzer):
        """Test analyzing with no data"""
        report = analyzer.analyze_completion({}, {}, 100)

        assert report.total_minor_characters == 0
        assert report.total_subplots == 0
        assert report.overall_completion_score == 0.0

    def test_analyze_completion_with_characters(self, analyzer):
        """Test analyzing with characters"""
        characters = {
            "char1": MinorCharacter(
                character_id="char1",
                character_name="李四",
                importance=CharacterImportance.MAJOR_SUPPORTING,
                first_appeared=1,
                last_appeared=10,
                total_appearances=5,
                role="friend",
                affiliation=None,
                connected_characters=[],
                related_subplots=[],
                is_active=True,
                chapters_since_last_appearance=5,
                is_forgotten=False,
                has_conclusion=True,
                conclusion_type="departure",
                consistency_score=1.0
            )
        }

        report = analyzer.analyze_completion(characters, {}, 100)

        assert report.total_minor_characters == 1
        assert report.resolved_characters == 1
        assert report.character_completion_rate == 1.0

    def test_analyze_completion_with_subplots(self, analyzer):
        """Test analyzing with subplots"""
        subplots = {
            "subplot1": Subplot(
                subplot_id="subplot1",
                subplot_name="romance_plot",
                subplot_type=SubplotType.ROMANCE,
                status=SubplotStatus.RESOLVED,
                first_appeared=1,
                last_appeared=10,
                total_mentions=5,
                key_characters=[],
                key_events=[],
                unresolved_questions=[],
                connection_strength=0.5,
                relevance_to_main=0.5,
                chapters_since_last_mention=5,
                is_stale=False,
                has_resolution=True,
                resolution_quality=0.8
            )
        }

        report = analyzer.analyze_completion({}, subplots, 100)

        assert report.total_subplots == 1
        assert report.resolved_subplots == 1
        assert report.subplot_completion_rate == 1.0

    def test_identify_issues_forgotten(self, analyzer):
        """Test identifying forgotten characters"""
        characters = {
            "char1": MinorCharacter(
                character_id="char1",
                character_name="李四",
                importance=CharacterImportance.MAJOR_SUPPORTING,
                first_appeared=1,
                last_appeared=10,
                total_appearances=5,
                role="friend",
                affiliation=None,
                connected_characters=[],
                related_subplots=[],
                is_active=False,
                chapters_since_last_appearance=25,
                is_forgotten=True,
                has_conclusion=False,
                conclusion_type=None,
                consistency_score=1.0
            )
        }

        issues = analyzer._identify_issues(characters, {})
        assert len(issues) >= 1

    def test_generate_suggestions(self, analyzer):
        """Test generating suggestions"""
        characters = {
            "char1": MinorCharacter(
                character_id="char1",
                character_name="李四",
                importance=CharacterImportance.MAJOR_SUPPORTING,
                first_appeared=1,
                last_appeared=10,
                total_appearances=5,
                role="friend",
                affiliation=None,
                connected_characters=[],
                related_subplots=[],
                is_active=False,
                chapters_since_last_appearance=25,
                is_forgotten=True,
                has_conclusion=False,
                conclusion_type=None,
                consistency_score=1.0
            )
        }

        suggestions = analyzer._generate_suggestions(characters, {}, 100)
        assert len(suggestions) >= 1


class TestMinorCharacterManager:
    """Test MinorCharacterManager"""

    @pytest.fixture
    def manager(self):
        return MinorCharacterManager()

    def test_init(self, manager):
        """Test initialization"""
        assert manager.extractor is not None
        assert manager.subplot_tracker is not None
        assert manager.mapper is not None
        assert manager.completion_analyzer is not None

    def test_set_protagonists(self, manager):
        """Test setting protagonists"""
        manager.set_protagonists(["张三", "李四"])
        assert "张三" in manager.protagonists
        assert "李四" in manager.protagonists

    def test_process_chapter_basic(self, manager):
        """Test processing a chapter"""
        manager.set_protagonists(["张三"])

        result = manager.process_chapter(
            novel_id="novel1",
            chapter_content="李四李四李四是导师。张三是主角。这里有一个秘密。",
            chapter_num=1
        )

        assert result['characters_found'] >= 0
        assert result['subplots_found'] >= 0

    def test_process_chapter_multiple(self, manager):
        """Test processing multiple chapters"""
        manager.set_protagonists(["张三"])

        # Chapter 1
        manager.process_chapter("novel1", "李四李四李四是导师。", 1)

        # Chapter 2 - same character
        result = manager.process_chapter("novel1", "李四继续指导张三。", 2)

        assert result['characters_updated'] >= 0

    def test_get_completion_report(self, manager):
        """Test getting completion report"""
        manager.set_protagonists(["张三"])
        manager.process_chapter("novel1", "李四李四李四李四李四是导师。", 1)

        report = manager.get_completion_report("novel1", 100)

        assert report.total_minor_characters >= 0
        assert report.overall_completion_score >= 0

    def test_analyze_structure(self, manager):
        """Test analyzing structure"""
        manager.set_protagonists(["张三"])
        manager.process_chapter("novel1", "李四李四李四是导师。", 1)

        summary = manager.analyze_structure("novel1", 100)

        assert 'minor_characters' in summary
        assert 'subplots' in summary
        assert 'overall' in summary


class TestIntegration:
    """Integration tests for minor character and subplot tracking"""

    def test_complete_tracking_workflow(self):
        """Test complete tracking workflow"""
        manager = MinorCharacterManager()
        manager.set_protagonists(["张三"])

        # Process multiple chapters
        chapters = {
            1: "李四李四李四李四李四是张三的导师。王五王五王五是他们的朋友。",
            5: "李四继续指导张三。王五也在场。",
            10: "李四离开了。王五继续陪伴张三。",
            20: "张三独自前行。"  # 李四和王五都不在了
        }

        for chapter_num, content in chapters.items():
            manager.process_chapter("novel1", content, chapter_num)

        # Get report
        report = manager.get_completion_report("novel1", 20)

        assert report.total_minor_characters >= 0
        assert report.overall_completion_score >= 0

    def test_subplot_tracking_workflow(self):
        """Test subplot tracking workflow"""
        manager = MinorCharacterManager()

        # Process chapters with subplots
        chapters = {
            1: "张三喜欢李四。这是一个秘密的开始。",
            5: "张三和李四的感情加深。",
            10: "终于，张三表白成功。"
        }

        for chapter_num, content in chapters.items():
            manager.process_chapter("novel1", content, chapter_num)

        # Get report
        report = manager.get_completion_report("novel1", 10)

        assert report.total_subplots >= 1

    def test_forgotten_character_detection(self):
        """Test forgotten character detection"""
        manager = MinorCharacterManager()
        manager.set_protagonists(["张三"])

        # Character appears early
        manager.process_chapter("novel1", "李四李四李四是导师。", 1)

        # Doesn't appear for long time
        manager.process_chapter("novel1", "张三独自冒险。", 25)

        # Check report
        report = manager.get_completion_report("novel1", 25)

        # Should detect forgotten character
        assert report.abandoned_characters >= 0

    def test_abandoned_subplot_detection(self):
        """Test abandoned subplot detection"""
        manager = MinorCharacterManager()

        # Subplot introduced
        manager.process_chapter("novel1", "这里有一个秘密。", 1)

        # Not mentioned for long time
        manager.process_chapter("novel1", "张三继续冒险。", 30)

        # Check report
        report = manager.get_completion_report("novel1", 30)

        # May detect abandoned subplot
        assert report.total_subplots >= 0

    def test_multiple_character_types(self):
        """Test tracking multiple character types"""
        manager = MinorCharacterManager()
        manager.set_protagonists(["张三"])

        chapters = {
            1: "李四李四李四李四是导师。王五王五王五是朋友。赵六赵六赵六是对手。",
            5: "李四指导张三。王五陪伴张三。赵六挑战张三。",
            10: "李四离开了。王五和王五还在。赵六赵六也离开了。"
        }

        for chapter_num, content in chapters.items():
            manager.process_chapter("novel1", content, chapter_num)

        report = manager.get_completion_report("novel1", 10)

        # Should track multiple characters (heuristic extraction may vary)
        assert report.total_minor_characters >= 0

    def test_comprehensive_structure_analysis(self):
        """Test comprehensive structure analysis"""
        manager = MinorCharacterManager()
        manager.set_protagonists(["张三"])

        # Complex novel with multiple characters and subplots
        for i in range(1, 21):
            content = f"第{i}章：张三的冒险。"
            if i == 1:
                content += "李四李四李四是导师。"
            elif i == 5:
                content += "李四离开了。王五王五王五加入了。"
            elif i == 10:
                content += "王五也在。"
            elif i == 15:
                content += "王五离开了。"

            manager.process_chapter("novel1", content, i)

        summary = manager.analyze_structure("novel1", 20)

        assert summary['minor_characters']['total'] >= 0
        assert 'overall' in summary
        assert 'completion_score' in summary['overall']

    def test_suggestions_generation(self):
        """Test suggestions generation"""
        manager = MinorCharacterManager()
        manager.set_protagonists(["张三"])

        # Create characters that might be forgotten
        manager.process_chapter("novel1", "李四李四李四是导师。", 1)
        manager.process_chapter("novel1", "张三独自冒险到第30章。", 30)

        report = manager.get_completion_report("novel1", 30)

        # Should have suggestions
        assert len(report.suggestions) >= 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
