"""
Chapter Length and Pacing Intelligent Control System

This module provides intelligent control over chapter length and narrative pacing
to optimize reader engagement and match genre conventions.

Key features:
- Genre-specific chapter length profiles
- Chapter type classification (setup, climax, transition, resolution)
- Pacing analysis (fast, moderate, slow)
- Reading fatigue prediction
- Real-time length monitoring and adjustment
- Chapter split point recommendations

Round 195: 章节长度与节奏智能控制系统
"""

from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import logging
import re
from collections import defaultdict
from statistics import mean, median, stdev

logger = logging.getLogger(__name__)


class NovelGenreForLength(str, Enum):
    """Novel genres for length optimization"""
    FANTASY_CULTIVATION = "fantasy_cultivation"  # 玄幻修仙 (3000-5000字)
    URBAN_ROMANCE = "urban_romance"  # 都市言情 (2000-3000字)
    SCIFI_FUTURE = "scifi_future"  # 科幻未来 (2500-4000字)
    MYSTERY_SUSPENSE = "mystery_suspense"  # 悬疑推理 (2500-3500字)
    HISTORICAL_FICTION = "historical_fiction"  # 历史架空 (3000-4500字)
    WUXIA_MARTIAL = "wuxia_martial"  # 武侠 (2500-4000字)
    URBAN_FANTASY = "urban_fantasy"  # 都市异能 (2500-4000字)
    HORROR_THRILLER = "horror_thriller"  # 恐怖惊悚 (2000-3500字)


class ChapterType(str, Enum):
    """Types of chapters based on narrative function"""
    SETUP = "setup"  # 铺垫章节（较短，1500-2500字）
    CLIMAX = "climax"  # 高潮章节（较长，3500-5000字）
    TRANSITION = "transition"  # 过渡章节（中等，2000-3000字）
    RESOLUTION = "resolution"  # 解决章节（较长，3000-4000字）
    EXPOSITION = "exposition"  # 说明章节（中等，2000-3000字）
    CHARACTER_DEVELOPMENT = "character_development"  # 角色发展（中等，2500-3500字）
    WORLD_BUILDING = "world_building"  # 世界观构建（较长，3000-4500字）


class PacingType(str, Enum):
    """Narrative pacing types"""
    FAST = "fast"  # 快节奏（短句，多对话，动作密集）
    MODERATE = "moderate"  # 中等节奏（平衡）
    SLOW = "slow"  # 慢节奏（长句，多描写，细节丰富）


@dataclass
class ChapterLengthProfile:
    """Length profile for a genre"""
    genre: NovelGenreForLength

    # Target length ranges (in characters for Chinese text)
    min_length: int = 2000
    target_length: int = 3000
    max_length: int = 5000

    # Chapter type adjustments
    setup_multiplier: float = 0.7  # 铺垫章节 70% 长度
    climax_multiplier: float = 1.3  # 高潮章节 130% 长度
    transition_multiplier: float = 0.8  # 过渡章节 80% 长度
    resolution_multiplier: float = 1.1  # 解决章节 110% 长度

    # Preferred pacing
    preferred_pacing: PacingType = PacingType.MODERATE


@dataclass
class ChapterMetrics:
    """Metrics for a generated chapter"""
    chapter_number: int

    # Length metrics
    total_characters: int = 0
    total_paragraphs: int = 0
    total_sentences: int = 0
    total_dialogue_lines: int = 0

    # Average lengths
    avg_sentence_length: float = 0.0
    avg_paragraph_length: float = 0.0
    avg_dialogue_length: float = 0.0

    # Content ratios
    dialogue_ratio: float = 0.0  # 对话占比
    description_ratio: float = 0.0  # 描写占比
    action_ratio: float = 0.0  # 动作占比

    # Pacing metrics
    pacing_type: PacingType = PacingType.MODERATE
    pacing_score: float = 0.5  # 0 (slow) to 1 (fast)

    # Reading time estimates
    estimated_reading_minutes: float = 0.0

    # Metadata
    generated_at: datetime = field(default_factory=datetime.now)


@dataclass
class FatiguePoint:
    """Potential reader fatigue point"""
    chapter_number: int
    fatigue_probability: float  # 0-1

    # Fatigue indicators
    consecutive_long_chapters: int = 0
    pacing_monotony: float = 0.0  # 0-1
    content_density: float = 0.0  # 0-1

    # Recommendation
    suggested_action: str = ""
    split_point: Optional[int] = None  # Character position to split


