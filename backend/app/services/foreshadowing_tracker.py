"""
Foreshadowing Tracking and Resolution System

This module identifies, tracks, and analyzes foreshadowing elements in novels
to help authors maintain narrative consistency and deliver satisfying payoffs.

Key features:
- Foreshadowing extraction and identification
- Categorization by type (item, identity, relationship, ability, time)
- Status tracking (pending, partially resolved, resolved)
- Resolution detection and quality assessment
- Abandoned foreshadowing alerts
- Resolution timing recommendations
- Foreshadowing quality scoring

Round 209: 伏笔追踪与回应系统
"""

from typing import Dict, List, Optional, Tuple, Any, Set
from dataclasses import dataclass, field
from datetime import datetime
from collections import defaultdict
from enum import Enum
import re
import logging

logger = logging.getLogger(__name__)


class ForeshadowingType(str, Enum):
    """Types of foreshadowing"""
    ITEM = "item"  # 神秘物品
    IDENTITY = "identity"  # 身世之谜
    RELATIONSHIP = "relationship"  # 隐藏关系
    ABILITY = "ability"  # 隐藏能力
    TIME = "time"  # 时间伏笔
    LOCATION = "location"  # 地点秘密
    ORGANIZATION = "organization"  # 组织背景
    PROPHECY = "prophecy"  # 预言/谶语
    MOTIVE = "motive"  # 动机隐藏
    OTHER = "other"


class ForeshadowingStatus(str, Enum):
    """Status of foreshadowing"""
    PENDING = "pending"  # 未回应
    PARTIALLY_RESOLVED = "partially_resolved"  # 部分回应
    RESOLVED = "resolved"  # 已回应
    ABANDONED = "abandoned"  # 已放弃


class ResolutionQuality(str, Enum):
    """Quality of foreshadowing resolution"""
    EXCELLENT = "excellent"  # 完美回应，出人意料但合情合理
    GOOD = "good"  # 良好回应，符合预期
    SATISFACTORY = "satisfactory"  # 基本回应
    WEAK = "weak"  # 回应不足
    NONE = "none"  # 未回应


@dataclass
class Foreshadowing:
    """A foreshadowing element"""
    foreshadowing_id: str
    novel_id: str
    chapter_introduced: int
    content: str

    foreshadowing_type: ForeshadowingType
    keywords: List[str]
    confidence: float  # 0-1, how confident we are this is foreshadowing

    importance: float  # 0-1, how important this foreshadowing is
    status: ForeshadowingStatus = ForeshadowingStatus.PENDING

    # Resolution tracking
    chapter_resolved: Optional[int] = None
    resolution_quality: Optional[ResolutionQuality] = None
    resolution_content: Optional[str] = None

    # Distance (chapters between introduction and resolution)
    chapter_distance: Optional[int] = None

    # Related foreshadowings
    related_foreshadowings: List[str] = field(default_factory=list)

    # Metadata
    created_at: datetime = field(default_factory=datetime.now)
    resolved_at: Optional[datetime] = None


@dataclass
class ResolutionMatch:
    """A potential resolution match for foreshadowing"""
    foreshadowing_id: str
    resolution_chapter: int
    resolution_content: str

    match_confidence: float  # 0-1
    match_reason: str  # Why we think this resolves it

    quality_score: float  # 0-1
    is_complete: bool


@dataclass
class ForeshadowingAlert:
    """Alert about foreshadowing issues"""
    alert_id: str
    alert_type: str  # "unresolved", "low_quality", "abandoned", "timing"

    foreshadowing_id: str
    foreshadowing_content: str
    chapter_introduced: int

    severity: str  # "info", "warning", "critical"

    message: str
    recommendation: str

    # If timing issue
    suggested_resolution_chapter: Optional[int] = None


@dataclass
class ForeshadowingMetrics:
    """Overall foreshadowing metrics for a novel"""
    total_foreshadowings: int
    resolved_count: int
    pending_count: int
    abandoned_count: int

    resolution_rate: float  # Percentage resolved
    avg_resolution_distance: float  # Avg chapters to resolution

    by_type: Dict[ForeshadowingType, int]
    by_quality: Dict[ResolutionQuality, int]

    # Quality metrics
    overall_quality_score: float  # 0-100
    pacing_score: float  # 0-100, how well-paced resolutions are


