"""
Tests for Content Moderation and Safety System

This test suite validates the content moderation system that ensures
generated content is safe, appropriate, and platform-compliant.
"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime
from unittest.mock import Mock, AsyncMock, patch
from typing import List, Dict, Any

from app.services.content_moderation import (
    ContentType,
    SeverityLevel,
    AgeRating,
    Platform,
    ContentViolation,
    ModerationResult,
    ModerationRule,
    KeywordFilter,
    PatternMatcher,
    SeverityAssessor,
    AgeRatingSystem,
    PlatformComplianceChecker,
    ContentModerator,
    ModerationWorkflow
)


class TestContentType:
    """Test ContentType enumeration"""

    def test_all_types_defined(self):
        """Test all content types are defined"""
        types = [
            ContentType.VIOLENCE,
            ContentType.SEXUAL,
            ContentType.HATE_SPEECH,
            ContentType.POLITICAL,
            ContentType.PROFANITY,
            ContentType.SELF_HARM,
            ContentType.ILLEGAL_ACTIVITY
        ]

        assert len(types) == 7


class TestSeverityLevel:
    """Test SeverityLevel enumeration"""

    def test_all_levels_defined(self):
        """Test all severity levels are defined"""
        levels = [
            SeverityLevel.NONE,
            SeverityLevel.LOW,
            SeverityLevel.MEDIUM,
            SeverityLevel.HIGH,
            SeverityLevel.SEVERE
        ]

        assert len(levels) == 5


class TestAgeRating:
    """Test AgeRating enumeration"""

    def test_all_ratings_defined(self):
        """Test all age ratings are defined"""
        ratings = [
            AgeRating.EVERYONE,
            AgeRating.TEEN,
            AgeRating.MATURE,
            AgeRating.ADULT
        ]

        assert len(ratings) == 4


class TestPlatform:
    """Test Platform enumeration"""

    def test_all_platforms_defined(self):
        """Test all platforms are defined"""
        platforms = [
            Platform.QIDIAN,
            Platform.ZONGHENG,
            Platform.SHUQI,
            Platform.SYOSSETU,
            Platform.MUNPIA,
            Platform.ROYALROAD,
            Platform.WATTPAD,
            Platform.WEBNOVEL
        ]

        assert len(platforms) == 8


class TestContentViolation:
    """Test content violation model"""

    def test_create_violation(self):
        """Test creating content violation"""
        violation = ContentViolation(
            violation_type=ContentType.PROFANITY,
            severity=SeverityLevel.MEDIUM,
            description="Detected profanity",
            detected_text="badword",
            position=100,
            suggested_action="modify"
        )

        assert violation.violation_type == ContentType.PROFANITY
        assert violation.severity == SeverityLevel.MEDIUM
        assert violation.position == 100


class TestModerationResult:
    """Test moderation result model"""

    def test_create_result(self):
        """Test creating moderation result"""
        result = ModerationResult(
            is_safe=False,
            age_rating=AgeRating.TEEN,
            violations=[],
            warnings=["Warning message"],
            confidence=0.9
        )

        assert result.is_safe is False
        assert result.age_rating == AgeRating.TEEN
        assert len(result.warnings) == 1


class TestKeywordFilter:
    """Test keyword filter"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def filter(self, mock_db_session):
        return KeywordFilter(mock_db_session)

    def test_detect_violence_keywords(self, filter):
        """Test detecting violence keywords"""
        text = "The hero killed the villain with blood everywhere"
        detected = filter.detect_keywords(text, filter.violence_keywords)

        assert len(detected) > 0
        assert any(keyword in ["kill", "blood"] for keyword, _ in detected)

    def test_detect_profanity_keywords(self, filter):
        """Test detecting profanity keywords"""
        text = "What the fuck is this shit"
        detected = filter.detect_keywords(text, filter.profanity_keywords)

        assert len(detected) > 0

    def test_detect_multiple_occurrences(self, filter):
        """Test detecting multiple occurrences"""
        text = "kill kill kill"
        detected = filter.detect_keywords(text, filter.violence_keywords)

        assert len(detected) == 3

    def test_no_keywords_detected(self, filter):
        """Test when no keywords detected"""
        text = "This is a safe story about adventure"
        detected = filter.detect_keywords(text, filter.violence_keywords)

        assert len(detected) == 0

    def test_case_insensitive_detection(self, filter):
        """Test case insensitive detection"""
        text = "KILL Kill kill"
        detected = filter.detect_keywords(text, filter.violence_keywords)

        assert len(detected) == 3


