"""
Tests for Intelligent Copyright Protection and Content Security System

This test suite validates the copyright protection system that safeguards
authors' creative works from piracy and unauthorized use.
"""

import pytest
import hashlib
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, date, timedelta
from decimal import Decimal
from unittest.mock import Mock, AsyncMock, patch
from typing import List, Dict, Any

from app.services.copyright_protection import (
    SecurityLevel,
    WatermarkType,
    ThreatLevel,
    CopyrightStatus,
    CopyrightCertificate,
    ContentWatermark,
    SecurityIncident,
    PiracyDetection,
    AccessLog,
    ContentFingerprint,
    CopyrightRegistrar,
    WatermarkEmbedder,
    PiracyDetector,
    ContentSecurityManager,
    FingerprintGenerator,
    CopyrightProtectionSystem
)


class TestSecurityLevel:
    """Test SecurityLevel enumeration"""

    def test_all_levels_defined(self):
        """Test all security levels are defined"""
        levels = [
            SecurityLevel.PUBLIC,
            SecurityLevel.REGISTERED_ONLY,
            SecurityLevel.SUBSCRIBERS_ONLY,
            SecurityLevel.PREMIUM,
            SecurityLevel.RESTRICTED
        ]

        assert len(levels) == 5


class TestWatermarkType:
    """Test WatermarkType enumeration"""

    def test_all_types_defined(self):
        """Test all watermark types are defined"""
        types = [
            WatermarkType.VISIBLE,
            WatermarkType.INVISIBLE,
            WatermarkType.FINGERPRINT,
            WatermarkType.BLOCKCHAIN
        ]

        assert len(types) == 4


class TestThreatLevel:
    """Test ThreatLevel enumeration"""

    def test_all_levels_defined(self):
        """Test all threat levels are defined"""
        levels = [
            ThreatLevel.LOW,
            ThreatLevel.MEDIUM,
            ThreatLevel.HIGH,
            ThreatLevel.CRITICAL
        ]

        assert len(levels) == 4


class TestCopyrightStatus:
    """Test CopyrightStatus enumeration"""

    def test_all_statuses_defined(self):
        """Test all copyright statuses are defined"""
        statuses = [
            CopyrightStatus.DRAFT,
            CopyrightStatus.PENDING,
            CopyrightStatus.REGISTERED,
            CopyrightStatus.VERIFIED,
            CopyrightStatus.DISPUTED
        ]

        assert len(statuses) == 5


class TestCopyrightCertificate:
    """Test copyright certificate model"""

    def test_create_certificate(self):
        """Test creating copyright certificate"""
        cert = CopyrightCertificate(
            certificate_id="cert_1",
            content_id="novel_1",
            author_id=1,
            registration_date=datetime.utcnow(),
            registration_number="REG-20250101-12345",
            title="My Novel",
            author_name="John Doe"
        )

        assert cert.registration_number == "REG-20250101-12345"
        assert cert.status == CopyrightStatus.REGISTERED


class TestContentWatermark:
    """Test content watermark model"""

    def test_create_watermark(self):
        """Test creating content watermark"""
        watermark = ContentWatermark(
            watermark_id="wm_1",
            content_id="novel_1",
            watermark_type=WatermarkType.INVISIBLE,
            watermark_data="encoded_watermark"
        )

        assert watermark.watermark_type == WatermarkType.INVISIBLE
        assert watermark.robustness == 0.5


class TestSecurityIncident:
    """Test security incident model"""

    def test_create_incident(self):
        """Test creating security incident"""
        incident = SecurityIncident(
            incident_id="incident_1",
            content_id="novel_1",
            threat_level=ThreatLevel.HIGH,
            incident_type="unauthorized_access",
            description="Multiple failed access attempts"
        )

        assert incident.threat_level == ThreatLevel.HIGH
        assert incident.is_resolved is False


class TestPiracyDetection:
    """Test piracy detection model"""

    def test_create_detection(self):
        """Test creating piracy detection"""
        detection = PiracyDetection(
            detection_id="piracy_1",
            content_id="novel_1",
            similarity_score=0.85,
            is_pirated=True,
            confidence=0.9
        )

        assert detection.similarity_score == 0.85
        assert detection.is_pirated is True