class ForeshadowingExtractor:
    """Extract foreshadowing elements from content"""

    def __init__(self):
        """Initialize the extractor"""
        # Foreshadowing indicators
        self.mystery_keywords = [
            '神秘', '未知', '奇怪', '诡异', '不寻常', '异常',
            '隐藏', '秘密', '谜团', '疑惑', '不解', '困惑'
        ]

        self.future_keywords = [
            '将来', '未来', '日后', '后来', '不久', '终有一天',
            '到时候', '那时', '此后'
        ]

        self.unresolved_keywords = [
            '似乎', '好像', '仿佛', '可能', '也许', '大概',
            '隐约', '若隐若现', '不明', '未解', '待查'
        ]

        # Suspense patterns
        self.suspense_patterns = [
            r'但[^。]{2,20}不知道[^。]{2,30}',
            r'但[^。]{2,50}不知道',
            r'然而[^。]{2,50}',
            r'却[^。]{2,50}',
            r'[^。]{2,20}并没有[^。]{2,30}',
            r'[^。]{2,20}暗中[^。]{2,30}',
            r'但[^。]{2,100}都是',
        ]

        # Item patterns
        self.item_patterns = [
            r'([^。]{2,10})(?:口袋|身上|怀里|背包)里(?:有|装着|藏|发现)([^。]{2,20})',
            r'([^。]{2,10})发现(?!了)([^。]{2,20})(?:奇怪|神秘|未知|的)',
            r'([^。]{2,20})引起了(?!的)([^。]{2,10})注意',
            r'([^。]{2,10})有(?:一枚|一个|一个)([^。]{2,20})',
        ]

        # Identity patterns
        self.identity_patterns = [
            r'([^。]{2,10})的(?:身世|出身|来历)(?:不明|神秘|未知|成谜)',
            r'([^。]{2,10})并不(?:知道|了解)([^。]{2,10})的真实(?:身份|背景)',
            r'([^。]{2,10})竟然(?!是)([^。]{2,10})',
        ]

    def extract_foreshadowings(
        self,
        content: str,
        chapter_num: int,
        novel_id: str
    ) -> List[Foreshadowing]:
        """Extract foreshadowings from content"""
        foreshadowings = []

        # Extract by type
        item_foreshadowings = self._extract_item_foreshadowings(
            content, chapter_num, novel_id
        )
        foreshadowings.extend(item_foreshadowings)

        identity_foreshadowings = self._extract_identity_foreshadowings(
            content, chapter_num, novel_id
        )
        foreshadowings.extend(identity_foreshadowings)

        suspense_foreshadowings = self._extract_suspense_foreshadowings(
            content, chapter_num, novel_id
        )
        foreshadowings.extend(suspense_foreshadowings)

        mystery_foreshadowings = self._extract_mystery_foreshadowings(
            content, chapter_num, novel_id
        )
        foreshadowings.extend(mystery_foreshadowings)

        return foreshadowings

    def _extract_item_foreshadowings(
        self,
        content: str,
        chapter_num: int,
        novel_id: str
    ) -> List[Foreshadowing]:
        """Extract item-related foreshadowings"""
        foreshadowings = []

        for pattern in self.item_patterns:
            matches = re.finditer(pattern, content)

            for match in matches:
                extracted_text = match.group(0)

                # Create foreshadowing
                foreshadowing_id = f"{novel_id}_ch{chapter_num}_item_{len(foreshadowings)}"

                foreshadowing = Foreshadowing(
                    foreshadowing_id=foreshadowing_id,
                    novel_id=novel_id,
                    chapter_introduced=chapter_num,
                    content=extracted_text,
                    foreshadowing_type=ForeshadowingType.ITEM,
                    keywords=self._extract_keywords(extracted_text),
                    confidence=self._calculate_confidence(extracted_text),
                    importance=self._calculate_importance(extracted_text)
                )

                foreshadowings.append(foreshadowing)

        return foreshadowings

    def _extract_identity_foreshadowings(
        self,
        content: str,
        chapter_num: int,
        novel_id: str
    ) -> List[Foreshadowing]:
        """Extract identity-related foreshadowings"""
        foreshadowings = []

        for pattern in self.identity_patterns:
            matches = re.finditer(pattern, content)

            for match in matches:
                extracted_text = match.group(0)

                foreshadowing_id = f"{novel_id}_ch{chapter_num}_identity_{len(foreshadowings)}"

                foreshadowing = Foreshadowing(
                    foreshadowing_id=foreshadowing_id,
                    novel_id=novel_id,
                    chapter_introduced=chapter_num,
                    content=extracted_text,
                    foreshadowing_type=ForeshadowingType.IDENTITY,
                    keywords=self._extract_keywords(extracted_text),
                    confidence=self._calculate_confidence(extracted_text),
                    importance=self._calculate_importance(extracted_text)
                )

                foreshadowings.append(foreshadowing)

        return foreshadowings

    def _extract_suspense_foreshadowings(
        self,
        content: str,
        chapter_num: int,
        novel_id: str
    ) -> List[Foreshadowing]:
        """Extract suspense-based foreshadowings"""
        foreshadowings = []

        for pattern in self.suspense_patterns:
            matches = re.finditer(pattern, content)

            for match in matches:
                extracted_text = match.group(0)

                if len(extracted_text) < 10:
                    continue

                foreshadowing_id = f"{novel_id}_ch{chapter_num}_suspense_{len(foreshadowings)}"

                foreshadowing = Foreshadowing(
                    foreshadowing_id=foreshadowing_id,
                    novel_id=novel_id,
                    chapter_introduced=chapter_num,
                    content=extracted_text,
                    foreshadowing_type=ForeshadowingType.OTHER,
                    keywords=self._extract_keywords(extracted_text),
                    confidence=self._calculate_confidence(extracted_text),
                    importance=self._calculate_importance(extracted_text)
                )

                foreshadowings.append(foreshadowing)

        return foreshadowings

    def _extract_mystery_foreshadowings(
        self,
        content: str,
        chapter_num: int,
        novel_id: str
    ) -> List[Foreshadowing]:
        """Extract mystery-related foreshadowings"""
        foreshadowings = []

        # Split into sentences
        sentences = re.split(r'[。！？]', content)

        for sentence in sentences:
            sentence = sentence.strip()

            if len(sentence) < 10:
                continue

            # Check for mystery keywords
            has_mystery = any(kw in sentence for kw in self.mystery_keywords)
            has_future = any(kw in sentence for kw in self.future_keywords)
            has_unresolved = any(kw in sentence for kw in self.unresolved_keywords)

            if has_mystery or has_future or has_unresolved:
                foreshadowing_id = f"{novel_id}_ch{chapter_num}_mystery_{len(foreshadowings)}"

                # Determine type
                if '身世' in sentence or '身份' in sentence:
                    f_type = ForeshadowingType.IDENTITY
                elif '能力' in sentence or '力量' in sentence:
                    f_type = ForeshadowingType.ABILITY
                elif '时间' in sentence or '将来' in sentence:
                    f_type = ForeshadowingType.TIME
                else:
                    f_type = ForeshadowingType.OTHER

                foreshadowing = Foreshadowing(
                    foreshadowing_id=foreshadowing_id,
                    novel_id=novel_id,
                    chapter_introduced=chapter_num,
                    content=sentence,
                    foreshadowing_type=f_type,
                    keywords=self._extract_keywords(sentence),
                    confidence=self._calculate_confidence(sentence),
                    importance=self._calculate_importance(sentence)
                )

                foreshadowings.append(foreshadowing)

        return foreshadowings

    def _extract_keywords(self, content: str) -> List[str]:
        """Extract keywords from foreshadowing content"""
        keywords = []

        # Extract important nouns/phrases
        for kw in self.mystery_keywords + self.future_keywords + self.unresolved_keywords:
            if kw in content:
                keywords.append(kw)

        return keywords

    def _calculate_confidence(self, content: str) -> float:
        """Calculate confidence score that this is actually foreshadowing"""
        confidence = 0.5  # Base confidence

        # Boost for multiple indicators
        indicator_count = 0

        for kw in self.mystery_keywords:
            if kw in content:
                indicator_count += 1
                confidence += 0.1

        for kw in self.future_keywords:
            if kw in content:
                indicator_count += 1
                confidence += 0.1

        for kw in self.unresolved_keywords:
            if kw in content:
                indicator_count += 1
                confidence += 0.05

        # Check for suspense patterns
        for pattern in self.suspense_patterns:
            if re.search(pattern, content):
                indicator_count += 1
                confidence += 0.15

        # More indicators = higher confidence
        confidence = min(1.0, confidence)

        # Penalize if too short
        if len(content) < 15:
            confidence *= 0.7

        return confidence

    def _calculate_importance(self, content: str) -> float:
        """Calculate importance of foreshadowing"""
        importance = 0.5  # Base importance

        # Boost for certain keywords
        high_importance_keywords = ['身世', '秘密', '真相', '真实', '幕后']
        for kw in high_importance_keywords:
            if kw in content:
                importance += 0.15

        # Boost for identity mysteries
        if any(kw in content for kw in ['身份', '来历', '出身']):
            importance += 0.2

        # Boost for prophecies
        if any(kw in content for kw in ['预言', '谶语', '预示']):
            importance += 0.15

        return min(1.0, importance)


