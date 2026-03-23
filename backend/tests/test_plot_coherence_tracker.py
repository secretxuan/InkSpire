"""
Tests for Plot Coherence Tracking System

Round 194: 情节连贯性追踪系统
"""

import pytest
from app.services.plot_coherence_tracker import (
    ForeshadowingLifecycleManager,
    CharacterRelationshipGraph,
    TimelineValidator,
    PlotDependencyAnalyzer,
    PlotCoherenceTracker,
    ForeshadowingStatus,
    RelationshipType,
    TimelineEventType,
    ForeshadowingElement,
    RelationshipEdge,
    TimelineEvent,
    PlotDependencyNode,
    CoherenceReport
)


class TestEnums:
    """Test enums"""

    def test_foreshadowing_status(self):
        """Test ForeshadowingStatus enum"""
        assert ForeshadowingStatus.PLANTED == "planted"
        assert ForeshadowingStatus.PAID_OFF == "paid_off"
        assert ForeshadowingStatus.ABANDONED == "abandoned"

    def test_relationship_type(self):
        """Test RelationshipType enum"""
        assert RelationshipType.ALLY == "ally"
        assert RelationshipType.ENEMY == "enemy"
        assert RelationshipType.MENTOR == "mentor"
        assert RelationshipType.ROMANTIC == "romantic"

    def test_timeline_event_type(self):
        """Test TimelineEventType enum"""
        assert TimelineEventType.MEETING == "meeting"
        assert TimelineEventType.BATTLE == "battle"
        assert TimelineEventType.DEATH == "death"


class TestDataclasses:
    """Test dataclasses"""

    def test_foreshadowing_element(self):
        """Test ForeshadowingElement dataclass"""
        element = ForeshadowingElement(
            element_id="test_foreshadow",
            description="A mysterious sword",
            planted_chapter=1,
            planted_content="张三发现了一把神秘的剑。"
        )

        assert element.element_id == "test_foreshadow"
        assert element.status == ForeshadowingStatus.PLANTED
        assert element.planted_chapter == 1

    def test_relationship_edge(self):
        """Test RelationshipEdge dataclass"""
        edge = RelationshipEdge(
            character_a="张三",
            character_b="李四",
            relationship_type=RelationshipType.FRIEND,
            strength=0.8
        )

        assert edge.character_a == "张三"
        assert edge.character_b == "李四"
        assert edge.relationship_type == RelationshipType.FRIEND

    def test_timeline_event(self):
        """Test TimelineEvent dataclass"""
        event = TimelineEvent(
            event_id="event_1",
            event_type=TimelineEventType.MEETING,
            description="张三遇见李四",
            chapter_number=1
        )

        assert event.event_id == "event_1"
        assert event.event_type == TimelineEventType.MEETING

    def test_plot_dependency_node(self):
        """Test PlotDependencyNode dataclass"""
        node = PlotDependencyNode(
            node_id="node_1",
            node_type="conflict",
            description="张三与李四的冲突",
            chapter_number=1
        )

        assert node.node_id == "node_1"
        assert node.node_type == "conflict"

    def test_coherence_report(self):
        """Test CoherenceReport dataclass"""
        report = CoherenceReport(
            total_score=0.8,
            foreshadowing_score=0.7,
            planted_count=5,
            paid_off_count=3,
            abandoned_count=0
        )

        assert report.total_score == 0.8
        assert report.foreshadowing_score == 0.7


