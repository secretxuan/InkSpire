"""
Character Development Arc Tracking System

This module tracks and analyzes character development arcs throughout novels
to help authors create compelling character growth.

Key features:
- Character state extraction and tracking
- Growth dimension analysis (ability, emotion, relationship, values)
- Arc type classification (hero's journey, redemption, fall, growth, tragedy)
- Turning point detection
- Growth quality scoring
- Arc coherence validation
- Multi-character arc coordination

Round 210: 角色成长弧线追踪系统
"""

from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass, field
from datetime import datetime
from collections import defaultdict
from enum import Enum
import re
import logging

logger = logging.getLogger(__name__)


class GrowthDimension(str, Enum):
    """Dimensions of character growth"""
    ABILITY = "ability"  # 技能、力量、知识
    EMOTION = "emotion"  # 情感成熟度
    RELATIONSHIP = "relationship"  # 人际关系
    VALUES = "values"  # 价值观、信念
    CONFIDENCE = "confidence"  # 自信心
    MATURITY = "maturity"  # 成熟度


class ArcType(str, Enum):
    """Types of character arcs"""
    HERO_JOURNEY = "hero_journey"  # 英雄之旅
    REDEMPTION = "redemption"  # 救赎弧线
    FALL = "fall"  # 堕落弧线
    GROWTH = "growth"  # 成长弧线
    TRAGEDY = "tragedy"  # 悲剧弧线
    FLAT = "flat"  # 平面角色（无成长）


class ChangeMagnitude(str, Enum):
    """Magnitude of character change"""
    NONE = "none"  # 无变化
    SUBTLE = "subtle"  # 微小变化
    MODERATE = "moderate"  # 中等变化
    SIGNIFICANT = "significant"  # 显著变化
    TRANSFORMATIVE = "transformative"  # 彻底转变


@dataclass
class CharacterState:
    """A character's state at a specific point"""
    character_id: str
    character_name: str
    chapter_number: int

    # Ability
    power_level: float  # 0-1
    skills: List[str]
    knowledge_level: float  # 0-1

    # Emotion
    confidence: float  # 0-1
    emotional_stability: float  # 0-1
    happiness: float  # 0-1

    # Relationships
    allies: List[str]
    enemies: List[str]
    romantic_interest: Optional[str]

    # Values
    primary_goal: str
    core_beliefs: List[str]
    moral_alignment: str  # "good", "neutral", "evil"

    # Status
    is_alive: bool
    position_status: str  # "protagonist", "antagonist", "supporting"

    # Context
    context_summary: str
    extracted_at: datetime = field(default_factory=datetime.now)


@dataclass
class StateChange:
    """A change in character state between chapters"""
    character_id: str
    character_name: str

    from_chapter: int
    to_chapter: int

    from_state: CharacterState
    to_state: CharacterState

    # Change analysis
    dimensions_changed: List[GrowthDimension]
    change_magnitude: ChangeMagnitude

    # Specific changes
    ability_change: float  # -1 to 1
    confidence_change: float  # -1 to 1
    moral_shift: float  # -1 to 1 (negative = more evil, positive = more good)

    # Turning point
    is_turning_point: bool
    turning_point_reason: str = ""


@dataclass
class GrowthArc:
    """A character's complete growth arc"""
    character_id: str
    character_name: str
    novel_id: str

    # Arc trajectory
    initial_state: CharacterState
    final_state: CharacterState
    state_changes: List[StateChange]

    # Arc classification
    arc_type: ArcType
    arc_quality_score: float  # 0-100

    # Analysis
    total_growth: float  # Overall change magnitude
    growth_by_dimension: Dict[GrowthDimension, float]

    # Turning points
    turning_points: List[StateChange]

    # Coherence
    is_coherent: bool
    coherence_issues: List[str]

    # Comparison with other characters
    arc_relationships: Dict[str, str]  # Other char ID -> relationship