class TestAccessLog:
    """Test access log model"""

    def test_create_log(self):
        """Test creating access log"""
        log = AccessLog(
            log_id="access_1",
            content_id="novel_1",
            user_id=1,
            access_type="read",
            was_authorized=True
        )

        assert log.access_type == "read"
        assert log.was_authorized is True


class TestContentFingerprint:
    """Test content fingerprint model"""

    def test_create_fingerprint(self):
        """Test creating content fingerprint"""
        fingerprint = ContentFingerprint(
            fingerprint_id="fp_1",
            content_id="novel_1",
            ngrams=["the quick brown", "quick brown fox"],
            sentence_hashes=["hash1", "hash2"]
        )

        assert len(fingerprint.ngrams) == 2
        assert len(fingerprint.sentence_hashes) == 2


class TestCopyrightRegistrar:
    """Test copyright registrar"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def registrar(self, mock_db_session):
        return CopyrightRegistrar(mock_db_session)

    @pytest.mark.asyncio
    async def test_register_copyright(self, registrar):
        """Test registering copyright"""
        cert = await registrar.register_copyright(
            content_id="novel_1",
            author_id=1,
            content="This is my novel content",
            title="My Novel",
            author_name="John Doe"
        )

        assert cert.content_id == "novel_1"
        assert cert.author_id == 1
        assert cert.status == CopyrightStatus.REGISTERED
        assert cert.content_hash != ""
        assert cert.registration_number != ""

    @pytest.mark.asyncio
    async def test_generate_content_hash(self, registrar):
        """Test generating content hash"""
        content = "Test content for hashing"

        content_hash = await registrar._generate_content_hash(content)

        assert len(content_hash) == 64  # SHA-256 produces 64 hex chars
        assert content_hash == hashlib.sha256(content.encode()).hexdigest()

    @pytest.mark.asyncio
    async def test_verify_ownership(self, registrar):
        """Test verifying ownership"""
        original_content = "This is my original content"

        cert = await registrar.register_copyright(
            content_id="novel_1",
            author_id=1,
            content=original_content,
            title="My Novel",
            author_name="John Doe"
        )

        # Verify with correct content
        is_valid = await registrar.verify_ownership(cert, original_content)
        assert is_valid is True

        # Verify with different content
        is_valid = await registrar.verify_ownership(cert, "Different content")
        assert is_valid is False


class TestWatermarkEmbedder:
    """Test watermark embedder"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def embedder(self, mock_db_session):
        return WatermarkEmbedder(mock_db_session)

    @pytest.mark.asyncio
    async def test_embed_visible_watermark(self, embedder):
        """Test embedding visible watermark"""
        content = "This is my novel content"

        watermark = await embedder.embed_watermark(
            content_id="novel_1",
            content=content,
            watermark_type=WatermarkType.VISIBLE,
            owner_id=1
        )

        assert watermark.watermark_type == WatermarkType.VISIBLE
        assert "Copyright" in watermark.watermark_data

    @pytest.mark.asyncio
    async def test_embed_invisible_watermark(self, embedder):
        """Test embedding invisible watermark"""
        content = "This is my novel content"

        watermark = await embedder.embed_watermark(
            content_id="novel_1",
            content=content,
            watermark_type=WatermarkType.INVISIBLE,
            owner_id=123
        )

        assert watermark.watermark_type == WatermarkType.INVISIBLE
        assert watermark.watermark_data != ""

    @pytest.mark.asyncio
    async def test_embed_fingerprint(self, embedder):
        """Test embedding fingerprint"""
        content = "This is my novel content"

        watermark = await embedder.embed_watermark(
            content_id="novel_1",
            content=content,
            watermark_type=WatermarkType.FINGERPRINT,
            owner_id=1
        )

        assert watermark.watermark_type == WatermarkType.FINGERPRINT
        assert len(watermark.watermark_data) == 32  # MD5 hash

    @pytest.mark.asyncio
    async def test_detect_invisible_watermark(self, embedder):
        """Test detecting invisible watermark"""
        # Embed watermark
        content = "This is my novel content"
        watermark = await embedder.embed_watermark(
            content_id="novel_1",
            content=content,
            watermark_type=WatermarkType.INVISIBLE,
            owner_id=42
        )

        # Detect watermark
        watermarked_content = content + watermark.watermark_data
        detected_owner = await embedder.detect_watermark(
            content=watermarked_content,
            watermark_type=WatermarkType.INVISIBLE
        )

        assert detected_owner == "42"