@dataclass
class LengthOptimizationReport:
    """Report for chapter length optimization"""
    chapter_number: int
    current_length: int
    target_length: int
    length_deviation: float  # Percentage deviation from target

    # Analysis
    is_optimal: bool
    chapter_type: Optional[ChapterType] = None
    pacing_type: PacingType = PacingType.MODERATE

    # Recommendations
    recommended_actions: List[str] = field(default_factory=list)
    should_expand: bool = False
    should_contract: bool = False
    suggested_expansion: int = 0  # Characters to add
    suggested_contraction: int = 0  # Characters to remove

    # Fatigue warning
    fatigue_risk: float = 0.0
    break_recommended: bool = False


class ChapterLengthProfiles:
    """
    Predefined length profiles for different genres
    """

    def __init__(self):
        """Initialize ChapterLengthProfiles"""
        self.profiles: Dict[NovelGenreForLength, ChapterLengthProfile] = {}
        self._initialize_profiles()

    def _initialize_profiles(self):
        """Initialize genre-specific profiles"""
        # Fantasy Cultivation - Long, detailed cultivation scenes
        self.profiles[NovelGenreForLength.FANTASY_CULTIVATION] = ChapterLengthProfile(
            genre=NovelGenreForLength.FANTASY_CULTIVATION,
            min_length=3000,
            target_length=4000,
            max_length=6000,
            preferred_pacing=PacingType.MODERATE
        )

        # Urban Romance - Shorter, faster-paced
        self.profiles[NovelGenreForLength.URBAN_ROMANCE] = ChapterLengthProfile(
            genre=NovelGenreForLength.URBAN_ROMANCE,
            min_length=1800,
            target_length=2500,
            max_length=3500,
            preferred_pacing=PacingType.FAST
        )

        # Sci-Fi - Moderate length, detailed world-building
        self.profiles[NovelGenreForLength.SCIFI_FUTURE] = ChapterLengthProfile(
            genre=NovelGenreForLength.SCIFI_FUTURE,
            min_length=2500,
            target_length=3500,
            max_length=5000,
            preferred_pacing=PacingType.MODERATE
        )

        # Mystery Suspense - Moderate, with pacing variations
        self.profiles[NovelGenreForLength.MYSTERY_SUSPENSE] = ChapterLengthProfile(
            genre=NovelGenreForLength.MYSTERY_SUSPENSE,
            min_length=2200,
            target_length=3000,
            max_length=4000,
            preferred_pacing=PacingType.MODERATE
        )

        # Historical Fiction - Long, detailed descriptions
        self.profiles[NovelGenreForLength.HISTORICAL_FICTION] = ChapterLengthProfile(
            genre=NovelGenreForLength.HISTORICAL_FICTION,
            min_length=3000,
            target_length=4500,
            max_length=6000,
            preferred_pacing=PacingType.SLOW
        )

        # Wuxia Martial - Action-oriented
        self.profiles[NovelGenreForLength.WUXIA_MARTIAL] = ChapterLengthProfile(
            genre=NovelGenreForLength.WUXIA_MARTIAL,
            min_length=2500,
            target_length=3500,
            max_length=5000,
            preferred_pacing=PacingType.FAST
        )

        # Urban Fantasy - Blend of urban and fantasy
        self.profiles[NovelGenreForLength.URBAN_FANTASY] = ChapterLengthProfile(
            genre=NovelGenreForLength.URBAN_FANTASY,
            min_length=2500,
            target_length=3500,
            max_length=5000,
            preferred_pacing=PacingType.MODERATE
        )

        # Horror Thriller - Short, intense
        self.profiles[NovelGenreForLength.HORROR_THRILLER] = ChapterLengthProfile(
            genre=NovelGenreForLength.HORROR_THRILLER,
            min_length=2000,
            target_length=2800,
            max_length=4000,
            preferred_pacing=PacingType.FAST
        )

    def get_profile(self, genre: NovelGenreForLength) -> ChapterLengthProfile:
        """Get profile for genre"""
        return self.profiles.get(genre, self.profiles[NovelGenreForLength.URBAN_ROMANCE])


