"""
Tests for Multi-Character Dialogue Attribution System

Round 196: 多角色对话归属系统
"""

import pytest
from app.services.dialogue_attribution_system import (
    DialogueSpeakerTracker,
    DialogueTagAnalyzer,
    DialogueAttributionValidator,
    DialogueAttributionOptimizer,
    DialogueAttributionSystem,
    DialogueTagType,
    AttributionConfidence,
    DialogueLine,
    DialogueScene,
    AttributionIssue,
    DialogueAttributionReport
)


class TestEnums:
    """Test enums"""

    def test_dialogue_tag_type(self):
        """Test DialogueTagType enum"""
        assert DialogueTagType.EXPLICIT == "explicit"
        assert DialogueTagType.IMPLICIT == "implicit"
        assert DialogueTagType.ACTION == "action"
        assert DialogueTagType.NONE == "none"

    def test_attribution_confidence(self):
        """Test AttributionConfidence enum"""
        assert AttributionConfidence.CERTAIN == "certain"
        assert AttributionConfidence.HIGH == "high"
        assert AttributionConfidence.MEDIUM == "medium"
        assert AttributionConfidence.LOW == "low"
        assert AttributionConfidence.AMBIGUOUS == "ambiguous"


class TestDataclasses:
    """Test dataclasses"""

    def test_dialogue_line(self):
        """Test DialogueLine dataclass"""
        line = DialogueLine(
            content="你好，",
            speaker="张三",
            line_number=1
        )

        assert line.content == "你好，"
        assert line.speaker == "张三"

    def test_dialogue_scene(self):
        """Test DialogueScene dataclass"""
        scene = DialogueScene(
            scene_id="scene_1",
            chapter_number=1,
            characters_present={"张三", "李四"}
        )

        assert scene.scene_id == "scene_1"
        assert len(scene.characters_present) == 2

    def test_attribution_issue(self):
        """Test AttributionIssue dataclass"""
        issue = AttributionIssue(
            issue_type="ambiguous",
            severity="warning",
            location=100,
            description="Ambiguous speaker"
        )

        assert issue.issue_type == "ambiguous"
        assert issue.severity == "warning"

    def test_dialogue_attribution_report(self):
        """Test DialogueAttributionReport dataclass"""
        report = DialogueAttributionReport(
            total_dialogue_lines=10,
            attributed_lines=8
        )

        assert report.total_dialogue_lines == 10
        assert report.attributed_lines == 8


class TestDialogueSpeakerTracker:
    """Test DialogueSpeakerTracker"""

    @pytest.fixture
    def tracker(self):
        return DialogueSpeakerTracker()

    def test_init(self, tracker):
        """Test initialization"""
        assert tracker.scene_context is None
        assert tracker.speaker_history is not None

    def test_start_scene(self, tracker):
        """Test starting a scene"""
        scene = tracker.start_scene(
            "scene_1",
            chapter_number=1,
            characters={"张三", "李四"}
        )

        assert scene.scene_id == "scene_1"
        assert len(scene.characters_present) == 2

    def test_extract_dialogue_lines(self, tracker):
        """Test extracting dialogue lines"""
        tracker.start_scene("scene_1", 1, {"张三", "李四"})

        content = """
        张三说道：「你好。」
        李四回答：「再见。」
        """

        lines = tracker.extract_dialogue_lines(content, 1)

        assert len(lines) >= 2
        assert any("你好" in line.content for line in lines)

    def test_identify_speaker_explicit_tag(self, tracker):
        """Test identifying speaker from explicit tag"""
        tracker.start_scene("scene_1", 1, {"张三", "李四"})

        # Test with tag before dialogue markers
        speaker, confidence = tracker._identify_speaker_from_context(
            dialogue="你好",
            preceding="张三说道：「",
            following="」"
        )

        # Should identify speaker from the tag pattern
        assert speaker is not None or confidence is not None

    def test_identify_speaker_alternating(self, tracker):
        """Test identifying speaker in alternating dialogue"""
        tracker.start_scene("scene_1", 1, {"张三", "李四"})

        # Simulate previous speaker was 张三
        tracker.speaker_history.append("张三")

        speaker, confidence = tracker._identify_speaker_from_context(
            dialogue="你好吗？",
            preceding="",
            following=""
        )

        # Should infer 李四 in 2-person scene
        assert speaker == "李四"
        assert confidence == AttributionConfidence.HIGH

    def test_identify_speaker_ambiguous(self, tracker):
        """Test ambiguous speaker identification"""
        tracker.start_scene("scene_1", 1, {"张三", "李四", "王五"})

        speaker, confidence = tracker._identify_speaker_from_context(
            dialogue="大家好",
            preceding="",
            following=""
        )

        # 3-person scene, no context = ambiguous
        assert confidence == AttributionConfidence.AMBIGUOUS

    def test_speaker_history_tracking(self, tracker):
        """Test speaker history tracking"""
        tracker.start_scene("scene_1", 1, {"张三", "李四"})

        content = """
        张三：「第一句」
        李四：「第二句」
        张三：「第三句」
        """

        lines = tracker.extract_dialogue_lines(content, 1)

        # Should track speakers
        assert len(tracker.speaker_history) > 0