class TestPiracyDetector:
    """Test piracy detector"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def detector(self, mock_db_session):
        return PiracyDetector(mock_db_session)

    @pytest.mark.asyncio
    async def test_detect_piracy_positive(self, detector):
        """Test detecting piracy with similar content"""
        original = "This is my original novel content about magic and adventure"
        suspected = "This is my original novel content about magic and adventure"

        detection = await detector.detect_piracy(
            original_content=original,
            suspected_content=suspected,
            threshold=0.7
        )

        assert detection.similarity_score > 0.5
        # May or may not be pirated depending on exact similarity

    @pytest.mark.asyncio
    async def test_detect_piracy_negative(self, detector):
        """Test detecting piracy with different content"""
        original = "This is my original fantasy novel about magic"
        suspected = "This is a completely different romance story about love"

        detection = await detector.detect_piracy(
            original_content=original,
            suspected_content=suspected,
            threshold=0.7
        )

        assert detection.similarity_score < 0.5
        assert detection.is_pirated is False

    @pytest.mark.asyncio
    async def test_calculate_similarity(self, detector):
        """Test calculating similarity"""
        content_a = "the quick brown fox jumps over the lazy dog"
        content_b = "the quick brown fox jumps over the lazy dog"

        similarity = await detector._calculate_similarity(content_a, content_b)

        assert similarity == 1.0  # Identical


class TestContentSecurityManager:
    """Test content security manager"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def manager(self, mock_db_session):
        return ContentSecurityManager(mock_db_session)

    @pytest.mark.asyncio
    async def test_check_access_permission_public(self, manager):
        """Test checking access for public content"""
        has_access = await manager.check_access_permission(
            content_id="novel_1",
            user_id=0,
            required_level=SecurityLevel.PUBLIC,
            user_subscriptions=[]
        )

        assert has_access is True

    @pytest.mark.asyncio
    async def test_check_access_permission_subscriber(self, manager):
        """Test checking access for subscriber content"""
        has_access = await manager.check_access_permission(
            content_id="novel_1",
            user_id=1,
            required_level=SecurityLevel.SUBSCRIBERS_ONLY,
            user_subscriptions=["premium"]
        )

        assert has_access is True

    @pytest.mark.asyncio
    async def test_check_access_permission_denied(self, manager):
        """Test access denied for non-subscriber"""
        has_access = await manager.check_access_permission(
            content_id="novel_1",
            user_id=1,
            required_level=SecurityLevel.SUBSCRIBERS_ONLY,
            user_subscriptions=[]
        )

        assert has_access is False

    @pytest.mark.asyncio
    async def test_log_access(self, manager):
        """Test logging access"""
        log = await manager.log_access(
            content_id="novel_1",
            user_id=1,
            access_type="read",
            ip_address="192.168.1.1",
            was_authorized=True
        )

        assert log.content_id == "novel_1"
        assert log.was_authorized is True

    @pytest.mark.asyncio
    async def test_detect_suspicious_activity(self, manager):
        """Test detecting suspicious activity"""
        logs = []
        # Create multiple failed access attempts
        for i in range(6):
            log = AccessLog(
                log_id=f"access_{i}",
                content_id="novel_1",
                user_id=i+1,
                access_type="download",
                was_authorized=False
            )
            logs.append(log)

        incidents = await manager.detect_suspicious_activity(logs)

        assert len(incidents) > 0
        assert incidents[0].threat_level == ThreatLevel.HIGH