class PacingAnalyzer:
    """
    Analyze narrative pacing of chapter content

    Determines if content is fast-paced, moderate, or slow-paced.
    """

    def __init__(self):
        """Initialize PacingAnalyzer"""
        self.dialogue_pattern = r'"[^"]*"'
        self.sentence_pattern = r'[。！？.!?]'

    def analyze_pacing(
        self,
        content: str,
        chapter_type: Optional[ChapterType] = None
    ) -> Tuple[PacingType, float]:
        """
        Analyze pacing of content

        Args:
            content: Chapter content
            chapter_type: Type of chapter (optional)

        Returns:
            (PacingType, pacing_score) where score is 0 (slow) to 1 (fast)
        """
        # Extract sentences
        sentences = re.split(self.sentence_pattern, content)
        sentences = [s.strip() for s in sentences if s.strip()]

        if not sentences:
            return PacingType.MODERATE, 0.5

        # Calculate metrics
        avg_sentence_length = mean(len(s) for s in sentences)
        dialogue_count = len(re.findall(self.dialogue_pattern, content))
        dialogue_ratio = dialogue_count / len(sentences) if sentences else 0

        # Calculate pacing score
        # Higher dialogue ratio = faster pacing
        # Shorter sentences = faster pacing
        length_score = 1.0 - min(1.0, avg_sentence_length / 100.0)  # Short sentences = fast
        dialogue_score = dialogue_ratio  # More dialogue = fast

        pacing_score = (length_score * 0.6 + dialogue_score * 0.4)

        # Adjust for chapter type
        if chapter_type == ChapterType.CLIMAX:
            # Climax should be fast-paced
            pacing_score = min(1.0, pacing_score * 1.2)
        elif chapter_type == ChapterType.SETUP:
            # Setup can be slower
            pacing_score = pacing_score * 0.9

        # Determine pacing type
        if pacing_score > 0.65:
            pacing_type = PacingType.FAST
        elif pacing_score < 0.35:
            pacing_type = PacingType.SLOW
        else:
            pacing_type = PacingType.MODERATE

        return pacing_type, pacing_score

    def calculate_content_ratios(self, content: str) -> Dict[str, float]:
        """
        Calculate content type ratios

        Args:
            content: Chapter content

        Returns:
            Dict with dialogue_ratio, description_ratio, action_ratio
        """
        # Simple heuristic-based classification
        sentences = re.split(self.sentence_pattern, content)
        sentences = [s.strip() for s in sentences if s.strip()]

        dialogue_count = 0
        description_count = 0
        action_count = 0

        for sentence in sentences:
            # Check for dialogue
            if '"' in sentence or '"' in sentence or "'" in sentence:
                dialogue_count += 1
            # Check for action indicators
            elif any(kw in sentence for kw in ["跑", "跳", "打", "杀", "冲", "飞", "攻击", "战斗"]):
                action_count += 1
            # Everything else is description
            else:
                description_count += 1

        total = dialogue_count + description_count + action_count

        if total == 0:
            return {
                "dialogue_ratio": 0.0,
                "description_ratio": 1.0,
                "action_ratio": 0.0
            }

        return {
            "dialogue_ratio": dialogue_count / total,
            "description_ratio": description_count / total,
            "action_ratio": action_count / total
        }


