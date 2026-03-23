"""
Reader Expectation Management System

This module manages and tracks reader expectations throughout a novel,
ensuring that setups are paid off and pacing matches reader anticipation.

Key features:
- Expectation setup tracking (期待设定追踪)
- Foreshadowing management (伏笔管理)
- Pacing-anticipation matching (节奏匹配)
- Satisfaction prediction (满意度预测)
- Payoff timing analysis (兑现时机分析)

Round 216: 读者期待管理系统
"""

from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field
from collections import defaultdict
from enum import Enum
import re
import logging

logger = logging.getLogger(__name__)


class ExpectationType(str, Enum):
    """Types of reader expectations"""
    PLOT_TWIST = "plot_twist"  # 剧情反转
    CHARACTER_RETURN = "character_return"  # 角色回归
    REVELATION = "revelation"  # 真相揭露
    CONFLICT_RESOLUTION = "conflict_resolution"  # 冲突解决
    POWER_UP = "power_up"  # 实力提升
    ROMANCE = "romance"  # 感情发展
    VENGEANCE = "vengeance"  # 复仇
    MYSTERY = "mystery"  # 悬疑解答


class ExpectationStatus(str, Enum):
    """Status of expectation"""
    PLANTED = "planted"  # 已埋设
    BUILDING = "building"  # 正在加强
    READY = "ready"  # 即将兑现
    PAID_OFF = "paid_off"  # 已兑现
    ABANDONED = "abandoned"  # 已放弃
    DISAPPOINTED = "disappointed"  # 令人失望


@dataclass
class ExpectationSetup:
    """An expectation setup point"""
    setup_id: str
    expectation_type: ExpectationType
    chapter_planted: int

    # Content
    description: str
    keywords: List[str]
    intensity: float  # 0-1, how strong the expectation is

    # Tracking
    status: ExpectationStatus
    chapter_paid_off: Optional[int]
    payoff_quality: float  # 0-1, how well it was paid off

    # Timing
    ideal_payoff_chapter: Optional[int]  # Estimated ideal chapter
    urgency: float  # 0-1, how urgent it is to pay off


@dataclass
class ForeshadowingElement:
    """A foreshadowing element"""
    foreshadowing_id: str
    chapter_planted: int

    # Content
    description: str
    hints: List[str]  # Hint text
    importance: float  # 0-1, how important to plot

    # Payoff tracking
    paid_off: bool
    chapter_paid_off: Optional[int]
    payoff_satisfaction: float  # 0-1

    # Reader engagement
    reader_attention_level: float  # 0-1


@dataclass
class PacingPattern:
    """Pacing pattern analysis"""
    chapter_number: int
    action_intensity: float  # 0-1
    emotional_intensity: float  # 0-1
    information_density: float  # 0-1

    # Expectation alignment
    expectation_buildup: float  # 0-1
    reader_engagement: float  # 0-1


@dataclass
class SatisfactionReport:
    """Report on reader satisfaction"""
    total_expectations: int
    paid_off_expectations: int
    abandoned_expectations: int

    # Satisfaction metrics
    overall_satisfaction: float  # 0-1
    plot_twist_satisfaction: float  # 0-1
    character_satisfaction: float  # 0-1
    pacing_satisfaction: float  # 0-1

    # Issues
    disappointing_moments: List[str]
    missed_opportunities: List[str]

    # Recommendations
    recommendations: List[str]