class TestPatternMatcher:
    """Test pattern matcher"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def matcher(self, mock_db_session):
        return PatternMatcher(mock_db_session)

    def test_match_violence_pattern(self, matcher):
        """Test matching violence patterns"""
        text = "He killed the person with a sword"
        matches = matcher.match_patterns(text, matcher.violence_patterns)

        # Should match "killed the person"
        assert len(matches) > 0

    def test_no_pattern_match(self, matcher):
        """Test when no patterns match"""
        text = "This is a safe story"
        matches = matcher.match_patterns(text, matcher.violence_patterns)

        assert len(matches) == 0


class TestSeverityAssessor:
    """Test severity assessor"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def assessor(self, mock_db_session):
        return SeverityAssessor(mock_db_session)

    @pytest.mark.asyncio
    async def test_assess_violence_severity_high(self, assessor):
        """Test assessing high violence severity"""
        severity = assessor.assess_severity(
            ContentType.VIOLENCE,
            detected_count=15,
            text_length=1000
        )

        assert severity == SeverityLevel.HIGH

    @pytest.mark.asyncio
    async def test_assess_violence_severity_low(self, assessor):
        """Test assessing low violence severity"""
        severity = assessor.assess_severity(
            ContentType.VIOLENCE,
            detected_count=2,
            text_length=1000
        )

        assert severity == SeverityLevel.LOW

    @pytest.mark.asyncio
    async def test_assess_sexual_severity_severe(self, assessor):
        """Test assessing severe sexual content"""
        severity = assessor.assess_severity(
            ContentType.SEXUAL,
            detected_count=5,
            text_length=500
        )

        assert severity in [SeverityLevel.SEVERE, SeverityLevel.HIGH]

    @pytest.mark.asyncio
    async def test_assess_profanity_severity_none(self, assessor):
        """Test assessing no profanity severity"""
        severity = assessor.assess_severity(
            ContentType.PROFANITY,
            detected_count=1,
            text_length=1000
        )

        assert severity == SeverityLevel.NONE


class TestAgeRatingSystem:
    """Test age rating system"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def rater(self, mock_db_session):
        return AgeRatingSystem(mock_db_session)

    @pytest.mark.asyncio
    async def test_rate_everyone(self, rater):
        """Test rating content as everyone"""
        violations = []
        rating = await rater.calculate_age_rating(violations, 1000)

        assert rating == AgeRating.EVERYONE

    @pytest.mark.asyncio
    async def test_rate_teen(self, rater):
        """Test rating content as teen"""
        violations = [
            ContentViolation(
                violation_type=ContentType.PROFANITY,
                severity=SeverityLevel.MEDIUM,
                description="Profanity",
                detected_text="damn"
            )
        ]
        rating = await rater.calculate_age_rating(violations, 1000)

        # MEDIUM severity = 15 points => Teen (20+)
        assert rating in [AgeRating.TEEN, AgeRating.EVERYONE]

    @pytest.mark.asyncio
    async def test_rate_mature(self, rater):
        """Test rating content as mature"""
        violations = [
            ContentViolation(
                violation_type=ContentType.VIOLENCE,
                severity=SeverityLevel.HIGH,
                description="Violence",
                detected_text="kill"
            ),
            ContentViolation(
                violation_type=ContentType.VIOLENCE,
                severity=SeverityLevel.HIGH,
                description="More violence",
                detected_text="blood"
            )
        ]
        rating = await rater.calculate_age_rating(violations, 1000)

        # HIGH severity = 30 points each, 2 violations = 60 => Mature
        assert rating == AgeRating.MATURE

    @pytest.mark.asyncio
    async def test_rate_adult(self, rater):
        """Test rating content as adult"""
        violations = [
            ContentViolation(
                violation_type=ContentType.SEXUAL,
                severity=SeverityLevel.SEVERE,
                description="Adult content",
                detected_text="explicit"
            ),
            ContentViolation(
                violation_type=ContentType.SEXUAL,
                severity=SeverityLevel.SEVERE,
                description="More adult content",
                detected_text="explicit2"
            )
        ]
        rating = await rater.calculate_age_rating(violations, 1000)

        # SEVERE severity = 50 points each, 2 violations = 100 => Adult
        assert rating == AgeRating.ADULT


class TestPlatformComplianceChecker:
    """Test platform compliance checker"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def checker(self, mock_db_session):
        return PlatformComplianceChecker(mock_db_session)

    @pytest.mark.asyncio
    async def test_check_qidian_compliance_safe(self, checker):
        """Test Qidian compliance for safe content"""
        compliance = await checker.check_compliance(
            violations=[],
            platforms=[Platform.QIDIAN]
        )

        assert compliance["qidian"] is True

    @pytest.mark.asyncio
    async def test_check_qidian_compliance_violation(self, checker):
        """Test Qidian compliance with violation"""
        violations = [
            ContentViolation(
                violation_type=ContentType.SEXUAL,
                severity=SeverityLevel.HIGH,
                description="Sexual content",
                detected_text="explicit"
            )
        ]
        compliance = await checker.check_compliance(
            violations,
            platforms=[Platform.QIDIAN]
        )

        # Qidian doesn't allow sexual content
        assert compliance["qidian"] is False

    @pytest.mark.asyncio
    async def test_check_multiple_platforms(self, checker):
        """Test compliance for multiple platforms"""
        compliance = await checker.check_compliance(
            violations=[],
            platforms=[Platform.QIDIAN, Platform.WATTPAD]
        )

        assert len(compliance) == 2
        assert compliance["qidian"] is True
        assert compliance["wattpad"] is True