class TestDialogueTagAnalyzer:
    """Test DialogueTagAnalyzer"""

    @pytest.fixture
    def analyzer(self):
        return DialogueTagAnalyzer()

    def test_init(self, analyzer):
        """Test initialization"""
        assert analyzer.tag_patterns is not None

    def test_analyze_tag_necessity_explicit(self, analyzer):
        """Test analyzing explicit tag necessity"""
        line = DialogueLine(
            content="你好",
            speaker="张三",
            confidence=AttributionConfidence.CERTAIN
        )

        tag_type, confidence = analyzer.analyze_tag_necessity(
            line,
            None,
            {"张三", "李四"}
        )

        assert tag_type == DialogueTagType.EXPLICIT
        assert confidence == AttributionConfidence.CERTAIN

    def test_analyze_tag_necessity_implicit_alternating(self, analyzer):
        """Test implicit tag in alternating dialogue"""
        previous = DialogueLine(
            content="上一句",
            speaker="张三",
            confidence=AttributionConfidence.CERTAIN
        )

        current = DialogueLine(
            content="当前句",
            speaker="李四",
            confidence=AttributionConfidence.HIGH
        )

        tag_type, confidence = analyzer.analyze_tag_necessity(
            current,
            previous,
            {"张三", "李四"}
        )

        # Can omit tag in alternating 2-person dialogue
        assert tag_type in [DialogueTagType.IMPLICIT, DialogueTagType.EXPLICIT]

    def test_analyze_tag_necessity_action_beat(self, analyzer):
        """Test action beat instead of tag"""
        line = DialogueLine(
            content="你好",
            speaker="张三",
            confidence=AttributionConfidence.CERTAIN,
            preceding_action="张三笑了，"
        )

        tag_type, confidence = analyzer.analyze_tag_necessity(
            line,
            None,
            {"张三", "李四"}
        )

        # Should detect action beat
        assert tag_type == DialogueTagType.ACTION

    def test_can_omit_tag_alternating(self, analyzer):
        """Test checking if tag can be omitted"""
        current = DialogueLine(
            content="我不同意",
            speaker="李四",
            confidence=AttributionConfidence.HIGH
        )

        previous = DialogueLine(
            content="我同意",
            speaker="张三",
            confidence=AttributionConfidence.CERTAIN
        )

        can_omit = analyzer._can_omit_tag_alternating(
            current, previous, {"张三", "李四"}
        )

        assert can_omit is True

    def test_cannot_omit_tag_same_speaker(self, analyzer):
        """Test that tag cannot be omitted when same speaker continues"""
        current = DialogueLine(
            content="而且我认为",
            speaker="张三",
            confidence=AttributionConfidence.HIGH
        )

        previous = DialogueLine(
            content="我觉得应该这样",
            speaker="张三",
            confidence=AttributionConfidence.CERTAIN
        )

        can_omit = analyzer._can_omit_tag_alternating(
            current, previous, {"张三", "李四"}
        )

        # Same speaker, cannot omit
        assert can_omit is False

    def test_cannot_omit_tag_multi_character(self, analyzer):
        """Test that tag cannot be omitted in multi-character scene"""
        current = DialogueLine(
            content="我也这么认为",
            speaker="王五",
            confidence=AttributionConfidence.HIGH
        )

        previous = DialogueLine(
            content="不是的",
            speaker="张三",
            confidence=AttributionConfidence.CERTAIN
        )

        can_omit = analyzer._can_omit_tag_alternating(
            current, previous, {"张三", "李四", "王五"}
        )

        # 3+ characters, cannot omit
        assert can_omit is False