@dataclass
class ArcRecommendation:
    """Recommendation for improving character arc"""
    recommendation_id: str
    character_name: str

    issue: str
    priority: str  # "high", "medium", "low"

    current_state: str
    suggested_change: str

    specific_actions: List[str]
    example_scenes: List[str]

    expected_impact: str


class CharacterStateExtractor:
    """Extract character state from content"""

    def __init__(self):
        """Initialize the extractor"""
        # Power indicators
        self.power_keywords = {
            'high': ['强大', '无敌', '巅峰', '极致', '圆满', '突破'],
            'medium': ['不错', '良好', '熟练', '精通'],
            'low': ['弱小', '无力', '初级', '入门']
        }

        # Confidence indicators
        self.confidence_keywords = {
            'high': ['自信', '坚定', '果断', '从容'],
            'medium': ['尚可', '还可以'],
            'low': ['自卑', '犹豫', '怀疑', '不安']
        }

        # Moral alignment indicators
        self.moral_keywords = {
            'good': ['正义', '善良', '仁慈', '保护', '帮助'],
            'evil': ['邪恶', '残忍', '伤害', '毁灭', '自私'],
            'neutral': ['中立', '平衡', '利益']
        }

    def extract_state(
        self,
        content: str,
        character_name: str,
        chapter_num: int,
        novel_id: str
    ) -> Optional[CharacterState]:
        """Extract character state from content"""
        # Check if character appears in content
        if character_name not in content:
            return None

        # Extract power level
        power_level = self._extract_power_level(content)

        # Extract skills
        skills = self._extract_skills(content, character_name)

        # Extract confidence
        confidence = self._extract_confidence(content)

        # Extract emotional state
        emotional_stability = self._extract_emotional_stability(content)
        happiness = self._extract_happiness(content)

        # Extract relationships
        allies = self._extract_allies(content)
        enemies = self._extract_enemies(content)

        # Extract goals and beliefs
        primary_goal = self._extract_primary_goal(content, character_name)
        core_beliefs = self._extract_core_beliefs(content)

        # Extract moral alignment
        moral_alignment = self._extract_moral_alignment(content)

        # Determine position status
        position_status = self._determine_position_status(content, character_name)

        # Check if alive
        is_alive = self._check_if_alive(content, character_name)

        character_id = f"{novel_id}_{character_name}"

        return CharacterState(
            character_id=character_id,
            character_name=character_name,
            chapter_number=chapter_num,
            power_level=power_level,
            skills=skills,
            knowledge_level=power_level * 0.9,  # Correlated with power
            confidence=confidence,
            emotional_stability=emotional_stability,
            happiness=happiness,
            allies=allies,
            enemies=enemies,
            romantic_interest=None,
            primary_goal=primary_goal,
            core_beliefs=core_beliefs,
            moral_alignment=moral_alignment,
            is_alive=is_alive,
            position_status=position_status,
            context_summary=content[:200]
        )

    def _extract_power_level(self, content: str) -> float:
        """Extract character power level (0-1)"""
        score = 0.5  # Base

        for level, keywords in self.power_keywords.items():
            for kw in keywords:
                if kw in content:
                    if level == 'high':
                        score = min(1.0, score + 0.2)
                    elif level == 'medium':
                        score = max(0.0, min(1.0, score))
                    else:  # low
                        score = max(0.0, score - 0.2)

        return max(0.0, min(1.0, score))

    def _extract_skills(self, content: str, character_name: str) -> List[str]:
        """Extract character skills"""
        skills = []

        # Common skill patterns
        skill_patterns = [
            f'{character_name}擅长([^。]{2,10})',
            f'{character_name}精通([^。]{2,10})',
            f'{character_name}掌握([^。]{2,10})',
        ]

        for pattern in skill_patterns:
            matches = re.findall(pattern, content)
            skills.extend(matches)

        return list(set(skills))

    def _extract_confidence(self, content: str) -> float:
        """Extract confidence level (0-1)"""
        score = 0.5  # Base

        for level, keywords in self.confidence_keywords.items():
            count = sum(1 for kw in keywords if kw in content)
            if level == 'high':
                score = min(1.0, score + count * 0.1)
            elif level == 'low':
                score = max(0.0, score - count * 0.1)

        return max(0.0, min(1.0, score))

    def _extract_emotional_stability(self, content: str) -> float:
        """Extract emotional stability (0-1)"""
        stability_words = ['平静', '冷静', '理智', '淡定']
        instability_words = ['激动', '愤怒', '恐慌', '混乱']

        stability_count = sum(1 for word in stability_words if word in content)
        instability_count = sum(1 for word in instability_words if word in content)

        if stability_count + instability_count == 0:
            return 0.5

        return stability_count / (stability_count + instability_count)

    def _extract_happiness(self, content: str) -> float:
        """Extract happiness level (0-1)"""
        happy_words = ['快乐', '幸福', '开心', '愉悦']
        sad_words = ['悲伤', '痛苦', '沮丧', '绝望']

        happy_count = sum(1 for word in happy_words if word in content)
        sad_count = sum(1 for word in sad_words if word in content)

        if happy_count + sad_count == 0:
            return 0.5

        return happy_count / (happy_count + sad_count)

    def _extract_allies(self, content: str) -> List[str]:
        """Extract character allies"""
        allies = []

        # Pattern: "X和Y是朋友/盟友"
        patterns = [
            r'([^。]{2,4})和([^。]{2,4})(?:是|成为)(?:朋友|盟友|伙伴)',
            r'([^。]{2,4})(?:信任|信赖)([^。]{2,4})',
            r'([^。]{2,4})(?:与|和)([^。]{2,4})是朋友',
        ]

        for pattern in patterns:
            matches = re.findall(pattern, content)
            for match in matches:
                allies.extend(list(match))

        return list(set(allies))

    def _extract_enemies(self, content: str) -> List[str]:
        """Extract character enemies"""
        enemies = []

        # Pattern: "X和Y是敌人/仇敌"
        patterns = [
            r'([^。]{2,4})(?:与|和)([^。]{2,4})(?:是|成为)(?:敌人|仇敌|对手)',
            r'([^。]{2,4})(?:仇恨|敌视)([^。]{2,4})',
            r'([^。]{2,4})(?:与|和)([^。]{2,4})是对手',
        ]

        for pattern in patterns:
            matches = re.findall(pattern, content)
            for match in matches:
                enemies.extend(list(match))

        return list(set(enemies))

    def _extract_primary_goal(self, content: str, character_name: str) -> str:
        """Extract character's primary goal"""
        # Look for goal statements
        patterns = [
            f'{character_name}的目标(?:是|为)([^。]{2,30})',
            f'{character_name}(?:想要|希望)([^。]{2,30})',
            f'{character_name}立志([^。]{2,30})',
        ]

        for pattern in patterns:
            match = re.search(pattern, content)
            if match:
                return match.group(1).strip()

        return "未明确"

    def _extract_core_beliefs(self, content: str) -> List[str]:
        """Extract character's core beliefs"""
        beliefs = []

        # Pattern: "X相信/认为..."
        patterns = [
            r'(?:他|她)相信([^。]{2,30})',
            r'(?:他|她)认为([^。]{2,30})',
            r'(?:他|她)坚信([^。]{2,30})',
        ]

        for pattern in patterns:
            matches = re.findall(pattern, content)
            beliefs.extend(matches)

        return list(set(beliefs))

    def _extract_moral_alignment(self, content: str) -> str:
        """Extract character's moral alignment"""
        good_count = sum(1 for kw in self.moral_keywords['good'] if kw in content)
        evil_count = sum(1 for kw in self.moral_keywords['evil'] if kw in content)

        if good_count > evil_count * 1.5:
            return "good"
        elif evil_count > good_count * 1.5:
            return "evil"
        else:
            return "neutral"

    def _determine_position_status(self, content: str, character_name: str) -> str:
        """Determine if character is protagonist, antagonist, or supporting"""
        # Simple heuristic: if name appears most frequently, likely protagonist
        name_count = content.count(character_name)
        total_chars = len(content)

        if name_count > total_chars * 0.02:  # Appears frequently
            return "protagonist"
        else:
            return "supporting"

    def _check_if_alive(self, content: str, character_name: str) -> bool:
        """Check if character is alive"""
        death_indicators = ['死亡', '死去', '牺牲', '被杀', '阵亡']

        for indicator in death_indicators:
            if indicator in content and character_name in content:
                # Check if it's saying character died
                pattern = f'{character_name}.*{indicator}'
                if re.search(pattern, content):
                    return False

        return True


