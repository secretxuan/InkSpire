"""
Writing Style Consistency Tracker

This module tracks writing style consistency across chapters,
ensuring the author's "voice" remains consistent throughout the novel.

Key features:
- Narrative perspective tracking
- Dialogue/description density analysis
- Sentence structure complexity
- Vocabulary formality level
- Rhetorical device detection
- Tone and emotional consistency
- Style shift detection

Round 204: 写作风格一致性追踪系统
"""

from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass, field
from enum import Enum
import re
import logging
from collections import defaultdict
from statistics import mean, stdev

logger = logging.getLogger(__name__)


class NarrativePerspective(str, Enum):
    """Narrative perspectives"""
    FIRST_PERSON = "first_person"  # 我, 我们
    THIRD_PERSON_LIMITED = "third_person_limited"  # 他/她, 有限视角
    THIRD_PERSON_OMNISCIENT = "third_person_omniscient"  # 全知视角
    SECOND_PERSON = "second_person"  # 你 (罕见)
    MIXED = "mixed"  # 混合视角


class ToneType(str, Enum):
    """Tone types"""
    HUMOROUS = "humorous"
    SERIOUS = "serious"
    SARCASTIC = "sarcastic"
    NEUTRAL = "neutral"
    ROMANTIC = "romantic"
    DARK = "dark"
    OPTIMISTIC = "optimistic"
    PESSIMISTIC = "pessimistic"


@dataclass
class StyleFeatures:
    """Extracted style features from a chapter"""
    chapter_number: int

    # Narrative perspective
    narrative_perspective: NarrativePerspective
    first_person_ratio: float = 0.0
    third_person_ratio: float = 0.0

    # Dialogue features
    dialogue_density: float = 0.0  # 0-1
    dialogue_ratio: float = 0.0

    # Description features
    description_density: float = 0.0
    imagery_density: float = 0.0

    # Sentence features
    avg_sentence_length: float = 0.0
    complex_sentence_ratio: float = 0.0
    sentence_variety: float = 0.0

    # Vocabulary features
    formality_level: float = 0.0  # 0-1 (casual to formal)
    vocabulary_complexity: float = 0.0
    archaic_word_ratio: float = 0.0

    # Rhetorical features
    metaphor_density: float = 0.0
    rhetoric_density: float = 0.0

    # Tone
    tone: ToneType = ToneType.NEUTRAL
    emotional_intensity: float = 0.0


@dataclass
class StyleShift:
    """A detected shift in writing style"""
    chapter_from: int
    chapter_to: int
    shift_type: str  # perspective, tone, formality, etc.
    from_value: Any
    to_value: Any
    severity: str  # minor, moderate, major
    description: str


@dataclass
class StyleInconsistency:
    """A style inconsistency issue"""
    chapter_number: int
    inconsistency_type: str
    description: str
    severity: str  # minor, moderate, major
    suggestion: str


@dataclass
class StyleConsistencyReport:
    """Comprehensive style consistency report"""
    total_chapters: int
    overall_consistency_score: float = 0.0  # 0-100

    # Style profile
    dominant_perspective: NarrativePerspective = NarrativePerspective.THIRD_PERSON_LIMITED
    dominant_tone: ToneType = ToneType.NEUTRAL
    avg_formality_level: float = 0.0

    # Consistency scores by dimension
    perspective_consistency: float = 0.0
    tone_consistency: float = 0.0
    formality_consistency: float = 0.0
    dialogue_consistency: float = 0.0
    structure_consistency: float = 0.0

    # Style evolution
    style_evolution: List[Dict[str, float]] = field(default_factory=list)

    # Issues
    style_shifts: List[StyleShift] = field(default_factory=list)
    inconsistencies: List[StyleInconsistency] = field(default_factory=list)

    # Recommendations
    recommendations: List[str] = field(default_factory=list)

    # Chapter features
    chapter_features: Dict[int, StyleFeatures] = field(default_factory=dict)