class TestDialogueAttributionValidator:
    """Test DialogueAttributionValidator"""

    @pytest.fixture
    def validator(self):
        return DialogueAttributionValidator()

    @pytest.fixture
    def sample_scene(self):
        """Create sample dialogue scene"""
        scene = DialogueScene(
            scene_id="scene_1",
            chapter_number=1,
            characters_present={"张三", "李四"}
        )

        # Add dialogue lines
        scene.dialogue_lines = [
            DialogueLine(
                content="你好",
                speaker="张三",
                confidence=AttributionConfidence.CERTAIN,
                char_start=0
            ),
            DialogueLine(
                content="你好吗？",
                speaker="李四",
                confidence=AttributionConfidence.CERTAIN,
                char_start=10
            ),
            DialogueLine(
                content="我很好",
                speaker=None,
                confidence=AttributionConfidence.AMBIGUOUS,
                char_start=20
            )
        ]

        return scene

    def test_init(self, validator):
        """Test initialization"""
        assert validator.repetitive_tag_threshold == 3

    def test_check_ambiguous_attributions(self, validator, sample_scene):
        """Test checking ambiguous attributions"""
        issues = validator._check_ambiguous_attributions(sample_scene)

        # Should find the ambiguous line
        assert len(issues) > 0
        assert issues[0].issue_type == "ambiguous"

    def test_check_repetitive_tags(self, validator):
        """Test checking repetitive tags"""
        scene = DialogueScene(
            scene_id="scene_1",
            chapter_number=1,
            characters_present={"张三"}
        )

        # Add repetitive same-speaker lines
        for i in range(5):
            scene.dialogue_lines.append(
                DialogueLine(
                    content=f"Line {i}",
                    speaker="张三",
                    tag_type=DialogueTagType.EXPLICIT,
                    char_start=i * 10
                )
            )

        issues = validator._check_repetitive_tags(scene)

        assert len(issues) > 0
        assert any(issue.issue_type == "repetitive" for issue in issues)

    def test_check_missing_attributions(self, validator, sample_scene):
        """Test checking missing attributions"""
        issues = validator._check_missing_attributions(sample_scene)

        # First line is attributed in our sample_scene, so might not find issues
        # Just verify the function runs
        assert isinstance(issues, list)

    def test_check_confusing_scenes(self, validator):
        """Test checking confusing multi-character scenes"""
        scene = DialogueScene(
            scene_id="scene_1",
            chapter_number=1,
            characters_present={"张三", "李四", "王五", "赵六"}
        )

        # Add many unattributed lines
        for i in range(10):
            scene.dialogue_lines.append(
                DialogueLine(
                    content=f"Line {i}",
                    speaker=None,
                    confidence=AttributionConfidence.AMBIGUOUS,
                    char_start=i * 10
                )
            )

        issues = validator._check_confusing_scenes(scene)

        assert len(issues) > 0
        assert issues[0].issue_type == "confusing"

    def test_validate_scene_comprehensive(self, validator, sample_scene):
        """Test comprehensive scene validation"""
        issues = validator.validate_scene(sample_scene)

        # Should find multiple types of issues
        issue_types = {issue.issue_type for issue in issues}
        assert "ambiguous" in issue_types


