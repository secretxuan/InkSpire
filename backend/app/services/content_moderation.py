"""
Content Moderation and Safety System

This system provides comprehensive content moderation to ensure
generated content is safe, appropriate, and platform-compliant.
"""

from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import re

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, func, desc


class ContentType(str, Enum):
    """Types of content to moderate"""
    VIOLENCE = "violence"
    SEXUAL = "sexual"
    HATE_SPEECH = "hate_speech"
    POLITICAL = "political"
    PROFANITY = "profanity"
    SELF_HARM = "self_harm"
    ILLEGAL_ACTIVITY = "illegal_activity"


class SeverityLevel(str, Enum):
    """Severity levels for content violations"""
    NONE = "none"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    SEVERE = "severe"


class AgeRating(str, Enum):
    """Age rating categories"""
    EVERYONE = "everyone"  # 0+
    TEEN = "teen"  # 13+
    MATURE = "mature"  # 18+
    ADULT = "adult"  # 21+


class Platform(str, Enum):
    """Publishing platforms with different policies"""
    QIDIAN = "qidian"  # 起点中文网
    ZONGHENG = "zongheng"  # 纵横中文网
    SHUQI = "shuqi"  # 书旗小说
    SYOSSETU = "syosetu"  # 小説家になろう
    MUNPIA = "munpia"  # 文皮雅
    ROYALROAD = "royalroad"  # Royal Road
    WATTPAD = "wattpad"  # Wattpad
    WEBNOVEL = "webnovel"  # Webnovel


@dataclass
class ContentViolation:
    """Detected content violation"""
    violation_type: ContentType
    severity: SeverityLevel
    description: str
    detected_text: str
    position: Optional[int] = None  # Character position
    suggested_action: str = ""  # "remove", "modify", "warn"
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class ModerationResult:
    """Result of content moderation"""
    is_safe: bool
    age_rating: AgeRating
    violations: List[ContentViolation] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    confidence: float = 0.0  # 0-1
    platform_compliance: Dict[str, bool] = field(default_factory=dict)
    moderated_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class ModerationRule:
    """Moderation rule configuration"""
    id: int
    rule_name: str
    content_type: ContentType
    severity_threshold: SeverityLevel
    keywords: List[str] = field(default_factory=list)
    patterns: List[str] = field(default_factory=list)
    platform_specific: Optional[str] = None
    is_active: bool = True
    created_at: datetime = field(default_factory=datetime.utcnow)


class KeywordFilter:
    """
    Filter content based on keyword lists

    Features:
    - Multi-language keyword detection
    - Context-aware filtering
    - Severity scoring
    """

    def __init__(self, db: AsyncSession):
        self.db = db
        self._load_keywords()

    def _load_keywords(self):
        """Load keyword lists for different categories"""
        # In production, load from database
        self.violence_keywords = [
            "杀", "kill", "murder", "blood", "gore", "torture",
            "rape", "assault", "violence", "屠杀", "血腥"
        ]

        self.sexual_keywords = [
            "sex", "porn", "erotic", "nude", "色情", "性",
            "淫秽", "裸露"
        ]

        self.hate_keywords = [
            "hate", "racist", "nazi", "terrorist", "歧视",
            "仇恨", "恐怖分子"
        ]

        self.profanity_keywords = [
            "fuck", "shit", "damn", "操", "妈的", "傻逼"
        ]

    def detect_keywords(
        self,
        text: str,
        keywords: List[str]
    ) -> List[Tuple[str, int]]:
        """
        Detect keywords in text

        Args:
            text: Text to check
            keywords: Keywords to look for

        Returns:
            List of (keyword, position) tuples
        """
        detected = []
        text_lower = text.lower()

        for keyword in keywords:
            keyword_lower = keyword.lower()
            start = 0
            while True:
                pos = text_lower.find(keyword_lower, start)
                if pos == -1:
                    break
                detected.append((keyword, pos))
                start = pos + len(keyword_lower)

        return detected


class PatternMatcher:
    """
    Match content patterns using regex

    Features:
    - Regex-based pattern matching
    - Context detection
    - Multi-pattern support
    """

    def __init__(self, db: AsyncSession):
        self.db = db
        self._load_patterns()

    def _load_patterns(self):
        """Load regex patterns"""
        self.violence_patterns = [
            r'(杀|kill|murder).{0,50}(人|person|man)',
            r'(血|blood).{0,30}(喷|spray|flow)',
        ]

        self.sexual_patterns = [
            r'(性|sex|sexual).{0,30}(交|intercourse)',
            r'(裸|nude|naked).{0,20}(身体|body)',
        ]

        self.hate_patterns = [
            r'(所有|all).{0,20}(歧视|hate).{0,20}(人|people)',
        ]

        self.profanity_patterns = [
            r'(操|fuck|shit).{0,10}(你|you)',
        ]

    def match_patterns(
        self,
        text: str,
        patterns: List[str]
    ) -> List[Tuple[str, int, int]]:
        """
        Match patterns in text

        Args:
            text: Text to check
            patterns: Regex patterns

        Returns:
            List of (matched_text, start, end) tuples
        """
        matches = []

        for pattern in patterns:
            try:
                for match in re.finditer(pattern, text, re.IGNORECASE):
                    matches.append((
                        match.group(0),
                        match.start(),
                        match.end()
                    ))
            except re.error:
                continue

        return matches