class TestForeshadowingLifecycleManager:
    """Test ForeshadowingLifecycleManager"""

    @pytest.fixture
    def manager(self):
        return ForeshadowingLifecycleManager()

    def test_init(self, manager):
        """Test initialization"""
        assert manager.foreshadowings is not None
        assert manager.chapter_foreshadowings is not None

    def test_plant_foreshadowing(self, manager):
        """Test planting foreshadowing"""
        element = manager.plant_foreshadowing(
            element_id="sword_mystery",
            description="神秘剑术",
            chapter=1,
            content="张三发现了一本神秘的剑谱",
            importance=0.8
        )

        assert element.element_id == "sword_mystery"
        assert element.status == ForeshadowingStatus.PLANTED
        assert element.planted_chapter == 1
        assert element.importance == 0.8

    def test_develop_foreshadowing(self, manager):
        """Test developing foreshadowing"""
        manager.plant_foreshadowing("test", "测试", 1, "内容")

        manager.develop_foreshadowing(
            "test",
            chapter=5,
            note="剑术有了新的进展"
        )

        element = manager.foreshadowings["test"]
        assert element.status == ForeshadowingStatus.DEVELOPING
        assert 5 in element.developed_chapters
        assert len(element.development_notes) > 0

    def test_payoff_foreshadowing(self, manager):
        """Test paying off foreshadowing"""
        manager.plant_foreshadowing("test", "测试", 1, "内容")

        manager.payoff_foreshadowing(
            "test",
            chapter=10,
            content="原来剑术是祖师留下的",
            quality=0.9
        )

        element = manager.foreshadowings["test"]
        assert element.status == ForeshadowingStatus.PAID_OFF
        assert element.payoff_chapter == 10
        assert element.payoff_quality == 0.9

    def test_detect_foreshadowing_in_content(self, manager):
        """Test detecting foreshadowing in content"""
        content = "张三发现了一个神秘的盒子，里面藏着秘密。"

        detected = manager.detect_foreshadowing_in_content(chapter=1, content=content)

        assert len(detected) > 0
        assert any("神秘" in elem.description for elem in detected)

    def test_check_overdue_foreshadowings(self, manager):
        """Test checking overdue foreshadowings"""
        manager.plant_foreshadowing("test", "测试", 1, "内容", importance=0.9)

        overdue = manager.check_overdue_foreshadowings(current_chapter=25)

        # High importance foreshadowing should be overdue after 20+ chapters
        assert len(overdue) > 0
        assert overdue[0].urgency > 0.7

    def test_get_abandoned_foreshadowings(self, manager):
        """Test getting abandoned foreshadowings"""
        manager.plant_foreshadowing("test", "测试", 1, "内容")

        abandoned = manager.get_abandoned_foreshadowings(current_chapter=60)

        assert len(abandoned) > 0
        assert abandoned[0].status == ForeshadowingStatus.ABANDONED

    def test_foreshadowing_lifecycle(self, manager):
        """Test complete foreshadowing lifecycle"""
        # Plant
        element = manager.plant_foreshadowing("test", "测试", 1, "内容")
        assert element.status == ForeshadowingStatus.PLANTED

        # Develop
        manager.develop_foreshadowing("test", 5, "发展")
        assert manager.foreshadowings["test"].status == ForeshadowingStatus.DEVELOPING

        # Payoff
        manager.payoff_foreshadowing("test", 10, "回收", 0.8)
        assert manager.foreshadowings["test"].status == ForeshadowingStatus.PAID_OFF

    def test_multiple_foreshadowings(self, manager):
        """Test managing multiple foreshadowings"""
        manager.plant_foreshadowing("f1", "伏笔1", 1, "内容1", importance=0.9)
        manager.plant_foreshadowing("f2", "伏笔2", 5, "内容2", importance=0.5)
        manager.plant_foreshadowing("f3", "伏笔3", 10, "内容3", importance=0.7)

        assert len(manager.foreshadowings) == 3

        # Pay off one
        manager.payoff_foreshadowing("f2", 15, "回收2", 0.8)

        paid_off = sum(1 for f in manager.foreshadowings.values()
                      if f.status == ForeshadowingStatus.PAID_OFF)
        assert paid_off == 1