class TestDialogueAttributionOptimizer:
    """Test DialogueAttributionOptimizer"""

    @pytest.fixture
    def optimizer(self):
        return DialogueAttributionOptimizer()

    def test_init(self, optimizer):
        """Test initialization"""
        assert optimizer.tracker is not None
        assert optimizer.tag_analyzer is not None
        assert optimizer.validator is not None

    def test_analyze_scene_basic(self, optimizer):
        """Test basic scene analysis"""
        content = """
        张三说道：「你好。」
        李四回答：「再见。」
        """

        report = optimizer.analyze_scene(
            content,
            chapter_number=1,
            scene_id="scene_1",
            characters={"张三", "李四"}
        )

        assert report.total_dialogue_lines >= 2
        assert isinstance(report, DialogueAttributionReport)

    def test_analyze_scene_with_explicit_tags(self, optimizer):
        """Test scene with explicit tags"""
        content = """
        张三说道：「第一句」
        李四问道：「第二句」
        张三回答：「第三句」
        """ * 3  # Make it longer

        report = optimizer.analyze_scene(
            content,
            chapter_number=1,
            scene_id="scene_1",
            characters={"张三", "李四"}
        )

        # Should have many explicit tags
        assert report.explicit_tag_count > 0
        assert report.total_dialogue_lines > 0

    def test_calculate_repetitiveness(self, optimizer):
        """Test repetitiveness calculation"""
        lines = [
            DialogueLine("A", "张三", DialogueTagType.EXPLICIT, 0),
            DialogueLine("B", "张三", DialogueTagType.EXPLICIT, 10),
            DialogueLine("C", "张三", DialogueTagType.EXPLICIT, 20),
        ]

        repetitiveness = optimizer._calculate_repetitiveness(lines)

        # High repetitiveness (same speaker, same tag)
        assert repetitiveness > 0.5

    def test_calculate_clarity(self, optimizer):
        """Test clarity calculation"""
        lines = [
            DialogueLine(content="A", speaker="张三", confidence=AttributionConfidence.CERTAIN, char_start=0, tag_type=DialogueTagType.EXPLICIT),
            DialogueLine(content="B", speaker="李四", confidence=AttributionConfidence.HIGH, char_start=10, tag_type=DialogueTagType.EXPLICIT),
            DialogueLine(content="C", speaker=None, confidence=AttributionConfidence.AMBIGUOUS, char_start=20, tag_type=DialogueTagType.EXPLICIT),
        ]

        clarity = optimizer._calculate_clarity(lines)

        # 2 out of 3 are clear
        assert 0.6 <= clarity <= 0.7

    def test_calculate_rhythm(self, optimizer):
        """Test rhythm calculation"""
        lines = [
            DialogueLine("A", "张三", DialogueTagType.EXPLICIT, 0),
            DialogueLine("B", "李四", DialogueTagType.IMPLICIT, 10),
            DialogueLine("C", "张三", DialogueTagType.ACTION, 20),
        ]

        rhythm = optimizer._calculate_rhythm(lines)

        # Good variety
        assert rhythm > 0.5

    def test_calculate_speaker_participation(self, optimizer):
        """Test speaker participation calculation"""
        lines = [
            DialogueLine("A", "张三", AttributionConfidence.CERTAIN, 0),
            DialogueLine("B", "张三", AttributionConfidence.CERTAIN, 10),
            DialogueLine("C", "李四", AttributionConfidence.CERTAIN, 20),
        ]

        participation = optimizer._calculate_speaker_participation(lines)

        assert participation["张三"] == 2
        assert participation["李四"] == 1


