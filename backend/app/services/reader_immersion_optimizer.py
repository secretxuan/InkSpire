"""
Reader Immersion Optimization System

This module analyzes and optimizes reader immersion in novels,
ensuring show-don't-tell technique, sensory details, and emotional concreteness.

Key features:
- Show vs Tell analysis (展示而非讲述)
- Sensory detail detection (五感描写检测)
- Emotional concreteness analysis (情感具体化)
- Pacing variation analysis (节奏变化分析)
- Immersion scoring (沉浸感评分)
- Improvement suggestions (改进建议)

Round 215: 读者沉浸感优化系统
"""

from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field
from collections import defaultdict, Counter
from enum import Enum
import re
import logging

logger = logging.getLogger(__name__)


class ImmersionIssueType(str, Enum):
    """Types of immersion issues"""
    TOO_MUCH_TELL = "too_much_tell"  # 过度讲述
    LACKS_SENSORY = "lacks_sensory"  # 缺乏感官描写
    ABSTRACT_EMOTION = "abstract_emotion"  # 抽象情感
    MONOTONOUS_PACING = "monotonous_pacing"  # 单调节奏
    INFO_DUMP = "info_dump"  # 信息倾倒
    PASSIVE_VOICE = "passive_voice"  # 被动语态


class SenseType(str, Enum):
    """Types of sensory descriptions"""
    VISUAL = "visual"  # 视觉
    AUDITORY = "auditory"  # 听觉
    OLFACTORY = "olfactory"  # 嗅觉
    GUSTATORY = "gustatory"  # 味觉
    TACTILE = "tactile"  # 触觉


@dataclass
class SensoryDetail:
    """A sensory description"""
    sense_type: SenseType
    description: str
    chapter_number: int
    line_position: int


@dataclass
class ShowTellSegment:
    """A segment analyzed for show vs tell"""
    text: str
    is_show: bool
    is_tell: bool
    show_score: float  # 0-1
    tell_score: float  # 0-1
    chapter_number: int


@dataclass
class EmotionDescription:
    """An emotion description"""
    text: str
    is_abstract: bool  # True if abstract ("他很生气")
    is_concrete: bool  # True if concrete (actions, expressions)
    concreteness_score: float  # 0-1
    chapter_number: int


@dataclass
class PacingPattern:
    """Pacing pattern in text"""
    sentence_lengths: List[int]
    avg_length: float
    length_variance: float
    has_variation: bool
    variety_score: float  # 0-1


@dataclass
class ImmersionReport:
    """Report on reader immersion quality"""
    total_segments_analyzed: int

    # Show vs Tell metrics
    show_ratio: float  # 0-1
    tell_ratio: float  # 0-1
    show_tell_balance: float  # 0-1

    # Sensory metrics
    sensory_details_count: int
    visual_count: int
    auditory_count: int
    olfactory_count: int
    gustatory_count: int
    tactile_count: int
    sensory_richness: float  # 0-1

    # Emotion metrics
    total_emotions: int
    abstract_emotions: int
    concrete_emotions: int
    emotion_concreteness: float  # 0-1

    # Pacing metrics
    avg_sentence_length: float
    pacing_variety: float  # 0-1

    # Overall score
    immersion_score: float  # 0-1

    # Issues found
    issues: List[str]

    # Recommendations
    recommendations: List[str]


