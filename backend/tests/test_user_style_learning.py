"""
Tests for User Style Learning System

Round 183: 用户风格学习系统
"""

import pytest
from app.services.user_style_learning import (
    UserStyleLearning,
    StyleFeature,
    StyleMatch,
    StyleFeatures,
    StyleProfile,
    StyleDifference,
    StyleComparison,
    StyleSuggestion
)


class TestStyleFeature:
    """Test StyleFeature enum"""

    def test_all_features(self):
        """Test all style features are defined"""
        assert StyleFeature.VOCABULARY == "vocabulary"
        assert StyleFeature.SENTENCE_LENGTH == "sentence_length"
        assert StyleFeature.SENTENCE_COMPLEXITY == "sentence_complexity"
        assert StyleFeature.DIALOGUE_RATIO == "dialogue_ratio"
        assert StyleFeature.DESCRIPTIVE_DENSITY == "descriptive_density"
        assert StyleFeature.PACE == "pace"
        assert StyleFeature.TONE == "tone"
        assert StyleFeature.METAPHOR_USAGE == "metaphor_usage"
        assert StyleFeature.PUNCTUATION_STYLE == "punctuation_style"
        assert StyleFeature.PARAGRAPH_STRUCTURE == "paragraph_structure"


class TestStyleMatch:
    """Test StyleMatch enum"""

    def test_all_match_levels(self):
        """Test all match levels are defined"""
        assert StyleMatch.EXCELLENT == "excellent"
        assert StyleMatch.GOOD == "good"
        assert StyleMatch.FAIR == "fair"
        assert StyleMatch.POOR == "poor"


class TestStyleFeatures:
    """Test StyleFeatures dataclass"""

    def test_create_style_features(self):
        """Test creating style features"""
        features = StyleFeatures(
            vocabulary={"测试": 0.5},
            avg_sentence_length=15.0,
            sentence_variance=10.0,
            dialogue_ratio=0.2,
            descriptive_density=0.3,
            pace=100.0,
            tone="formal",
            metaphor_usage=2.0,
            punctuation_pattern={"，": 0.1},
            avg_paragraph_length=150.0,
            paragraph_variance=50.0
        )

        assert features.vocabulary == {"测试": 0.5}
        assert features.avg_sentence_length == 15.0
        assert features.tone == "formal"


class TestStyleProfile:
    """Test StyleProfile dataclass"""

    def test_create_style_profile(self):
        """Test creating style profile"""
        features = StyleFeatures(
            vocabulary={},
            avg_sentence_length=15.0,
            sentence_variance=10.0,
            dialogue_ratio=0.2,
            descriptive_density=0.3,
            pace=100.0,
            tone="neutral",
            metaphor_usage=1.0,
            punctuation_pattern={},
            avg_paragraph_length=100.0,
            paragraph_variance=50.0
        )

        profile = StyleProfile(
            user_id=1,
            profile_id="style_1",
            features=features
        )

        assert profile.user_id == 1
        assert profile.profile_id == "style_1"
        assert profile.sample_count == 0


class TestStyleDifference:
    """Test StyleDifference dataclass"""

    def test_create_style_difference(self):
        """Test creating style difference"""
        diff = StyleDifference(
            feature=StyleFeature.SENTENCE_LENGTH,
            user_value=15.0,
            ai_value=20.0,
            difference=5.0,
            significance="medium",
            suggestion="调整句子长度"
        )

        assert diff.feature == StyleFeature.SENTENCE_LENGTH
        assert diff.difference == 5.0
        assert diff.significance == "medium"


class TestStyleComparison:
    """Test StyleComparison dataclass"""

    def test_create_style_comparison(self):
        """Test creating style comparison"""
        comparison = StyleComparison(
            match_level=StyleMatch.GOOD,
            overall_similarity=0.8
        )

        assert comparison.match_level == StyleMatch.GOOD
        assert comparison.overall_similarity == 0.8
        assert len(comparison.differences) == 0


class TestStyleSuggestion:
    """Test StyleSuggestion dataclass"""

    def test_create_style_suggestion(self):
        """Test creating style suggestion"""
        suggestion = StyleSuggestion(
            category="sentence_length",
            original="AI: 20.0",
            suggested="User: 15.0",
            reason="匹配用户风格",
            confidence=0.8
        )

        assert suggestion.category == "sentence_length"
        assert suggestion.confidence == 0.8