class TestCharacterRelationshipGraph:
    """Test CharacterRelationshipGraph"""

    @pytest.fixture
    def graph(self):
        return CharacterRelationshipGraph()

    def test_init(self, graph):
        """Test initialization"""
        assert graph.nodes is not None
        assert graph.edges is not None

    def test_add_character(self, graph):
        """Test adding character"""
        graph.add_character("张三", chapter=1)

        assert "张三" in graph.nodes
        assert 1 in graph.character_appearances["张三"]

    def test_add_relationship(self, graph):
        """Test adding relationship"""
        edge = graph.add_relationship(
            character_a="张三",
            character_b="李四",
            relationship_type=RelationshipType.FRIEND,
            chapter=1,
            strength=0.8,
            description="好朋友"
        )

        assert edge.character_a == "张三"
        assert edge.character_b == "李四"
        assert edge.relationship_type == RelationshipType.FRIEND

    def test_get_relationship(self, graph):
        """Test getting relationship"""
        graph.add_relationship("张三", "李四", RelationshipType.ALLY, 1)

        relationship = graph.get_relationship("张三", "李四")

        assert relationship is not None
        assert relationship.relationship_type == RelationshipType.ALLY

    def test_get_character_relationships(self, graph):
        """Test getting all relationships for a character"""
        graph.add_relationship("张三", "李四", RelationshipType.FRIEND, 1)
        graph.add_relationship("张三", "王五", RelationshipType.ENEMY, 2)

        relationships = graph.get_character_relationships("张三")

        assert len(relationships) == 2

    def test_update_relationship(self, graph):
        """Test updating existing relationship"""
        graph.add_relationship("张三", "李四", RelationshipType.FRIEND, 1)

        # Update to enemy
        updated_edge = graph.add_relationship(
            "张三",
            "李四",
            RelationshipType.ENEMY,
            chapter=10,
            description="背叛"
        )

        assert updated_edge.relationship_type == RelationshipType.ENEMY
        assert 10 in updated_edge.changed_chapters

    def test_calculate_relationship_consistency(self, graph):
        """Test calculating relationship consistency"""
        # Stable relationships
        graph.add_relationship("张三", "李四", RelationshipType.FRIEND, 1)
        graph.add_relationship("李四", "王五", RelationshipType.ALLY, 2)

        consistency = graph.calculate_relationship_consistency()

        assert 0.0 <= consistency <= 1.0
        assert consistency > 0.5  # Should be high with stable relationships

    def test_relationship_changes_reduce_consistency(self, graph):
        """Test that relationship changes reduce consistency"""
        # Add relationship with many changes
        edge = graph.add_relationship("张三", "李四", RelationshipType.FRIEND, 1)
        for i in range(2, 10):
            graph.add_relationship("张三", "李四", RelationshipType.ENEMY, i)

        consistency = graph.calculate_relationship_consistency()

        # Should be lower due to frequent changes
        assert consistency < 0.8