class ShowTellAnalyzer:
    """Analyze show vs tell technique"""

    def __init__(self):
        """Initialize the analyzer"""
        # Tell indicators (abstract descriptions)
        self.tell_patterns = [
            r'[\u4e00-\u9fa5]+(?:是|显得)(?:非常|很|挺|颇)(?:[\u4e00-\u9fa5]+)',
            r'[\u4e00-\u9fa5]+(?:感到|觉得)(?:[\u4e00-\u9fa5]+)',
        ]

        # Show indicators (concrete actions, details)
        self.show_indicators = [
            '动作', '神态', '目光', '笑容', '眼神',
            '皱眉', '点头', '摇头', '转身', '停顿',
            '抓紧', '松开', '颤抖', '僵硬'
        ]

    def analyze_segment(
        self,
        text: str,
        chapter_num: int
    ) -> ShowTellSegment:
        """Analyze a text segment for show vs tell"""
        # Calculate tell score
        tell_score = 0.0
        for pattern in self.tell_patterns:
            if re.search(pattern, text):
                tell_score += 0.5

        tell_score = min(1.0, tell_score)

        # Calculate show score
        show_score = 0.0
        show_count = sum(1 for indicator in self.show_indicators if indicator in text)
        show_score = min(1.0, show_count * 0.2)

        # Determine if segment is show or tell (lowered threshold)
        is_show = show_score > 0.2
        is_tell = tell_score > 0.3

        return ShowTellSegment(
            text=text,
            is_show=is_show,
            is_tell=is_tell,
            show_score=show_score,
            tell_score=tell_score,
            chapter_number=chapter_num
        )

    def analyze_chapter(
        self,
        content: str,
        chapter_num: int
    ) -> Tuple[float, float]:
        """Analyze entire chapter for show vs tell ratio"""
        # Split into segments (paragraphs or sentences)
        segments = re.split(r'[。！？]', content)

        show_count = 0
        tell_count = 0
        total = 0

        for segment in segments:
            if len(segment.strip()) > 5:  # Ignore very short segments
                analysis = self.analyze_segment(segment, chapter_num)
                if analysis.is_show:
                    show_count += 1
                if analysis.is_tell:
                    tell_count += 1
                total += 1

        if total == 0:
            return 0.5, 0.5

        show_ratio = show_count / total
        tell_ratio = tell_count / total

        return show_ratio, tell_ratio


class SensoryDetailDetector:
    """Detect sensory descriptions in text"""

    def __init__(self):
        """Initialize the detector"""
        # Visual indicators
        self.visual_keywords = [
            '看', '见', '观', '望', '瞧', '注视', '凝视',
            '红色', '蓝色', '绿色', '黄色', '黑色', '白色',
            '明亮', '昏暗', '闪烁', '发光', '阴影', '色彩',
            '形状', '大小', '高低', '远近'
        ]

        # Auditory indicators
        self.auditory_keywords = [
            '听', '闻', '声音', '响', '喊', '叫', '呼',
            '安静', '嘈杂', '喧哗', '寂静', '轰鸣',
            '歌唱', '说话', '耳语', '咆哮', '哭泣'
        ]

        # Olfactory indicators
        self.olafactory_keywords = [
            '闻', '嗅', '气味', '香味', '臭味',
            '芬芳', '腥臭', '清香', '刺鼻'
        ]

        # Gustatory indicators
        self.gustatory_keywords = [
            '尝', '味道', '甜', '酸', '苦', '辣', '咸',
            '美味', '难吃', '可口', '苦涩'
        ]

        # Tactile indicators
        self.tactile_keywords = [
            '摸', '触', '碰', '感觉', '冷', '热',
            '软', '硬', '滑', '粗糙', '温暖', '寒冷',
            '疼痛', '舒适', '刺痛', '麻木'
        ]

    def detect_sensory_details(
        self,
        content: str,
        chapter_num: int
    ) -> List[SensoryDetail]:
        """Detect all sensory details in content"""
        details = []

        # Detect visual details
        for keyword in self.visual_keywords:
            if keyword in content:
                details.append(SensoryDetail(
                    sense_type=SenseType.VISUAL,
                    description=keyword,
                    chapter_number=chapter_num,
                    line_position=content.find(keyword)
                ))

        # Detect auditory details
        for keyword in self.auditory_keywords:
            if keyword in content:
                details.append(SensoryDetail(
                    sense_type=SenseType.AUDITORY,
                    description=keyword,
                    chapter_number=chapter_num,
                    line_position=content.find(keyword)
                ))

        # Detect olfactory details
        for keyword in self.olafactory_keywords:
            if keyword in content:
                details.append(SensoryDetail(
                    sense_type=SenseType.OLFACTORY,
                    description=keyword,
                    chapter_number=chapter_num,
                    line_position=content.find(keyword)
                ))

        # Detect gustatory details
        for keyword in self.gustatory_keywords:
            if keyword in content:
                details.append(SensoryDetail(
                    sense_type=SenseType.GUSTATORY,
                    description=keyword,
                    chapter_number=chapter_num,
                    line_position=content.find(keyword)
                ))

        # Detect tactile details
        for keyword in self.tactile_keywords:
            if keyword in content:
                details.append(SensoryDetail(
                    sense_type=SenseType.TACTILE,
                    description=keyword,
                    chapter_number=chapter_num,
                    line_position=content.find(keyword)
                ))

        return details

    def calculate_sensory_richness(
        self,
        details: List[SensoryDetail]
    ) -> float:
        """Calculate sensory richness score (0-1)"""
        if not details:
            return 0.0

        # Count different senses used
        senses_used = set(d.sense_type for d in details)

        # More senses = higher richness
        richness = len(senses_used) / 5.0  # 5 senses total

        # Also consider total detail count
        detail_bonus = min(0.2, len(details) * 0.01)

        return min(1.0, richness + detail_bonus)