class ForeshadowingClassifier:
    """Classify foreshadowing by type and importance"""

    def classify_foreshadowing(self, foreshadowing: Foreshadowing) -> Foreshadowing:
        """Classify or re-classify a foreshadowing"""
        # Re-determine type based on content
        foreshadowing.foreshadowing_type = self._determine_type(foreshadowing.content)

        # Update keywords
        foreshadowing.keywords = self._extract_better_keywords(foreshadowing.content)

        return foreshadowing

    def _determine_type(self, content: str) -> ForeshadowingType:
        """Determine foreshadowing type from content"""
        # Priority-based classification

        # Identity
        if any(kw in content for kw in ['身世', '身份', '来历', '出身', '真实']):
            return ForeshadowingType.IDENTITY

        # Ability
        if any(kw in content for kw in ['能力', '力量', '天赋', '技能', '潜力']):
            return ForeshadowingType.ABILITY

        # Item
        if any(kw in content for kw in ['物品', '东西', '宝物', '神器', '武器']):
            return ForeshadowingType.ITEM

        # Relationship
        if any(kw in content for kw in ['关系', '认识', '熟人', '旧识']):
            return ForeshadowingType.RELATIONSHIP

        # Organization
        if any(kw in content for kw in ['组织', '门派', '家族', '势力', '阵营']):
            return ForeshadowingType.ORGANIZATION

        # Prophecy
        if any(kw in content for kw in ['预言', '谶语', '预示', '预言']):
            return ForeshadowingType.PROPHECY

        # Motive
        if any(kw in content for kw in ['目的', '动机', '意图', '阴谋']):
            return ForeshadowingType.MOTIVE

        # Location
        if any(kw in content for kw in ['地方', '地点', '位置', '场所']):
            return ForeshadowingType.LOCATION

        # Time
        if any(kw in content for kw in ['将来', '未来', '日后', '后来']):
            return ForeshadowingType.TIME

        return ForeshadowingType.OTHER

    def _extract_better_keywords(self, content: str) -> List[str]:
        """Extract better keywords"""
        keywords = []

        # Important nouns
        important_words = [
            '秘密', '神秘', '未知', '真相', '真实', '身世', '身份',
            '来历', '出身', '目的', '动机', '阴谋', '背后', '暗中',
            '将来', '未来', '日后', '预言', '谶语'
        ]

        for word in important_words:
            if word in content:
                keywords.append(word)

        return keywords