class ExpectationTracker:
    """Track expectation setups"""

    def __init__(self):
        """Initialize the tracker"""
        self.expectations: Dict[str, ExpectationSetup] = {}

        # Setup patterns
        self.setup_patterns = {
            ExpectationType.PLOT_TWIST: [
                r'[^。]{5,30}(?:秘密|阴谋|计划|企图)',
                r'[^。]{5,30}(?:不对|奇怪|可疑)'
            ],
            ExpectationType.CHARACTER_RETURN: [
                r'[^。]{5,30}(?:离开|分别|告别)',
                r'[^。]{5,30}(?:将来|日后|以后)'
            ],
            ExpectationType.REVELATION: [
                r'[^。]{5,30}(?:真相|秘密|身世)',
                r'[^。]{5,30}(?:发现|探索)'
            ],
            ExpectationType.POWER_UP: [
                r'[^。]{5,30}(?:突破|提升|进阶)',
                r'[^。]{5,30}(?:修炼|训练)'
            ]
        }

    def detect_setups(
        self,
        content: str,
        chapter_num: int
    ) -> List[ExpectationSetup]:
        """Detect expectation setups in content"""
        setups = []

        for exp_type, patterns in self.setup_patterns.items():
            for pattern in patterns:
                matches = re.finditer(pattern, content)
                for match in matches:
                    setup_id = f"{exp_type.value}_{chapter_num}_{len(setups)}"

                    # Calculate intensity based on keywords
                    intensity = self._calculate_intensity(match.group(0))

                    setup = ExpectationSetup(
                        setup_id=setup_id,
                        expectation_type=exp_type,
                        chapter_planted=chapter_num,
                        description=match.group(0),
                        keywords=self._extract_keywords(match.group(0)),
                        intensity=intensity,
                        status=ExpectationStatus.PLANTED,
                        chapter_paid_off=None,
                        payoff_quality=0.0,
                        ideal_payoff_chapter=None,
                        urgency=0.5
                    )

                    setups.append(setup)

        return setups

    def _calculate_intensity(self, text: str) -> float:
        """Calculate intensity of expectation setup"""
        intensity = 0.5  # Base intensity

        # Boost for strong words
        strong_words = ['重大', '关键', '重要', '必须', '一定']
        for word in strong_words:
            if word in text:
                intensity += 0.1

        # Boost for emotional words
        emotional_words = ['仇恨', '爱情', '复仇', '拯救']
        for word in emotional_words:
            if word in text:
                intensity += 0.15

        return min(1.0, intensity)

    def _extract_keywords(self, text: str) -> List[str]:
        """Extract keywords from text"""
        # Simple keyword extraction
        keywords = re.findall(r'[\u4e00-\u9fa5]{2,4}', text)
        return list(set(keywords))[:5]  # Limit to top 5


class ForeshadowingManager:
    """Manage foreshadowing elements"""

    def __init__(self):
        """Initialize the manager"""
        self.foreshadowings: Dict[str, ForeshadowingElement] = {}

        # Foreshadowing patterns
        self.foreshadowing_patterns = [
            r'[^。]{5,30}(?:似乎|隐隐|莫名)(?:感觉|觉得)',
            r'[^。]{5,30}(?:不详|奇怪|异常)',
            r'[^。]{5,30}(?:暗示|预示|征兆)',
            r'[^。]{5,30}(?:埋下|留下)(?:伏笔|线索)'
        ]

    def detect_foreshadowings(
        self,
        content: str,
        chapter_num: int
    ) -> List[ForeshadowingElement]:
        """Detect foreshadowing in content"""
        foreshadowings = []

        for pattern in self.foreshadowing_patterns:
            matches = re.finditer(pattern, content)
            for match in matches:
                foreshadowing_id = f"foreshadow_{chapter_num}_{len(foreshadowings)}"

                # Extract hints
                hints = self._extract_hints(match.group(0))

                # Calculate importance
                importance = self._calculate_importance(match.group(0))

                foreshadowing = ForeshadowingElement(
                    foreshadowing_id=foreshadowing_id,
                    chapter_planted=chapter_num,
                    description=match.group(0),
                    hints=hints,
                    importance=importance,
                    paid_off=False,
                    chapter_paid_off=None,
                    payoff_satisfaction=0.0,
                    reader_attention_level=0.5
                )

                foreshadowings.append(foreshadowing)

        return foreshadowings

    def _extract_hints(self, text: str) -> List[str]:
        """Extract hints from text"""
        hints = []

        # Look for specific hint indicators
        hint_patterns = [
            r'(?:似乎|好像)([\u4e00-\u9fa5]{2,6})',
            r'([\u4e00-\u9fa5]{2,6})(?:的?迹象)',
            r'([\u4e00-\u9fa5]{2,6})(?:的?预兆)'
        ]

        for pattern in hint_patterns:
            matches = re.findall(pattern, text)
            hints.extend(matches)

        return list(set(hints))[:3]

    def _calculate_importance(self, text: str) -> float:
        """Calculate importance of foreshadowing"""
        importance = 0.3  # Base importance

        # Boost for plot-critical words
        critical_words = ['命运', '终将', '最终', '关键']
        for word in critical_words:
            if word in text:
                importance += 0.2

        # Boost for character involvement
        if re.search(r'[\u4e00-\u9fa5]{2,3}', text):
            importance += 0.1

        return min(1.0, importance)

    def check_payoff(
        self,
        foreshadowing_id: str,
        content: str,
        chapter_num: int
    ) -> bool:
        """Check if foreshadowing is paid off"""
        if foreshadowing_id not in self.foreshadowings:
            return False

        foreshadowing = self.foreshadowings[foreshadowing_id]

        # Check if hints appear in content
        for hint in foreshadowing.hints:
            if hint in content:
                foreshadowing.paid_off = True
                foreshadowing.chapter_paid_off = chapter_num

                # Calculate satisfaction based on timing
                delay = chapter_num - foreshadowing.chapter_planted
                if delay <= 10:
                    foreshadowing.payoff_satisfaction = 1.0
                elif delay <= 20:
                    foreshadowing.payoff_satisfaction = 0.8
                else:
                    foreshadowing.payoff_satisfaction = 0.6

                return True

        return False