class TestTimelineValidator:
    """Test TimelineValidator"""

    @pytest.fixture
    def validator(self):
        return TimelineValidator()

    def test_init(self, validator):
        """Test initialization"""
        assert validator.events is not None
        assert validator.chapter_events is not None

    def test_add_event(self, validator):
        """Test adding event"""
        event = validator.add_event(
            event_id="meeting_1",
            event_type=TimelineEventType.MEETING,
            description="张三遇见李四",
            chapter=1,
            characters={"张三", "李四"}
        )

        assert event.event_id == "meeting_1"
        assert event.event_type == TimelineEventType.MEETING
        assert "张三" in event.characters_involved

    def test_detect_events_in_content(self, validator):
        """Test detecting events in content"""
        content = "张三在路上遇到了李四，两人一见如故。"

        events = validator.detect_events_in_content(chapter=1, content=content)

        assert len(events) > 0
        assert events[0].event_type == TimelineEventType.MEETING

    def test_detect_death_event(self, validator):
        """Test detecting death event"""
        content = "李四为了救大家英勇牺牲。"

        events = validator.detect_events_in_content(chapter=1, content=content)

        assert len(events) > 0
        assert events[0].event_type == TimelineEventType.DEATH

    def test_detect_battle_event(self, validator):
        """Test detecting battle event"""
        content = "张三与敌人展开激烈的战斗。"

        events = validator.detect_events_in_content(chapter=1, content=content)

        assert len(events) > 0
        assert events[0].event_type == TimelineEventType.BATTLE

    def test_validate_timeline_death_before_appearance(self, validator):
        """Test timeline validation: death before later appearance"""
        # Character dies in chapter 5
        validator.add_event(
            "death_1",
            TimelineEventType.DEATH,
            "李四死亡",
            5,
            characters={"李四"}
        )

        # Character appears again in chapter 10
        validator.add_event(
            "meeting_2",
            TimelineEventType.MEETING,
            "李四出现",
            10,
            characters={"李四"}
        )

        violations = validator.validate_timeline()

        # Should detect the inconsistency
        assert len(violations) > 0
        assert "李四" in violations[0]

    def test_extract_temporal_flow(self, validator):
        """Test extracting temporal markers"""
        content = "三天后，张三来到了青云山。当晚，他发现了秘密。"

        markers = validator.extract_temporal_flow(content)

        assert "天后" in markers
        assert "当晚" in markers


class TestPlotDependencyAnalyzer:
    """Test PlotDependencyAnalyzer"""

    @pytest.fixture
    def analyzer(self):
        return PlotDependencyAnalyzer()

    def test_init(self, analyzer):
        """Test initialization"""
        assert analyzer.nodes is not None
        assert analyzer.chapter_nodes is not None

    def test_add_node(self, analyzer):
        """Test adding plot node"""
        node = analyzer.add_node(
            node_id="conflict_1",
            node_type="conflict",
            description="张三与李四的冲突",
            chapter=1
        )

        assert node.node_id == "conflict_1"
        assert node.node_type == "conflict"

    def test_add_node_with_dependencies(self, analyzer):
        """Test adding node with dependencies"""
        analyzer.add_node("node_1", "event", "事件1", 1)
        node2 = analyzer.add_node(
            "node_2",
            "event",
            "事件2",
            chapter=2,
            depends_on=["node_1"]
        )

        assert "node_1" in node2.depends_on
        assert "node_2" in analyzer.nodes["node_1"].enables

    def test_detect_plot_nodes(self, analyzer):
        """Test detecting plot nodes in content"""
        content = "张三与李四发生了激烈的冲突，双方都不肯退让。"

        nodes = analyzer.detect_plot_nodes(chapter=1, content=content)

        assert len(nodes) > 0
        assert nodes[0].node_type == "conflict"

    def test_detect_revelation_node(self, analyzer):
        """Test detecting revelation node"""
        content = "真相终于被揭露，原来是李四背叛了大家。"

        nodes = analyzer.detect_plot_nodes(chapter=1, content=content)

        assert len(nodes) > 0
        assert nodes[0].node_type == "revelation"

    def test_detect_resolution_node(self, analyzer):
        """Test detecting resolution node"""
        content = "经过调解，问题终于得到了解决。"

        nodes = analyzer.detect_plot_nodes(chapter=1, content=content)

        assert len(nodes) > 0
        assert nodes[0].node_type == "resolution"

    def test_analyze_dependencies_no_cycles(self, analyzer):
        """Test dependency analysis with no cycles"""
        analyzer.add_node("node_1", "event", "事件1", 1)
        analyzer.add_node("node_2", "event", "事件2", 2, depends_on=["node_1"])
        analyzer.add_node("node_3", "event", "事件3", 3, depends_on=["node_2"])

        issues = analyzer.analyze_dependencies()

        assert len(issues) == 0

    def test_analyze_dependencies_with_cycles(self, analyzer):
        """Test dependency analysis with circular dependencies"""
        analyzer.add_node("node_1", "event", "事件1", 1, depends_on=["node_3"])
        analyzer.add_node("node_2", "event", "事件2", 2, depends_on=["node_1"])
        analyzer.add_node("node_3", "event", "事件3", 3, depends_on=["node_2"])

        issues = analyzer.analyze_dependencies()

        # Should detect circular dependency
        assert len(issues) > 0
        assert "Circular" in issues[0]

    def test_calculate_logical_consistency(self, analyzer):
        """Test calculating logical consistency"""
        analyzer.add_node("node_1", "event", "事件1", 1)
        analyzer.add_node("node_2", "event", "事件2", 2, depends_on=["node_1"])

        consistency = analyzer.calculate_logical_consistency()

        assert 0.0 <= consistency <= 1.0
        assert consistency > 0.5  # Should be high without issues


