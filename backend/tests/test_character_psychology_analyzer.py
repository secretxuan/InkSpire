"""
Tests for Character Psychology and Emotional Depth Analysis System

Round 186: 角色心理与情感深度分析系统
"""

import pytest
from datetime import datetime
from app.services.character_psychology_analyzer import (
    CharacterPsychologyAnalyzer,
    PersonalityTrait,
    EmotionType,
    CharacterArchetype,
    RelationshipType,
    EmotionalState,
    CharacterPersonality,
    CharacterRelationship,
    CharacterGrowthArc,
    CharacterConsistencyReport,
    EmotionalTrajectoryAnalysis
)


class TestEnums:
    """Test enums"""

    def test_personality_traits(self):
        """Test PersonalityTrait enum"""
        assert PersonalityTrait.OPENNESS == "openness"
        assert PersonalityTrait.CONSCIENTIOUSNESS == "conscientiousness"
        assert PersonalityTrait.EXTRAVERSION == "extraversion"
        assert PersonalityTrait.AGREEABLENESS == "agreeableness"
        assert PersonalityTrait.NEUROTICISM == "neuroticism"

    def test_emotion_types(self):
        """Test EmotionType enum"""
        assert EmotionType.JOY == "joy"
        assert EmotionType.SADNESS == "sadness"
        assert EmotionType.ANGER == "anger"
        assert EmotionType.FEAR == "fear"

    def test_character_archetypes(self):
        """Test CharacterArchetype enum"""
        assert CharacterArchetype.HERO == "hero"
        assert CharacterArchetype.MENTOR == "mentor"
        assert CharacterArchetype.VILLAIN == "villain"

    def test_relationship_types(self):
        """Test RelationshipType enum"""
        assert RelationshipType.FRIEND == "friend"
        assert RelationshipType.ENEMY == "enemy"
        assert RelationshipType.ROMANTIC == "romantic"


class TestDataclasses:
    """Test dataclasses"""

    def test_emotional_state(self):
        """Test EmotionalState dataclass"""
        state = EmotionalState(
            chapter_number=1,
            primary_emotion=EmotionType.JOY,
            emotion_intensity=0.8,
            emotional_context="Character is happy"
        )

        assert state.chapter_number == 1
        assert state.primary_emotion == EmotionType.JOY
        assert state.emotion_intensity == 0.8

    def test_character_personality(self):
        """Test CharacterPersonality dataclass"""
        personality = CharacterPersonality(
            character_id="char_1",
            character_name="张三",
            traits={
                PersonalityTrait.OPENNESS: 0.8,
                PersonalityTrait.EXTRAVERSION: 0.6
            }
        )

        assert personality.character_id == "char_1"
        assert personality.character_name == "张三"
        assert personality.traits[PersonalityTrait.OPENNESS] == 0.8

    def test_character_relationship(self):
        """Test CharacterRelationship dataclass"""
        relationship = CharacterRelationship(
            relationship_id="rel_1",
            character_a_id="char_1",
            character_b_id="char_2",
            relationship_type=RelationshipType.FRIEND,
            relationship_strength=0.8,
            power_balance=0.0,
            emotional_intensity=0.5,
            trust_level=0.7
        )

        assert relationship.relationship_id == "rel_1"
        assert relationship.relationship_type == RelationshipType.FRIEND
        assert relationship.relationship_strength == 0.8

    def test_character_growth_arc(self):
        """Test CharacterGrowthArc dataclass"""
        arc = CharacterGrowthArc(
            character_id="char_1",
            arc_type="growth"
        )

        assert arc.character_id == "char_1"
        assert arc.arc_type == "growth"

    def test_character_consistency_report(self):
        """Test CharacterConsistencyReport dataclass"""
        report = CharacterConsistencyReport(
            character_id="char_1",
            character_name="张三",
            personality_consistency=0.8,
            voice_consistency=0.9,
            behavior_consistency=0.85,
            overall_consistency=0.85
        )

        assert report.character_id == "char_1"
        assert report.overall_consistency == 0.85

    def test_emotional_trajectory_analysis(self):
        """Test EmotionalTrajectoryAnalysis dataclass"""
        analysis = EmotionalTrajectoryAnalysis(
            character_id="char_1",
            character_name="张三"
        )

        assert analysis.character_id == "char_1"
        assert analysis.character_name == "张三"


