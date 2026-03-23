"""
Intelligent Quality Improvement Advisor

This module provides actionable, prioritized improvement recommendations
based on multi-dimensional quality analysis.

Key features:
- Specific action recommendations (not just "improve" but "how")
- Quick win identification
- Long-term optimization roadmap
- Improvement impact prediction
- Dependency analysis between improvements
- Resource allocation prioritization

Round 203: 智能质量改进建议系统
"""

from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import logging
from collections import defaultdict

logger = logging.getLogger(__name__)


class ImprovementType(str, Enum):
    """Types of improvements"""
    QUICK_FIX = "quick_fix"  # Can be done quickly (1-2 hours)
    STRUCTURAL = "structural"  # Requires structural changes
    CONTENT_REVISION = "content_revision"  # Content rewriting
    SYSTEM_ENHANCEMENT = "system_enhancement"  # System-level changes
    TRAINING = "training"  # Requires learning/practice
    TOOLING = "tooling"  # Better tools/processes


class UrgencyLevel(str, Enum):
    """Urgency levels for improvements"""
    CRITICAL = "critical"  # Must fix immediately
    HIGH = "high"  # Fix soon
    MEDIUM = "medium"  # Fix when possible
    LOW = "low"  # Fix when convenient


class ImpactLevel(str, Enum):
    """Impact levels"""
    TRANSFORMATIVE = "transformative"  # 20+ point improvement
    SIGNIFICANT = "significant"  # 10-19 point improvement
    MODERATE = "moderate"  # 5-9 point improvement
    MINOR = "minor"  # 1-4 point improvement


@dataclass
class ImprovementAction:
    """A specific improvement action"""
    action_id: str
    title: str
    description: str

    # Classification
    improvement_type: ImprovementType
    urgency: UrgencyLevel
    impact: ImpactLevel

    # Target
    target_dimension: str  # Which dimension this improves
    target_chapters: List[int] = field(default_factory=list)  # Which chapters

    # Effort estimation
    estimated_time: float = 0.0  # Hours
    estimated_difficulty: float = 0.0  # 0-1

    # Expected results
    expected_score_increase: float = 0.0  # Points
    confidence: float = 0.0  # 0-1

    # Prerequisites
    prerequisites: List[str] = field(default_factory=list)
    blocks: List[str] = field(default_factory=list)  # What this blocks

    # Steps
    steps: List[str] = field(default_factory=list)

    # Examples
    before_example: str = ""
    after_example: str = ""


@dataclass
class ImprovementPlan:
    """Comprehensive improvement plan"""
    overall_score: float = 0.0  # Current score
    target_score: float = 0.0  # Target score
    gap: float = 0.0  # Points to improve

    # Prioritized actions
    quick_wins: List[ImprovementAction] = field(default_factory=list)
    high_priority: List[ImprovementAction] = field(default_factory=list)
    medium_priority: List[ImprovementAction] = field(default_factory=list)
    long_term: List[ImprovementAction] = field(default_factory=list)

    # Roadmap
    phase_1_actions: List[str] = field(default_factory=list)  # Week 1
    phase_2_actions: List[str] = field(default_factory=list)  # Week 2-4
    phase_3_actions: List[str] = field(default_factory=list)  # Month 2-3

    # Resource allocation
    time_allocation: Dict[str, float] = field(default_factory=dict)  # dimension -> hours

    # Expected outcomes
    projected_score: float = 0.0
    projected_tier: str = ""

    generated_at: datetime = field(default_factory=datetime.now)

    def __post_init__(self):
        """Calculate gap automatically"""
        self.gap = self.target_score - self.overall_score