class ChapterLengthOptimizer:
    """
    Optimize chapter length based on genre and content

    Monitors and adjusts chapter generation to match target lengths.
    """

    def __init__(self, profiles: ChapterLengthProfiles):
        """Initialize ChapterLengthOptimizer"""
        self.profiles = profiles
        self.pacing_analyzer = PacingAnalyzer()

        # Track chapter history
        self.chapter_metrics: Dict[int, ChapterMetrics] = {}
        self.recent_lengths: List[int] = []

    def calculate_target_length(
        self,
        genre: NovelGenreForLength,
        chapter_number: int,
        chapter_type: Optional[ChapterType] = None
    ) -> int:
        """
        Calculate target length for a chapter

        Args:
            genre: Novel genre
            chapter_number: Chapter number
            chapter_type: Type of chapter

        Returns:
            Target length in characters
        """
        profile = self.profiles.get_profile(genre)
        base_target = profile.target_length

        # Adjust for chapter type
        if chapter_type:
            if chapter_type == ChapterType.SETUP:
                base_target = int(base_target * profile.setup_multiplier)
            elif chapter_type == ChapterType.CLIMAX:
                base_target = int(base_target * profile.climax_multiplier)
            elif chapter_type == ChapterType.TRANSITION:
                base_target = int(base_target * profile.transition_multiplier)
            elif chapter_type == ChapterType.RESOLUTION:
                base_target = int(base_target * profile.resolution_multiplier)

        # Adjust for chapter position (early chapters can be shorter)
        if chapter_number <= 3:
            base_target = int(base_target * 0.9)

        return base_target

    def analyze_chapter(
        self,
        content: str,
        chapter_number: int,
        genre: NovelGenreForLength,
        chapter_type: Optional[ChapterType] = None
    ) -> ChapterMetrics:
        """
        Analyze generated chapter

        Args:
            content: Chapter content
            chapter_number: Chapter number
            genre: Novel genre
            chapter_type: Type of chapter

        Returns:
            ChapterMetrics
        """
        # Basic metrics
        total_characters = len(content)
        paragraphs = [p.strip() for p in content.split('\n\n') if p.strip()]
        total_paragraphs = len(paragraphs)

        sentences = re.split(r'[。！？.!?]', content)
        sentences = [s.strip() for s in sentences if s.strip()]
        total_sentences = len(sentences)

        # Average lengths
        avg_sentence_length = mean(len(s) for s in sentences) if sentences else 0
        avg_paragraph_length = mean(len(p) for p in paragraphs) if paragraphs else 0

        # Dialogue metrics
        dialogue_lines = len(re.findall(r'["「『].*?["」』]', content))

        # Content ratios
        ratios = self.pacing_analyzer.calculate_content_ratios(content)

        # Pacing analysis
        pacing_type, pacing_score = self.pacing_analyzer.analyze_pacing(content, chapter_type)

        # Reading time estimate (average reading speed: 500 chars/min for Chinese)
        estimated_reading_minutes = total_characters / 500.0

        metrics = ChapterMetrics(
            chapter_number=chapter_number,
            total_characters=total_characters,
            total_paragraphs=total_paragraphs,
            total_sentences=total_sentences,
            total_dialogue_lines=dialogue_lines,
            avg_sentence_length=avg_sentence_length,
            avg_paragraph_length=avg_paragraph_length,
            avg_dialogue_length=total_characters / dialogue_lines if dialogue_lines > 0 else 0,
            dialogue_ratio=ratios["dialogue_ratio"],
            description_ratio=ratios["description_ratio"],
            action_ratio=ratios["action_ratio"],
            pacing_type=pacing_type,
            pacing_score=pacing_score,
            estimated_reading_minutes=estimated_reading_minutes
        )

        self.chapter_metrics[chapter_number] = metrics
        self.recent_lengths.append(total_characters)

        return metrics

    def generate_optimization_report(
        self,
        chapter_number: int,
        genre: NovelGenreForLength,
        chapter_type: Optional[ChapterType] = None
    ) -> LengthOptimizationReport:
        """
        Generate optimization report for a chapter

        Args:
            chapter_number: Chapter number
            genre: Novel genre
            chapter_type: Type of chapter

        Returns:
            LengthOptimizationReport
        """
        if chapter_number not in self.chapter_metrics:
            raise ValueError(f"No metrics found for chapter {chapter_number}")

        metrics = self.chapter_metrics[chapter_number]
        target_length = self.calculate_target_length(genre, chapter_number, chapter_type)

        current_length = metrics.total_characters
        deviation = (current_length - target_length) / target_length

        # Check if optimal (within 10% of target)
        is_optimal = abs(deviation) <= 0.1

        # Generate recommendations
        recommended_actions = []
        should_expand = False
        should_contract = False
        suggested_expansion = 0
        suggested_contraction = 0

        if deviation < -0.1:  # Too short
            should_expand = True
            suggested_expansion = int(target_length * 0.15)  # Suggest adding 15%
            recommended_actions.append(f"建议扩展 {suggested_expansion} 字")
            recommended_actions.append("可添加：角色对话、场景描写、心理活动")

        elif deviation > 0.1:  # Too long
            should_contract = True
            suggested_contraction = int(current_length - target_length * 1.05)
            recommended_actions.append(f"建议精简 {suggested_contraction} 字")
            recommended_actions.append("可删减：重复描写、冗余对话")

        # Fatigue risk
        fatigue_risk = self._calculate_fatigue_risk(chapter_number)
        break_recommended = fatigue_risk > 0.7

        if break_recommended:
            recommended_actions.append("建议在此章后设置章节分割点（读者疲劳风险高）")

        return LengthOptimizationReport(
            chapter_number=chapter_number,
            current_length=current_length,
            target_length=target_length,
            length_deviation=deviation,
            is_optimal=is_optimal,
            chapter_type=chapter_type,
            pacing_type=metrics.pacing_type,
            recommended_actions=recommended_actions,
            should_expand=should_expand,
            should_contract=should_contract,
            suggested_expansion=suggested_expansion,
            suggested_contraction=suggested_contraction,
            fatigue_risk=fatigue_risk,
            break_recommended=break_recommended
        )

    def _calculate_fatigue_risk(self, chapter_number: int) -> float:
        """
        Calculate reader fatigue risk

        Args:
            chapter_number: Chapter number

        Returns:
            Fatigue risk score (0-1)
        """
        if chapter_number not in self.chapter_metrics:
            return 0.0

        metrics = self.chapter_metrics[chapter_number]
        fatigue_factors = []

        # Factor 1: Consecutive long chapters
        if len(self.recent_lengths) >= 3:
            recent_avg = mean(self.recent_lengths[-3:])
            if metrics.total_characters > recent_avg * 1.2:
                fatigue_factors.append(0.3)

        # Factor 2: Slow pacing in long chapter
        if metrics.total_characters > 4000 and metrics.pacing_type == PacingType.SLOW:
            fatigue_factors.append(0.4)

        # Factor 3: Low dialogue ratio (harder to read)
        if metrics.dialogue_ratio < 0.2 and metrics.total_characters > 3500:
            fatigue_factors.append(0.3)

        # Factor 4: Monotonous pacing
        if len(self.chapter_metrics) >= 5:
            recent_pacings = [
                self.chapter_metrics[ch].pacing_score
                for ch in range(max(1, chapter_number - 4), chapter_number + 1)
                if ch in self.chapter_metrics
            ]
            if len(recent_pacings) >= 3:
                pacing_variance = stdev(recent_pacings) if len(recent_pacings) > 1 else 0
                if pacing_variance < 0.1:  # Very consistent pacing
                    fatigue_factors.append(0.2)

        return sum(fatigue_factors)