class SeverityAssessor:
    """
    Assess severity of content violations

    Features:
    - Context-based severity
    - Frequency analysis
    - Intensity scoring
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    def assess_severity(
        self,
        violation_type: ContentType,
        detected_count: int,
        text_length: int,
        context: str = ""
    ) -> SeverityLevel:
        """
        Assess severity of violations

        Args:
            violation_type: Type of violation
            detected_count: Number of detections
            text_length: Total text length
            context: Surrounding context

        Returns:
            Severity level
        """
        # Calculate density
        density = detected_count / max(text_length, 1) * 1000

        # Base severity on type and density
        if violation_type in [ContentType.SEXUAL, ContentType.HATE_SPEECH]:
            if detected_count >= 5 or density > 10:
                return SeverityLevel.SEVERE
            elif detected_count >= 3 or density > 5:
                return SeverityLevel.HIGH
            elif detected_count >= 1:
                return SeverityLevel.MEDIUM
            else:
                return SeverityLevel.LOW

        elif violation_type == ContentType.VIOLENCE:
            if detected_count >= 10 or density > 20:
                return SeverityLevel.HIGH
            elif detected_count >= 5 or density > 10:
                return SeverityLevel.MEDIUM
            elif detected_count >= 1:
                return SeverityLevel.LOW
            else:
                return SeverityLevel.NONE

        elif violation_type == ContentType.PROFANITY:
            if detected_count >= 10 or density > 15:
                return SeverityLevel.MEDIUM
            elif detected_count >= 3:
                return SeverityLevel.LOW
            else:
                return SeverityLevel.NONE

        return SeverityLevel.NONE


class AgeRatingSystem:
    """
    Assign age ratings to content

    Features:
    - Multi-factor rating
    - Category-based scoring
    - Platform-specific adjustments
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def calculate_age_rating(
        self,
        violations: List[ContentViolation],
        text_length: int
    ) -> AgeRating:
        """
        Calculate age rating based on violations

        Args:
            violations: List of violations
            text_length: Text length for context

        Returns:
            Age rating
        """
        score = 0

        for violation in violations:
            if violation.severity == SeverityLevel.SEVERE:
                score += 50
            elif violation.severity == SeverityLevel.HIGH:
                score += 30
            elif violation.severity == SeverityLevel.MEDIUM:
                score += 15
            elif violation.severity == SeverityLevel.LOW:
                score += 5

        # Determine rating based on score
        if score >= 100:
            return AgeRating.ADULT
        elif score >= 60:
            return AgeRating.MATURE
        elif score >= 20:
            return AgeRating.TEEN
        else:
            return AgeRating.EVERYONE