class PacingAnalyzer:
    """Analyze pacing and anticipation"""

    def __init__(self):
        """Initialize the analyzer"""
        pass

    def analyze_pacing(
        self,
        content: str,
        chapter_num: int
    ) -> PacingPattern:
        """Analyze pacing pattern"""
        # Calculate action intensity
        action_intensity = self._calculate_action_intensity(content)

        # Calculate emotional intensity
        emotional_intensity = self._calculate_emotional_intensity(content)

        # Calculate information density
        info_density = self._calculate_info_density(content)

        # Calculate expectation buildup
        expectation_buildup = self._calculate_expectation_buildup(content)

        # Calculate reader engagement
        reader_engagement = self._calculate_reader_engagement(content)

        return PacingPattern(
            chapter_number=chapter_num,
            action_intensity=action_intensity,
            emotional_intensity=emotional_intensity,
            information_density=info_density,
            expectation_buildup=expectation_buildup,
            reader_engagement=reader_engagement
        )

    def _calculate_action_intensity(self, content: str) -> float:
        """Calculate action intensity"""
        action_keywords = ['战斗', '追击', '逃跑', '攻击', '防御', '冲突', '激烈']
        count = sum(1 for kw in action_keywords if kw in content)
        return min(1.0, count * 0.15)

    def _calculate_emotional_intensity(self, content: str) -> float:
        """Calculate emotional intensity"""
        emotion_keywords = ['愤怒', '悲伤', '恐惧', '高兴', '兴奋', '紧张', '焦虑']
        count = sum(1 for kw in emotion_keywords if kw in content)
        return min(1.0, count * 0.15)

    def _calculate_info_density(self, content: str) -> float:
        """Calculate information density"""
        # Use sentence length and complexity as proxy
        sentences = re.split(r'[。！？]', content)
        if not sentences:
            return 0.5

        avg_length = sum(len(s) for s in sentences) / len(sentences)
        return min(1.0, avg_length / 50.0)

    def _calculate_expectation_buildup(self, content: str) -> float:
        """Calculate expectation buildup"""
        buildup_keywords = ['即将', '马上', '很快', '逼近', '接近', '渐渐']
        count = sum(1 for kw in buildup_keywords if kw in content)
        return min(1.0, count * 0.2)

    def _calculate_reader_engagement(self, content: str) -> float:
        """Calculate reader engagement"""
        # Use punctuation and sentence variety as proxy
        exclamations = content.count('！') + content.count('!')
        questions = content.count('？') + content.count('?')

        engagement = 0.3 + (exclamations * 0.1) + (questions * 0.1)
        return min(1.0, engagement)


class SatisfactionPredictor:
    """Predict reader satisfaction"""

    def __init__(self):
        """Initialize the predictor"""
        pass

    def predict_satisfaction(
        self,
        expectations: List[ExpectationSetup],
        foreshadowings: List[ForeshadowingElement],
        current_chapter: int
    ) -> float:
        """Predict overall reader satisfaction"""
        if not expectations and not foreshadowings:
            return 0.7  # Neutral if no expectations set

        # Calculate payoff rate
        paid_expectations = sum(1 for e in expectations if e.status == ExpectationStatus.PAID_OFF)
        total_expectations = len(expectations)

        if total_expectations > 0:
            payoff_rate = paid_expectations / total_expectations
        else:
            payoff_rate = 0.5

        # Calculate foreshadowing satisfaction
        if foreshadowings:
            avg_foreshadowing_sat = sum(f.payoff_satisfaction for f in foreshadowings if f.paid_off) / len(foreshadowings)
        else:
            avg_foreshadowing_sat = 0.5

        # Overall satisfaction
        satisfaction = (payoff_rate * 0.6 + avg_foreshadowing_sat * 0.4)

        return satisfaction


