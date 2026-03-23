"""
Chapter Transition Analysis System

This module provides advanced analysis of transitions between chapters:
- Continuity checking between consecutive chapters
- Plot thread tracking across chapters
- Character state transition validation
- Temporal consistency verification
- Narrative flow analysis

Round 175: 章节衔接分析系统
"""

from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_
import logging
import re
from collections import Counter
from enum import Enum

logger = logging.getLogger(__name__)


class TransitionIssueType(str, Enum):
    """Types of transition issues"""
    TEMPORAL_INCONSISTENCY = "temporal_inconsistency"  # 时间不一致
    CHARACTER_STATE_MISMATCH = "character_state_mismatch"  # 角色状态不匹配
    PLOT_HOLE = "plot_hole"  # 剧情漏洞
    ABRUPT_TRANSITION = "abrupt_transition"  # 突兀过渡
    MISSING_CONTEXT = "missing_context"  # 缺少上下文
    CONTRADICTION = "contradiction"  # 前后矛盾
    WEAK_LINK = "weak_link"  # 衔接薄弱


class TransitionQuality(str, Enum):
    """Quality of transition"""
    EXCELLENT = "excellent"  # 优秀
    GOOD = "good"  # 良好
    FAIR = "fair"  # 一般
    POOR = "poor"  # 较差
    CRITICAL = "critical"  # 严重问题


@dataclass
class TransitionIssue:
    """Issue found in transition"""
    issue_id: str
    issue_type: TransitionIssueType
    severity: str  # "critical", "warning", "info"
    description: str
    location: str  # "beginning", "middle", "end" of transition
    suggestion: str = ""
    affected_elements: List[str] = field(default_factory=list)  # characters, plot points, etc.


@dataclass
class TransitionMetrics:
    """Metrics for transition quality"""
    overall_quality: TransitionQuality
    continuity_score: float  # 0.0 to 1.0
    coherence_score: float  # 0.0 to 1.0
    narrative_flow_score: float  # 0.0 to 1.0

    # Detailed scores
    temporal_consistency: float = 0.0
    character_consistency: float = 0.0
    plot_continuity: float = 0.0

    # Issues
    issues: List[TransitionIssue] = field(default_factory=list)

    # Suggestions
    suggestions: List[str] = field(default_factory=list)


@dataclass
class ChapterTransition:
    """Transition between two consecutive chapters"""
    from_chapter: int
    to_chapter: int
    from_content: str
    to_content: str

    # Analysis
    metrics: TransitionMetrics = field(default_factory=lambda: TransitionMetrics(
        overall_quality=TransitionQuality.FAIR,
        continuity_score=0.5,
        coherence_score=0.5,
        narrative_flow_score=0.5
    ))

    # Connection strength
    connection_strength: float = 0.0  # 0.0 to 1.0

    # Bridge elements (hooks, callbacks, etc.)
    bridge_elements: List[str] = field(default_factory=list)