class TestPlotCoherenceTracker:
    """Test PlotCoherenceTracker"""

    @pytest.fixture
    def tracker(self):
        return PlotCoherenceTracker()

    def test_init(self, tracker):
        """Test initialization"""
        assert tracker.foreshadowing_manager is not None
        assert tracker.relationship_graph is not None
        assert tracker.timeline_validator is not None
        assert tracker.dependency_analyzer is not None

    def test_process_chapter(self, tracker):
        """Test processing a chapter"""
        content = """
        张三在路上遇到了李四，两人一见如故，成为了朋友。
        神秘的是，张三身上带着一把古老的剑，似乎隐藏着什么秘密。
        """

        report = tracker.process_chapter(chapter_number=1, content=content)

        assert isinstance(report, CoherenceReport)
        assert report.total_score >= 0.0

    def test_generate_coherence_report(self, tracker):
        """Test generating coherence report"""
        report = tracker.generate_coherence_report()

        assert isinstance(report, CoherenceReport)
        assert 0.0 <= report.total_score <= 1.0
        assert 0.0 <= report.foreshadowing_score <= 1.0
        assert 0.0 <= report.relationship_consistency <= 1.0
        assert 0.0 <= report.timeline_consistency <= 1.0
        assert 0.0 <= report.plot_logic_score <= 1.0

    def test_get_foreshadowing_summary(self, tracker):
        """Test getting foreshadowing summary"""
        tracker.foreshadowing_manager.plant_foreshadowing("f1", "伏笔1", 1, "内容")
        tracker.foreshadowing_manager.payoff_foreshadowing("f1", 5, "回收", 0.8)

        summary = tracker.get_foreshadowing_summary()

        assert summary["total"] == 1
        assert summary["paid_off"] == 1

    def test_get_relationship_graph_summary(self, tracker):
        """Test getting relationship graph summary"""
        tracker.relationship_graph.add_relationship(
            "张三", "李四", RelationshipType.FRIEND, 1
        )

        summary = tracker.get_relationship_graph_summary()

        assert summary["characters"] == 2
        assert summary["relationships"] == 1