class ReaderExpectationManager:
    """Main reader expectation management system"""

    def __init__(self):
        """Initialize the manager"""
        self.expectation_tracker = ExpectationTracker()
        self.foreshadowing_manager = ForeshadowingManager()
        self.pacing_analyzer = PacingAnalyzer()
        self.satisfaction_predictor = SatisfactionPredictor()

        self.expectations: Dict[str, ExpectationSetup] = {}
        self.foreshadowings: Dict[str, ForeshadowingElement] = {}
        self.pacing_patterns: List[PacingPattern] = []

    def process_chapter(
        self,
        content: str,
        chapter_num: int
    ) -> Dict[str, int]:
        """Process a chapter for expectations and foreshadowing"""
        result = {
            'expectations_planted': 0,
            'foreshadowings_planted': 0,
            'expectations_paid_off': 0,
            'foreshadowings_paid_off': 0
        }

        # Detect expectations
        new_expectations = self.expectation_tracker.detect_setups(content, chapter_num)
        for exp in new_expectations:
            self.expectations[exp.setup_id] = exp
            result['expectations_planted'] += 1

        # Detect foreshadowings
        new_foreshadowings = self.foreshadowing_manager.detect_foreshadowings(content, chapter_num)
        for fs in new_foreshadowings:
            self.foreshadowings[fs.foreshadowing_id] = fs
            result['foreshadowings_planted'] += 1

        # Check for payoffs
        for exp_id, exp in self.expectations.items():
            if exp.status == ExpectationStatus.PLANTED:
                # Check if current chapter pays off this expectation
                for keyword in exp.keywords:
                    if keyword in content:
                        exp.status = ExpectationStatus.PAID_OFF
                        exp.chapter_paid_off = chapter_num
                        exp.payoff_quality = 0.8  # Simplified
                        result['expectations_paid_off'] += 1
                        break

        # Check foreshadowing payoffs
        for fs_id, fs in self.foreshadowings.items():
            if not fs.paid_off:
                if self.foreshadowing_manager.check_payoff(fs_id, content, chapter_num):
                    result['foreshadowings_paid_off'] += 1

        # Analyze pacing
        pacing = self.pacing_analyzer.analyze_pacing(content, chapter_num)
        self.pacing_patterns.append(pacing)

        return result

    def generate_satisfaction_report(
        self,
        total_chapters: int
    ) -> SatisfactionReport:
        """Generate satisfaction report"""
        # Calculate statistics
        total_expectations = len(self.expectations)
        paid_off_expectations = sum(1 for e in self.expectations.values() if e.status == ExpectationStatus.PAID_OFF)
        abandoned_expectations = sum(1 for e in self.expectations.values() if e.status == ExpectationStatus.ABANDONED)

        # Predict satisfaction
        all_expectations = list(self.expectations.values())
        all_foreshadowings = list(self.foreshadowings.values())

        overall_satisfaction = self.satisfaction_predictor.predict_satisfaction(
            all_expectations,
            all_foreshadowings,
            total_chapters
        )

        # Identify issues
        disappointing_moments = self._identify_disappointing_moments()
        missed_opportunities = self._identify_missed_opportunities()

        # Generate recommendations
        recommendations = self._generate_recommendations(
            paid_off_expectations,
            total_expectations,
            overall_satisfaction
        )

        return SatisfactionReport(
            total_expectations=total_expectations,
            paid_off_expectations=paid_off_expectations,
            abandoned_expectations=abandoned_expectations,
            overall_satisfaction=overall_satisfaction,
            plot_twist_satisfaction=0.7,  # Simplified
            character_satisfaction=0.7,  # Simplified
            pacing_satisfaction=0.7,  # Simplified
            disappointing_moments=disappointing_moments,
            missed_opportunities=missed_opportunities,
            recommendations=recommendations
        )

    def _identify_disappointing_moments(self) -> List[str]:
        """Identify potentially disappointing moments"""
        moments = []

        # Check for overdue expectations
        for exp in self.expectations.values():
            if exp.status == ExpectationStatus.PLANTED:
                if exp.urgency > 0.7:
                    moments.append(f"期待未兑现：{exp.description}（强度：{exp.intensity:.2f}）")

        return moments

    def _identify_missed_opportunities(self) -> List[str]:
        """Identify missed payoff opportunities"""
        opportunities = []

        # Check for abandoned foreshadowings
        for fs in self.foreshadowings.values():
            if not fs.paid_off and fs.importance > 0.7:
                opportunities.append(f"重要伏笔未回收：{fs.description}（重要性：{fs.importance:.2f}）")

        return opportunities

    def _generate_recommendations(
        self,
        paid_off: int,
        total: int,
        satisfaction: float
    ) -> List[str]:
        """Generate improvement recommendations"""
        recommendations = []

        if total > 0:
            payoff_rate = paid_off / total
            if payoff_rate < 0.5:
                recommendations.append(f"期待兑现率较低（{payoff_rate:.1%}），建议加快兑现埋下的期待")

        if satisfaction < 0.6:
            recommendations.append("读者满意度偏低，建议增加高潮情节或兑现重要期待")

        if not recommendations:
            recommendations.append("期待管理良好，继续保持")

        return recommendations