class ForeshadowingTracker:
    """Track foreshadowing status across chapters"""

    def __init__(self):
        """Initialize the tracker"""
        self.foreshadowings: Dict[str, Foreshadowing] = {}
        self.novel_foreshadowings: Dict[str, List[str]] = defaultdict(list)

    def add_foreshadowing(self, foreshadowing: Foreshadowing) -> None:
        """Add foreshadowing to tracking"""
        self.foreshadowings[foreshadowing.foreshadowing_id] = foreshadowing
        self.novel_foreshadowings[foreshadowing.novel_id].append(
            foreshadowing.foreshadowing_id
        )

    def get_foreshadowing(self, foreshadowing_id: str) -> Optional[Foreshadowing]:
        """Get foreshadowing by ID"""
        return self.foreshadowings.get(foreshadowing_id)

    def get_novel_foreshadowings(self, novel_id: str) -> List[Foreshadowing]:
        """Get all foreshadowings for a novel"""
        ids = self.novel_foreshadowings.get(novel_id, [])
        return [self.foreshadowings[fid] for fid in ids if fid in self.foreshadowings]

    def get_pending_foreshadowings(self, novel_id: str) -> List[Foreshadowing]:
        """Get unresolved foreshadowings"""
        foreshadowings = self.get_novel_foreshadowings(novel_id)
        return [f for f in foreshadowings if f.status == ForeshadowingStatus.PENDING]

    def update_status(
        self,
        foreshadowing_id: str,
        status: ForeshadowingStatus,
        chapter_resolved: Optional[int] = None,
        resolution_quality: Optional[ResolutionQuality] = None
    ) -> bool:
        """Update foreshadowing status"""
        foreshadowing = self.foreshadowings.get(foreshadowing_id)
        if not foreshadowing:
            return False

        foreshadowing.status = status

        if chapter_resolved:
            foreshadowing.chapter_resolved = chapter_resolved
            foreshadowing.chapter_distance = chapter_resolved - foreshadowing.chapter_introduced
            foreshadowing.resolved_at = datetime.now()

        if resolution_quality:
            foreshadowing.resolution_quality = resolution_quality

        return True