class TestIntegration:
    """Integration tests for plot coherence tracker"""

    def test_complete_plot_tracking_workflow(self):
        """Test complete plot tracking workflow"""
        tracker = PlotCoherenceTracker()

        # Manually add relationship first
        tracker.relationship_graph.add_relationship(
            "张三", "李四", RelationshipType.FRIEND, 1
        )

        # Chapter 1: Plant foreshadowing, introduce characters
        content1 = """
        张三开始了他的冒险之旅。在出发前，师父给了他一把神秘的剑，
        告诉他这把剑藏着重要的秘密。
        在路上，张三遇到了李四，两人成为了朋友。
        """

        report1 = tracker.process_chapter(1, content1)

        assert report1.planted_count >= 1
        assert report1.total_relationships >= 1

        # Chapter 5: Develop foreshadowing
        content5 = """
        张三在战斗中使用了那把神秘的剑，剑身散发出奇异的光芒。
        剑中的秘密似乎即将被揭开。
        """

        tracker.foreshadowing_manager.develop_foreshadowing(
            list(tracker.foreshadowing_manager.foreshadowings.keys())[0],
            chapter=5,
            note="剑显示了神秘力量"
        )

        report5 = tracker.process_chapter(5, content5)

        # Chapter 10: Payoff foreshadowing
        content10 = """
        真相终于大白，原来这把剑是祖师留下的传承，
        只有有缘人才能发挥它的真正力量。
        张三就是那个有缘人。
        """

        foreshadowing_id = list(tracker.foreshadowing_manager.foreshadowings.keys())[0]
        tracker.foreshadowing_manager.payoff_foreshadowing(
            foreshadowing_id,
            chapter=10,
            content="剑是祖师传承",
            quality=0.9
        )

        report10 = tracker.process_chapter(10, content10)

        # Should have paid off foreshadowing
        assert report10.paid_off_count >= 1
        assert report10.foreshadowing_score > 0.0

    def test_character_relationship_evolution(self):
        """Test character relationship evolution over time"""
        graph = CharacterRelationshipGraph()

        # Chapter 1: Friends
        graph.add_relationship("张三", "李四", RelationshipType.FRIEND, 1)

        # Chapter 10: Betrayal - become enemies
        graph.add_relationship("张三", "李四", RelationshipType.ENEMY, 10)

        # Chapter 20: Reconciliation - become allies
        graph.add_relationship("张三", "李四", RelationshipType.ALLY, 20)

        relationship = graph.get_relationship("张三", "李四")

        assert relationship.relationship_type == RelationshipType.ALLY
        assert len(relationship.changed_chapters) == 2  # Two changes
        assert len(relationship.change_history) == 2

    def test_timeline_with_death(self):
        """Test timeline validation with character death"""
        validator = TimelineValidator()

        # Chapter 1: Character appears
        validator.add_event(
            "birth_1",
            TimelineEventType.MEETING,
            "李四登场",
            1,
            characters={"李四"}
        )

        # Chapter 50: Character dies
        validator.add_event(
            "death_1",
            TimelineEventType.DEATH,
            "李四死亡",
            50,
            characters={"李四"}
        )

        # Chapter 60: Character should not appear
        validator.add_event(
            "event_late",
            TimelineEventType.MEETING,
            "李四出现",  # This is inconsistent
            60,
            characters={"李四"}
        )

        violations = validator.validate_timeline()

        assert len(violations) > 0

    def test_complex_plot_dependencies(self):
        """Test complex plot dependency graph"""
        analyzer = PlotDependencyAnalyzer()

        # Create dependency chain
        analyzer.add_node("discover_sword", "revelation", "发现剑", 1)
        analyzer.add_node("learn_secret", "revelation", "学习秘密", 5, depends_on=["discover_sword"])
        analyzer.add_node("master_skill", "transformation", "掌握技能", 10, depends_on=["learn_secret"])
        analyzer.add_node("defeat_enemy", "resolution", "击败敌人", 15, depends_on=["master_skill"])

        # Should have no issues
        issues = analyzer.analyze_dependencies()
        assert len(issues) == 0

        # All nodes should be connected
        assert analyzer.nodes["defeat_enemy"].depends_on == ["master_skill"]
        assert "defeat_enemy" in analyzer.nodes["master_skill"].enables

    def test_overdue_foreshadowing_detection(self):
        """Test detection of overdue foreshadowings"""
        tracker = PlotCoherenceTracker()

        # Plant important foreshadowing early
        tracker.foreshadowing_manager.plant_foreshadowing(
            "mystery_box",
            "神秘盒子",
            chapter=1,
            content="张三发现了一个神秘的盒子",
            importance=0.9
        )

        # Process 30 chapters later without payoff
        for i in range(2, 31):
            tracker.process_chapter(i, f"第{i}章内容")

        report = tracker.generate_coherence_report()

        # Should detect overdue foreshadowing
        assert len(report.overdue_foreshadowings) > 0
        assert any("盒子" in rec for rec in report.recommendations)

    def test_multi_chapter_coherence_tracking(self):
        """Test tracking coherence across multiple chapters"""
        tracker = PlotCoherenceTracker()

        # Process 20 chapters with various plot elements
        chapters = [
            (1, "张三开始冒险，得到神秘剑。"),
            (5, "张三与李四成为朋友。"),
            (10, "张三与敌人战斗，剑显示出力量。"),
            (15, "李四背叛张三，两人成为敌人。"),
            (20, "张三掌握剑的真正力量，击败敌人。")
        ]

        for chapter_num, content in chapters:
            tracker.process_chapter(chapter_num, content)

        # Manually add relationships to track
        tracker.relationship_graph.add_relationship("张三", "李四", RelationshipType.FRIEND, 5)
        tracker.relationship_graph.add_relationship("张三", "李四", RelationshipType.ENEMY, 15)

        report = tracker.generate_coherence_report()

        # Should have tracked all elements
        assert report.planted_count >= 1
        assert report.total_relationships >= 1
        assert report.total_events >= 0

        # Score should be reasonable
        assert 0.0 <= report.total_score <= 1.0

    def test_foreshadowing_with_high_importance(self):
        """Test that high importance foreshadowings are prioritized"""
        manager = ForeshadowingLifecycleManager()

        # Plant high importance foreshadowing
        manager.plant_foreshadowing(
            "main_mystery",
            "主线谜题",
            chapter=1,
            content="核心谜题",
            importance=1.0
        )

        # Plant low importance foreshadowing
        manager.plant_foreshadowing(
            "minor_detail",
            "次要细节",
            chapter=1,
            content="小细节",
            importance=0.3
        )

        overdue = manager.check_overdue_foreshadowings(current_chapter=15)

        # High importance should have higher urgency
        main_mystery = next(f for f in manager.foreshadowings.values() if f.element_id == "main_mystery")
        minor_detail = next(f for f in manager.foreshadowings.values() if f.element_id == "minor_detail")

        assert main_mystery.urgency > minor_detail.urgency

    def test_relationship_sentiment_tracking(self):
        """Test relationship sentiment tracking"""
        graph = CharacterRelationshipGraph()

        # Positive relationship
        edge1 = graph.add_relationship(
            "张三",
            "李四",
            RelationshipType.FRIEND,
            chapter=1,
            sentiment=0.8
        )

        # Negative relationship
        edge2 = graph.add_relationship(
            "张三",
            "王五",
            RelationshipType.ENEMY,
            chapter=1,
            sentiment=-0.7
        )

        assert edge1.sentiment > 0
        assert edge2.sentiment < 0

    def test_comprehensive_coherence_report(self):
        """Test comprehensive coherence report generation"""
        tracker = PlotCoherenceTracker()

        # Add various elements
        tracker.foreshadowing_manager.plant_foreshadowing("f1", "伏笔1", 1, "内容", importance=0.8)
        tracker.foreshadowing_manager.payoff_foreshadowing("f1", 10, "回收", 0.9)

        tracker.relationship_graph.add_relationship("张三", "李四", RelationshipType.FRIEND, 1)

        tracker.timeline_validator.add_event(
            "event1",
            TimelineEventType.MEETING,
            "相遇",
            1,
            characters={"张三", "李四"}
        )

        tracker.dependency_analyzer.add_node("node1", "event", "事件1", 1)

        report = tracker.generate_coherence_report()

        # Verify all metrics are calculated
        assert report.foreshadowing_score >= 0.0
        assert report.relationship_consistency >= 0.0
        assert report.timeline_consistency >= 0.0
        assert report.plot_logic_score >= 0.0
        assert report.total_score >= 0.0

        # Verify counts
        assert report.planted_count == 1
        assert report.paid_off_count == 1
        assert report.total_relationships == 1
        assert report.total_events == 1
        assert report.total_nodes == 1


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