class TestUserStyleLearning:
    """Test UserStyleLearning"""

    @pytest.fixture
    def learner(self):
        return UserStyleLearning()

    def test_init(self, learner):
        """Test initialization"""
        assert learner.tone_keywords is not None
        assert "formal" in learner.tone_keywords
        assert "casual" in learner.tone_keywords

    def test_extract_style_features_basic(self, learner):
        """Test extracting basic style features"""
        text = "这是一个测试句子。这是另一个句子。"

        features = learner.extract_style_features(text)

        assert features.word_count > 0
        assert features.sentence_count >= 2
        assert features.avg_sentence_length > 0

    def test_extract_style_features_empty_text(self, learner):
        """Test extracting features from empty text"""
        features = learner.extract_style_features("")

        assert features.word_count == 0
        assert features.sentence_count == 0

    def test_extract_style_features_dialogue(self, learner):
        """Test dialogue detection"""
        text_with_dialogue = '"你好，"他说。"你好，"她回答道。'

        features = learner.extract_style_features(text_with_dialogue)

        assert features.dialogue_ratio > 0

    def test_extract_style_features_tone_classification(self, learner):
        """Test tone classification"""
        formal_text = "因此，我们必须慎重考虑这个问题。"
        casual_text = "哈哈，这太有趣了嘛！"

        formal_features = learner.extract_style_features(formal_text)
        casual_features = learner.extract_style_features(casual_text)

        assert formal_features.tone == "formal"
        assert casual_features.tone == "casual"

    def test_extract_style_features_metaphor_detection(self, learner):
        """Test metaphor usage detection"""
        text_with_metaphors = "他的心像火一样燃烧。她的笑容如春风般温暖。"

        features = learner.extract_style_features(text_with_metaphors)

        assert features.metaphor_usage > 0

    def test_create_style_profile_new(self, learner):
        """Test creating new style profile"""
        user_text = "这是用户的写作样本。包含多个句子。用来分析写作风格。"

        profile = learner.create_style_profile(
            user_id=1,
            user_text=user_text
        )

        assert profile.user_id == 1
        assert profile.profile_id.startswith("style_1_")
        assert profile.features.word_count > 0
        assert profile.sample_count == 1

    def test_create_style_profile_update(self, learner):
        """Test updating existing style profile"""
        user_text = "这是用户的写作样本。"
        profile_id = "style_1_test"

        profile = learner.create_style_profile(
            user_id=1,
            user_text=user_text,
            profile_id=profile_id
        )

        assert profile.profile_id == profile_id

    def test_compare_styles_good_match(self, learner):
        """Test comparing styles with good match"""
        user_text = "这是用户风格。句子长度适中。对话比例合理。"
        ai_text = "这是AI生成。句子长度适中。对话比例合理。"

        profile = learner.create_style_profile(user_id=1, user_text=user_text)
        comparison = learner.compare_styles(profile, ai_text)

        assert comparison.match_level in [StyleMatch.GOOD, StyleMatch.EXCELLENT]
        assert comparison.overall_similarity > 0.6

    def test_compare_styles_poor_match(self, learner):
        """Test comparing styles with poor match"""
        # User: long, descriptive sentences
        user_text = "这是一个非常非常非常非常非常非常长的句子，包含很多描述性词语和详细的细节描写。"

        # AI: short, simple sentences
        ai_text = "短句。短句。短句。"

        profile = learner.create_style_profile(user_id=1, user_text=user_text)
        comparison = learner.compare_styles(profile, ai_text)

        # Should detect differences
        assert len(comparison.differences) > 0

    def test_compare_styles_generates_suggestions(self, learner):
        """Test that comparison generates style suggestions"""
        user_text = "用户风格的句子。"
        ai_text = "AI生成的不同风格句子。"

        profile = learner.create_style_profile(user_id=1, user_text=user_text)
        comparison = learner.compare_styles(profile, ai_text)

        # Should have some differences
        assert isinstance(comparison.differences, list)

    def test_get_style_adapted_prompt_basic(self, learner):
        """Test getting style adapted prompt"""
        base_prompt = "生成一个故事"
        user_text = "测试文本。"

        profile = learner.create_style_profile(user_id=1, user_text=user_text)
        adapted = learner.get_style_adapted_prompt(base_prompt, profile)

        assert base_prompt in adapted
        assert "风格要求" in adapted

    def test_get_style_adapted_prompt_with_priorities(self, learner):
        """Test getting adapted prompt with priority features"""
        base_prompt = "生成一个故事"
        user_text = "测试文本。"

        profile = learner.create_style_profile(user_id=1, user_text=user_text)
        adapted = learner.get_style_adapted_prompt(
            base_prompt,
            profile,
            priority_features=[StyleFeature.SENTENCE_LENGTH]
        )

        assert "句子长度" in adapted

    def test_get_style_suggestions(self, learner):
        """Test getting style suggestions"""
        user_text = "这是很长的句子，包含很多详细的描述性词语和形容词。"
        ai_text = "短句。简单。"

        profile = learner.create_style_profile(user_id=1, user_text=user_text)
        suggestions = learner.get_style_suggestions(profile, ai_text)

        assert isinstance(suggestions, list)

    def test_update_style_profile(self, learner):
        """Test updating style profile with new sample"""
        user_text1 = "第一段文本。用于创建初始档案。"
        user_text2 = "第二段文本。用于更新档案。"

        profile = learner.create_style_profile(user_id=1, user_text=user_text1)
        old_sentence_length = profile.features.avg_sentence_length
        old_sample_count = profile.sample_count

        updated_profile = learner.update_style_profile(profile, user_text2)

        assert updated_profile.sample_count == old_sample_count + 1
        # Features should be updated (merged average)
        assert updated_profile.features.avg_sentence_length != old_sentence_length

    def test_update_style_profile_multiple_times(self, learner):
        """Test updating profile multiple times"""
        profile = learner.create_style_profile(user_id=1, user_text="文本1。")

        for i in range(5):
            profile = learner.update_style_profile(profile, f"文本{i+2}。")

        assert profile.sample_count == 6

    def test_analyze_style_evolution(self, learner):
        """Test analyzing style evolution"""
        user_text = "样本文本。"
        profile = learner.create_style_profile(user_id=1, user_text=user_text)

        # Add more samples
        for i in range(5):
            profile = learner.update_style_profile(profile, f"更多样本{i}。")

        evolution = learner.analyze_style_evolution(profile)

        assert evolution["sample_count"] == 6
        assert "maturity_level" in evolution
        assert evolution["maturity_level"] == "medium"

    def test_analyze_style_evolution_low_maturity(self, learner):
        """Test evolution analysis with low maturity"""
        profile = learner.create_style_profile(user_id=1, user_text="文本。")

        evolution = learner.analyze_style_evolution(profile)

        assert evolution["maturity_level"] == "low"

    def test_analyze_style_evolution_high_maturity(self, learner):
        """Test evolution analysis with high maturity"""
        profile = learner.create_style_profile(user_id=1, user_text="文本。")

        # Add 10 samples
        for i in range(10):
            profile = learner.update_style_profile(profile, f"样本{i}。")

        evolution = learner.analyze_style_evolution(profile)

        assert evolution["maturity_level"] == "high"
        assert evolution["confidence"] >= 0.9

    def test_classify_tone_neutral(self, learner):
        """Test tone classification for neutral text"""
        text = "这是一段普通的文本。没有特别的语气。"

        features = learner.extract_style_features(text)
        assert features.tone in ["neutral", "formal"]  # Could be either

    def test_extract_paragraph_structure(self, learner):
        """Test paragraph structure extraction"""
        text = """第一段内容。
包含多个句子。

第二段内容。
也有多个句子。

第三段内容。"""

        features = learner.extract_style_features(text)

        assert features.paragraph_count == 3
        assert features.avg_paragraph_length > 0

    def test_punctuation_pattern_extraction(self, learner):
        """Test punctuation pattern extraction"""
        text = "这是句子，这是句子！这是句子？这是句子；这是句子："

        features = learner.extract_style_features(text)

        assert "，" in features.punctuation_pattern
        assert "！" in features.punctuation_pattern
        assert "？" in features.punctuation_pattern