class ForeshadowingResolver:
    """Detect and analyze foreshadowing resolutions"""

    def __init__(self):
        """Initialize the resolver"""
        # Resolution indicators
        self.resolution_phrases = [
            '原来', '真相', '竟然', '没想到', '终于', '原来如此',
            '揭开', '揭示', '发现', '明白', '意识到', '得知'
        ]

        self.completion_phrases = [
            '终于', '最终', '最后', '结束', '完成', '实现'
        ]

    def find_resolutions(
        self,
        chapter_content: str,
        chapter_num: int,
        foreshadowings: List[Foreshadowing]
    ) -> List[ResolutionMatch]:
        """Find potential resolutions in chapter"""
        resolutions = []

        for foreshadowing in foreshadowings:
            # Skip already resolved
            if foreshadowing.status == ForeshadowingStatus.RESOLVED:
                continue

            # Check for resolution
            match = self._check_resolution(foreshadowing, chapter_content, chapter_num)
            if match:
                resolutions.append(match)

        return resolutions

    def _check_resolution(
        self,
        foreshadowing: Foreshadowing,
        chapter_content: str,
        chapter_num: int
    ) -> Optional[ResolutionMatch]:
        """Check if foreshadowing is resolved in content"""
        # Extract sentences
        sentences = re.split(r'[。！？]', chapter_content)

        for sentence in sentences:
            sentence = sentence.strip()

            if len(sentence) < 10:
                continue

            # Check for resolution indicators
            has_resolution_phrase = any(phrase in sentence for phrase in self.resolution_phrases)

            # Check keyword overlap
            keyword_overlap = sum(1 for kw in foreshadowing.keywords if kw in sentence)

            # Check if mentions similar content
            content_similarity = self._calculate_content_similarity(
                foreshadowing.content, sentence
            )

            # Determine if this is a resolution
            if has_resolution_phrase or keyword_overlap >= 2 or content_similarity > 0.5:
                confidence = self._calculate_resolution_confidence(
                    foreshadowing, sentence, has_resolution_phrase, keyword_overlap
                )

                if confidence > 0.4:
                    quality = self._assess_resolution_quality(
                        foreshadowing, sentence
                    )

                    return ResolutionMatch(
                        foreshadowing_id=foreshadowing.foreshadowing_id,
                        resolution_chapter=chapter_num,
                        resolution_content=sentence,
                        match_confidence=confidence,
                        match_reason=self._generate_match_reason(
                            has_resolution_phrase, keyword_overlap
                        ),
                        quality_score=quality,
                        is_complete=quality > 0.6
                    )

        return None

    def _calculate_content_similarity(self, content1: str, content2: str) -> float:
        """Calculate similarity between two contents"""
        words1 = set(content1)
        words2 = set(content2)

        if not words1 or not words2:
            return 0.0

        intersection = words1 & words2
        union = words1 | words2

        return len(intersection) / len(union) if union else 0.0

    def _calculate_resolution_confidence(
        self,
        foreshadowing: Foreshadowing,
        sentence: str,
        has_phrase: bool,
        keyword_overlap: int
    ) -> float:
        """Calculate confidence that this is a resolution"""
        confidence = 0.0

        # Resolution phrase boost
        if has_phrase:
            confidence += 0.4

        # Keyword overlap boost
        confidence += min(0.4, keyword_overlap * 0.2)

        # Content similarity
        similarity = self._calculate_content_similarity(foreshadowing.content, sentence)
        confidence += similarity * 0.2

        return min(1.0, confidence)

    def _assess_resolution_quality(
        self,
        foreshadowing: Foreshadowing,
        resolution: str
    ) -> float:
        """Assess quality of resolution (0-1)"""
        quality = 0.5

        # Boost for explanation
        if any(phrase in resolution for phrase in ['原来', '真相', '揭示']):
            quality += 0.2

        # Boost for completeness
        if any(phrase in resolution for phrase in ['终于', '最终', '完全']):
            quality += 0.15

        # Boost for emotional closure
        if any(phrase in resolution for phrase in ['明白', '理解', '释然']):
            quality += 0.1

        return min(1.0, quality)

    def _generate_match_reason(self, has_phrase: bool, keyword_overlap: int) -> str:
        """Generate reason for match"""
        reasons = []

        if has_phrase:
            reasons.append("contains resolution phrase")

        if keyword_overlap > 0:
            reasons.append(f"matches {keyword_overlap} keywords")

        return "; ".join(reasons) if reasons else "content similarity"