class ChapterTransitionAnalyzer:
    """
    Analyzer for chapter transitions and continuity

    Features:
    - Automatic detection of continuity issues
    - Character state tracking across chapters
    - Plot thread verification
    - Temporal consistency checking
    - Narrative flow analysis
    """

    def __init__(self, db: AsyncSession):
        """
        Initialize ChapterTransitionAnalyzer

        Args:
            db: Database session
        """
        self.db = db

        # Transition patterns
        self.transition_patterns = {
            "continuation_markers": [
                "接着", "随后", "然后", "之后",
                "与此同时", "与此同时", "就在这时",
                "次日", "几天后", "数日后"
            ],
            "temporal_markers": [
                "次日", "当天", "当晚", "次日清晨",
                "三天后", "一周后", "数日后",
                "片刻之后", "片刻后", "须臾"
            ],
            "location_markers": [
                "来到", "到达", "返回", "离开",
                "前往", "赶往", "进入", "走出"
            ],
            "action_markers": [
                "突然", "猛然", "刹那间", "忽然",
                "正在", "开始", "继续", "停止"
            ]
        }

    async def analyze_transition(
        self,
        novel_id: int,
        from_chapter: int,
        to_chapter: int
    ) -> ChapterTransition:
        """
        Analyze transition between two consecutive chapters

        Args:
            novel_id: The novel ID
            from_chapter: Source chapter number
            to_chapter: Target chapter number

        Returns:
            ChapterTransition with analysis results
        """
        from app.models.chapter import Chapter

        # Get chapters
        result = await self.db.execute(
            select(Chapter)
            .where(Chapter.novel_id == novel_id)
            .where(Chapter.chapter_number.in_([from_chapter, to_chapter]))
        )
        chapters = result.scalars().all()

        if len(chapters) != 2:
            raise ValueError(f"Could not find both chapters {from_chapter} and {to_chapter}")

        chapter_dict = {c.chapter_number: c for c in chapters}
        from_content = chapter_dict[from_chapter].content or ""
        to_content = chapter_dict[to_chapter].content or ""

        transition = ChapterTransition(
            from_chapter=from_chapter,
            to_chapter=to_chapter,
            from_content=from_content,
            to_content=to_content
        )

        # Analyze different aspects
        continuity = self._check_continuity(from_content, to_content)
        transition.metrics.continuity_score = continuity

        coherence = self._check_coherence(from_content, to_content)
        transition.metrics.coherence_score = coherence

        narrative_flow = self._check_narrative_flow(from_content, to_content)
        transition.metrics.narrative_flow_score = narrative_flow

        # Check for specific issues
        issues = self._detect_transition_issues(from_content, to_content, from_chapter, to_chapter)
        transition.metrics.issues = issues

        # Check temporal consistency
        temporal = self._check_temporal_consistency(from_content, to_content)
        transition.metrics.temporal_consistency = temporal

        # Check character consistency
        character_cons = self._check_character_continuity(from_content, to_content)
        transition.metrics.character_consistency = character_cons

        # Calculate connection strength
        transition.connection_strength = self._calculate_connection_strength(
            from_content, to_content
        )

        # Identify bridge elements
        transition.bridge_elements = self._identify_bridge_elements(
            from_content, to_content
        )

        # Generate suggestions
        transition.metrics.suggestions = self._generate_suggestions(
            transition.metrics, from_chapter, to_chapter
        )

        # Determine overall quality
        transition.metrics.overall_quality = self._determine_overall_quality(transition.metrics)

        return transition

    def _check_continuity(self, from_content: str, to_content: str) -> float:
        """
        Check continuity between chapters

        Args:
            from_content: Previous chapter content
            to_content: Current chapter content

        Returns:
            Continuity score (0.0 to 1.0)
        """
        score = 0.5  # Base score

        # Check for continuation markers
        continuation_count = sum(
            1 for marker in self.transition_patterns["continuation_markers"]
            if marker in to_content
        )

        if continuation_count >= 3:
            score += 0.3
        elif continuation_count >= 1:
            score += 0.1

        # Check for abrupt start (no context)
        first_100_chars = to_content[:100]
        if len(first_100_chars.strip()) < 10:
            score -= 0.3  # Very short start

        # Check for context bridge
        if any(marker in to_content[:200] for marker in ["上文", "之前", "此前", "接着"]):
            score += 0.2

        return max(0.0, min(score, 1.0))

    def _check_coherence(self, from_content: str, to_content: str) -> float:
        """
        Check coherence between chapters

        Args:
            from_content: Previous chapter content
            to_content: Current chapter content

        Returns:
            Coherence score (0.0 to 1.0)
        """
        score = 0.5  # Base score

        # Extract keywords from end of previous chapter
        from_end = from_content[-200:] if len(from_content) > 200 else from_content
        from_keywords = set(self._extract_keywords(from_end))

        # Extract keywords from start of current chapter
        to_start = to_content[:200] if len(to_content) > 200 else to_content
        to_keywords = set(self._extract_keywords(to_start))

        # Check keyword overlap
        if from_keywords and to_keywords:
            overlap = len(from_keywords & to_keywords)
            union = len(from_keywords | to_keywords)
            jaccard = overlap / union if union > 0 else 0

            score += jaccard * 0.3

        # Check for logical connection
        connection_markers = ["因此", "所以", "于是", "接着", "随后"]
        connection_count = sum(1 for marker in connection_markers if marker in to_content[:100])
        if connection_count > 0:
            score += min(connection_count * 0.1, 0.2)

        return max(0.0, min(score, 1.0))

    def _check_narrative_flow(self, from_content: str, to_content: str) -> float:
        """
        Check narrative flow between chapters

        Args:
            from_content: Previous chapter content
            to_content: Current chapter content

        Returns:
            Flow score (0.0 to 1.0)
        """
        score = 0.5  # Base score

        # Check sentence structure transition
        from_sentences = from_content.split('。')
        to_sentences = to_content.split('。')

        if from_sentences and to_sentences:
            # Get last sentence of previous chapter
            from_last = from_sentences[-1].strip()

            # Get first sentence of current chapter
            to_first = to_sentences[0].strip()

            # Check for smooth transition
            if len(from_last) > 0 and len(to_first) > 0:
                # Check if they flow naturally
                if from_last[-1] in ['。', '！', '？'] and to_first[0] not in ['"', '"']:
                    score += 0.2  # Good punctuation flow

        # Check for pacing consistency
        from_avg_len = sum(len(s) for s in from_sentences) / len(from_sentences) if from_sentences else 0
        to_avg_len = sum(len(s) for s in to_sentences) / len(to_sentences) if to_sentences else 0

        if from_avg_len > 0 and to_avg_len > 0:
            length_ratio = min(from_avg_len, to_avg_len) / max(from_avg_len, to_avg_len)
            score += length_ratio * 0.3

        return max(0.0, min(score, 1.0))

    async def _detect_transition_issues(
        self,
        from_content: str,
        to_content: str,
        from_chapter: int,
        to_chapter: int
    ) -> List[TransitionIssue]:
        """
        Detect issues in transition

        Args:
            from_content: Previous chapter content
            to_content: Current chapter content
            from_chapter: Previous chapter number
            to_chapter: Current chapter number

        Returns:
            List of TransitionIssue objects
        """
        issues = []

        # Check for abrupt transition
        first_100 = to_content[:100]
        if len(first_100.strip()) < 20:
            issues.append(TransitionIssue(
                issue_id=f"abrupt_{from_chapter}_to_{to_chapter}",
                issue_type=TransitionIssueType.ABRUPT_TRANSITION,
                severity="warning",
                description=f"第{to_chapter}章开头过短，过渡突兀",
                location="beginning",
                suggestion="建议在章节开头增加过渡性内容，承接前文"
            ))

        # Check for temporal inconsistencies
        from_times = self._extract_temporal_markers(from_content)
        to_times = self._extract_temporal_markers(to_content)

        if from_times and to_times:
            # Check if time flows logically
            if not self._is_temporal_sequence_logical(from_times, to_times):
                issues.append(TransitionIssue(
                    issue_id=f"temporal_{from_chapter}_to_{to_chapter}",
                    issue_type=TransitionIssueType.TEMPORAL_INCONSISTENCY,
                    severity="critical",
                    description=f"第{from_chapter}章到第{to_chapter}章的时间顺序可能存在逻辑问题",
                    location="middle",
                    suggestion="检查时间线是否合理，确保时间顺序符合逻辑"
                ))

        # Check for context gaps
        if not any(marker in to_content[:300] for marker in ["上文", "之前", "此前"]):
            # Check if there's a lack of context
            context_indicators = ["主角", "他", "她", "角色名"]
            has_context = any(indicator in to_content[:100] for indicator in context_indicators)

            if not has_context:
                issues.append(TransitionIssue(
                    issue_id=f"context_{from_chapter}_to_{to_chapter}",
                    issue_type=TransitionIssueType.MISSING_CONTEXT,
                    severity="info",
                    description=f"第{to_chapter}章开头缺少与上文的衔接",
                    location="beginning",
                    suggestion="建议增加承上启下的过渡句"
                ))

        return issues

    def _check_temporal_consistency(self, from_content: str, to_content: str) -> float:
        """
        Check temporal consistency between chapters

        Args:
            from_content: Previous chapter content
            to_content: Current chapter content

        Returns:
            Temporal consistency score (0.0 to 1.0)
        """
        from_times = self._extract_temporal_markers(from_content)
        to_times = self._extract_temporal_markers(to_content)

        if not from_times or not to_times:
            return 1.0  # Can't assess, assume good

        # Check if sequence is logical
        is_logical = self._is_temporal_sequence_logical(from_times, to_times)

        return 1.0 if is_logical else 0.3

    def _check_character_continuity(self, from_content: str, to_content: str) -> float:
        """
        Check character continuity between chapters

        Args:
            from_content: Previous chapter content
            to_content: Current chapter content

        Returns:
            Character continuity score (0.0 to 1.0)
        """
        # Extract character mentions from both chapters
        from_chars = self._extract_character_mentions(from_content)
        to_chars = self._extract_character_mentions(to_content)

        if not from_chars or not to_chars:
            return 1.0  # Can't assess

        # Check for character overlap
        common_chars = from_chars & to_chars

        if common_chars:
            # High overlap is good
            overlap_ratio = len(common_chars) / max(len(from_chars), len(to_chars))
            return min(overlap_ratio + 0.5, 1.0)

        # No common characters - might be intentional scene change
        return 0.7

    def _calculate_connection_strength(
        self,
        from_content: str,
        to_content: str
    ) -> float:
        """
        Calculate strength of connection between chapters

        Args:
            from_content: Previous chapter content
            to_content: Current chapter content

        Returns:
            Connection strength (0.0 to 1.0)
        """
        strength = 0.0

        # Check for explicit connection markers
        connection_markers = [
            "接着", "随后", "然后", "之后",
            "次日", "同时", "与此同时",
            "回到", "重返", "再次"
        ]

        marker_count = sum(1 for marker in connection_markers if marker in to_content[:200])
        strength += min(marker_count * 0.2, 0.6)

        # Check for content references
        from_keywords = self._extract_keywords(from_content[-300:])
        to_keywords = self._extract_keywords(to_content[:300])

        if from_keywords and to_keywords:
            overlap = len(set(from_keywords) & set(to_keywords))
            strength += min(overlap * 0.05, 0.4)

        return min(strength, 1.0)

    def _identify_bridge_elements(
        self,
        from_content: str,
        to_content: str
    ) -> List[str]:
        """
        Identify elements that bridge the two chapters

        Args:
            from_content: Previous chapter content
            to_content: Current chapter content

        Returns:
            List of bridge element descriptions
        """
        bridges = []

        # Check for temporal bridges
        from_times = self._extract_temporal_markers(from_content[-100:])
        to_times = self._extract_temporal_markers(to_content[:100])

        if from_times and to_times:
            bridges.append(f"时间延续: {', '.join(from_times)} → {', '.join(to_times)}")

        # Check for location bridges
        from_locations = self._extract_location_mentions(from_content[-100:])
        to_locations = self._extract_location_mentions(to_content[:100])

        if from_locations and to_locations and from_locations & to_locations:
            bridges.append(f"地点延续: {', '.join(from_locations & to_locations)}")

        # Check for character bridges
        from_chars = self._extract_character_mentions(from_content[-100:])
        to_chars = self._extract_character_mentions(to_content[:100])

        common = from_chars & to_chars
        if common:
            bridges.append(f"角色延续: {', '.join(common)}")

        return bridges

    async def _generate_suggestions(
        self,
        metrics: TransitionMetrics,
        from_chapter: int,
        to_chapter: int
    ) -> List[str]:
        """
        Generate suggestions for improving transition

        Args:
            metrics: Transition metrics
            from_chapter: Previous chapter number
            to_chapter: Current chapter number

        Returns:
            List of suggestions
        """
        suggestions = []

        if metrics.continuity_score < 0.6:
            suggestions.append(
                f"建议在第{to_chapter}章开头增加过渡句，明确时间、地点或人物的延续性"
            )

        if metrics.coherence_score < 0.6:
            suggestions.append(
                f"建议在第{to_chapter}章开头提及第{from_chapter}章的关键内容，增强连贯性"
            )

        if metrics.narrative_flow_score < 0.6:
            suggestions.append(
                f"建议调整第{to_chapter}章开头的句子结构，使其与第{from_chapter}章结尾更自然地衔接"
            )

        if metrics.temporal_consistency < 0.6:
            suggestions.append(
                "检查并修正时间线逻辑，确保章节间的时间顺序合理"
            )

        if metrics.character_consistency < 0.6:
            suggestions.append(
                "确保主要角色在章节间的状态和位置保持一致"
            )

        return suggestions

    def _determine_overall_quality(self, metrics: TransitionMetrics) -> TransitionQuality:
        """
        Determine overall transition quality

        Args:
            metrics: Transition metrics

        Returns:
            Overall quality rating
        """
        avg_score = (
            metrics.continuity_score +
            metrics.coherence_score +
            metrics.narrative_flow_score +
            metrics.temporal_consistency +
            metrics.character_consistency
        ) / 5

        # Count critical issues
        critical_count = sum(1 for i in metrics.issues if i.severity == "critical")

        if critical_count > 0 or avg_score < 0.3:
            return TransitionQuality.CRITICAL
        elif avg_score < 0.5:
            return TransitionQuality.POOR
        elif avg_score < 0.7:
            return TransitionQuality.FAIR
        elif avg_score < 0.85:
            return TransitionQuality.GOOD
        else:
            return TransitionQuality.EXCELLENT

    def _extract_keywords(self, text: str) -> List[str]:
        """Extract keywords from text"""
        # Simple keyword extraction: meaningful words
        # This is a simplified version - in production use NLP
        words = text.split()
        keywords = []

        # Filter out common stop words
        stop_words = {"的", "了", "是", "在", "和", "与", "或", "但", "而", "等"}

        for word in words:
            if len(word) >= 2 and word not in stop_words:
                keywords.append(word)

        return keywords

    def _extract_temporal_markers(self, text: str) -> List[str]:
        """Extract temporal markers from text"""
        markers = []
        for pattern in self.transition_patterns["temporal_markers"]:
            if pattern in text:
                markers.append(pattern)
        return markers

    def _extract_location_mentions(self, text: str) -> List[str]:
        """Extract location mentions from text"""
        locations = []
        # Simple pattern: look for location indicators
        for pattern in self.transition_patterns["location_markers"]:
            if pattern in text:
                # Extract location after the marker
                idx = text.find(pattern)
                if idx != -1:
                    remaining = text[idx + len(pattern):idx + len(pattern) + 10]
                    location_match = re.search(r'[\u4e00-\u9fa5]{2,6}', remaining)
                    if location_match:
                        locations.append(location_match.group())
        return locations

    def _extract_character_mentions(self, text: str) -> set:
        """Extract character names from text"""
        # Simplified: look for common name patterns
        # In production, use NER or character database
        characters = set()

        # Look for patterns like "张三", "李四" etc.
        name_pattern = r'[\u4e00-\u9fa5]{2,4}'
        potential_names = re.findall(name_pattern, text)

        # Filter common non-name words
        non_names = {"这个", "那个", "什么", "怎么", "为什么", "因为", "所以"}

        for name in potential_names:
            if name not in non_names and text.count(name) >= 2:  # Mentioned at least twice
                characters.add(name)

        return characters

    def _is_temporal_sequence_logical(
        self,
        from_times: List[str],
        to_times: List[str]
    ) -> bool:
        """
        Check if temporal sequence is logical

        Args:
            from_times: Temporal markers in previous chapter
            to_times: Temporal markers in current chapter

        Returns:
            True if sequence is logical
        """
        # Simplified logic: check if time moves forward
        # In production, use more sophisticated temporal reasoning

        # Define temporal order
        time_order = {
            "片刻": 0, "片刻后": 1, "片刻之后": 2,
            "须臾": 3, "须臾间": 4,
            "当天": 10, "当日": 11, "当晚": 12,
            "次日": 20, "第二天": 21, "翌日": 22,
            "三天后": 30, "数日后": 40, "一周后": 50,
            "数日后": 40
        }

        from_max = max([time_order.get(t, 15) for t in from_times])
        to_min = min([time_order.get(t, 25) for t in to_times])

        return from_max <= to_min or to_min - from_max < 10  # Allow some flexibility

    async def analyze_all_transitions(
        self,
        novel_id: int,
        start_chapter: int = 1,
        end_chapter: Optional[int] = None
    ) -> List[ChapterTransition]:
        """
        Analyze all transitions in a range of chapters

        Args:
            novel_id: The novel ID
            start_chapter: First chapter to analyze
            end_chapter: Last chapter to analyze (None = all chapters)

        Returns:
            List of ChapterTransition objects
        """
        from app.models.chapter import Chapter

        # Get chapter range
        query = select(Chapter).where(Chapter.novel_id == novel_id)

        if end_chapter:
            query = query.where(Chapter.chapter_number.between(start_chapter, end_chapter))
        else:
            query = query.where(Chapter.chapter_number >= start_chapter)

        query = query.order_by(Chapter.chapter_number)

        result = await self.db.execute(query)
        chapters = result.scalars().all()

        transitions = []

        # Analyze each consecutive pair
        for i in range(len(chapters) - 1):
            from_ch = chapters[i]
            to_ch = chapters[i + 1]

            transition = await self.analyze_transition(
                novel_id=novel_id,
                from_chapter=from_ch.chapter_number,
                to_chapter=to_ch.chapter_number
            )

            transitions.append(transition)

        return transitions

    async def get_transition_summary(
        self,
        transitions: List[ChapterTransition]
    ) -> Dict[str, Any]:
        """
        Get summary of transition analysis

        Args:
            transitions: List of transitions to summarize

        Returns:
            Summary dictionary
        """
        if not transitions:
            return {
                "total_transitions": 0,
                "average_quality": "N/A",
                "issue_count": 0
            }

        # Count quality levels
        quality_counts = Counter(t.metrics.overall_quality for t in transitions)

        # Count issues
        all_issues = []
        for t in transitions:
            all_issues.extend(t.metrics.issues)

        issue_type_counts = Counter(i.issue_type for i in all_issues)
        severity_counts = Counter(i.severity for i in all_issues)

        # Calculate average scores
        avg_continuity = sum(t.metrics.continuity_score for t in transitions) / len(transitions)
        avg_coherence = sum(t.metrics.coherence_score for t in transitions) / len(transitions)
        avg_flow = sum(t.metrics.narrative_flow_score for t in transitions) / len(transitions)

        return {
            "total_transitions": len(transitions),
            "quality_distribution": {
                q.value: count for q, count in quality_counts.items()
            },
            "average_scores": {
                "continuity": round(avg_continuity, 2),
                "coherence": round(avg_coherence, 2),
                "narrative_flow": round(avg_flow, 2)
            },
            "issues": {
                "total": len(all_issues),
                "by_type": {it.value: count for it, count in issue_type_counts.items()},
                "by_severity": dict(severity_counts)
            },
            "needs_attention": [
                {
                    "transition": f"{t.from_chapter}→{t.to_chapter}",
                    "quality": t.metrics.overall_quality.value,
                    "critical_issues": len([i for i in t.metrics.issues if i.severity == "critical"])
                }
                for t in transitions
                if t.metrics.overall_quality in [TransitionQuality.POOR, TransitionQuality.CRITICAL]
            ]
        }