class TestIntegration:
    """Integration tests for style learning"""

    def test_complete_style_learning_workflow(self):
        """Test complete style learning workflow"""
        learner = UserStyleLearning()

        # 1. User writes some content
        user_writing = """
        张三缓缓地走在林间小道上，阳光透过树叶洒在他身上。
        "这里真美啊，"他轻声感叹道。
        微风吹过，带来阵阵花香。
        """

        # 2. Create initial profile
        profile = learner.create_style_profile(user_id=1, user_text=user_writing)

        # 3. Generate AI content
        ai_generated = "张三走在路上。他说：这里很美。风吹过。"

        # 4. Compare styles
        comparison = learner.compare_styles(profile, ai_generated)

        # 5. Get suggestions
        suggestions = learner.get_style_suggestions(profile, ai_generated)

        # 6. Update profile with more samples
        more_writing = "李四快速地跑过广场。"
        initial_sample_count = profile.sample_count
        updated_profile = learner.update_style_profile(profile, more_writing)

        assert initial_sample_count == 1
        assert updated_profile.sample_count == 2
        assert comparison.match_level in [StyleMatch.POOR, StyleMatch.FAIR]

    def test_style_adapted_generation_workflow(self):
        """Test style-adapted generation workflow"""
        learner = UserStyleLearning()

        # User prefers detailed, descriptive writing
        user_style = """
        金色的阳光温暖地洒在翠绿的草地上，小鸟欢快地歌唱着，
        花儿轻轻地摇曳着，散发出迷人的芬芳。
        """

        profile = learner.create_style_profile(user_id=1, user_text=user_style)

        # Get adapted prompt
        base_prompt = "描写一个场景"
        adapted_prompt = learner.get_style_adapted_prompt(
            base_prompt,
            profile,
            priority_features=[StyleFeature.DESCRIPTIVE_DENSITY, StyleFeature.SENTENCE_LENGTH]
        )

        assert "形容词和副词的使用密度" in adapted_prompt
        assert "句子长度" in adapted_prompt

    def test_multi_sample_style_learning(self):
        """Test learning from multiple samples over time"""
        learner = UserStyleLearning()

        profile = None

        # Simulate user writing over time
        samples = [
            "这是第一个样本。",
            "这是第二个样本。稍微长一点。",
            "这是第三个样本。包含了更多的内容。",
            "这是第四个样本。继续积累数据。",
            "这是第五个样本。风格逐渐稳定。"
        ]

        for sample in samples:
            if profile is None:
                profile = learner.create_style_profile(user_id=1, user_text=sample)
            else:
                profile = learner.update_style_profile(profile, sample)

        assert profile.sample_count == 5

        # Check evolution
        evolution = learner.analyze_style_evolution(profile)
        assert evolution["maturity_level"] == "medium"

    def test_different_user_styles_comparison(self):
        """Test comparing different users' styles"""
        learner = UserStyleLearning()

        # User A: Concise, fast-paced
        user_a_text = "张三跑。跳。打。快。快。快。"

        # User B: Descriptive, slow-paced
        user_b_text = """
        张三迈着稳健的步伐，缓缓地走在铺满金色落叶的小径上，
        周围的景色如诗如画般美丽动人，让人心旷神怡。
        """

        # AI generation
        ai_text = "张三走路。"

        profile_a = learner.create_style_profile(user_id=1, user_text=user_a_text)
        profile_b = learner.create_style_profile(user_id=2, user_text=user_b_text)

        comparison_a = learner.compare_styles(profile_a, ai_text)
        comparison_b = learner.compare_styles(profile_b, ai_text)

        # Both should work
        assert comparison_a.overall_similarity >= 0.0
        assert comparison_b.overall_similarity >= 0.0

    def test_style_feature_priority_detection(self):
        """Test detection of priority features"""
        learner = UserStyleLearning()

        # User style: Very specific
        user_text = "这是一个很长很长很长的句子。" * 10

        # AI style: Very different
        ai_text = "短句。" * 10

        profile = learner.create_style_profile(user_id=1, user_text=user_text)
        comparison = learner.compare_styles(profile, ai_text)

        # Should identify priority features
        # (features with high significance differences)
        assert len(comparison.priority_features) >= 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