class ForeshadowingAlertGenerator:
    """Generate alerts for foreshadowing issues"""

    def generate_alerts(
        self,
        foreshadowings: List[Foreshadowing],
        current_chapter: int,
        total_chapters: int
    ) -> List[ForeshadowingAlert]:
        """Generate alerts for foreshadowing issues"""
        alerts = []

        for foreshadowing in foreshadowings:
            # Skip resolved
            if foreshadowing.status == ForeshadowingStatus.RESOLVED:
                continue

            # Check for long-unresolved
            chapters_since_intro = current_chapter - foreshadowing.chapter_introduced

            if chapters_since_intro > 30:
                alert = ForeshadowingAlert(
                    alert_id=f"long_unresolved_{foreshadowing.foreshadowing_id}",
                    alert_type="unresolved",
                    foreshadowing_id=foreshadowing.foreshadowing_id,
                    foreshadowing_content=foreshadowing.content[:50] + "...",
                    chapter_introduced=foreshadowing.chapter_introduced,
                    severity="warning" if foreshadowing.importance > 0.7 else "info",
                    message=f"Foreshadowing introduced {chapters_since_intro} chapters ago remains unresolved",
                    recommendation="Consider resolving this foreshadowing soon, or readers may lose interest",
                    suggested_resolution_chapter=current_chapter + 5
                )
                alerts.append(alert)

            # Check for abandoned (near end of novel)
            if current_chapter >= total_chapters - 5:
                if foreshadowing.status == ForeshadowingStatus.PENDING:
                    alert = ForeshadowingAlert(
                        alert_id=f"abandoned_{foreshadowing.foreshadowing_id}",
                        alert_type="abandoned",
                        foreshadowing_id=foreshadowing.foreshadowing_id,
                        foreshadowing_content=foreshadowing.content[:50] + "...",
                        chapter_introduced=foreshadowing.chapter_introduced,
                        severity="critical" if foreshadowing.importance > 0.7 else "warning",
                        message="Foreshadowing may be abandoned (novel near end)",
                        recommendation="Either resolve this foreshadowing or explicitly acknowledge it won't be resolved"
                    )
                    alerts.append(alert)

        return alerts