class GrowthAnalyzer:
    """Analyze character growth"""

    def __init__(self):
        """Initialize the analyzer"""
        pass

    def analyze_growth(
        self,
        state_changes: List[StateChange]
    ) -> Tuple[float, Dict[GrowthDimension, float]]:
        """Analyze overall growth and growth by dimension"""
        if not state_changes:
            return 0.0, {}

        # Calculate total growth
        total_growth = 0.0
        growth_by_dim: Dict[GrowthDimension, float] = defaultdict(float)

        for change in state_changes:
            total_growth += abs(change.ability_change)
            total_growth += abs(change.confidence_change)
            total_growth += abs(change.moral_shift)

            for dim in change.dimensions_changed:
                if dim == GrowthDimension.ABILITY:
                    growth_by_dim[dim] += abs(change.ability_change)
                elif dim == GrowthDimension.CONFIDENCE:
                    growth_by_dim[dim] += abs(change.confidence_change)
                elif dim == GrowthDimension.VALUES:
                    growth_by_dim[dim] += abs(change.moral_shift)

        # Normalize
        max_growth = len(state_changes) * 3  # Max possible growth
        normalized_total = (total_growth / max_growth) * 100 if max_growth > 0 else 0

        return normalized_total, dict(growth_by_dim)

    def classify_arc(
        self,
        initial_state: CharacterState,
        final_state: CharacterState,
        state_changes: List[StateChange]
    ) -> ArcType:
        """Classify the type of character arc"""
        # Calculate overall change
        moral_change = self._calculate_moral_change(initial_state, final_state)
        power_change = final_state.power_level - initial_state.power_level
        confidence_change = final_state.confidence - initial_state.confidence

        # Significant moral improvement = Redemption
        if moral_change > 0.3 and initial_state.moral_alignment == "evil":
            return ArcType.REDEMPTION

        # Significant moral decline = Fall
        if moral_change < -0.3 and initial_state.moral_alignment == "good":
            return ArcType.FALL

        # Significant growth in power/confidence = Hero's Journey
        if power_change > 0.3 and confidence_change > 0.2:
            return ArcType.HERO_JOURNEY

        # Moderate growth = Growth Arc
        if confidence_change > 0.1 or power_change > 0.1:
            return ArcType.GROWTH

        # Decline in happiness/stability = Tragedy
        if final_state.happiness < initial_state.happiness - 0.3:
            return ArcType.TRAGEDY

        # No significant change = Flat
        return ArcType.FLAT

    def _calculate_moral_change(
        self,
        initial: CharacterState,
        final: CharacterState
    ) -> float:
        """Calculate moral alignment change (-1 to 1)"""
        moral_values = {"evil": 0.0, "neutral": 0.5, "good": 1.0}

        initial_val = moral_values.get(initial.moral_alignment, 0.5)
        final_val = moral_values.get(final.moral_alignment, 0.5)

        return final_val - initial_val