class TestCharacterPsychologyAnalyzer:
    """Test CharacterPsychologyAnalyzer"""

    @pytest.fixture
    def analyzer(self):
        return CharacterPsychologyAnalyzer()

    def test_init(self, analyzer):
        """Test initialization"""
        assert analyzer.character_personalities is not None
        assert analyzer.character_relationships is not None
        assert analyzer.emotional_trajectories is not None
        assert analyzer.emotion_keywords is not None

    def test_create_character_personality(self, analyzer):
        """Test creating character personality"""
        personality = analyzer.create_character_personality(
            character_id="char_1",
            character_name="张三",
            traits={
                PersonalityTrait.OPENNESS: 0.8,
                PersonalityTrait.CONSCIENTIOUSNESS: 0.7
            },
            speech_pattern="简洁",
            decision_style="果断"
        )

        assert personality.character_id == "char_1"
        assert personality.character_name == "张三"
        assert personality.traits[PersonalityTrait.OPENNESS] == 0.8
        assert personality.speech_pattern == "简洁"

    def test_create_character_personality_with_archetype(self, analyzer):
        """Test creating character with archetype"""
        personality = analyzer.create_character_personality(
            character_id="char_1",
            character_name="李四",
            traits={},
            archetype=CharacterArchetype.HERO
        )

        assert personality.archetype == CharacterArchetype.HERO

    def test_create_character_personality_with_values(self, analyzer):
        """Test creating character with core values"""
        personality = analyzer.create_character_personality(
            character_id="char_1",
            character_name="王五",
            traits={},
            core_values=["正义", "勇气", "牺牲"],
            primary_motivation="保护家人"
        )

        assert "正义" in personality.core_values
        assert personality.primary_motivation == "保护家人"

    def test_create_relationship(self, analyzer):
        """Test creating character relationship"""
        relationship = analyzer.create_relationship(
            character_a_id="char_1",
            character_b_id="char_2",
            relationship_type=RelationshipType.FRIEND,
            strength=0.8
        )

        assert relationship.character_a_id == "char_1"
        assert relationship.character_b_id == "char_2"
        assert relationship.relationship_type == RelationshipType.FRIEND
        assert relationship.relationship_strength == 0.8

    def test_create_relationship_with_details(self, analyzer):
        """Test creating relationship with detailed attributes"""
        relationship = analyzer.create_relationship(
            character_a_id="char_1",
            character_b_id="char_2",
            relationship_type=RelationshipType.ROMANTIC,
            strength=0.9,
            trust_level=0.8,
            emotional_intensity=0.9
        )

        assert relationship.trust_level == 0.8
        assert relationship.emotional_intensity == 0.9

    def test_get_relationship_network(self, analyzer):
        """Test getting character's relationship network"""
        analyzer.create_relationship("char_1", "char_2", RelationshipType.FRIEND)
        analyzer.create_relationship("char_1", "char_3", RelationshipType.ENEMY)
        analyzer.create_relationship("char_2", "char_3", RelationshipType.ALLY)

        network = analyzer.get_relationship_network("char_1")

        assert len(network) == 2

    def test_get_relationship_network_empty(self, analyzer):
        """Test getting network for character with no relationships"""
        network = analyzer.get_relationship_network("char_999")

        assert len(network) == 0

    def test_track_emotional_state(self, analyzer):
        """Test tracking emotional state"""
        content = "张三感到非常开心和快乐。他激动地说：太好了！"

        state = analyzer.track_emotional_state(
            character_id="char_1",
            character_name="张三",
            chapter_number=1,
            content=content
        )

        assert state.chapter_number == 1
        assert state.primary_emotion == EmotionType.JOY
        assert state.emotion_intensity > 0

    def test_track_emotional_state_sadness(self, analyzer):
        """Test tracking sadness emotion"""
        content = "李四非常难过和悲伤。他感到痛苦和沮丧。"

        state = analyzer.track_emotional_state(
            character_id="char_2",
            character_name="李四",
            chapter_number=2,
            content=content
        )

        assert state.primary_emotion == EmotionType.SADNESS

    def test_track_emotional_state_anger(self, analyzer):
        """Test tracking anger emotion"""
        content = "王五感到愤怒和生气。他怒火中烧。"

        state = analyzer.track_emotional_state(
            character_id="char_3",
            character_name="王五",
            chapter_number=3,
            content=content
        )

        assert state.primary_emotion == EmotionType.ANGER

    def test_analyze_character_consistency(self, analyzer):
        """Test analyzing character consistency"""
        personality = analyzer.create_character_personality(
            character_id="char_1",
            character_name="张三",
            traits={PersonalityTrait.OPENNESS: 0.8},
            speech_pattern="简洁"
        )

        chapters = {
            1: "张三说：好的。",
            2: "张三回答：可以。",
            3: "张三表示：同意。"
        }

        report = analyzer.analyze_character_consistency("char_1", chapters)

        assert report.character_id == "char_1"
        assert report.character_name == "张三"
        assert 0.0 <= report.overall_consistency <= 1.0

    def test_analyze_character_consistency_no_personality(self, analyzer):
        """Test consistency analysis without personality profile"""
        chapters = {1: "张三说：好的。"}

        report = analyzer.analyze_character_consistency("char_999", chapters)

        assert report.overall_consistency == 0.0
        assert len(report.inconsistencies) > 0

    def test_analyze_emotional_trajectory(self, analyzer):
        """Test analyzing emotional trajectory"""
        # Track multiple emotional states
        analyzer.track_emotional_state("char_1", "张三", 1, "张三很开心")
        analyzer.track_emotional_state("char_1", "张三", 2, "张三很悲伤")
        analyzer.track_emotional_state("char_1", "张三", 3, "张三很愤怒")

        trajectory = analyzer.analyze_emotional_trajectory("char_1")

        assert len(trajectory.emotional_states) == 3
        assert len(trajectory.dominant_emotions) > 0
        assert trajectory.emotional_range > 0

    def test_analyze_emotional_trajectory_no_states(self, analyzer):
        """Test analyzing trajectory with no states"""
        trajectory = analyzer.analyze_emotional_trajectory("char_999")

        assert len(trajectory.emotional_states) == 0

    def test_extract_character_dialogue(self, analyzer):
        """Test extracting character dialogue"""
        content = '张三说："你好！"然后张三道："再见！"'

        dialogues = analyzer._extract_character_dialogue(content, "张三")

        # Should extract at least one dialogue
        assert len(dialogues) >= 1
        assert any("你好" in d or "再见" in d for d in dialogues)

    def test_extract_character_actions(self, analyzer):
        """Test extracting character actions"""
        content = "张三走到门口。张三打开门。张三走了出去。"

        actions = analyzer._extract_character_actions(content, "张三")

        assert len(actions) == 3

    def test_generate_character_report(self, analyzer):
        """Test generating comprehensive character report"""
        # Setup
        analyzer.create_character_personality(
            "char_1", "张三",
            {PersonalityTrait.OPENNESS: 0.8},
            archetype=CharacterArchetype.HERO
        )
        analyzer.track_emotional_state("char_1", "张三", 1, "张三很开心")
        analyzer.create_relationship("char_1", "char_2", RelationshipType.FRIEND)

        chapters = {1: "张三说：好的。"}

        report = analyzer.generate_character_report("char_1", chapters)

        assert "personality" in report
        assert "consistency" in report
        assert "emotional_journey" in report
        assert "relationships" in report
        assert report["character_name"] == "张三"

    def test_voice_consistency_calculation(self, analyzer):
        """Test voice consistency calculation"""
        # Track dialogue across chapters
        analyzer.character_dialogue["char_1"] = {
            1: ["短句。", "另一个短句。"],
            2: ["还是短句。", "继续短句。"],
            3: ["很长的句子，这里有很多内容。"]
        }

        consistency = analyzer._calculate_voice_consistency("char_1", {})

        # Should have some consistency (not 0, not 1 due to variation)
        assert 0.0 < consistency < 1.0

    def test_speech_consistency_analysis(self, analyzer):
        """Test speech pattern consistency analysis"""
        personality = analyzer.create_character_personality(
            "char_1", "张三", {}, speech_pattern="简洁"
        )

        content = '张三说："好的。"'
        consistency = analyzer._analyze_speech_consistency(content, "张三", "简洁")

        assert 0.0 <= consistency <= 1.0

    def test_behavior_consistency_analysis(self, analyzer):
        """Test behavior consistency analysis"""
        personality = analyzer.create_character_personality(
            "char_1", "张三",
            {PersonalityTrait.CONSCIENTIOUSNESS: 0.8},
            decision_style="谨慎"
        )

        content = "张三思考后，计划了下一步行动。"
        consistency = analyzer._analyze_behavior_consistency(content, personality, 1)

        assert 0.0 <= consistency <= 1.0

    def test_emotional_context_generation(self, analyzer):
        """Test emotional context generation"""
        content = "张三看着远方，心中充满了希望。他微笑着走向未来。"
        context = analyzer._generate_emotional_context(content, "张三")

        assert isinstance(context, str)
        assert len(context) > 0

    def test_growth_arc_storage(self, analyzer):
        """Test storing and retrieving growth arcs"""
        arc = CharacterGrowthArc(
            character_id="char_1",
            arc_type="growth",
            starting_point="普通村民",
            ending_point="英雄"
        )

        analyzer.growth_arcs["char_1"] = arc

        retrieved = analyzer.growth_arcs.get("char_1")
        assert retrieved is not None
        assert retrieved.arc_type == "growth"

    def test_multiple_characters_tracking(self, analyzer):
        """Test tracking multiple characters"""
        # Create multiple characters
        analyzer.create_character_personality("char_1", "张三", {})
        analyzer.create_character_personality("char_2", "李四", {})
        analyzer.create_character_personality("char_3", "王五", {})

        # Create relationships
        analyzer.create_relationship("char_1", "char_2", RelationshipType.FRIEND)
        analyzer.create_relationship("char_1", "char_3", RelationshipType.ENEMY)

        # Verify
        assert len(analyzer.character_personalities) == 3
        assert len(analyzer.character_relationships) == 2

    def test_emotional_keywords_coverage(self, analyzer):
        """Test that all emotion types have keywords"""
        assert EmotionType.JOY in analyzer.emotion_keywords
        assert EmotionType.SADNESS in analyzer.emotion_keywords
        assert EmotionType.ANGER in analyzer.emotion_keywords
        assert EmotionType.FEAR in analyzer.emotion_keywords

        # Each emotion should have keywords
        for emotion, keywords in analyzer.emotion_keywords.items():
            assert len(keywords) > 0