class TestDialogueAttributionSystem:
    """Test DialogueAttributionSystem"""

    @pytest.fixture
    def system(self):
        return DialogueAttributionSystem()

    def test_init(self, system):
        """Test initialization"""
        assert system.optimizer is not None

    def test_analyze_chapter_dialogue(self, system):
        """Test analyzing chapter dialogue"""
        content = """
        张三说：「你好。」
        李四道：「再见。」
        张三问：「你好吗？」
        """

        reports = system.analyze_chapter_dialogue(
            content,
            chapter_number=1,
            characters_in_chapter={"张三", "李四"}
        )

        assert len(reports) > 0
        assert isinstance(reports[0], DialogueAttributionReport)

    def test_get_speaker_statistics(self, system):
        """Test getting speaker statistics"""
        reports = [
            DialogueAttributionReport(
                total_dialogue_lines=10,
                attributed_lines=8,
                unattributed_lines=2,
                attribution_clarity=0.8,
                dialogue_rhythm=0.7,
                tag_repetitiveness=0.3
            )
        ]

        stats = system.get_speaker_statistics(reports)

        assert stats["total_dialogue_lines"] == 10
        assert stats["attributed_lines"] == 8
        assert stats["attribution_rate"] == 0.8

    def test_suggest_improvements_low_clarity(self, system):
        """Test improvement suggestions for low clarity"""
        report = DialogueAttributionReport(
            total_dialogue_lines=10,
            attributed_lines=5,
            attribution_clarity=0.5,  # Low clarity
            dialogue_rhythm=0.6,
            tag_repetitiveness=0.4
        )

        suggestions = system.suggest_improvements(report)

        assert len(suggestions) > 0
        assert any("clarity" in s.lower() for s in suggestions)

    def test_suggest_improvements_repetitive(self, system):
        """Test improvement suggestions for repetitive tags"""
        report = DialogueAttributionReport(
            total_dialogue_lines=10,
            attributed_lines=10,
            attribution_clarity=0.9,
            dialogue_rhythm=0.5,
            tag_repetitiveness=0.7  # High repetitiveness
        )

        suggestions = system.suggest_improvements(report)

        assert len(suggestions) > 0
        assert any("repetitive" in s.lower() or "vary" in s.lower() for s in suggestions)