class ArcQualityScorer:
    """Score character arc quality"""

    def score_arc(
        self,
        arc: GrowthArc,
        total_chapters: int
    ) -> float:
        """Score character arc quality (0-100)"""
        score = 50.0  # Base score

        # Growth bonus
        score += min(30, arc.total_growth * 0.3)

        # Arc type bonus
        if arc.arc_type == ArcType.HERO_JOURNEY:
            score += 10
        elif arc.arc_type == ArcType.REDEMPTION:
            score += 15
        elif arc.arc_type == ArcType.FLAT:
            score -= 20

        # Coherence bonus
        if arc.is_coherent:
            score += 10
        else:
            score -= len(arc.coherence_issues) * 5

        # Turning points bonus (but not too many)
        num_turning_points = len(arc.turning_points)
        optimal_turning_points = max(1, total_chapters // 20)

        if num_turning_points <= optimal_turning_points:
            score += num_turning_points * 3
        else:
            score -= (num_turning_points - optimal_turning_points) * 2

        return max(0.0, min(100.0, score))


class CharacterDevelopmentTracker:
    """Track character development across novel"""

    def __init__(self):
        """Initialize the tracker"""
        self.state_extractor = CharacterStateExtractor()
        self.growth_analyzer = GrowthAnalyzer()
        self.quality_scorer = ArcQualityScorer()

        self.character_states: Dict[str, List[CharacterState]] = defaultdict(list)
        self.character_arcs: Dict[str, GrowthArc] = {}

    def track_chapter(
        self,
        novel_id: str,
        chapter_content: str,
        chapter_num: int,
        characters: List[str]
    ) -> Dict[str, Any]:
        """Track character states in a chapter"""
        results = {
            'tracked_characters': [],
            'states_extracted': 0,
            'significant_changes': 0
        }

        for character_name in characters:
            # Extract state
            state = self.state_extractor.extract_state(
                chapter_content, character_name, chapter_num, novel_id
            )

            if state:
                self.character_states[state.character_id].append(state)
                results['states_extracted'] += 1
                results['tracked_characters'].append(character_name)

        return results

    def analyze_character_arc(
        self,
        character_id: str,
        character_name: str,
        novel_id: str,
        total_chapters: int
    ) -> Optional[GrowthArc]:
        """Analyze complete character arc"""
        states = self.character_states.get(character_id, [])

        if len(states) < 2:
            return None

        # Sort by chapter
        states = sorted(states, key=lambda s: s.chapter_number)

        # Calculate state changes
        state_changes = []
        for i in range(len(states) - 1):
            change = self._calculate_state_change(states[i], states[i + 1])
            state_changes.append(change)

        # Analyze growth
        total_growth, growth_by_dim = self.growth_analyzer.analyze_growth(state_changes)

        # Classify arc type
        arc_type = self.growth_analyzer.classify_arc(
            states[0], states[-1], state_changes
        )

        # Find turning points
        turning_points = [c for c in state_changes if c.is_turning_point]

        # Check coherence
        coherence_issues = self._check_coherence(state_changes)
        is_coherent = len(coherence_issues) == 0

        # Create arc
        arc = GrowthArc(
            character_id=character_id,
            character_name=character_name,
            novel_id=novel_id,
            initial_state=states[0],
            final_state=states[-1],
            state_changes=state_changes,
            arc_type=arc_type,
            arc_quality_score=0.0,  # Will be calculated
            total_growth=total_growth,
            growth_by_dimension=growth_by_dim,
            turning_points=turning_points,
            is_coherent=is_coherent,
            coherence_issues=coherence_issues,
            arc_relationships={}
        )

        # Score the arc
        arc.arc_quality_score = self.quality_scorer.score_arc(arc, total_chapters)

        self.character_arcs[character_id] = arc

        return arc

    def _calculate_state_change(
        self,
        from_state: CharacterState,
        to_state: CharacterState
    ) -> StateChange:
        """Calculate change between two states"""
        # Calculate specific changes
        ability_change = to_state.power_level - from_state.power_level
        confidence_change = to_state.confidence - from_state.confidence

        # Calculate moral shift
        moral_values = {"evil": 0.0, "neutral": 0.5, "good": 1.0}
        from_moral = moral_values.get(from_state.moral_alignment, 0.5)
        to_moral = moral_values.get(to_state.moral_alignment, 0.5)
        moral_shift = to_moral - from_moral

        # Determine dimensions changed
        dimensions_changed = []
        if abs(ability_change) > 0.1:
            dimensions_changed.append(GrowthDimension.ABILITY)
        if abs(confidence_change) > 0.1:
            dimensions_changed.append(GrowthDimension.CONFIDENCE)
        if abs(moral_shift) > 0.2:
            dimensions_changed.append(GrowthDimension.VALUES)

        # Determine magnitude
        total_change = abs(ability_change) + abs(confidence_change) + abs(moral_shift)

        if total_change < 0.2:
            magnitude = ChangeMagnitude.SUBTLE
        elif total_change < 0.5:
            magnitude = ChangeMagnitude.MODERATE
        elif total_change < 0.8:
            magnitude = ChangeMagnitude.SIGNIFICANT
        else:
            magnitude = ChangeMagnitude.TRANSFORMATIVE

        # Check if turning point
        is_turning_point = magnitude in [ChangeMagnitude.SIGNIFICANT, ChangeMagnitude.TRANSFORMATIVE]

        turning_point_reason = ""
        if is_turning_point:
            if dimensions_changed:
                turning_point_reason = f"Significant change in {', '.join(d.value for d in dimensions_changed)}"

        return StateChange(
            character_id=from_state.character_id,
            character_name=from_state.character_name,
            from_chapter=from_state.chapter_number,
            to_chapter=to_state.chapter_number,
            from_state=from_state,
            to_state=to_state,
            dimensions_changed=dimensions_changed,
            change_magnitude=magnitude,
            ability_change=ability_change,
            confidence_change=confidence_change,
            moral_shift=moral_shift,
            is_turning_point=is_turning_point,
            turning_point_reason=turning_point_reason
        )

    def _check_coherence(self, state_changes: List[StateChange]) -> List[str]:
        """Check arc coherence and return list of issues"""
        issues = []

        # Check for sudden changes without buildup
        for i, change in enumerate(state_changes):
            if change.change_magnitude == ChangeMagnitude.TRANSFORMATIVE:
                # Check if there was buildup
                if i == 0:
                    issues.append(
                        f"Transformative change at chapter {change.to_chapter} "
                        f"without prior buildup (first occurrence)"
                    )

        # Check for oscillating changes (back and forth)
        if len(state_changes) >= 3:
            for i in range(len(state_changes) - 2):
                c1 = state_changes[i].moral_shift
                c2 = state_changes[i + 1].moral_shift
                c3 = state_changes[i + 2].moral_shift

                # If signs alternate: +, -, +
                if (c1 > 0.1 and c2 < -0.1 and c3 > 0.1) or \
                   (c1 < -0.1 and c2 > 0.1 and c3 < -0.1):
                    issues.append(
                        f"Oscillating moral alignment between chapters "
                        f"{state_changes[i].from_chapter} and {state_changes[i+2].to_chapter}"
                    )

        return issues

    def get_report(
        self,
        novel_id: str,
        characters: List[str]
    ) -> Dict[str, Any]:
        """Get comprehensive character development report"""
        report = {
            'characters': {},
            'overall_metrics': {
                'total_characters': len(characters),
                'arcs_analyzed': 0,
                'avg_quality_score': 0.0
            }
        }

        total_quality = 0.0
        arcs_analyzed = 0

        for character_name in characters:
            character_id = f"{novel_id}_{character_name}"
            arc = self.character_arcs.get(character_id)

            if arc:
                arcs_analyzed += 1
                total_quality += arc.arc_quality_score

                report['characters'][character_name] = {
                    'arc_type': arc.arc_type,
                    'quality_score': arc.arc_quality_score,
                    'total_growth': arc.total_growth,
                    'turning_points': len(arc.turning_points),
                    'is_coherent': arc.is_coherent,
                    'coherence_issues': arc.coherence_issues
                }

        if arcs_analyzed > 0:
            report['overall_metrics']['arcs_analyzed'] = arcs_analyzed
            report['overall_metrics']['avg_quality_score'] = total_quality / arcs_analyzed

        return report