class TestIntegration:
    """Integration tests for character psychology analyzer"""

    def test_complete_character_analysis_workflow(self):
        """Test complete character analysis workflow"""
        analyzer = CharacterPsychologyAnalyzer()

        # 1. Create character personality
        personality = analyzer.create_character_personality(
            character_id="protagonist",
            character_name="张三",
            traits={
                PersonalityTrait.OPENNESS: 0.8,
                PersonalityTrait.CONSCIENTIOUSNESS: 0.6,
                PersonalityTrait.EXTRAVERSION: 0.7
            },
            speech_pattern="热情",
            decision_style="冲动",
            archetype=CharacterArchetype.HERO,
            primary_motivation="拯救世界"
        )

        assert personality.character_name == "张三"

        # 2. Track emotional states across chapters
        chapters = {
            1: "张三开心地开始了冒险。他对未来充满期待。",
            2: "张三遇到了困难，感到很害怕和担心。",
            3: "张三战胜了困难，感到非常开心和激动。",
            4: "张三失去了一个朋友，感到很悲伤。"
        }

        for chapter_num, content in chapters.items():
            analyzer.track_emotional_state("protagonist", "张三", chapter_num, content)

        # 3. Analyze emotional trajectory
        trajectory = analyzer.analyze_emotional_trajectory("protagonist")

        assert len(trajectory.emotional_states) == 4
        assert trajectory.emotional_range > 0

        # 4. Create relationships
        analyzer.create_relationship(
            "protagonist", "mentor",
            RelationshipType.MENTOR,
            strength=0.9,
            trust_level=0.95
        )
        analyzer.create_relationship(
            "protagonist", "villain",
            RelationshipType.ENEMY,
            strength=0.8
        )

        # 5. Analyze consistency
        consistency_report = analyzer.analyze_character_consistency("protagonist", chapters)

        assert consistency_report.character_name == "张三"

        # 6. Generate comprehensive report
        report = analyzer.generate_character_report("protagonist", chapters)

        assert "personality" in report
        assert "emotional_journey" in report
        assert report["relationships"]["count"] == 2

    def test_character_development_across_story(self):
        """Test character development across entire story"""
        analyzer = CharacterPsychologyAnalyzer()

        # Character starts one way, grows, changes
        character_id = "hero"

        # Beginning
        analyzer.track_emotional_state(character_id, "英雄", 1, "英雄是一个普通的村民，感到平静。")

        # Inciting incident
        analyzer.track_emotional_state(character_id, "英雄", 2, "英雄遇到了危机，感到恐惧和不安。")

        # Journey
        analyzer.track_emotional_state(character_id, "英雄", 5, "英雄经历了考验，感到坚定。")

        # Climax
        analyzer.track_emotional_state(character_id, "英雄", 9, "英雄面对最终挑战，感到勇敢和决心。")

        # Resolution
        analyzer.track_emotional_state(character_id, "英雄", 10, "英雄获得了成长，感到满足和平静。")

        trajectory = analyzer.analyze_emotional_trajectory(character_id)

        # Should show emotional growth
        assert len(trajectory.emotional_states) == 5
        assert trajectory.emotional_depth_score > 0

    def test_relationship_evolution_tracking(self):
        """Test tracking relationship evolution"""
        analyzer = CharacterPsychologyAnalyzer()

        # Create initial relationship
        relationship = analyzer.create_relationship(
            "char_a", "char_b",
            RelationshipType.NEUTRAL,
            strength=0.3
        )

        assert relationship.relationship_type == RelationshipType.NEUTRAL

        # Relationship evolves
        relationship.relationship_type = RelationshipType.FRIEND
        relationship.relationship_strength = 0.7
        relationship.relationship_history.append({
            "chapter": 5,
            "change": "became friends after shared experience"
        })

        assert relationship.relationship_strength == 0.7
        assert len(relationship.relationship_history) == 1

    def test_multi_character_scene_analysis(self):
        """Test analyzing scenes with multiple characters"""
        analyzer = CharacterPsychologyAnalyzer()

        # Create multiple characters
        analyzer.create_character_personality("char_1", "张三", {})
        analyzer.create_character_personality("char_2", "李四", {})
        analyzer.create_character_personality("char_3", "王五", {})

        # Track emotions for each character separately
        content_1 = "张三快乐地开心大笑，真是太高兴太快乐了！"
        content_2 = "李四悲伤地痛苦哭诉，感到非常痛苦和伤心难过。"
        content_3 = "王五愤怒地大喊大叫，太让人生气了！非常愤怒。"

        analyzer.track_emotional_state("char_1", "张三", 1, content_1)
        analyzer.track_emotional_state("char_2", "李四", 1, content_2)
        analyzer.track_emotional_state("char_3", "王五", 1, content_3)

        # Verify different emotions detected
        trajectory_1 = analyzer.analyze_emotional_trajectory("char_1")
        trajectory_2 = analyzer.analyze_emotional_trajectory("char_2")
        trajectory_3 = analyzer.analyze_emotional_trajectory("char_3")

        assert trajectory_1.emotional_states[0].primary_emotion == EmotionType.JOY
        assert trajectory_2.emotional_states[0].primary_emotion == EmotionType.SADNESS
        assert trajectory_3.emotional_states[0].primary_emotion == EmotionType.ANGER


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