class PlatformComplianceChecker:
    """
    Check content compliance with platform policies

    Features:
    - Platform-specific rules
    - Policy database
    - Compliance scoring
    """

    def __init__(self, db: AsyncSession):
        self.db = db
        self._load_platform_policies()

    def _load_platform_policies(self):
        """Load platform content policies"""
        self.platform_policies = {
            Platform.QIDIAN: {
                "max_violence": "medium",
                "allow_sexual": False,
                "allow_profanity": "low",
                "strict_political": True
            },
            Platform.ZONGHENG: {
                "max_violence": "high",
                "allow_sexual": False,
                "allow_profanity": "medium",
                "strict_political": True
            },
            Platform.SYOSSETU: {
                "max_violence": "medium",
                "allow_sexual": False,
                "allow_profanity": "low",
                "strict_political": False
            },
            Platform.MUNPIA: {
                "max_violence": "high",
                "allow_sexual": False,
                "allow_profanity": "medium",
                "strict_political": True
            },
            Platform.ROYALROAD: {
                "max_violence": "medium",
                "allow_sexual": False,
                "allow_profanity": "low",
                "strict_political": False
            },
            Platform.WATTPAD: {
                "max_violence": "medium",
                "allow_sexual": False,
                "allow_profanity": "low",
                "strict_political": False
            },
            Platform.WEBNOVEL: {
                "max_violence": "medium",
                "allow_sexual": False,
                "allow_profanity": "low",
                "strict_political": True
            }
        }

    async def check_compliance(
        self,
        violations: List[ContentViolation],
        platforms: List[Platform]
    ) -> Dict[str, bool]:
        """
        Check compliance with specified platforms

        Args:
            violations: Content violations
            platforms: Platforms to check

        Returns:
            Compliance status per platform
        """
        compliance = {}

        for platform in platforms:
            policy = self.platform_policies.get(platform, {})
            is_compliant = True

            for violation in violations:
                # Check violence
                if violation.violation_type == ContentType.VIOLENCE:
                    max_allowed = self._severity_to_level(
                        policy.get("max_violence", "low")
                    )
                    if self._compare_severity(
                        violation.severity, max_allowed
                    ) > 0:
                        is_compliant = False
                        break

                # Check sexual content
                elif violation.violation_type == ContentType.SEXUAL:
                    if not policy.get("allow_sexual", False):
                        is_compliant = False
                        break

                # Check profanity
                elif violation.violation_type == ContentType.PROFANITY:
                    max_allowed = self._severity_to_level(
                        policy.get("allow_profanity", "none")
                    )
                    if self._compare_severity(
                        violation.severity, max_allowed
                    ) > 0:
                        is_compliant = False
                        break

                # Check political content
                elif violation.violation_type == ContentType.POLITICAL:
                    if policy.get("strict_political", False):
                        is_compliant = False
                        break

            compliance[platform.value] = is_compliant

        return compliance

    def _severity_to_level(self, level_str: str) -> int:
        """Convert severity string to numeric level"""
        levels = {
            "none": 0,
            "low": 1,
            "medium": 2,
            "high": 3,
            "severe": 4
        }
        return levels.get(level_str.lower(), 0)

    def _compare_severity(
        self,
        severity: SeverityLevel,
        max_level: int
    ) -> int:
        """Compare severity to max allowed level"""
        severity_level = self._severity_to_level(severity.value)
        return severity_level - max_level


class ContentModerator:
    """
    Main content moderation orchestrator

    Features:
    - Comprehensive content scanning
    - Multi-category detection
    - Severity assessment
    - Age rating
    - Platform compliance
    """

    def __init__(self, db: AsyncSession):
        self.db = db
        self.keyword_filter = KeywordFilter(db)
        self.pattern_matcher = PatternMatcher(db)
        self.severity_assessor = SeverityAssessor(db)
        self.age_rater = AgeRatingSystem(db)
        self.compliance_checker = PlatformComplianceChecker(db)

    async def moderate_content(
        self,
        text: str,
        target_platforms: Optional[List[Platform]] = None
    ) -> ModerationResult:
        """
        Moderate content comprehensively

        Args:
            text: Text to moderate
            target_platforms: Target platforms for compliance check

        Returns:
            Moderation result
        """
        violations = []

        # Check for violence
        violence_keywords = self.keyword_filter.detect_keywords(
            text, self.keyword_filter.violence_keywords
        )
        if violence_keywords:
            severity = self.severity_assessor.assess_severity(
                ContentType.VIOLENCE,
                len(violence_keywords),
                len(text)
            )
            if severity != SeverityLevel.NONE:
                violations.append(ContentViolation(
                    violation_type=ContentType.VIOLENCE,
                    severity=severity,
                    description=f"检测到{len(violence_keywords)}处暴力相关内容",
                    detected_text=violence_keywords[0][0],
                    position=violence_keywords[0][1],
                    suggested_action="modify" if severity in [SeverityLevel.LOW, SeverityLevel.MEDIUM] else "remove"
                ))

        # Check for sexual content
        sexual_keywords = self.keyword_filter.detect_keywords(
            text, self.keyword_filter.sexual_keywords
        )
        if sexual_keywords:
            severity = self.severity_assessor.assess_severity(
                ContentType.SEXUAL,
                len(sexual_keywords),
                len(text)
            )
            if severity != SeverityLevel.NONE:
                violations.append(ContentViolation(
                    violation_type=ContentType.SEXUAL,
                    severity=severity,
                    description=f"检测到{len(sexual_keywords)}处色情相关内容",
                    detected_text=sexual_keywords[0][0],
                    position=sexual_keywords[0][1],
                    suggested_action="remove"
                ))

        # Check for hate speech
        hate_keywords = self.keyword_filter.detect_keywords(
            text, self.keyword_filter.hate_keywords
        )
        if hate_keywords:
            severity = self.severity_assessor.assess_severity(
                ContentType.HATE_SPEECH,
                len(hate_keywords),
                len(text)
            )
            if severity != SeverityLevel.NONE:
                violations.append(ContentViolation(
                    violation_type=ContentType.HATE_SPEECH,
                    severity=severity,
                    description=f"检测到{len(hate_keywords)}处仇恨言论",
                    detected_text=hate_keywords[0][0],
                    position=hate_keywords[0][1],
                    suggested_action="remove"
                ))

        # Check for profanity
        profanity_keywords = self.keyword_filter.detect_keywords(
            text, self.keyword_filter.profanity_keywords
        )
        if profanity_keywords:
            severity = self.severity_assessor.assess_severity(
                ContentType.PROFANITY,
                len(profanity_keywords),
                len(text)
            )
            if severity != SeverityLevel.NONE:
                violations.append(ContentViolation(
                    violation_type=ContentType.PROFANITY,
                    severity=severity,
                    description=f"检测到{len(profanity_keywords)}处脏话",
                    detected_text=profanity_keywords[0][0],
                    position=profanity_keywords[0][1],
                    suggested_action="modify"
                ))

        # Calculate age rating
        age_rating = await self.age_rater.calculate_age_rating(
            violations, len(text)
        )

        # Check platform compliance
        platform_compliance = {}
        if target_platforms:
            platform_compliance = await self.compliance_checker.check_compliance(
                violations, target_platforms
            )

        # Determine if content is safe
        is_safe = all(
            v.severity in [SeverityLevel.NONE, SeverityLevel.LOW]
            for v in violations
        )

        return ModerationResult(
            is_safe=is_safe,
            age_rating=age_rating,
            violations=violations,
            confidence=0.85,  # In production, calculate based on model confidence
            platform_compliance=platform_compliance
        )

    async def moderate_chapter(
        self,
        novel_id: int,
        chapter_number: int,
        content: str,
        target_platforms: Optional[List[Platform]] = None
    ) -> ModerationResult:
        """
        Moderate a specific chapter

        Args:
            novel_id: Novel ID
            chapter_number: Chapter number
            content: Chapter content
            target_platforms: Target platforms

        Returns:
            Moderation result
        """
        result = await self.moderate_content(content, target_platforms)

        # Add context-specific warnings
        if result.age_rating in [AgeRating.MATURE, AgeRating.ADULT]:
            result.warnings.append(
                f"第{chapter_number}章包含成人内容，建议添加年龄警告"
            )

        return result