class IntelligentImprovementAdvisor:
    """
    Generate intelligent, actionable improvement recommendations

    Goes beyond "improve X" to provide specific "how to improve X".
    """

    def __init__(self):
        """Initialize IntelligentImprovementAdvisor"""
        # Improvement templates for each dimension
        self.improvement_templates = self._load_improvement_templates()

    def generate_improvement_plan(
        self,
        quality_report: Any,
        dimension_scores: Dict[str, Any]
    ) -> ImprovementPlan:
        """
        Generate comprehensive improvement plan

        Args:
            quality_report: Overall quality report from scorer
            dimension_scores: Dimension scores and details

        Returns:
            ImprovementPlan with actionable recommendations
        """
        current_score = quality_report.weighted_score
        target_score = min(100.0, current_score + 20.0)  # Target: +20 points
        gap = target_score - current_score

        # Generate actions for each dimension
        all_actions = self._generate_dimension_actions(dimension_scores)

        # Categorize and prioritize
        quick_wins = [a for a in all_actions if self._is_quick_win(a)]
        high_priority = [a for a in all_actions if self._is_high_priority(a)]
        medium_priority = [a for a in all_actions if a._is_medium_priority(a)]
        long_term = [a for a in all_actions if self._is_long_term(a)]

        # Build roadmap
        phase_1, phase_2, phase_3 = self._build_roadmap(
            quick_wins, high_priority, medium_priority
        )

        # Calculate resource allocation
        time_allocation = self._allocate_time(
            quick_wins, high_priority, medium_priority, long_term
        )

        # Project outcomes
        projected_score = self._project_score(
            current_score, all_actions
        )

        return ImprovementPlan(
            overall_score=current_score,
            target_score=target_score,
            gap=gap,
            quick_wins=quick_wins,
            high_priority=high_priority,
            medium_priority=medium_priority,
            long_term=long_term,
            phase_1_actions=phase_1,
            phase_2_actions=phase_2,
            phase_3_actions=phase_3,
            time_allocation=time_allocation,
            projected_score=projected_score,
            projected_tier=self._score_to_tier(projected_score)
        )

    def _generate_dimension_actions(
        self,
        dimension_scores: Dict[str, Any]
    ) -> List[ImprovementAction]:
        """Generate improvement actions for each dimension"""
        actions = []

        for dimension, score_data in dimension_scores.items():
            score = score_data.get("score", 70.0)

            if score < 85:  # Only suggest improvements if score < 85
                dimension_actions = self._get_actions_for_dimension(
                    dimension, score, score_data
                )
                actions.extend(dimension_actions)

        # Sort by impact/effort ratio
        actions.sort(key=lambda a: a.expected_score_increase / max(a.estimated_time, 0.1), reverse=True)

        return actions

    def _get_actions_for_dimension(
        self,
        dimension: str,
        score: float,
        score_data: Dict[str, Any]
    ) -> List[ImprovementAction]:
        """Get specific improvement actions for a dimension"""
        actions = []

        if dimension == "churn_retention":
            if score < 70:
                actions.append(ImprovementAction(
                    action_id=f"churn_hook_1",
                    title="增加悬念钩子",
                    description="在每章结尾添加悬念，吸引读者继续阅读",
                    improvement_type=ImprovementType.CONTENT_REVISION,
                    urgency=UrgencyLevel.HIGH,
                    impact=ImpactLevel.SIGNIFICANT,
                    target_dimension=dimension,
                    estimated_time=2.0,
                    estimated_difficulty=0.4,
                    expected_score_increase=8.0,
                    confidence=0.8,
                    steps=[
                        "审查每章结尾",
                        "识别缺乏悬念的章节",
                        "添加1-2句话的悬念钩子",
                        "示例：'但他不知道，危险正在逼近...'"
                    ],
                    before_example="章节结束得很平淡。",
                    after_example="章节结束于悬念：'他在抽屉里发现了一封信，颤抖着手打开。信的第一行让他浑身冰凉...'"
                ))
                actions.append(ImprovementAction(
                    action_id=f"churn_pacing_1",
                    title="优化节奏",
                    description="调整章节节奏，避免读者疲劳",
                    improvement_type=ImprovementType.STRUCTURAL,
                    urgency=UrgencyLevel.MEDIUM,
                    impact=ImpactLevel.MODERATE,
                    target_dimension=dimension,
                    estimated_time=4.0,
                    estimated_difficulty=0.6,
                    expected_score_increase=5.0,
                    confidence=0.7,
                    steps=[
                        "分析章节长度分布",
                        "识别过长或过短的章节",
                        "调整章节长度至合适范围（2000-5000字）",
                        "确保每章都有推进"
                    ]
                ))

        elif dimension == "character_consistency":
            if score < 80:
                actions.append(ImprovementAction(
                    action_id=f"char_profile_1",
                    title="创建角色档案",
                    description="为每个主要角色创建详细档案",
                    improvement_type=ImprovementType.TOOLING,
                    urgency=UrgencyLevel.CRITICAL,
                    impact=ImpactLevel.TRANSFORMATIVE,
                    target_dimension=dimension,
                    estimated_time=3.0,
                    estimated_difficulty=0.3,
                    expected_score_increase=15.0,
                    confidence=0.9,
                    steps=[
                        "列出所有主要角色",
                        "为每个角色创建档案：外貌、性格、背景",
                        "记录角色在每章的状态",
                        "在生成前参考档案"
                    ],
                    before_example="角色外貌在不同章节描述不一致。",
                    after_example="使用角色档案系统，所有外貌描写保持一致。"
                ))
                actions.append(ImprovementAction(
                    action_id=f"char_check_1",
                    title="添加一致性检查",
                    description="在生成新章节前检查角色状态",
                    improvement_type=ImprovementType.SYSTEM_ENHANCEMENT,
                    urgency=UrgencyLevel.HIGH,
                    impact=ImpactLevel.SIGNIFICANT,
                    target_dimension=dimension,
                    estimated_time=1.0,
                    estimated_difficulty=0.2,
                    expected_score_increase=10.0,
                    confidence=0.85,
                    steps=[
                        "在生成新章节前",
                        "查询角色当前状态",
                        "确保新章节与之前状态一致",
                        "更新角色状态"
                    ]
                ))

        elif dimension == "emotional_arc":
            if score < 75:
                actions.append(ImprovementAction(
                    action_id=f"emotion_climax_1",
                    title="创建情感高潮",
                    description="在故事中后段设置情感高潮点",
                    improvement_type=ImprovementType.CONTENT_REVISION,
                    urgency=UrgencyLevel.HIGH,
                    impact=ImpactLevel.SIGNIFICANT,
                    target_dimension=dimension,
                    estimated_time=3.0,
                    estimated_difficulty=0.7,
                    expected_score_increase=8.0,
                    confidence=0.7,
                    steps=[
                        "识别故事中点（约60%处）",
                        "设计情感高潮场景",
                        "增加冲突和紧张感",
                        "确保情感宣泄"
                    ]
                ))

        elif dimension == "scene_continuity":
            if score < 80:
                actions.append(ImprovementAction(
                    action_id=f"scene_transition_1",
                    title="添加场景转换",
                    description="在章节间添加场景转换说明",
                    improvement_type=ImprovementType.QUICK_FIX,
                    urgency=UrgencyLevel.MEDIUM,
                    impact=ImpactLevel.MODERATE,
                    target_dimension=dimension,
                    estimated_time=1.5,
                    estimated_difficulty=0.2,
                    expected_score_increase=5.0,
                    confidence=0.8,
                    steps=[
                        "识别场景跳跃的章节",
                        "添加1-2句话的过渡",
                        "说明时间/地点变化",
                        "示例：'三小时后，他来到了...'"
                    ],
                    before_example="章节开始时角色突然出现在新地点。",
                    after_example="添加过渡：'经过两小时的跋涉，他终于抵达了...'"
                ))

        elif dimension == "prose_quality":
            if score < 75:
                actions.append(ImprovementAction(
                    action_id=f"prose_vocabulary_1",
                    title="丰富词汇",
                    description="替换重复和简单的词汇",
                    improvement_type=ImprovementType.CONTENT_REVISION,
                    urgency=UrgencyLevel.MEDIUM,
                    impact=ImpactLevel.MODERATE,
                    target_dimension=dimension,
                    estimated_time=2.0,
                    estimated_difficulty=0.4,
                    expected_score_increase=6.0,
                    confidence=0.7,
                    steps=[
                        "识别重复词汇（'很'、'非常'等）",
                        "使用同义词替换",
                        "增加描述性词汇",
                        "使用词汇丰富度工具检查"
                    ]
                ))
                actions.append(ImprovementAction(
                    action_id=f"prose_imagery_1",
                    title="增强描写",
                    description="添加感官细节和视觉描写",
                    improvement_type=ImprovementType.CONTENT_REVISION,
                    urgency=UrgencyLevel.MEDIUM,
                    impact=ImpactLevel.MODERATE,
                    target_dimension=dimension,
                    estimated_time=2.5,
                    estimated_difficulty=0.5,
                    expected_score_increase=5.0,
                    confidence=0.6,
                    steps=[
                        "识别抽象叙述",
                        "添加视觉细节（颜色、形状）",
                        "添加感官细节（声音、气味、触觉）",
                        "使用比喻和意象"
                    ],
                    before_example="他感到很悲伤。",
                    after_example="泪水模糊了他的双眼，心如刀绞般的痛苦让他几乎无法呼吸。"
                ))

        return actions

    def _is_quick_win(self, action: ImprovementAction) -> bool:
        """Determine if action is a quick win"""
        return (
            action.estimated_time <= 2.0 and
            action.estimated_difficulty <= 0.4 and
            action.expected_score_increase >= 3.0
        )

    def _is_high_priority(self, action: ImprovementAction) -> bool:
        """Determine if action is high priority"""
        return (
            action.urgency in [UrgencyLevel.CRITICAL, UrgencyLevel.HIGH] or
            (action.impact in [ImpactLevel.TRANSFORMATIVE, ImpactLevel.SIGNIFICANT] and
             action.estimated_time <= 5.0)
        )

    def _is_medium_priority(self, action: ImprovementAction) -> bool:
        """Determine if action is medium priority"""
        return (
            action.urgency == UrgencyLevel.MEDIUM and
            action.estimated_time <= 4.0
        )

    def _is_long_term(self, action: ImprovementAction) -> bool:
        """Determine if action is long-term"""
        return (
            action.estimated_time > 4.0 or
            action.improvement_type in [ImprovementType.STRUCTURAL, ImprovementType.TRAINING]
        )

    def _build_roadmap(
        self,
        quick_wins: List[ImprovementAction],
        high_priority: List[ImprovementAction],
        medium_priority: List[ImprovementAction]
    ) -> Tuple[List[str], List[str], List[str]]:
        """Build improvement roadmap"""
        phase_1 = []
        phase_2 = []
        phase_3 = []

        # Phase 1: Quick wins (Week 1)
        for action in quick_wins[:5]:
            phase_1.append(f"{action.title} ({action.estimated_time}h)")

        # Phase 2: High priority (Week 2-4)
        for action in high_priority[:5]:
            phase_2.append(f"{action.title} ({action.estimated_time}h)")

        # Phase 3: Medium priority and remaining (Month 2-3)
        for action in medium_priority[:3]:
            phase_3.append(f"{action.title} ({action.estimated_time}h)")

        return phase_1, phase_2, phase_3

    def _allocate_time(
        self,
        quick_wins: List[ImprovementAction],
        high_priority: List[ImprovementAction],
        medium_priority: List[ImprovementAction],
        long_term: List[ImprovementAction]
    ) -> Dict[str, float]:
        """Calculate time allocation"""
        allocation = {}

        # Sum time for each category
        allocation["quick_wins"] = sum(a.estimated_time for a in quick_wins)
        allocation["high_priority"] = sum(a.estimated_time for a in high_priority)
        allocation["medium_priority"] = sum(a.estimated_time for a in medium_priority)
        allocation["long_term"] = sum(a.estimated_time for a in long_term)

        allocation["total"] = sum(allocation.values())

        return allocation

    def _project_score(
        self,
        current_score: float,
        actions: List[ImprovementAction]
    ) -> float:
        """Project score after implementing actions"""
        # Simple projection: add expected increases
        # In reality, there would be diminishing returns
        total_increase = 0.0

        for action in actions:
            # Apply confidence weighting
            weighted_increase = action.expected_score_increase * action.confidence
            total_increase += weighted_increase

        # Apply diminishing returns curve
        projected = current_score + min(total_increase, 30.0)  # Cap at +30 points

        return min(100.0, projected)

    def _score_to_tier(self, score: float) -> str:
        """Convert score to tier name"""
        if score >= 95:
            return "exceptional"
        elif score >= 85:
            return "excellent"
        elif score >= 75:
            return "good"
        elif score >= 65:
            return "satisfactory"
        else:
            return "needs_work"

    def _load_improvement_templates(self) -> Dict[str, List[Dict]]:
        """Load improvement templates for each dimension"""
        # In production, would load from config file or database
        return {}