class EmotionConcretenessAnalyzer:
    """Analyze emotional concreteness"""

    def __init__(self):
        """Initialize the analyzer"""
        # Abstract emotion words
        self.abstract_emotions = [
            '生气', '愤怒', '高兴', '开心', '悲伤', '难过',
            '恐惧', '害怕', '惊讶', '震惊', '厌恶', '讨厌',
            '害羞', '尴尬', '骄傲', '自豪', '嫉妒', '羡慕'
        ]

        # Concrete emotion indicators (actions, expressions, physical reactions)
        self.concrete_indicators = [
            # Facial expressions
            '皱眉', '微笑', '大笑', '哭泣', '流泪',
            '瞪眼', '闭眼', '张嘴', '咬唇',
            '眉头', '笑容', '眼神',

            # Physical reactions
            '颤抖', '僵硬', '放松', '紧握', '松开',
            '心跳加速', '呼吸急促', '脸红', '脸色苍白',

            # Actions
            '拍', '跺脚', '拥抱', '推开', '转身',
            '停顿', '后退', '前进', '用力', '点头'
        ]

    def analyze_emotion(
        self,
        text: str,
        chapter_num: int
    ) -> EmotionDescription:
        """Analyze emotion description for concreteness"""
        # Check for abstract emotions
        abstract_found = []
        for emotion in self.abstract_emotions:
            if emotion in text:
                abstract_found.append(emotion)

        # Check for concrete indicators
        concrete_count = sum(1 for indicator in self.concrete_indicators if indicator in text)

        # Determine if abstract or concrete
        is_abstract = len(abstract_found) > 0
        is_concrete = concrete_count > 0

        # Calculate concreteness score
        if is_concrete and not is_abstract:
            score = 1.0
        elif is_concrete and is_abstract:
            score = 0.7  # Mix of both
        elif not is_concrete and is_abstract:
            score = 0.3  # Only abstract
        else:
            score = 0.5  # Neither

        return EmotionDescription(
            text=text,
            is_abstract=is_abstract,
            is_concrete=is_concrete,
            concreteness_score=score,
            chapter_number=chapter_num
        )


class PacingAnalyzer:
    """Analyze pacing variation"""

    def __init__(self):
        """Initialize the analyzer"""
        pass

    def analyze_sentence_lengths(self, content: str) -> List[int]:
        """Extract sentence lengths"""
        # Split by sentence terminators
        sentences = re.split(r'[。！？]', content)

        # Calculate lengths
        lengths = [len(s.strip()) for s in sentences if len(s.strip()) > 0]

        return lengths

    def analyze_pacing(self, content: str) -> PacingPattern:
        """Analyze pacing pattern"""
        lengths = self.analyze_sentence_lengths(content)

        if not lengths:
            return PacingPattern(
                sentence_lengths=[],
                avg_length=0.0,
                length_variance=0.0,
                has_variation=False,
                variety_score=0.0
            )

        # Calculate statistics
        avg_length = sum(lengths) / len(lengths)

        # Calculate variance
        variance = sum((l - avg_length) ** 2 for l in lengths) / len(lengths)

        # Determine if has good variation
        has_variation = variance > 10.0

        # Calculate variety score
        variety_score = min(1.0, variance / 50.0)

        return PacingPattern(
            sentence_lengths=lengths,
            avg_length=avg_length,
            length_variance=variance,
            has_variation=has_variation,
            variety_score=variety_score
        )