class StyleFeatureExtractor:
    """Extract style features from chapter content"""

    def __init__(self):
        """Initialize StyleFeatureExtractor"""
        # First person pronouns
        self.first_person_pronouns = ['我', '我们', '咱们', '本人']

        # Third person pronouns
        self.third_person_pronouns = ['他', '她', '它', '他们', '她们', '它们']

        # Second person pronouns
        self.second_person_pronouns = ['你', '你们', '您']

        # Dialogue markers
        self.dialogue_markers = ['"', '"', '"', '"', ':', '：', '说', '道', '问', '答', '喊', '叫']

        # Formal words
        self.formal_words = [
            '因此', '然而', '此外', '总之', '鉴于', '综上所述',
            '颇为', '甚是', '亦', '乃', '遂', '故', '予以',
            '进行', '实施', '采取', '加以', '予以', '致使'
        ]

        # Casual words
        self.casual_words = [
            '吧', '嘛', '呗', '哦', '啊', '呀', '哇', '啦',
            '超级', '特别', '巨', '贼', '挺', '蛮', '好'
        ]

        # Archaic/literary words
        self.archaic_words = [
            '之', '乎', '者', '也', '矣', '焉', '哉', '兮',
            '吾', '汝', '尔', '其', '乃', '且', '夫', '盖'
        ]

        # Metaphor indicators
        self.metaphor_patterns = [
            r'仿佛', r'好像', r'如同', r'宛如', r'犹如', r'恰似',
            r'像是', r'好比', r'如同', r'好比', r'一般'
        ]

        # Tone indicators
        self.humorous_indicators = ['有趣', '好笑', '滑稽', '幽默', '搞笑', '逗']
        self.serious_indicators = ['严肃', '庄重', '认真', '郑重', '正式']
        self.sarcastic_indicators = ['讽刺', '嘲弄', '挖苦', '反讽']
        self.romantic_indicators = ['浪漫', '温柔', '甜蜜', '深情']
        self.dark_indicators = ['黑暗', '阴森', '恐怖', '绝望', '凄凉']

    def extract_features(self, chapter_number: int, content: str) -> StyleFeatures:
        """Extract all style features from chapter content"""
        if not content or not content.strip():
            return StyleFeatures(chapter_number=chapter_number,
                               narrative_perspective=NarrativePerspective.THIRD_PERSON_LIMITED)

        # Extract narrative perspective
        perspective = self._extract_narrative_perspective(content)
        first_ratio, third_ratio = self._calculate_perspective_ratios(content)

        # Extract dialogue features
        dialogue_density, dialogue_ratio = self._extract_dialogue_features(content)

        # Extract description features
        description_density, imagery_density = self._extract_description_features(content)

        # Extract sentence features
        avg_len, complex_ratio, variety = self._extract_sentence_features(content)

        # Extract vocabulary features
        formality, complexity, archaic = self._extract_vocabulary_features(content)

        # Extract rhetorical features
        metaphor_density, rhetoric_density = self._extract_rhetorical_features(content)

        # Extract tone
        tone, emotional_intensity = self._extract_tone(content)

        return StyleFeatures(
            chapter_number=chapter_number,
            narrative_perspective=perspective,
            first_person_ratio=first_ratio,
            third_person_ratio=third_ratio,
            dialogue_density=dialogue_density,
            dialogue_ratio=dialogue_ratio,
            description_density=description_density,
            imagery_density=imagery_density,
            avg_sentence_length=avg_len,
            complex_sentence_ratio=complex_ratio,
            sentence_variety=variety,
            formality_level=formality,
            vocabulary_complexity=complexity,
            archaic_word_ratio=archaic,
            metaphor_density=metaphor_density,
            rhetoric_density=rhetoric_density,
            tone=tone,
            emotional_intensity=emotional_intensity
        )

    def _extract_narrative_perspective(self, content: str) -> NarrativePerspective:
        """Determine narrative perspective"""
        first_count = sum(1 for pronoun in self.first_person_pronouns
                         if pronoun in content)
        third_count = sum(1 for pronoun in self.third_person_pronouns
                         if pronoun in content)
        second_count = sum(1 for pronoun in self.second_person_pronouns
                          if pronoun in content)

        total = first_count + third_count + second_count
        if total == 0:
            return NarrativePerspective.THIRD_PERSON_LIMITED

        first_ratio = first_count / total
        third_ratio = third_count / total
        second_ratio = second_count / total

        # Check for mixed perspective
        max_ratio = max(first_ratio, third_ratio, second_ratio)
        if max_ratio < 0.7:
            return NarrativePerspective.MIXED

        if first_ratio >= 0.7:
            return NarrativePerspective.FIRST_PERSON
        elif second_ratio >= 0.7:
            return NarrativePerspective.SECOND_PERSON
        else:
            # Distinguish between limited and omniscient
            # Omniscient often uses multiple character names and internal states
            character_refs = len(re.findall(r'他|她', content))
            internal_states = len(re.findall(r'想|觉得|认为|感到|意识到', content))

            if character_refs > 10 and internal_states > 5:
                return NarrativePerspective.THIRD_PERSON_OMNISCIENT
            else:
                return NarrativePerspective.THIRD_PERSON_LIMITED

    def _calculate_perspective_ratios(self, content: str) -> Tuple[float, float]:
        """Calculate first and third person pronoun ratios"""
        words = list(content)  # Chinese characters
        if not words:
            return 0.0, 0.0

        first_count = sum(1 for char in words if char in self.first_person_pronouns)
        third_count = sum(1 for char in words if char in self.third_person_pronouns)

        total = len(words)
        first_ratio = first_count / total if total > 0 else 0.0
        third_ratio = third_count / total if total > 0 else 0.0

        return first_ratio, third_ratio

    def _extract_dialogue_features(self, content: str) -> Tuple[float, float]:
        """Extract dialogue density and ratio"""
        # Count dialogue markers
        dialogue_count = 0
        for marker in self.dialogue_markers:
            dialogue_count += content.count(marker)

        # Count quoted dialogue
        quoted_dialogue = len(re.findall(r'["«『「](.*?)["」』」]', content))

        total_chars = len(content)
        if total_chars == 0:
            return 0.0, 0.0

        # Estimate dialogue density
        dialogue_density = min(1.0, (dialogue_count + quoted_dialogue * 10) / total_chars)

        # Estimate dialogue ratio (lines with dialogue)
        lines = content.split('\n')
        dialogue_lines = sum(1 for line in lines if any(m in line for m in self.dialogue_markers))
        dialogue_ratio = dialogue_lines / len(lines) if lines else 0.0

        return dialogue_density, dialogue_ratio

    def _extract_description_features(self, content: str) -> Tuple[float, float]:
        """Extract description and imagery density"""
        # Description indicators
        desc_patterns = [
            r'看着', r'看见', r'发现', r'注意到',
            r'显得', r'看起来', r'仿佛', r'好像'
        ]

        # Imagery indicators (visual, auditory, etc.)
        imagery_patterns = [
            r'颜色', r'红色', r'蓝色', r'绿色', r'白色', r'黑色',
            r'声音', r'响声', r'噪音', r'安静', r'寂静',
            r'气味', r'香味', r'臭味', r'芳香',
            r'触', r'摸', r'感觉', r'冰冷', r'温暖', r'柔软'
        ]

        desc_count = sum(len(re.findall(p, content)) for p in desc_patterns)
        imagery_count = sum(len(re.findall(p, content)) for p in imagery_patterns)

        total_chars = len(content)
        if total_chars == 0:
            return 0.0, 0.0

        description_density = min(1.0, desc_count / total_chars * 100)
        imagery_density = min(1.0, imagery_count / total_chars * 100)

        return description_density, imagery_density

    def _extract_sentence_features(self, content: str) -> Tuple[float, float, float]:
        """Extract sentence structure features"""
        # Split into sentences
        sentences = re.split(r'[。！？\n]', content)
        sentences = [s.strip() for s in sentences if s.strip()]

        if not sentences:
            return 0.0, 0.0, 0.0

        # Average sentence length
        lengths = [len(s) for s in sentences]
        avg_length = mean(lengths)

        # Complex sentence ratio (has conjunctions or multiple clauses)
        complex_indicators = ['因为', '所以', '虽然', '但是', '如果', '那么', '不仅', '而且']
        complex_count = sum(1 for s in sentences if any(ind in s for ind in complex_indicators))
        complex_ratio = complex_count / len(sentences)

        # Sentence variety (variance in length)
        if len(lengths) > 1:
            length_variance = stdev(lengths) if len(lengths) > 1 else 0
            variety = min(1.0, length_variance / avg_length) if avg_length > 0 else 0.0
        else:
            variety = 0.0

        return avg_length, complex_ratio, variety

    def _extract_vocabulary_features(self, content: str) -> Tuple[float, float, float]:
        """Extract vocabulary features"""
        chars = list(content)
        if not chars:
            return 0.0, 0.0, 0.0

        # Formal words
        formal_count = sum(1 for word in self.formal_words if word in content)

        # Casual words
        casual_count = sum(1 for word in self.casual_words if word in content)

        # Archaic words
        archaic_count = sum(1 for word in self.archaic_words if word in content)

        # Calculate formality (0=casual, 1=formal)
        total_style_words = formal_count + casual_count + 1
        formality = formal_count / total_style_words
        formality = max(0.0, min(1.0, formality))

        # Calculate complexity (avg word length, rare chars)
        rare_chars = sum(1 for char in chars if ord(char) > 0x6000)  # Less common chars
        complexity = rare_chars / len(chars) if chars else 0.0

        # Archaic ratio
        archaic_ratio = archaic_count / len(chars) if chars else 0.0

        return formality, complexity, archaic_ratio

    def _extract_rhetorical_features(self, content: str) -> Tuple[float, float]:
        """Extract rhetorical device usage"""
        # Metaphor density
        metaphor_count = sum(len(re.findall(p, content)) for p in self.metaphor_patterns)

        # Other rhetoric (parallelism, repetition, etc.)
        parallelism_patterns = [
            r'(.*?[，。]).*?\1',  # Repetition
            r'不仅.*?而且',  # Not only... but also
            r'既.*?又',  # Both... and
            r'或是.*?或是',  # Either... or
        ]

        rhetoric_count = sum(len(re.findall(p, content)) for p in parallelism_patterns)

        total_chars = len(content)
        if total_chars == 0:
            return 0.0, 0.0

        metaphor_density = min(1.0, metaphor_count / total_chars * 50)
        rhetoric_density = min(1.0, rhetoric_count / total_chars * 50)

        return metaphor_density, rhetoric_density

    def _extract_tone(self, content: str) -> Tuple[ToneType, float]:
        """Extract tone and emotional intensity"""
        # Count tone indicators
        humorous_count = sum(1 for word in self.humorous_indicators if word in content)
        serious_count = sum(1 for word in self.serious_indicators if word in content)
        sarcastic_count = sum(1 for word in self.sarcastic_indicators if word in content)
        romantic_count = sum(1 for word in self.romantic_indicators if word in content)
        dark_count = sum(1 for word in self.dark_indicators if word in content)

        # Calculate emotional intensity
        emotion_words = (humorous_count + serious_count + sarcastic_count +
                        romantic_count + dark_count)
        total_chars = len(content)
        emotional_intensity = min(1.0, emotion_words / total_chars * 100) if total_chars > 0 else 0.0

        # Determine dominant tone
        # If no emotional indicators found, default to NEUTRAL
        if emotion_words == 0:
            return ToneType.NEUTRAL, emotional_intensity

        tone_scores = {
            ToneType.HUMOROUS: humorous_count,
            ToneType.SERIOUS: serious_count,
            ToneType.SARCASTIC: sarcastic_count,
            ToneType.ROMANTIC: romantic_count,
            ToneType.DARK: dark_count,
        }

        dominant_tone = max(tone_scores.items(), key=lambda x: x[1])[0]

        return dominant_tone, emotional_intensity