class ReadingFatiguePredictor:
    """
    Predict reader fatigue points

    Identifies where readers are likely to get tired
    and suggests chapter breaks or pacing changes.
    """

    def __init__(self):
        """Initialize ReadingFatiguePredictor"""
        self.fatigue_history: List[FatiguePoint] = []

    def predict_fatigue_points(
        self,
        chapter_metrics: Dict[int, ChapterMetrics],
        genre: NovelGenreForLength
    ) -> List[FatiguePoint]:
        """
        Predict fatigue points in novel

        Args:
            chapter_metrics: Dict of chapter number to metrics
            genre: Novel genre

        Returns:
            List of predicted fatigue points
        """
        fatigue_points = []

        for chapter_num, metrics in chapter_metrics.items():
            # Calculate fatigue probability
            factors = []

            # Long chapter
            if metrics.total_characters > 4500:
                factors.append(0.3)

            # Slow pacing
            if metrics.pacing_type == PacingType.SLOW:
                factors.append(0.2)

            # Low dialogue
            if metrics.dialogue_ratio < 0.15:
                factors.append(0.2)

            # Long reading time
            if metrics.estimated_reading_minutes > 10:
                factors.append(0.3)

            fatigue_probability = min(1.0, sum(factors))

            if fatigue_probability > 0.5:
                # Check for consecutive long chapters
                consecutive_long = self._count_consecutive_long_chapters(
                    chapter_num, chapter_metrics
                )

                # Pacing monotony
                pacing_monotony = self._calculate_pacing_monotony(
                    chapter_num, chapter_metrics
                )

                # Content density (high density = more fatigue)
                content_density = metrics.total_characters / max(1, metrics.total_paragraphs)

                # Generate suggestion
                if fatigue_probability > 0.7:
                    suggested_action = "强烈建议在此章后设置情节转折或章节分割"
                elif fatigue_probability > 0.6:
                    suggested_action = "建议增加对话或加快节奏"
                else:
                    suggested_action = "可考虑添加悬念或情节推进"

                fatigue_point = FatiguePoint(
                    chapter_number=chapter_num,
                    fatigue_probability=fatigue_probability,
                    consecutive_long_chapters=consecutive_long,
                    pacing_monotony=pacing_monotony,
                    content_density=content_density,
                    suggested_action=suggested_action
                )

                fatigue_points.append(fatigue_point)

        return sorted(fatigue_points, key=lambda fp: fp.fatigue_probability, reverse=True)

    def _count_consecutive_long_chapters(
        self,
        chapter_number: int,
        metrics: Dict[int, ChapterMetrics]
    ) -> int:
        """Count consecutive long chapters before this one"""
        count = 0
        for i in range(chapter_number - 1, 0, -1):
            if i in metrics and metrics[i].total_characters > 4000:
                count += 1
            else:
                break
        return count

    def _calculate_pacing_monotony(
        self,
        chapter_number: int,
        metrics: Dict[int, ChapterMetrics]
    ) -> float:
        """Calculate pacing monotony score"""
        recent_scores = []
        for i in range(max(1, chapter_number - 4), chapter_number + 1):
            if i in metrics:
                recent_scores.append(metrics[i].pacing_score)

        if len(recent_scores) < 2:
            return 0.0

        # Low variance = high monotony
        variance = stdev(recent_scores) if len(recent_scores) > 1 else 0
        monotony = max(0.0, 1.0 - variance * 2)

        return monotony

    def recommend_split_points(
        self,
        content: str,
        chapter_number: int
    ) -> List[int]:
        """
        Recommend chapter split points

        Args:
            content: Chapter content
            chapter_number: Chapter number

        Returns:
            List of character positions for potential splits
        """
        splits = []

        # Look for natural break points
        paragraphs = content.split('\n\n')
        current_pos = 0

        for i, paragraph in enumerate(paragraphs):
            paragraph_end = current_pos + len(paragraph)

            # Good split indicators
            # 1. Time jump
            if any(marker in paragraph for marker in ["次日", "几天后", "与此同时", "另一边"]):
                splits.append(paragraph_end)

            # 2. Scene change
            elif any(marker in paragraph for marker in ["来到", "赶往", "回到", "离开"]):
                splits.append(paragraph_end)

            # 3. Chapter conclusion patterns
            elif i > 5 and any(marker in paragraph for marker in ["...", "——", "想到这里"]):
                splits.append(paragraph_end)

            current_pos = paragraph_end + 2  # +2 for \n\n

        return splits


