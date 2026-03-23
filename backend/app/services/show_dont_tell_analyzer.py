"""
Intelligent Show Don't Tell Analysis System

This module provides comprehensive analysis of the "Show, Don't Tell" principle
in writing, identifying instances where writers tell rather than show.

Key features:
- Detect direct emotion statements (telling emotions vs showing through action)
- Identify character trait telling (judgment statements vs demonstration)
- Find abstract descriptions (generalities vs sensory details)
- Flag summary statements (summaries vs scenes)
- Analyze judgment statements (opinions vs descriptions)
- Provide specific rewrite suggestions
- Track show/tell ratio across chapters
- Calculate narrative impact scores

Round 190: Show Don't Tell 智能分析系统
"""

from typing import Dict, List, Optional, Any, Tuple, Set
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import logging
import re
from collections import defaultdict, Counter

logger = logging.getLogger(__name__)


class TellingType(str, Enum):
    """Types of telling (vs showing)"""
    DIRECT_EMOTION = "direct_emotion"  # 直接陈述情绪
    CHARACTER_TRAIT = "character_trait"  # 角色特征描述
    ABSTRACT_DESCRIPTION = "abstract_description"  # 抽象描述
    SUMMARY_STATEMENT = "summary_statement"  # 总结陈述
    JUDGMENT_STATEMENT = "judgment_statement"  # 判断陈述
    ADVERB_OVERUSE = "adverb_overuse"  # 副词过度使用


class ShowingTechnique(str, Enum):
    """Types of showing techniques"""
    SENSORY_DETAIL = "sensory_detail"  # 感官细节
    ACTION_BEAT = "action_beat"  # 动作节拍
    DIALOGUE = "dialogue"  # 对话
    METAPHOR_SIMILE = "metaphor_simile"  # 比喻
    SPECIFIC_DETAIL = "specific_detail"  # 具体细节
    INTERNAL_MONOLOGUE = "internal_monologue"  # 内心独白


@dataclass
class TellingInstance:
    """An instance of telling (vs showing)"""
    instance_id: str
    telling_type: TellingType
    original_text: str
    location_chapter: int
    line_number: int = 0

    # Analysis
    severity: str = "medium"  # "critical", "high", "medium", "low"
    confidence: float = 0.0  # 0-1

    # Suggestion
    suggested_rewrite: str = ""
    showing_suggestions: List[str] = field(default_factory=list)

    # Context
    context_before: str = ""
    context_after: str = ""


@dataclass
class ShowingInstance:
    """An instance of effective showing"""
    instance_id: str
    technique: ShowingTechnique
    text: str
    location_chapter: int

    # Analysis
    effectiveness_score: float = 0.0  # 0-1
    sensory_modalities: List[str] = field(default_factory=list)  # visual, auditory, etc.


@dataclass
class ShowTellRatio:
    """Show vs tell ratio for a chapter"""
    chapter_number: int
    telling_count: int = 0
    showing_count: int = 0
    neutral_count: int = 0

    # Metrics
    show_ratio: float = 0.0  # 0-1
    tell_ratio: float = 0.0  # 0-1
    balance_score: float = 0.0  # 0-1 (higher is better)

    # Breakdown by type
    telling_by_type: Dict[str, int] = field(default_factory=dict)
    showing_by_technique: Dict[str, int] = field(default_factory=dict)


@dataclass
class ShowTellReport:
    """Comprehensive show/tell analysis report"""
    chapter_number: int

    # Overall metrics
    show_tell_ratio: ShowTellRatio
    overall_balance: str  # "excellent", "good", "fair", "poor"
    narrative_impact_score: float  # 0-1

    # Instances found
    telling_instances: List[TellingInstance] = field(default_factory=list)
    showing_instances: List[ShowingInstance] = field(default_factory=list)

    # Statistics
    total_sentences: int = 0
    total_words: int = 0
    avg_sentence_length: float = 0.0

    # Recommendations
    recommendations: List[str] = field(default_factory=list)
    priority_improvements: List[str] = field(default_factory=list)