class StyleConsistencyAnalyzer:
    """Analyze style consistency across chapters"""

    def __init__(self):
        """Initialize StyleConsistencyAnalyzer"""
        self.features: Dict[int, StyleFeatures] = {}

    def analyze_consistency(self, features: Dict[int, StyleFeatures]) -> StyleConsistencyReport:
        """Analyze overall style consistency"""
        if not features:
            return StyleConsistencyReport(total_chapters=0)

        self.features = features
        total_chapters = len(features)

        # Calculate consistency scores
        perspective_cons = self._calculate_perspective_consistency()
        tone_cons = self._calculate_tone_consistency()
        formality_cons = self._calculate_formality_consistency()
        dialogue_cons = self._calculate_dialogue_consistency()
        structure_cons = self._calculate_structure_consistency()

        # Overall consistency
        overall = mean([perspective_cons, tone_cons, formality_cons,
                       dialogue_cons, structure_cons])

        # Detect shifts
        shifts = self._detect_style_shifts()

        # Detect inconsistencies
        inconsistencies = self._detect_inconsistencies()

        # Generate recommendations
        recommendations = self._generate_recommendations(
            overall, perspective_cons, tone_cons, formality_cons
        )

        # Build style evolution
        style_evolution = self._build_style_evolution()

        # Determine dominant style
        dominant_perspective = self._determine_dominant_perspective()
        dominant_tone = self._determine_dominant_tone()
        avg_formality = mean([f.formality_level for f in features.values()])

        return StyleConsistencyReport(
            total_chapters=total_chapters,
            overall_consistency_score=overall,
            dominant_perspective=dominant_perspective,
            dominant_tone=dominant_tone,
            avg_formality_level=avg_formality,
            perspective_consistency=perspective_cons,
            tone_consistency=tone_cons,
            formality_consistency=formality_cons,
            dialogue_consistency=dialogue_cons,
            structure_consistency=structure_cons,
            style_evolution=style_evolution,
            style_shifts=shifts,
            inconsistencies=inconsistencies,
            recommendations=recommendations,
            chapter_features=features
        )

    def _calculate_perspective_consistency(self) -> float:
        """Calculate perspective consistency score"""
        if len(self.features) < 2:
            return 100.0

        perspectives = [f.narrative_perspective for f in self.features.values()]

        # Count dominant perspective
        perspective_counts = defaultdict(int)
        for p in perspectives:
            perspective_counts[p] += 1

        dominant_count = max(perspective_counts.values())
        consistency = (dominant_count / len(perspectives)) * 100

        return consistency

    def _calculate_tone_consistency(self) -> float:
        """Calculate tone consistency score"""
        if len(self.features) < 2:
            return 100.0

        tones = [f.tone for f in self.features.values()]

        # Count dominant tone
        tone_counts = defaultdict(int)
        for t in tones:
            tone_counts[t] += 1

        dominant_count = max(tone_counts.values())
        consistency = (dominant_count / len(tones)) * 100

        return consistency

    def _calculate_formality_consistency(self) -> float:
        """Calculate formality consistency score"""
        if len(self.features) < 2:
            return 100.0

        formality_levels = [f.formality_level for f in self.features.values()]

        # Calculate variance
        if len(formality_levels) > 1:
            avg_formality = mean(formality_levels)
            variance = sum((x - avg_formality) ** 2 for x in formality_levels) / len(formality_levels)
            std_dev = variance ** 0.5

            # Lower std dev = higher consistency
            consistency = max(0.0, 100.0 - std_dev * 200)
        else:
            consistency = 100.0

        return consistency

    def _calculate_dialogue_consistency(self) -> float:
        """Calculate dialogue consistency score"""
        if len(self.features) < 2:
            return 100.0

        dialogue_ratios = [f.dialogue_ratio for f in self.features.values()]

        if len(dialogue_ratios) > 1:
            avg_dialogue = mean(dialogue_ratios)
            variance = sum((x - avg_dialogue) ** 2 for x in dialogue_ratios) / len(dialogue_ratios)
            std_dev = variance ** 0.5

            consistency = max(0.0, 100.0 - std_dev * 200)
        else:
            consistency = 100.0

        return consistency

    def _calculate_structure_consistency(self) -> float:
        """Calculate structure consistency score"""
        if len(self.features) < 2:
            return 100.0

        avg_lengths = [f.avg_sentence_length for f in self.features.values()]

        if len(avg_lengths) > 1:
            avg_length = mean(avg_lengths)
            variance = sum((x - avg_length) ** 2 for x in avg_lengths) / len(avg_lengths)
            std_dev = variance ** 0.5

            consistency = max(0.0, 100.0 - std_dev * 10)
        else:
            consistency = 100.0

        return consistency

    def _detect_style_shifts(self) -> List[StyleShift]:
        """Detect significant style shifts between chapters"""
        shifts = []
        chapters = sorted(self.features.keys())

        for i in range(len(chapters) - 1):
            curr_chapter = chapters[i]
            next_chapter = chapters[i + 1]

            curr_features = self.features[curr_chapter]
            next_features = self.features[next_chapter]

            # Check perspective shift
            if curr_features.narrative_perspective != next_features.narrative_perspective:
                shifts.append(StyleShift(
                    chapter_from=curr_chapter,
                    chapter_to=next_chapter,
                    shift_type="perspective",
                    from_value=curr_features.narrative_perspective,
                    to_value=next_features.narrative_perspective,
                    severity="major",
                    description=f"叙述视角从 {curr_features.narrative_perspective.value} 变为 {next_features.narrative_perspective.value}"
                ))

            # Check tone shift
            if curr_features.tone != next_features.tone:
                shifts.append(StyleShift(
                    chapter_from=curr_chapter,
                    chapter_to=next_chapter,
                    shift_type="tone",
                    from_value=curr_features.tone,
                    to_value=next_features.tone,
                    severity="moderate",
                    description=f"情感基调从 {curr_features.tone.value} 变为 {next_features.tone.value}"
                ))

            # Check formality shift
            formality_diff = abs(curr_features.formality_level - next_features.formality_level)
            if formality_diff > 0.3:
                shifts.append(StyleShift(
                    chapter_from=curr_chapter,
                    chapter_to=next_chapter,
                    shift_type="formality",
                    from_value=f"{curr_features.formality_level:.2f}",
                    to_value=f"{next_features.formality_level:.2f}",
                    severity="moderate" if formality_diff < 0.5 else "major",
                    description=f"正式程度显著变化（{formality_diff:.2f}）"
                ))

        return shifts

    def _detect_inconsistencies(self) -> List[StyleInconsistency]:
        """Detect style inconsistencies"""
        inconsistencies = []

        for chapter_num, features in self.features.items():
            # Check for mixed perspective
            if features.narrative_perspective == NarrativePerspective.MIXED:
                inconsistencies.append(StyleInconsistency(
                    chapter_number=chapter_num,
                    inconsistency_type="mixed_perspective",
                    description="章节混合使用多种叙述视角",
                    severity="moderate",
                    suggestion="建议统一使用一种叙述视角"
                ))

            # Check for extreme dialogue variations
            if features.dialogue_ratio > 0.8:
                inconsistencies.append(StyleInconsistency(
                    chapter_number=chapter_num,
                    inconsistency_type="excessive_dialogue",
                    description="对话比例过高",
                    severity="minor",
                    suggestion="考虑增加叙述内容以平衡对话"
                ))
            elif features.dialogue_ratio < 0.1 and features.dialogue_density < 0.1:
                inconsistencies.append(StyleInconsistency(
                    chapter_number=chapter_num,
                    inconsistency_type="insufficient_dialogue",
                    description="对话比例过低",
                    severity="minor",
                    suggestion="考虑增加对话以增强互动性"
                ))

        return inconsistencies

    def _generate_recommendations(
        self,
        overall: float,
        perspective_cons: float,
        tone_cons: float,
        formality_cons: float
    ) -> List[str]:
        """Generate improvement recommendations"""
        recommendations = []

        if overall >= 90:
            recommendations.append("整体风格非常一致，保持了良好的叙述声音。")
        elif overall >= 75:
            recommendations.append("整体风格较为一致，有少量变化需要注意。")
        else:
            recommendations.append("风格一致性有待提升，建议重点检查以下方面。")

        if perspective_cons < 80:
            recommendations.append("叙述视角不够一致，建议统一使用一种视角。")

        if tone_cons < 80:
            recommendations.append("情感基调变化较大，建议保持相对统一的基调。")

        if formality_cons < 70:
            recommendations.append("正式程度波动较大，建议统一语言风格（正式/口语）。")

        return recommendations

    def _build_style_evolution(self) -> List[Dict[str, float]]:
        """Build style evolution timeline"""
        evolution = []

        for chapter_num in sorted(self.features.keys()):
            features = self.features[chapter_num]
            evolution.append({
                "chapter": chapter_num,
                "formality": features.formality_level,
                "dialogue_ratio": features.dialogue_ratio,
                "avg_sentence_length": features.avg_sentence_length,
                "emotional_intensity": features.emotional_intensity
            })

        return evolution

    def _determine_dominant_perspective(self) -> NarrativePerspective:
        """Determine dominant narrative perspective"""
        perspectives = [f.narrative_perspective for f in self.features.values()]

        if not perspectives:
            return NarrativePerspective.THIRD_PERSON_LIMITED

        perspective_counts = defaultdict(int)
        for p in perspectives:
            perspective_counts[p] += 1

        return max(perspective_counts.items(), key=lambda x: x[1])[0]

    def _determine_dominant_tone(self) -> ToneType:
        """Determine dominant tone"""
        tones = [f.tone for f in self.features.values()]

        if not tones:
            return ToneType.NEUTRAL

        tone_counts = defaultdict(int)
        for t in tones:
            tone_counts[t] += 1

        return max(tone_counts.items(), key=lambda x: x[1])[0]