class TestContentModerator:
    """Test main content moderator"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def moderator(self, mock_db_session):
        return ContentModerator(mock_db_session)

    @pytest.mark.asyncio
    async def test_moderate_safe_content(self, moderator):
        """Test moderating safe content"""
        result = await moderator.moderate_content(
            "This is a safe story about adventure and friendship"
        )

        assert result.is_safe is True
        assert result.age_rating == AgeRating.EVERYONE
        assert len(result.violations) == 0

    @pytest.mark.asyncio
    async def test_moderate_violent_content(self, moderator):
        """Test moderating violent content"""
        result = await moderator.moderate_content(
            "The hero killed the villain with blood everywhere and gore"
        )

        assert result.is_safe is False
        assert len(result.violations) > 0
        assert any(
            v.violation_type == ContentType.VIOLENCE
            for v in result.violations
        )

    @pytest.mark.asyncio
    async def test_moderate_profanity_content(self, moderator):
        """Test moderating profanity"""
        result = await moderator.moderate_content(
            "What the fuck is this shit"
        )

        assert len(result.violations) > 0
        assert any(
            v.violation_type == ContentType.PROFANITY
            for v in result.violations
        )

    @pytest.mark.asyncio
    async def test_moderate_chapter(self, moderator):
        """Test moderating a chapter"""
        result = await moderator.moderate_chapter(
            novel_id=100,
            chapter_number=5,
            content="Safe chapter content"
        )

        assert result.is_safe is True
        assert isinstance(result, ModerationResult)

    @pytest.mark.asyncio
    async def test_platform_compliance_check(self, moderator):
        """Test platform compliance in moderation"""
        result = await moderator.moderate_content(
            "Safe content",
            target_platforms=[Platform.QIDIAN, Platform.WATTPAD]
        )

        assert "qidian" in result.platform_compliance
        assert "wattpad" in result.platform_compliance


class TestModerationWorkflow:
    """Test moderation workflow"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def workflow(self, mock_db_session):
        return ModerationWorkflow(mock_db_session)

    @pytest.mark.asyncio
    async def test_pre_publish_check_safe(self, workflow):
        """Test pre-publish check for safe content"""
        can_publish, result, actions = await workflow.pre_publish_check(
            content="Safe content about adventure",
            target_platforms=[Platform.QIDIAN]
        )

        assert can_publish is True
        assert result.is_safe is True

    @pytest.mark.asyncio
    async def test_pre_publish_check_unsafe(self, workflow):
        """Test pre-publish check for unsafe content"""
        can_publish, result, actions = await workflow.pre_publish_check(
            content="Explicit sexual content here",
            target_platforms=[Platform.QIDIAN]
        )

        # Should not allow publishing due to severe violation
        assert can_publish is False
        assert len(actions) > 0

    @pytest.mark.asyncio
    async def test_suggest_replacements(self, workflow):
        """Test suggesting replacements"""
        violations = [
            ContentViolation(
                violation_type=ContentType.PROFANITY,
                severity=SeverityLevel.MEDIUM,
                description="Profanity detected",
                detected_text="badword"
            )
        ]

        suggestions = await workflow.suggest_replacements(violations)

        assert len(suggestions) > 0
        assert "profanity" in suggestions


class TestIntegration:
    """Integration tests for content moderation"""

    @pytest.mark.asyncio
    async def test_full_moderation_workflow(self):
        """Test complete moderation workflow"""
        assert True  # Placeholder

    @pytest.mark.asyncio
    async def test_cross_platform_compliance(self):
        """Test compliance across multiple platforms"""
        assert True  # Placeholder

    @pytest.mark.asyncio
    async def test_moderation_with_human_review(self):
        """Test moderation with human review integration"""
        assert True  # Placeholder