class ChapterLengthController:
    """
    Main controller for chapter length optimization

    Combines all components into one interface.
    """

    def __init__(self):
        """Initialize ChapterLengthController"""
        self.profiles = ChapterLengthProfiles()
        self.optimizer = ChapterLengthOptimizer(self.profiles)
        self.fatigue_predictor = ReadingFatiguePredictor()

    def process_chapter(
        self,
        content: str,
        chapter_number: int,
        genre: NovelGenreForLength,
        chapter_type: Optional[ChapterType] = None
    ) -> Tuple[ChapterMetrics, LengthOptimizationReport]:
        """
        Process a chapter and generate recommendations

        Args:
            content: Chapter content
            chapter_number: Chapter number
            genre: Novel genre
            chapter_type: Type of chapter

        Returns:
            (ChapterMetrics, LengthOptimizationReport)
        """
        # Analyze chapter
        metrics = self.optimizer.analyze_chapter(
            content, chapter_number, genre, chapter_type
        )

        # Generate optimization report
        report = self.optimizer.generate_optimization_report(
            chapter_number, genre, chapter_type
        )

        return metrics, report

    def get_target_length(
        self,
        genre: NovelGenreForLength,
        chapter_number: int,
        chapter_type: Optional[ChapterType] = None
    ) -> int:
        """Get target length for a chapter"""
        return self.optimizer.calculate_target_length(
            genre, chapter_number, chapter_type
        )

    def predict_fatigue_points(
        self,
        genre: NovelGenreForLength
    ) -> List[FatiguePoint]:
        """Predict fatigue points in the novel"""
        return self.fatigue_predictor.predict_fatigue_points(
            self.optimizer.chapter_metrics, genre
        )

    def get_length_summary(self) -> Dict[str, Any]:
        """Get summary of all chapters"""
        if not self.optimizer.chapter_metrics:
            return {}

        all_lengths = [
            m.total_characters
            for m in self.optimizer.chapter_metrics.values()
        ]

        return {
            "total_chapters": len(self.optimizer.chapter_metrics),
            "avg_length": mean(all_lengths) if all_lengths else 0,
            "min_length": min(all_lengths) if all_lengths else 0,
            "max_length": max(all_lengths) if all_lengths else 0,
            "median_length": median(all_lengths) if all_lengths else 0,
            "optimal_chapters": sum(
                1 for m in self.optimizer.chapter_metrics.values()
                if 2000 <= m.total_characters <= 5000
            )
        }