class WritingStyleTracker:
    """Main entry point for writing style tracking"""

    def __init__(self):
        """Initialize WritingStyleTracker"""
        self.extractor = StyleFeatureExtractor()
        self.analyzer = StyleConsistencyAnalyzer()

    def analyze_novel(self, chapters: Dict[int, str]) -> StyleConsistencyReport:
        """
        Analyze writing style consistency across novel

        Args:
            chapters: Dictionary mapping chapter numbers to content

        Returns:
            StyleConsistencyReport with comprehensive analysis
        """
        # Extract features for each chapter
        features = {}
        for chapter_num, content in chapters.items():
            feature = self.extractor.extract_features(chapter_num, content)
            features[chapter_num] = feature

        # Analyze consistency
        report = self.analyzer.analyze_consistency(features)

        return report

    def get_chapter_style(self, chapter_number: int, content: str) -> StyleFeatures:
        """Get style features for a single chapter"""
        return self.extractor.extract_features(chapter_number, content)

    def compare_chapters(self, chapter1: int, content1: str,
                        chapter2: int, content2: str) -> Dict[str, Any]:
        """Compare style between two chapters"""
        features1 = self.extractor.extract_features(chapter1, content1)
        features2 = self.extractor.extract_features(chapter2, content2)

        comparison = {
            "perspective_match": features1.narrative_perspective == features2.narrative_perspective,
            "tone_match": features1.tone == features2.tone,
            "formality_difference": abs(features1.formality_level - features2.formality_level),
            "dialogue_difference": abs(features1.dialogue_ratio - features2.dialogue_ratio),
            "structure_difference": abs(features1.avg_sentence_length - features2.avg_sentence_length),
            "overall_similarity": self._calculate_similarity(features1, features2)
        }

        return comparison

    def _calculate_similarity(self, features1: StyleFeatures, features2: StyleFeatures) -> float:
        """Calculate overall style similarity score"""
        scores = []

        # Perspective match
        if features1.narrative_perspective == features2.narrative_perspective:
            scores.append(1.0)
        else:
            scores.append(0.0)

        # Tone match
        if features1.tone == features2.tone:
            scores.append(1.0)
        else:
            scores.append(0.0)

        # Formality similarity
        formality_diff = abs(features1.formality_level - features2.formality_level)
        formality_sim = max(0.0, 1.0 - formality_diff)
        scores.append(formality_sim)

        # Dialogue similarity
        dialogue_diff = abs(features1.dialogue_ratio - features2.dialogue_ratio)
        dialogue_sim = max(0.0, 1.0 - dialogue_diff)
        scores.append(dialogue_sim)

        # Structure similarity
        structure_diff = abs(features1.avg_sentence_length - features2.avg_sentence_length)
        structure_sim = max(0.0, 1.0 - structure_diff / 50)  # Normalize
        scores.append(structure_sim)

        return mean(scores) * 100  # Convert to percentage