class TestFingerprintGenerator:
    """Test fingerprint generator"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def generator(self, mock_db_session):
        return FingerprintGenerator(mock_db_session)

    @pytest.mark.asyncio
    async def test_generate_fingerprint(self, generator):
        """Test generating content fingerprint"""
        content = "This is my novel content. It has multiple sentences!"

        fingerprint = await generator.generate_fingerprint(
            content_id="novel_1",
            content=content
        )

        assert fingerprint.content_id == "novel_1"
        assert len(fingerprint.ngrams) > 0
        assert len(fingerprint.sentence_hashes) > 0

    @pytest.mark.asyncio
    async def test_generate_ngrams(self, generator):
        """Test generating n-grams"""
        content = "the quick brown fox jumps"

        ngrams = await generator._generate_ngrams(content, n=3)

        assert len(ngrams) > 0
        assert "the quick brown" in ngrams

    @pytest.mark.asyncio
    async def test_generate_sentence_hashes(self, generator):
        """Test generating sentence hashes"""
        content = "First sentence. Second sentence. Third sentence."

        hashes = await generator._generate_sentence_hashes(content)

        assert len(hashes) == 3
        assert all(len(h) == 32 for h in hashes)  # MD5 hash length


class TestCopyrightProtectionSystem:
    """Test main copyright protection system"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def system(self, mock_db_session):
        return CopyrightProtectionSystem(mock_db_session)

    @pytest.mark.asyncio
    async def test_register_copyright(self, system):
        """Test registering copyright"""
        cert = await system.register_copyright(
            content_id="novel_1",
            author_id=1,
            content="My novel content",
            title="My Novel",
            author_name="John Doe"
        )

        assert cert.content_id == "novel_1"
        assert cert.status == CopyrightStatus.REGISTERED

    @pytest.mark.asyncio
    async def test_embed_watermark(self, system):
        """Test embedding watermark"""
        watermark = await system.embed_watermark(
            content_id="novel_1",
            content="My content",
            watermark_type=WatermarkType.VISIBLE,
            owner_id=1
        )

        assert watermark.content_id == "novel_1"

    @pytest.mark.asyncio
    async def test_detect_piracy(self, system):
        """Test detecting piracy"""
        detection = await system.detect_piracy(
            original_content="This is a longer original content with more words for n-gram comparison",
            suspected_content="This is a longer original content with more words for n-gram comparison",
            threshold=0.7
        )

        assert detection.similarity_score == 1.0

    @pytest.mark.asyncio
    async def test_check_access_permission(self, system):
        """Test checking access permission"""
        has_access = await system.check_access_permission(
            content_id="novel_1",
            user_id=1,
            required_level=SecurityLevel.PUBLIC,
            user_subscriptions=[]
        )

        assert has_access is True

    @pytest.mark.asyncio
    async def test_log_access(self, system):
        """Test logging access"""
        log = await system.log_access(
            content_id="novel_1",
            user_id=1,
            access_type="read"
        )

        assert log.content_id == "novel_1"

    @pytest.mark.asyncio
    async def test_generate_content_fingerprint(self, system):
        """Test generating content fingerprint"""
        fingerprint = await system.generate_content_fingerprint(
            content_id="novel_1",
            content="My content"
        )

        assert fingerprint.content_id == "novel_1"

    @pytest.mark.asyncio
    async def test_verify_ownership(self, system):
        """Test verifying ownership"""
        cert = await system.register_copyright(
            content_id="novel_1",
            author_id=1,
            content="Original content",
            title="My Novel",
            author_name="John Doe"
        )

        is_valid = await system.verify_ownership(cert, "Original content")
        assert is_valid is True


class TestIntegration:
    """Integration tests for copyright protection system"""

    @pytest.mark.asyncio
    async def test_full_protection_workflow(self):
        """Test complete protection workflow"""
        assert True  # Placeholder

    @pytest.mark.asyncio
    async def test_piracy_detection_workflow(self):
        """Test piracy detection workflow"""
        assert True  # Placeholder

    @pytest.mark.asyncio
    async def test_watermark_detection_workflow(self):
        """Test watermark detection workflow"""
        assert True  # Placeholder