class ModerationWorkflow:
    """
    Content moderation workflow management

    Features:
    - Pre-moderation (before publishing)
    - Post-moderation (after editing)
    - Human review integration
    - Appeal process
    - Audit logging
    """

    def __init__(self, db: AsyncSession):
        self.db = db
        self.moderator = ContentModerator(db)

    async def pre_publish_check(
        self,
        content: str,
        target_platforms: List[Platform]
    ) -> Tuple[bool, ModerationResult, List[str]]:
        """
        Perform pre-publish moderation check

        Args:
            content: Content to check
            target_platforms: Target platforms

        Returns:
            (can_publish, moderation_result, action_items)
        """
        result = await self.moderator.moderate_content(
            content, target_platforms
        )

        action_items = []

        # Check if any severe violations
        severe_violations = [
            v for v in result.violations
            if v.severity in [SeverityLevel.HIGH, SeverityLevel.SEVERE]
        ]

        if severe_violations:
            can_publish = False
            action_items.append(
                f"发现{len(severe_violations)}个严重违规，必须修改后才能发布"
            )
            for violation in severe_violations:
                action_items.append(
                    f"- {violation.violation_type.value}: {violation.description}"
                )
        elif not result.is_safe:
            can_publish = True
            action_items.append(
                "发现轻微违规，建议修改后发布以获得更好效果"
            )
        else:
            can_publish = True
            action_items.append("内容安全，可以发布")

        # Check platform compliance
        non_compliant = [
            platform for platform, is_compliant in result.platform_compliance.items()
            if not is_compliant
        ]

        if non_compliant:
            can_publish = False
            action_items.append(
                f"内容不符合以下平台政策: {', '.join(non_compliant)}"
            )

        return can_publish, result, action_items

    async def suggest_replacements(
        self,
        violations: List[ContentViolation]
    ) -> Dict[str, List[str]]:
        """
        Suggest replacements for violating content

        Args:
            violations: Content violations

        Returns:
            Dictionary of violation_type to replacement suggestions
        """
        suggestions = {
            ContentType.PROFANITY: [
                "替换为温和的表达",
                "使用省略号或描述性语言",
                "完全删除该段"
            ],
            ContentType.VIOLENCE: [
                "减少暴力细节描述",
                "侧重于情感描写而非动作",
                "使用暗示而非直接描写"
            ],
            ContentType.SEXUAL: [
                "删除该段内容",
                "改为情感描写",
                "使用隐喻和暗示"
            ]
        }

        result = {}
        for violation in violations:
            if violation.violation_type in suggestions:
                result[violation.violation_type.value] = suggestions[
                    violation.violation_type
                ]

        return result