class ShowDontTellAnalyzer:
    """
    Show Don't Tell analyzer

    Identifies instances of telling vs showing in narrative,
    providing specific suggestions for improvement.
    """

    def __init__(self):
        """Initialize ShowDontTellAnalyzer"""
        # Telling patterns
        self.emotion_telling_patterns = [
            r"([\u4e00-\u9fa5]+)(很|非常|特别|极其|十分)([\u4e00-\u9fa5]{2,4})",
            # "很生气", "非常高兴", etc.
            r"([\u4e00-\u9fa5]+)(感到|感觉|觉得)([\u4e00-\u9fa5]{2,4})",
            # "感到悲伤", "觉得开心", etc.
        ]

        self.direct_emotion_words = [
            "生气", "高兴", "悲伤", "害怕", "紧张", "兴奋",
            "愤怒", "开心", "难过", "恐惧", "焦虑", "激动",
            "angry", "happy", "sad", "scared", "nervous", "excited"
        ]

        self.character_trait_words = [
            "聪明", "愚蠢", "勇敢", "懦弱", "善良", "邪恶",
            "美丽", "丑陋", "强大", "弱小", "富有", "贫穷",
            "smart", "stupid", "brave", "cowardly", "kind", "evil"
        ]

        self.abstract_description_words = [
            "美丽", "壮观", "宏伟", "神秘", "恐怖", "奇妙",
            "beautiful", "magnificent", "mysterious", "horrible", "wonderful"
        ]

        self.summary_indicators = [
            "经过一番战斗", "打了一架", "吵了一架", "谈了很久",
            "after a fight", "they argued", "they talked for a long time"
        ]

        self.judgment_indicators = [
            "这是", "那是", "显然", "当然", "毫无疑问",
            "this is", "that is", "obviously", "of course", "undoubtedly"
        ]

        self.adverb_overuse_patterns = [
            r"\w+地(快|慢|轻|重|大声|小声)",
            # "快速地", "慢慢地", etc.
        ]

        # Showing patterns
        self.sensory_detail_patterns = [
            r"(看到|听见|闻到|摸到|尝到|感觉)(.+)",
            # "看到...", "听见...", etc.
        ]

        self.action_beat_patterns = [
            r"([\u4e00-\u9fa5]+)(握|打|跑|跳|笑|哭|喊|叫)(.+)",
            # Action verbs
        ]

        self.metaphor_patterns = [
            r"像.+?一样", "如同", "仿佛", "好似",
            "like", "as if", "as though", "resembled"
        ]

        # Modality labels
        self.sensory_modalities = [
            "visual", "auditory", "tactile", "olfactory", "gustatory"
        ]

    def detect_direct_emotion_telling(
        self,
        text: str,
        chapter_number: int
    ) -> List[TellingInstance]:
        """
        Detect direct emotion statements (telling)

        Args:
            text: Text to analyze
            chapter_number: Chapter number

        Returns:
            List of TellingInstance objects
        """
        instances = []

        for emotion_word in self.direct_emotion_words:
            # Pattern: "很生气", "非常高兴", etc.
            pattern = rf"(.+?)(很|非常|特别|极其){emotion_word}"
            matches = re.finditer(pattern, text)

            for match in matches:
                instance = TellingInstance(
                    instance_id=f"emotion_{chapter_number}_{match.start()}",
                    telling_type=TellingType.DIRECT_EMOTION,
                    original_text=match.group(0),
                    location_chapter=chapter_number,
                    confidence=0.8,
                    suggested_rewrite=self._suggest_emotion_rewrite(emotion_word),
                    showing_suggestions=self._generate_emotion_showing_suggestions(emotion_word)
                )
                instances.append(instance)

        # Pattern: "感到生气", "觉得高兴", etc.
        for emotion_word in self.direct_emotion_words:
            pattern = rf"(.+?)(感到|感觉|觉得){emotion_word}"
            matches = re.finditer(pattern, text)

            for match in matches:
                instance = TellingInstance(
                    instance_id=f"emotion_feel_{chapter_number}_{match.start()}",
                    telling_type=TellingType.DIRECT_EMOTION,
                    original_text=match.group(0),
                    location_chapter=chapter_number,
                    confidence=0.7,
                    suggested_rewrite=self._suggest_emotion_rewrite(emotion_word),
                    showing_suggestions=self._generate_emotion_showing_suggestions(emotion_word)
                )
                instances.append(instance)

        return instances

    def detect_character_trait_telling(
        self,
        text: str,
        chapter_number: int
    ) -> List[TellingInstance]:
        """
        Detect character trait statements (telling)

        Args:
            text: Text to analyze
            chapter_number: Chapter number

        Returns:
            List of TellingInstance objects
        """
        instances = []

        for trait_word in self.character_trait_words:
            # Pattern: "很聪明", "非常勇敢", etc.
            pattern = rf"([\u4e00-\u9fa5]+)(很|非常|特别|极其|是一个|是个){trait_word}"
            matches = re.finditer(pattern, text)

            for match in matches:
                instance = TellingInstance(
                    instance_id=f"trait_{chapter_number}_{match.start()}",
                    telling_type=TellingType.CHARACTER_TRAIT,
                    original_text=match.group(0),
                    location_chapter=chapter_number,
                    confidence=0.75,
                    suggested_rewrite=f"通过行动展示{match.group(1)}的{trait_word}特质",
                    showing_suggestions=[
                        f"描述{match.group(1)}的具体行为来体现{trait_word}",
                        f"通过其他角色的反应来侧面表现{trait_word}",
                        f"使用具体事例而不是直接陈述"
                    ]
                )
                instances.append(instance)

        return instances

    def detect_abstract_description(
        self,
        text: str,
        chapter_number: int
    ) -> List[TellingInstance]:
        """
        Detect abstract descriptions (telling)

        Args:
            text: Text to analyze
            chapter_number: Chapter number

        Returns:
            List of TellingInstance objects
        """
        instances = []

        for abstract_word in self.abstract_description_words:
            # Pattern: "很美丽", "非常壮观", etc.
            pattern = rf"(.+?)(很|非常|特别|极其|十分){abstract_word}"
            matches = re.finditer(pattern, text)

            for match in matches:
                instance = TellingInstance(
                    instance_id=f"abstract_{chapter_number}_{match.start()}",
                    telling_type=TellingType.ABSTRACT_DESCRIPTION,
                    original_text=match.group(0),
                    location_chapter=chapter_number,
                    confidence=0.6,
                    suggested_rewrite=f"用具体的感官细节描述{match.group(1)}",
                    showing_suggestions=[
                        "描述视觉细节（颜色、形状、大小）",
                        "添加听觉、嗅觉等感官信息",
                        "使用具体、可观察的特征"
                    ]
                )
                instances.append(instance)

        return instances

    def detect_summary_statements(
        self,
        text: str,
        chapter_number: int
    ) -> List[TellingInstance]:
        """
        Detect summary statements (telling)

        Args:
            text: Text to analyze
            chapter_number: Chapter number

        Returns:
            List of TellingInstance objects
        """
        instances = []

        for summary_indicator in self.summary_indicators:
            if summary_indicator in text:
                instance = TellingInstance(
                    instance_id=f"summary_{chapter_number}_{text.find(summary_indicator)}",
                    telling_type=TellingType.SUMMARY_STATEMENT,
                    original_text=summary_indicator,
                    location_chapter=chapter_number,
                    confidence=0.7,
                    suggested_rewrite="将总结扩展为具体场景",
                    showing_suggestions=[
                        "展示具体的行动和对话",
                        "描述场景的细节和过程",
                        "让读者通过观察自己得出结论"
                    ]
                )
                instances.append(instance)

        return instances

    def detect_showing_techniques(
        self,
        text: str,
        chapter_number: int
    ) -> List[ShowingInstance]:
        """
        Detect effective showing techniques

        Args:
            text: Text to analyze
            chapter_number: Chapter number

        Returns:
            List of ShowingInstance objects
        """
        instances = []

        # Detect sensory details
        for pattern_str in self.sensory_detail_patterns:
            matches = re.finditer(pattern_str, text)
            for match in matches:
                instance = ShowingInstance(
                    instance_id=f"sensory_{chapter_number}_{match.start()}",
                    technique=ShowingTechnique.SENSORY_DETAIL,
                    text=match.group(0),
                    location_chapter=chapter_number,
                    effectiveness_score=0.8,
                    sensory_modalities=["visual"]  # Simplified
                )
                instances.append(instance)

        # Detect action beats
        for pattern_str in self.action_beat_patterns:
            matches = re.finditer(pattern_str, text)
            for match in matches:
                instance = ShowingInstance(
                    instance_id=f"action_{chapter_number}_{match.start()}",
                    technique=ShowingTechnique.ACTION_BEAT,
                    text=match.group(0),
                    location_chapter=chapter_number,
                    effectiveness_score=0.75
                )
                instances.append(instance)

        # Detect metaphors/similes
        for pattern_str in self.metaphor_patterns:
            matches = re.finditer(pattern_str, text)
            for match in matches:
                instance = ShowingInstance(
                    instance_id=f"metaphor_{chapter_number}_{match.start()}",
                    technique=ShowingTechnique.METAPHOR_SIMILE,
                    text=match.group(0),
                    location_chapter=chapter_number,
                    effectiveness_score=0.85
                )
                instances.append(instance)

        return instances

    def calculate_show_tell_ratio(
        self,
        text: str,
        chapter_number: int
    ) -> ShowTellRatio:
        """
        Calculate show vs tell ratio

        Args:
            text: Text to analyze
            chapter_number: Chapter number

        Returns:
            ShowTellRatio object
        """
        # Detect telling
        telling_instances = []
        telling_instances.extend(self.detect_direct_emotion_telling(text, chapter_number))
        telling_instances.extend(self.detect_character_trait_telling(text, chapter_number))
        telling_instances.extend(self.detect_abstract_description(text, chapter_number))
        telling_instances.extend(self.detect_summary_statements(text, chapter_number))

        # Detect showing
        showing_instances = self.detect_showing_techniques(text, chapter_number)

        # Count by type
        telling_by_type = Counter(instance.telling_type for instance in telling_instances)
        showing_by_technique = Counter(instance.technique for instance in showing_instances)

        # Calculate total words and sentences for neutral count
        sentences = re.split(r'[。！？.!?]', text)
        total_sentences = len([s for s in sentences if s.strip()])

        total_words = len(text)

        # Calculate ratios
        total_instances = len(telling_instances) + len(showing_instances)
        if total_instances > 0:
            show_ratio = len(showing_instances) / total_instances
            tell_ratio = len(telling_instances) / total_instances
        else:
            show_ratio = 0.5  # Neutral
            tell_ratio = 0.5

        # Calculate balance score (ideal is around 60-70% showing)
        if show_ratio > 0.7:
            balance_score = 1.0 - (show_ratio - 0.7)  # Too much showing
        elif show_ratio < 0.4:
            balance_score = show_ratio  # Not enough showing
        else:
            balance_score = 1.0  # Good balance

        return ShowTellRatio(
            chapter_number=chapter_number,
            telling_count=len(telling_instances),
            showing_count=len(showing_instances),
            neutral_count=total_sentences - len(telling_instances) - len(showing_instances),
            show_ratio=show_ratio,
            tell_ratio=tell_ratio,
            balance_score=balance_score,
            telling_by_type=dict(telling_by_type),
            showing_by_technique=dict(showing_by_technique)
        )

    def generate_chapter_report(
        self,
        content: str,
        chapter_number: int
    ) -> ShowTellReport:
        """
        Generate comprehensive show/tell analysis report

        Args:
            content: Chapter content
            chapter_number: Chapter number

        Returns:
            ShowTellReport object
        """
        # Calculate ratio
        ratio = self.calculate_show_tell_ratio(content, chapter_number)

        # Collect all telling instances
        telling_instances = []
        telling_instances.extend(self.detect_direct_emotion_telling(content, chapter_number))
        telling_instances.extend(self.detect_character_trait_telling(content, chapter_number))
        telling_instances.extend(self.detect_abstract_description(content, chapter_number))
        telling_instances.extend(self.detect_summary_statements(content, chapter_number))

        # Collect all showing instances
        showing_instances = self.detect_showing_techniques(content, chapter_number)

        # Calculate overall balance
        if ratio.balance_score >= 0.8:
            overall_balance = "excellent"
        elif ratio.balance_score >= 0.6:
            overall_balance = "good"
        elif ratio.balance_score >= 0.4:
            overall_balance = "fair"
        else:
            overall_balance = "poor"

        # Calculate narrative impact score
        # Higher showing ratio = higher impact
        narrative_impact = ratio.show_ratio * 0.7 + ratio.balance_score * 0.3

        # Calculate statistics
        sentences = re.split(r'[。！？.!?]', content)
        total_sentences = len([s for s in sentences if s.strip()])
        total_words = len(content)
        avg_sentence_length = total_words / total_sentences if total_sentences > 0 else 0

        # Generate recommendations
        recommendations = self._generate_recommendations(ratio, telling_instances)
        priority_improvements = self._generate_priority_improvements(telling_instances)

        return ShowTellReport(
            chapter_number=chapter_number,
            show_tell_ratio=ratio,
            overall_balance=overall_balance,
            narrative_impact_score=narrative_impact,
            telling_instances=telling_instances[:10],  # Limit to top 10
            showing_instances=showing_instances[:10],
            total_sentences=total_sentences,
            total_words=total_words,
            avg_sentence_length=avg_sentence_length,
            recommendations=recommendations,
            priority_improvements=priority_improvements
        )

    def _suggest_emotion_rewrite(self, emotion: str) -> str:
        """Suggest rewrite for emotion telling"""
        suggestions = {
            "生气": "通过动作、表情、生理反应表现愤怒",
            "高兴": "通过笑容、动作、语言表现喜悦",
            "悲伤": "通过眼泪、动作、环境表现悲伤",
            "害怕": "通过颤抖、冷汗、逃避表现恐惧",
            "紧张": "通过心跳、出汗、小动作表现紧张"
        }
        return suggestions.get(emotion, "通过具体表现展示情绪")

    def _generate_emotion_showing_suggestions(self, emotion: str) -> List[str]:
        """Generate specific showing suggestions for emotion"""
        suggestions = {
            "生气": [
                "描写紧握的拳头、通红的脸",
                "描述提高的音量、急促的呼吸",
                "表现摔东西、踱步等动作"
            ],
            "高兴": [
                "描写嘴角的微笑、眼里的光芒",
                "描述轻快的步伐、哼唱的小曲",
                "表现与他人分享好消息的行为"
            ],
            "悲伤": [
                "描写落下的眼泪、低垂的头",
                "描述缓慢的动作、沉默寡言",
                "表现对周围事物失去兴趣"
            ],
            "害怕": [
                "描写颤抖的手、冷汗",
                "描述急促的心跳、回避的眼神",
                "表现想要逃离、寻找遮蔽的行为"
            ],
            "紧张": [
                "描写咬指甲、踱步",
                "描述结巴的语言、频繁的清嗓子",
                "表现频繁看时间、检查门锁等行为"
            ]
        }
        return suggestions.get(emotion, ["通过具体行动表现", "通过生理反应表现", "通过环境描写表现"])

    def _generate_recommendations(
        self,
        ratio: ShowTellRatio,
        telling_instances: List[TellingInstance]
    ) -> List[str]:
        """Generate improvement recommendations"""
        recommendations = []

        if ratio.show_ratio < 0.4:
            recommendations.append("展示比例过低，建议增加具体场景描写")

        if ratio.show_ratio > 0.8:
            recommendations.append("展示比例过高，可能影响节奏，适当增加简洁叙述")

        # Check for specific telling types
        telling_types = Counter(instance.telling_type for instance in telling_instances)

        if telling_types[TellingType.DIRECT_EMOTION] > 3:
            recommendations.append("发现多处直接情绪陈述，建议用行动和生理反应代替")

        if telling_types[TellingType.CHARACTER_TRAIT] > 2:
            recommendations.append("发现多处角色特征描述，建议通过具体事例展示")

        if telling_types[TellingType.ABSTRACT_DESCRIPTION] > 2:
            recommendations.append("发现多处抽象描述，建议添加感官细节")

        if telling_types[TellingType.SUMMARY_STATEMENT] > 1:
            recommendations.append("发现总结陈述，建议扩展为具体场景")

        if not recommendations:
            recommendations.append("展示与讲述比例适当")

        return recommendations

    def _generate_priority_improvements(
        self,
        telling_instances: List[TellingInstance]
    ) -> List[str]:
        """Generate priority improvement list"""
        # Sort by severity and confidence
        priority_instances = sorted(
            telling_instances,
            key=lambda x: (x.severity, x.confidence),
            reverse=True
        )

        improvements = []
        for instance in priority_instances[:5]:
            improvement = f"修改：{instance.original_text[:30]}... → {instance.suggested_rewrite}"
            improvements.append(improvement)

        return improvements