class ForeshadowingQualityScorer:
    """Score foreshadowing quality"""

    def score_foreshadowing(
        self,
        foreshadowing: Foreshadowing,
        total_chapters: int
    ) -> float:
        """Score foreshadowing quality (0-100)"""
        score = 50.0  # Base score

        # Importance boost
        score += foreshadowing.importance * 20

        # Confidence boost
        score += foreshadowing.confidence * 10

        # Resolution bonus
        if foreshadowing.status == ForeshadowingStatus.RESOLVED:
            # Good resolution distance (10-30% of novel)
            if foreshadowing.chapter_distance:
                distance_ratio = foreshadowing.chapter_distance / total_chapters
                if 0.1 <= distance_ratio <= 0.3:
                    score += 15
                elif distance_ratio < 0.1:
                    score -= 25  # Too soon - strong penalty
                elif distance_ratio > 0.5:
                    score -= 10  # Too long

            # Quality bonus
            if foreshadowing.resolution_quality:
                if foreshadowing.resolution_quality == ResolutionQuality.EXCELLENT:
                    score += 15
                elif foreshadowing.resolution_quality == ResolutionQuality.GOOD:
                    score += 10
                elif foreshadowing.resolution_quality == ResolutionQuality.SATISFACTORY:
                    score += 5
                elif foreshadowing.resolution_quality == ResolutionQuality.WEAK:
                    score -= 5
        else:
            # Unresolved penalty
            score -= 10

        return max(0.0, min(100.0, score))

    def calculate_novel_metrics(
        self,
        foreshadowings: List[Foreshadowing],
        total_chapters: int
    ) -> ForeshadowingMetrics:
        """Calculate overall metrics for a novel"""
        total = len(foreshadowings)

        if total == 0:
            return ForeshadowingMetrics(
                total_foreshadowings=0,
                resolved_count=0,
                pending_count=0,
                abandoned_count=0,
                resolution_rate=0.0,
                avg_resolution_distance=0.0,
                by_type={},
                by_quality={},
                overall_quality_score=0.0,
                pacing_score=0.0
            )

        # Count by status
        resolved = sum(1 for f in foreshadowings if f.status == ForeshadowingStatus.RESOLVED)
        pending = sum(1 for f in foreshadowings if f.status == ForeshadowingStatus.PENDING)
        abandoned = sum(1 for f in foreshadowings if f.status == ForeshadowingStatus.ABANDONED)

        # Resolution rate
        resolution_rate = (resolved / total) * 100 if total > 0 else 0.0

        # Average resolution distance
        distances = [f.chapter_distance for f in foreshadowings if f.chapter_distance]
        avg_distance = sum(distances) / len(distances) if distances else 0.0

        # Count by type
        by_type = {}
        for f in foreshadowings:
            by_type[f.foreshadowing_type] = by_type.get(f.foreshadowing_type, 0) + 1

        # Count by quality
        by_quality = {}
        for f in foreshadowings:
            if f.resolution_quality:
                by_quality[f.resolution_quality] = by_quality.get(f.resolution_quality, 0) + 1

        # Overall quality score
        individual_scores = [
            self.score_foreshadowing(f, total_chapters)
            for f in foreshadowings
        ]
        overall_quality = sum(individual_scores) / len(individual_scores) if individual_scores else 0.0

        # Pacing score (how well resolutions are paced)
        pacing_score = self._calculate_pacing_score(foreshadowings, total_chapters)

        return ForeshadowingMetrics(
            total_foreshadowings=total,
            resolved_count=resolved,
            pending_count=pending,
            abandoned_count=abandoned,
            resolution_rate=resolution_rate,
            avg_resolution_distance=avg_distance,
            by_type=by_type,
            by_quality=by_quality,
            overall_quality_score=overall_quality,
            pacing_score=pacing_score
        )

    def _calculate_pacing_score(
        self,
        foreshadowings: List[Foreshadowing],
        total_chapters: int
    ) -> float:
        """Calculate pacing score for resolutions (0-100)"""
        resolved = [f for f in foreshadowings if f.chapter_distance is not None]

        if not resolved:
            return 50.0

        # Need at least 2 resolutions to calculate distribution
        if len(resolved) < 2:
            return 70.0

        # Ideal: resolutions spread throughout novel
        resolution_positions = [f.chapter_resolved for f in resolved if f.chapter_resolved]

        if not resolution_positions:
            return 50.0

        # Sort positions
        sorted_positions = sorted(resolution_positions)

        # Calculate gaps between consecutive resolutions
        actual_gaps = []
        for i in range(1, len(sorted_positions)):
            gap = sorted_positions[i] - sorted_positions[i - 1]
            actual_gaps.append(gap)

        if not actual_gaps:
            return 50.0

        # Calculate ideal gap (even distribution from start)
        ideal_gap = total_chapters / len(resolved)

        # If all resolutions are within a small range, that's poor pacing
        min_pos = min(sorted_positions)
        max_pos = max(sorted_positions)
        range_span = max_pos - min_pos

        # If all resolutions happen within 20% of the novel, that's poor pacing
        if range_span < total_chapters * 0.2:
            return 40.0  # Poor pacing - clumped together

        # Calculate variance from ideal
        variance = sum((gap - ideal_gap) ** 2 for gap in actual_gaps) / len(actual_gaps)

        # Better formula: consider both spread and evenness
        spread_score = min(50.0, (range_span / total_chapters) * 100)  # Max 50 points for spread

        # Lower variance = better pacing (but not too strict)
        variance_penalty = min(50.0, variance * 2)
        variance_score = 50.0 - variance_penalty

        score = spread_score + variance_score
        return max(0.0, min(100.0, score))


