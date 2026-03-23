"""
User Style Learning System for AI Novel Generation

This module provides style learning capabilities to adapt AI-generated
content to match individual users' writing styles and preferences.

Key features:
- Extract style features from user text (vocabulary, sentence structure, tone)
- Compare AI-generated content with user edits to identify style differences
- Build personalized style profiles over time
- Generate style-adapted prompts for AI
- Provide style suggestions and feedback
- Track style evolution over time

Round 183: 用户风格学习系统
"""

from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import logging
import re
from collections import Counter

# Optional jieba for Chinese text processing
try:
    import jieba
    import jieba.posseg as pseg
    JIEBA_AVAILABLE = True
except ImportError:
    JIEBA_AVAILABLE = False
    logger = logging.getLogger(__name__)
    logger.warning("jieba not available, using fallback text processing")

logger = logging.getLogger(__name__)


class StyleFeature(str, Enum):
    """Style features that can be learned"""
    VOCABULARY = "vocabulary"  # Word choice
    SENTENCE_LENGTH = "sentence_length"  # Average sentence length
    SENTENCE_COMPLEXITY = "sentence_complexity"  # Sentence structure complexity
    DIALOGUE_RATIO = "dialogue_ratio"  # Proportion of dialogue
    DESCRIPTIVE_DENSITY = "descriptive_density"  # Amount of description
    PACE = "pace"  # Narrative pacing
    TONE = "tone"  # Emotional tone (formal, casual, dramatic, etc.)
    METAPHOR_USAGE = "metaphor_usage"  # Use of metaphors and figurative language
    PUNCTUATION_STYLE = "punctuation_style"  # Punctuation patterns
    PARAGRAPH_STRUCTURE = "paragraph_structure"  # Paragraph length and organization


class StyleMatch(str, Enum):
    """Style match levels"""
    EXCELLENT = "excellent"  # 90%+ match
    GOOD = "good"  # 75-90% match
    FAIR = "fair"  # 60-75% match
    POOR = "poor"  # < 60% match


@dataclass
class StyleFeatures:
    """Extracted style features from text"""
    vocabulary: Dict[str, float]  # Word frequency distribution
    avg_sentence_length: float
    sentence_variance: float  # Variance in sentence length
    dialogue_ratio: float  # Proportion of dialogue
    descriptive_density: float  # Adjectives and adverbs per word
    pace: float  # Words per action/event
    tone: str  # Dominant tone
    metaphor_usage: float  # Metaphors per 1000 words
    punctuation_pattern: Dict[str, float]  # Punctuation frequency
    avg_paragraph_length: float
    paragraph_variance: float

    # Metadata
    word_count: int = 0
    sentence_count: int = 0
    paragraph_count: int = 0


@dataclass
class StyleProfile:
    """User's writing style profile"""
    user_id: int
    profile_id: str

    # Learned features
    features: StyleFeatures

    # Feature confidence (how much data we have)
    feature_confidence: Dict[StyleFeature, float] = field(default_factory=dict)

    # Style preferences
    preferred_vocabulary: List[str] = field(default_factory=list)
    avoided_phrases: List[str] = field(default_factory=list)
    favorite_patterns: List[str] = field(default_factory=list)

    # Evolution tracking
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    sample_count: int = 0  # Number of writing samples analyzed


@dataclass
class StyleDifference:
    """Difference between two styles"""
    feature: StyleFeature
    user_value: float
    ai_value: float
    difference: float
    significance: str  # "high", "medium", "low"
    suggestion: str


@dataclass
class StyleComparison:
    """Comparison between user style and AI-generated content"""
    match_level: StyleMatch
    overall_similarity: float  # 0.0 to 1.0

    # Feature-by-feature differences
    differences: List[StyleDifference] = field(default_factory=list)

    # Recommendations
    style_adjustments: List[str] = field(default_factory=list)
    priority_features: List[StyleFeature] = field(default_factory=list)

    # Metadata
    compared_at: datetime = field(default_factory=datetime.now)


@dataclass
class StyleSuggestion:
    """Style improvement suggestion"""
    category: str
    original: str
    suggested: str
    reason: str
    confidence: float