class ReaderImmersionOptimizer:
    """Main reader immersion optimization system"""

    def __init__(self):
        """Initialize the optimizer"""
        self.show_tell_analyzer = ShowTellAnalyzer()
        self.sensory_detector = SensoryDetailDetector()
        self.emotion_analyzer = EmotionConcretenessAnalyzer()
        self.pacing_analyzer = PacingAnalyzer()

    def analyze_chapter(
        self,
        content: str,
        chapter_num: int
    ) -> ImmersionReport:
        """Analyze a chapter for immersion quality"""
        # Analyze show vs tell
        show_ratio, tell_ratio = self.show_tell_analyzer.analyze_chapter(content, chapter_num)
        show_tell_balance = 1.0 - abs(show_ratio - tell_ratio)

        # Detect sensory details
        sensory_details = self.sensory_detector.detect_sensory_details(content, chapter_num)
        sensory_richness = self.sensory_detector.calculate_sensory_richness(sensory_details)

        # Count by sense type
        visual_count = sum(1 for d in sensory_details if d.sense_type == SenseType.VISUAL)
        auditory_count = sum(1 for d in sensory_details if d.sense_type == SenseType.AUDITORY)
        olfactory_count = sum(1 for d in sensory_details if d.sense_type == SenseType.OLFACTORY)
        gustatory_count = sum(1 for d in sensory_details if d.sense_type == SenseType.GUSTATORY)
        tactile_count = sum(1 for d in sensory_details if d.sense_type == SenseType.TACTILE)

        # Analyze emotions
        segments = re.split(r'[。！？]', content)
        emotions = []
        for segment in segments:
            if len(segment.strip()) > 3:
                emotion = self.emotion_analyzer.analyze_emotion(segment, chapter_num)
                if emotion.is_abstract or emotion.is_concrete:
                    emotions.append(emotion)

        abstract_count = sum(1 for e in emotions if e.is_abstract)
        concrete_count = sum(1 for e in emotions if e.is_concrete)
        emotion_concreteness = concrete_count / len(emotions) if emotions else 0.5

        # Analyze pacing
        pacing_pattern = self.pacing_analyzer.analyze_pacing(content)

        # Calculate overall immersion score
        immersion_score = (
            show_tell_balance * 0.3 +
            sensory_richness * 0.3 +
            emotion_concreteness * 0.2 +
            pacing_pattern.variety_score * 0.2
        )

        # Identify issues
        issues = self._identify_issues(
            show_ratio, tell_ratio, sensory_richness,
            emotion_concreteness, pacing_pattern.variety_score
        )

        # Generate recommendations
        recommendations = self._generate_recommendations(
            show_ratio, sensory_richness, emotion_concreteness,
            pacing_pattern.variety_score, issues
        )

        return ImmersionReport(
            total_segments_analyzed=len(segments),
            show_ratio=show_ratio,
            tell_ratio=tell_ratio,
            show_tell_balance=show_tell_balance,
            sensory_details_count=len(sensory_details),
            visual_count=visual_count,
            auditory_count=auditory_count,
            olfactory_count=olfactory_count,
            gustatory_count=gustatory_count,
            tactile_count=tactile_count,
            sensory_richness=sensory_richness,
            total_emotions=len(emotions),
            abstract_emotions=abstract_count,
            concrete_emotions=concrete_count,
            emotion_concreteness=emotion_concreteness,
            avg_sentence_length=pacing_pattern.avg_length,
            pacing_variety=pacing_pattern.variety_score,
            immersion_score=immersion_score,
            issues=issues,
            recommendations=recommendations
        )

    def _identify_issues(
        self,
        show_ratio: float,
        tell_ratio: float,
        sensory_richness: float,
        emotion_concreteness: float,
        pacing_variety: float
    ) -> List[str]:
        """Identify immersion issues"""
        issues = []

        if tell_ratio > 0.6:
            issues.append("过度使用讲述（Tell），应该增加展示（Show）")

        if sensory_richness < 0.3:
            issues.append("感官描写不足，缺乏视觉、听觉等细节")

        if emotion_concreteness < 0.4:
            issues.append("情感描写过于抽象，应该通过动作和表情展示")

        if pacing_variety < 0.3:
            issues.append("句式节奏单一，缺乏变化")

        return issues

    def _generate_recommendations(
        self,
        show_ratio: float,
        sensory_richness: float,
        emotion_concreteness: float,
        pacing_variety: float,
        issues: List[str]
    ) -> List[str]:
        """Generate improvement recommendations"""
        recommendations = []

        # Calculate tell_ratio from show_ratio
        tell_ratio = 1.0 - show_ratio

        if tell_ratio > 0.6:
            recommendations.append("将部分讲述改为展示：通过角色的行动、对话和反应来表现，而非直接说明")

        if sensory_richness < 0.3:
            recommendations.append("增加感官描写：描述场景的视觉细节、声音、气味等，让读者身临其境")

        if emotion_concreteness < 0.4:
            recommendations.append("情感具体化：用表情、动作、生理反应来替代抽象的情感词")

        if pacing_variety < 0.3:
            recommendations.append("丰富句式节奏：混合使用短句和长句，创造紧张和舒缓的变化")

        if not recommendations:
            recommendations.append("沉浸感良好，继续保持")

        return recommendations