class ForeshadowingTrackerSystem:
    """Main foreshadowing tracking system"""

    def __init__(self):
        """Initialize the system"""
        self.extractor = ForeshadowingExtractor()
        self.classifier = ForeshadowingClassifier()
        self.tracker = ForeshadowingTracker()
        self.resolver = ForeshadowingResolver()
        self.alert_generator = ForeshadowingAlertGenerator()
        self.quality_scorer = ForeshadowingQualityScorer()

    def process_chapter(
        self,
        novel_id: str,
        chapter_content: str,
        chapter_num: int,
        total_chapters: int
    ) -> Dict[str, Any]:
        """Process a chapter for foreshadowing"""
        # Extract foreshadowings
        foreshadowings = self.extractor.extract_foreshadowings(
            chapter_content, chapter_num, novel_id
        )

        # Classify them
        for foreshadowing in foreshadowings:
            self.classifier.classify_foreshadowing(foreshadowing)
            self.tracker.add_foreshadowing(foreshadowing)

        # Check for resolutions
        all_foreshadowings = self.tracker.get_novel_foreshadowings(novel_id)
        resolutions = self.resolver.find_resolutions(
            chapter_content, chapter_num, all_foreshadowings
        )

        # Update status for resolved
        for resolution in resolutions:
            if resolution.is_complete:
                self.tracker.update_status(
                    resolution.foreshadowing_id,
                    ForeshadowingStatus.RESOLVED,
                    chapter_num,
                    ResolutionQuality.GOOD if resolution.quality_score > 0.7 else ResolutionQuality.SATISFACTORY
                )
            else:
                self.tracker.update_status(
                    resolution.foreshadowing_id,
                    ForeshadowingStatus.PARTIALLY_RESOLVED,
                    chapter_num
                )

        # Generate alerts
        pending = self.tracker.get_pending_foreshadowings(novel_id)
        alerts = self.alert_generator.generate_alerts(
            pending, chapter_num, total_chapters
        )

        return {
            'extracted': len(foreshadowings),
            'resolved': len(resolutions),
            'alerts': len(alerts),
            'foreshadowings': [f.content for f in foreshadowings],
            'resolutions': [r.match_reason for r in resolutions],
            'alert_messages': [a.message for a in alerts]
        }

    def get_report(
        self,
        novel_id: str,
        total_chapters: int
    ) -> Dict[str, Any]:
        """Get comprehensive foreshadowing report"""
        foreshadowings = self.tracker.get_novel_foreshadowings(novel_id)

        # Calculate metrics
        metrics = self.quality_scorer.calculate_novel_metrics(
            foreshadowings, total_chapters
        )

        # Get pending
        pending = self.tracker.get_pending_foreshadowings(novel_id)

        return {
            'metrics': {
                'total': metrics.total_foreshadowings,
                'resolved': metrics.resolved_count,
                'pending': metrics.pending_count,
                'abandoned': metrics.abandoned_count,
                'resolution_rate': f"{metrics.resolution_rate:.1f}%",
                'avg_distance': f"{metrics.avg_resolution_distance:.1f} chapters",
                'overall_quality': f"{metrics.overall_quality_score:.1f}/100",
                'pacing_score': f"{metrics.pacing_score:.1f}/100"
            },
            'by_type': metrics.by_type,
            'pending_foreshadowings': [
                {
                    'content': f.content,
                    'chapter': f.chapter_introduced,
                    'type': f.foreshadowing_type,
                    'importance': f.importance
                }
                for f in pending
            ]
        }