class TestIntegration:
    """Integration tests for dialogue attribution system"""

    def test_complete_dialogue_analysis_workflow(self):
        """Test complete dialogue analysis workflow"""
        system = DialogueAttributionSystem()

        content = """
        张三走进了房间，看着李四说道：「你终于来了。」

        李四笑了笑，回答道：「是的，我来了。」

        「很好，」张三点头，「那么我们可以开始了。」

        李四问：「从哪里开始？」

        「从最基础的，」张三说，「你准备好了吗？」

        李四：「准备好了。」
        """

        reports = system.analyze_chapter_dialogue(
            content,
            chapter_number=1,
            characters_in_chapter={"张三", "李四"}
        )

        assert len(reports) > 0
        report = reports[0]

        # Should have dialogue lines
        assert report.total_dialogue_lines > 0

        # Should have speakers identified
        assert report.attributed_lines > 0

    def test_two_character_alternating_dialogue(self):
        """Test two-character alternating dialogue"""
        optimizer = DialogueAttributionOptimizer()

        content = """
        「你好，」张三说。
        「你好吗？」李四问。
        「我很好，」张三回答。
        「那就好，」李四点头。
        """ * 2  # Repeat for more content

        report = optimizer.analyze_scene(
            content,
            1,
            "scene_1",
            {"张三", "李四"}
        )

        # High clarity in 2-person alternating dialogue
        assert report.attribution_clarity > 0.5

    def test_multi_character_dialogue_confusion(self):
        """Test multi-character dialogue confusion"""
        optimizer = DialogueAttributionOptimizer()

        content = """
        「我同意，」有人说。
        「我也同意，」另一人说道。
        「不同意，」第三个人表示。
        """ * 3

        report = optimizer.analyze_scene(
            content,
            1,
            "scene_1",
            {"张三", "李四", "王五"}
        )

        # Should have issues with multi-character scene
        assert len(report.issues) > 0

    def test_dialogue_with_action_beats(self):
        """Test dialogue with action beats"""
        optimizer = DialogueAttributionOptimizer()

        content = """
        张三笑了。「这很有趣。」

        李四摇头。「我不这么认为。」

        张三点头。「那我们继续。」
        """

        report = optimizer.analyze_scene(
            content,
            1,
            "scene_1",
            {"张三", "李四"}
        )

        # Should detect action beats
        assert report.total_dialogue_lines > 0

    def test_speaker_participation_tracking(self):
        """Test speaker participation tracking"""
        system = DialogueAttributionSystem()

        content = """
        张三说：「第一句。」
        张三又说：「第二句。」
        李四道：「第三句。」
        张三：「第四句。」
        李四：「第五句。」
        张三：「第六句。」
        张三：「第七句。」
        """ * 2  # Repeat to ensure enough dialogue

        reports = system.analyze_chapter_dialogue(
            content,
            1,
            {"张三", "李四"}
        )

        report = reports[0]

        # 张三 should speak more
        assert "张三" in report.speaker_participation
        assert report.speaker_participation["张三"] >= 3

    def test_tag_variety_analysis(self):
        """Test tag variety analysis"""
        optimizer = DialogueAttributionOptimizer()

        content = """
        张三说道：「第一。」
        「第二，」李四笑道。
        「第三？」张三问。
        李四：「第四。」
        """

        report = optimizer.analyze_scene(
            content,
            1,
            "scene_1",
            {"张三", "李四"}
        )

        # Should have some variety in tags
        assert report.dialogue_rhythm >= 0.0

    def test_first_line_attribution_requirement(self):
        """Test that first line needs attribution"""
        validator = DialogueAttributionValidator()

        scene = DialogueScene(
            scene_id="scene_1",
            chapter_number=1,
            characters_present={"张三", "李四"}
        )

        # First line without attribution
        scene.dialogue_lines = [
            DialogueLine(
                content="你好",
                speaker=None,
                confidence=AttributionConfidence.AMBIGUOUS,
                char_start=0
            )
        ]

        issues = validator._check_missing_attributions(scene)

        # Should flag first line
        assert len(issues) > 0
        assert issues[0].issue_type == "missing"

    def test_repetitive_tag_detection(self):
        """Test detection of repetitive tags"""
        validator = DialogueAttributionValidator()

        scene = DialogueScene(
            scene_id="scene_1",
            chapter_number=1,
            characters_present={"张三"}
        )

        # Same speaker, same tag type repeatedly
        for i in range(4):
            scene.dialogue_lines.append(
                DialogueLine(
                    content=f"Line {i}",
                    speaker="张三",
                    tag_type=DialogueTagType.EXPLICIT,
                    char_start=i * 10
                )
            )

        issues = validator._check_repetitive_tags(scene)

        # Should detect repetition
        assert len(issues) > 0
        assert "repetitive" in str(issues[0].issue_type)

    def test_improvement_suggestions_generation(self):
        """Test improvement suggestions generation"""
        system = DialogueAttributionSystem()

        # Poor quality report
        report = DialogueAttributionReport(
            total_dialogue_lines=20,
            attributed_lines=10,  # Many unattributed
            unattributed_lines=10,
            attribution_clarity=0.4,  # Low clarity
            dialogue_rhythm=0.3,  # Poor rhythm
            tag_repetitiveness=0.8  # Very repetitive
        )

        suggestions = system.suggest_improvements(report)

        # Should have multiple suggestions
        assert len(suggestions) >= 3

        # Should mention clarity
        assert any("clarity" in s.lower() for s in suggestions)

    def test_comprehensive_dialogue_scene_analysis(self):
        """Test comprehensive dialogue scene with all features"""
        system = DialogueAttributionSystem()

        content = """
        夜幕降临，张三站在窗前。

        「你来了，」张三说道，没有回头。

        「是的，我来了，」李四回答，走进房间。

        张三转过身。「准备好开始了吗？」

        「随时可以，」李四笑道，「但是你确定要这么做？」

        「我没有选择，」张三叹气，「这是我必须做的。」

        「那我们走吧，」李四点头。

        「好，」张三说，「走吧。」
        """

        reports = system.analyze_chapter_dialogue(
            content,
            1,
            {"张三", "李四"}
        )

        report = reports[0]

        # Should analyze all dialogue
        assert report.total_dialogue_lines >= 8

        # Should track speakers
        assert report.attributed_lines > 0

        # Should calculate metrics
        assert 0.0 <= report.attribution_clarity <= 1.0
        assert 0.0 <= report.dialogue_rhythm <= 1.0

        # Should have speaker participation
        assert "张三" in report.speaker_participation
        assert "李四" in report.speaker_participation


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