class UserStyleLearning:
    """
    User style learning system

    Analyzes user writing patterns and adapts AI generation
    to match individual style preferences.
    """

    def __init__(self):
        """Initialize UserStyleLearning"""
        # Tone keywords for classification
        self.tone_keywords = {
            "formal": ["因此", "故而", "由此", "诚然", "毋庸置疑"],
            "casual": ["嘛", "呢", "呀", "嘿嘿", "哈哈"],
            "dramatic": ["!", "！", "震惊", "难以置信", "竟然"],
            "romantic": ["温柔", "深情", "心动", "眷恋", "柔情"],
            "humorous": ["哈哈", "逗", "有趣", "搞笑", "滑稽"],
            "melancholic": ["悲伤", "哀愁", "凄凉", "惆怅", "哀伤"]
        }

        # Initialize jieba if available
        if JIEBA_AVAILABLE:
            jieba.initialize()

    def extract_style_features(self, text: str) -> StyleFeatures:
        """
        Extract style features from text

        Args:
            text: Text to analyze

        Returns:
            StyleFeatures
        """
        if not text or not text.strip():
            return self._get_default_features()

        # Basic statistics
        if JIEBA_AVAILABLE:
            words = list(jieba.cut(text))
        else:
            # Fallback: split by characters and filter punctuation
            words = [c for c in text if c not in '，。！？；：""「」\n\r\t ']

        word_count = len(words)
        sentences = [s for s in text.split('。') if s.strip()]
        sentence_count = len(sentences)
        paragraphs = [p for p in text.split('\n\n') if p.strip()]
        paragraph_count = len(paragraphs)

        if word_count == 0:
            return self._get_default_features()

        # Vocabulary
        word_freq = Counter(words)
        vocabulary = {word: count / word_count for word, count in word_freq.items()}

        # Sentence length
        if JIEBA_AVAILABLE:
            sentence_lengths = [len(list(jieba.cut(s))) for s in sentences]
        else:
            sentence_lengths = [len([c for c in s if c not in '，。！？；：""「」\n\r\t ']) for s in sentences]

        avg_sentence_length = sum(sentence_lengths) / len(sentence_lengths) if sentence_lengths else 0
        sentence_variance = (
            sum((l - avg_sentence_length) ** 2 for l in sentence_lengths) / len(sentence_lengths)
            if sentence_lengths else 0
        )

        # Dialogue ratio
        dialogue_chars = text.count('"') + text.count('"') + text.count('「') + text.count('」')
        dialogue_ratio = dialogue_chars / word_count if word_count > 0 else 0

        # Descriptive density (adjectives and adverbs)
        if JIEBA_AVAILABLE:
            words_with_pos = list(pseg.cut(text))
            adj_adv_count = sum(1 for word, flag in words_with_pos if flag.startswith(('a', 'd')))
        else:
            # Fallback: estimate using common descriptive markers
            adj_adv_count = sum(text.count(word) for word in ['的', '地', '得', '很', '非常', '十分', '极其', '特别'])

        descriptive_density = adj_adv_count / word_count if word_count > 0 else 0

        # Narrative pace (simplified estimation)
        action_verbs = ['冲', '跑', '跳', '打', '杀', '逃', '追', '攻击', '战斗']
        action_count = sum(text.count(verb) for verb in action_verbs)
        pace = word_count / (action_count + 1)  # Lower = faster pace

        # Tone classification
        tone = self._classify_tone(text)

        # Metaphor usage (simplified detection)
        metaphor_patterns = ['像', '如', '仿佛', '犹如', '好似', '如同']
        metaphor_count = sum(text.count(pattern) for pattern in metaphor_patterns)
        metaphor_usage = (metaphor_count / word_count) * 1000 if word_count > 0 else 0

        # Punctuation patterns
        punctuation_marks = ['，', '。', '！', '？', '；', '：', '"', '"', '「', '」']
        punctuation_pattern = {
            mark: text.count(mark) / word_count if word_count > 0 else 0
            for mark in punctuation_marks
        }

        # Paragraph structure
        if JIEBA_AVAILABLE:
            para_lengths = [len(list(jieba.cut(p))) for p in paragraphs]
        else:
            para_lengths = [len([c for c in p if c not in '，。！？；：""「」\n\r\t ']) for p in paragraphs]

        avg_paragraph_length = sum(para_lengths) / len(para_lengths) if para_lengths else 0
        paragraph_variance = (
            sum((l - avg_paragraph_length) ** 2 for l in para_lengths) / len(para_lengths)
            if para_lengths else 0
        )

        return StyleFeatures(
            vocabulary=vocabulary,
            avg_sentence_length=avg_sentence_length,
            sentence_variance=sentence_variance,
            dialogue_ratio=dialogue_ratio,
            descriptive_density=descriptive_density,
            pace=pace,
            tone=tone,
            metaphor_usage=metaphor_usage,
            punctuation_pattern=punctuation_pattern,
            avg_paragraph_length=avg_paragraph_length,
            paragraph_variance=paragraph_variance,
            word_count=word_count,
            sentence_count=sentence_count,
            paragraph_count=paragraph_count
        )

    def _get_default_features(self) -> StyleFeatures:
        """Get default/empty style features"""
        return StyleFeatures(
            vocabulary={},
            avg_sentence_length=15.0,
            sentence_variance=10.0,
            dialogue_ratio=0.1,
            descriptive_density=0.2,
            pace=100.0,
            tone="neutral",
            metaphor_usage=1.0,
            punctuation_pattern={},
            avg_paragraph_length=100.0,
            paragraph_variance=50.0,
            word_count=0,
            sentence_count=0,
            paragraph_count=0
        )

    def _classify_tone(self, text: str) -> str:
        """Classify the dominant tone of text"""
        tone_scores = {}

        for tone, keywords in self.tone_keywords.items():
            score = sum(text.count(keyword) for keyword in keywords)
            tone_scores[tone] = score

        if not tone_scores or max(tone_scores.values()) == 0:
            return "neutral"

        return max(tone_scores, key=tone_scores.get)

    def create_style_profile(
        self,
        user_id: int,
        user_text: str,
        profile_id: Optional[str] = None
    ) -> StyleProfile:
        """
        Create or update a user's style profile

        Args:
            user_id: User ID
            user_text: Sample of user's writing
            profile_id: Optional existing profile ID to update

        Returns:
            StyleProfile
        """
        features = self.extract_style_features(user_text)

        if profile_id:
            # Update existing profile
            # In production, would load existing profile and merge
            profile = StyleProfile(
                user_id=user_id,
                profile_id=profile_id,
                features=features,
                sample_count=1,
                updated_at=datetime.now()
            )
        else:
            # Create new profile
            profile_id = f"style_{user_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            profile = StyleProfile(
                user_id=user_id,
                profile_id=profile_id,
                features=features,
                sample_count=1,
                created_at=datetime.now(),
                updated_at=datetime.now()
            )

        logger.info(f"Created style profile {profile_id} for user {user_id}")
        return profile

    def compare_styles(
        self,
        user_profile: StyleProfile,
        ai_generated_text: str
    ) -> StyleComparison:
        """
        Compare user style with AI-generated text

        Args:
            user_profile: User's style profile
            ai_generated_text: AI-generated content to compare

        Returns:
            StyleComparison
        """
        ai_features = self.extract_style_features(ai_generated_text)
        user_features = user_profile.features

        differences = []
        total_similarity = 0.0
        feature_count = 0

        # Compare numerical features
        numerical_features = [
            (StyleFeature.SENTENCE_LENGTH, user_features.avg_sentence_length, ai_features.avg_sentence_length),
            (StyleFeature.DIALOGUE_RATIO, user_features.dialogue_ratio, ai_features.dialogue_ratio),
            (StyleFeature.DESCRIPTIVE_DENSITY, user_features.descriptive_density, ai_features.descriptive_density),
            (StyleFeature.METAPHOR_USAGE, user_features.metaphor_usage, ai_features.metaphor_usage),
            (StyleFeature.PACE, user_features.pace, ai_features.pace),
            (StyleFeature.SENTENCE_COMPLEXITY, user_features.sentence_variance, ai_features.sentence_variance),
        ]

        for feature, user_val, ai_val in numerical_features:
            if user_val > 0 and ai_val > 0:
                diff = abs(user_val - ai_val)
                similarity = 1.0 - min(diff / max(user_val, ai_val), 1.0)
                total_similarity += similarity
                feature_count += 1

                significance = "high" if diff > max(user_val, ai_val) * 0.3 else "medium" if diff > max(user_val, ai_val) * 0.15 else "low"

                differences.append(StyleDifference(
                    feature=feature,
                    user_value=user_val,
                    ai_value=ai_val,
                    difference=diff,
                    significance=significance,
                    suggestion=self._get_style_suggestion(feature, user_val, ai_val)
                ))

        # Compare tone
        if user_features.tone != "neutral":
            tone_match = 1.0 if user_features.tone == ai_features.tone else 0.5
            total_similarity += tone_match
            feature_count += 1

            if user_features.tone != ai_features.tone:
                differences.append(StyleDifference(
                    feature=StyleFeature.TONE,
                    user_value=1.0,
                    ai_value=tone_match,
                    difference=1.0 - tone_match,
                    significance="high",
                    suggestion=f"调整语气为'{user_features.tone}'风格"
                ))

        # Calculate overall similarity
        overall_similarity = total_similarity / feature_count if feature_count > 0 else 0.5

        # Determine match level
        if overall_similarity >= 0.9:
            match_level = StyleMatch.EXCELLENT
        elif overall_similarity >= 0.75:
            match_level = StyleMatch.GOOD
        elif overall_similarity >= 0.6:
            match_level = StyleMatch.FAIR
        else:
            match_level = StyleMatch.POOR

        # Generate style adjustments
        style_adjustments = [diff.suggestion for diff in differences if diff.significance in ["high", "medium"]]

        # Identify priority features
        priority_features = [diff.feature for diff in differences if diff.significance == "high"]

        return StyleComparison(
            match_level=match_level,
            overall_similarity=overall_similarity,
            differences=differences,
            style_adjustments=style_adjustments,
            priority_features=priority_features
        )

    def _get_style_suggestion(
        self,
        feature: StyleFeature,
        user_val: float,
        ai_val: float
    ) -> str:
        """Generate style adjustment suggestion"""
        suggestions = {
            StyleFeature.SENTENCE_LENGTH: f"调整句子长度，目标平均: {user_val:.1f} 词",
            StyleFeature.DIALOGUE_RATIO: f"调整对话比例，目标: {user_val*100:.1f}%",
            StyleFeature.DESCRIPTIVE_DENSITY: f"调整描写密度，目标形容词/副词比例: {user_val*100:.1f}%",
            StyleFeature.METAPHOR_USAGE: f"调整比喻使用频率，目标: {user_val:.1f} 个/千词",
            StyleFeature.PACE: f"调整叙事节奏，目标速度值: {user_val:.1f}",
            StyleFeature.SENTENCE_COMPLEXITY: f"调整句子复杂度变化",
        }

        return suggestions.get(feature, "调整此特征以匹配用户风格")

    def get_style_adapted_prompt(
        self,
        base_prompt: str,
        user_profile: StyleProfile,
        priority_features: Optional[List[StyleFeature]] = None
    ) -> str:
        """
        Adapt a generation prompt based on user style

        Args:
            base_prompt: Original generation prompt
            user_profile: User's style profile
            priority_features: Optional priority features to focus on

        Returns:
            Adapted prompt string
        """
        features = user_profile.features
        style_instructions = []

        # Build style instructions
        if priority_features:
            # Focus on priority features
            if StyleFeature.SENTENCE_LENGTH in priority_features:
                style_instructions.append(f"平均句子长度应约为 {features.avg_sentence_length:.1f} 个词")

            if StyleFeature.DIALOGUE_RATIO in priority_features:
                style_instructions.append(f"对话内容应约占 {features.dialogue_ratio*100:.1f}%")

            if StyleFeature.DESCRIPTIVE_DENSITY in priority_features:
                style_instructions.append(f"形容词和副词的使用密度约为 {features.descriptive_density*100:.1f}%")

            if StyleFeature.TONE in priority_features and features.tone != "neutral":
                style_instructions.append(f"整体语气应保持'{features.tone}'风格")

            if StyleFeature.METAPHOR_USAGE in priority_features:
                style_instructions.append(f"比喻和修辞的使用频率约为 {features.metaphor_usage:.1f} 个每千词")
        else:
            # Use all features
            style_instructions.append(f"写作风格要求:")
            style_instructions.append(f"- 平均句子长度: {features.avg_sentence_length:.1f} 词")
            style_instructions.append(f"- 对话比例: {features.dialogue_ratio*100:.1f}%")
            style_instructions.append(f"- 描写密度: {features.descriptive_density*100:.1f}%")

            if features.tone != "neutral":
                style_instructions.append(f"- 整体语气: {features.tone}")

            style_instructions.append(f"- 叙事节奏: {'较快' if features.pace < 80 else '中等' if features.pace < 120 else '较慢'}")

        # Combine with base prompt
        if style_instructions:
            adapted_prompt = f"{base_prompt}\n\n【风格要求】\n" + "\n".join(f"  {instr}" for instr in style_instructions)
        else:
            adapted_prompt = base_prompt

        return adapted_prompt

    def get_style_suggestions(
        self,
        user_profile: StyleProfile,
        ai_text: str
    ) -> List[StyleSuggestion]:
        """
        Get specific style improvement suggestions

        Args:
            user_profile: User's style profile
            ai_text: AI-generated text

        Returns:
            List of StyleSuggestion
        """
        comparison = self.compare_styles(user_profile, ai_text)
        suggestions = []

        for diff in comparison.differences:
            if diff.significance == "high":
                suggestions.append(StyleSuggestion(
                    category=diff.feature.value,
                    original=f"AI生成: {diff.feature.value} = {diff.ai_value:.2f}",
                    suggested=f"用户风格: {diff.feature.value} = {diff.user_value:.2f}",
                    reason=diff.suggestion,
                    confidence=0.8
                ))

        return suggestions

    def update_style_profile(
        self,
        profile: StyleProfile,
        new_text: str
    ) -> StyleProfile:
        """
        Update style profile with new writing sample

        Args:
            profile: Existing style profile
            new_text: New writing sample

        Returns:
            Updated StyleProfile
        """
        new_features = self.extract_style_features(new_text)

        # Merge features (simple average for now)
        # In production, would use more sophisticated merging
        old_count = profile.sample_count
        new_count = old_count + 1

        def merge_average(old_val, new_val):
            return (old_val * old_count + new_val) / new_count

        updated_features = StyleFeatures(
            vocabulary=new_features.vocabulary,  # Simplified: just use new
            avg_sentence_length=merge_average(profile.features.avg_sentence_length, new_features.avg_sentence_length),
            sentence_variance=merge_average(profile.features.sentence_variance, new_features.sentence_variance),
            dialogue_ratio=merge_average(profile.features.dialogue_ratio, new_features.dialogue_ratio),
            descriptive_density=merge_average(profile.features.descriptive_density, new_features.descriptive_density),
            pace=merge_average(profile.features.pace, new_features.pace),
            tone=new_features.tone,  # Use most recent tone
            metaphor_usage=merge_average(profile.features.metaphor_usage, new_features.metaphor_usage),
            punctuation_pattern=new_features.punctuation_pattern,
            avg_paragraph_length=merge_average(profile.features.avg_paragraph_length, new_features.avg_paragraph_length),
            paragraph_variance=merge_average(profile.features.paragraph_variance, new_features.paragraph_variance),
            word_count=new_features.word_count,
            sentence_count=new_features.sentence_count,
            paragraph_count=new_features.paragraph_count
        )

        profile.features = updated_features
        profile.sample_count = new_count
        profile.updated_at = datetime.now()

        logger.info(f"Updated style profile {profile.profile_id}, sample count: {new_count}")
        return profile

    def analyze_style_evolution(
        self,
        profile: StyleProfile
    ) -> Dict[str, Any]:
        """
        Analyze how user's style has evolved

        Args:
            profile: User's style profile

        Returns:
            Evolution analysis
        """
        # This would require historical data
        # For now, return basic info
        return {
            "profile_id": profile.profile_id,
            "sample_count": profile.sample_count,
            "analysis_date": datetime.now().isoformat(),
            "maturity_level": "high" if profile.sample_count >= 10 else "medium" if profile.sample_count >= 5 else "low",
            "confidence": min(profile.sample_count / 10.0, 1.0)
        }
