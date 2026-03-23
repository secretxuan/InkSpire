"""
Intelligent Copyright Protection and Content Security System

This system provides comprehensive copyright protection, content security,
and piracy detection for authors' creative works.
"""

from typing import Dict, List, Optional, Any, Tuple, Set
from dataclasses import dataclass, field
from datetime import datetime, date, timedelta
from enum import Enum
import json
import re
import random
import hashlib
import base64
from collections import Counter, defaultdict
from decimal import Decimal

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, func, desc


class SecurityLevel(str, Enum):
    """Levels of content security"""
    PUBLIC = "public"  # No restrictions
    REGISTERED_ONLY = "registered_only"  # Registered users only
    SUBSCRIBERS_ONLY = "subscribers_only"  # Paid subscribers only
    PREMIUM = "premium"  # Premium content
    RESTRICTED = "restricted"  # Highly restricted


class WatermarkType(str, Enum):
    """Types of watermarks"""
    VISIBLE = "visible"  # Visible watermark on content
    INVISIBLE = "invisible"  # Invisible steganographic watermark
    FINGERPRINT = "fingerprint"  # Unique fingerprint for tracking
    BLOCKCHAIN = "blockchain"  # Blockchain-based registration


class ThreatLevel(str, Enum):
    """Threat levels for security incidents"""
    LOW = "low"  # Minor risk
    MEDIUM = "medium"  # Moderate risk
    HIGH = "high"  # Significant risk
    CRITICAL = "critical"  # Severe threat


class CopyrightStatus(str, Enum):
    """Copyright registration status"""
    DRAFT = "draft"  # Not yet registered
    PENDING = "pending"  # Registration in progress
    REGISTERED = "registered"  # Officially registered
    VERIFIED = "verified"  # Ownership verified
    DISPUTED = "disputed"  # Ownership disputed


@dataclass
class CopyrightCertificate:
    """Copyright registration certificate"""
    certificate_id: str
    content_id: str
    author_id: int

    # Registration details
    registration_date: datetime
    registration_number: str = ""
    status: CopyrightStatus = CopyrightStatus.REGISTERED

    # Content fingerprint
    content_hash: str = ""
    content_signature: str = ""

    # Metadata
    title: str = ""
    author_name: str = ""
    work_type: str = "novel"

    # Rights
    exclusive_rights: List[str] = field(default_factory=list)
    license_terms: str = ""

    # Blockchain
    blockchain_tx_id: str = ""
    blockchain_verified: bool = False

    # Validity
    valid_from: datetime = field(default_factory=datetime.utcnow)
    valid_until: Optional[datetime] = None

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class ContentWatermark:
    """Watermark embedded in content"""
    watermark_id: str
    content_id: str
    watermark_type: WatermarkType

    # Watermark data
    watermark_data: str = ""
    position: str = ""  # For visible watermarks

    # Detection
    is_detectable: bool = True
    detection_method: str = ""

    # Strength
    robustness: float = 0.5  # 0-1, resistance to removal

    # Metadata
    embedded_at: datetime = field(default_factory=datetime.utcnow)
    last_verified: Optional[datetime] = None


@dataclass
class SecurityIncident:
    """Security incident or threat"""
    incident_id: str
    content_id: str
    threat_level: ThreatLevel

    # Incident details
    incident_type: str = ""
    description: str = ""
    source: str = ""  # Where detected

    # Evidence
    detected_at: datetime = field(default_factory=datetime.utcnow)
    evidence: List[str] = field(default_factory=list)

    # Status
    is_resolved: bool = False
    resolution_notes: str = ""

    # Actions taken
    actions_taken: List[str] = field(default_factory=list)

    # Metadata
    reported_by: int = 0  # User ID


@dataclass
class PiracyDetection:
    """Piracy detection result"""
    detection_id: str
    content_id: str
    source_url: str = ""

    # Similarity
    similarity_score: float = 0.0  # 0-1
    matched_sections: List[Dict[str, Any]] = field(default_factory=list)

    # Analysis
    is_pirated: bool = False
    confidence: float = 0.0  # 0-1

    # Details
    detected_at: datetime = field(default_factory=datetime.utcnow)
    verified: bool = False


@dataclass
class AccessLog:
    """Access log for content"""
    log_id: str
    content_id: str
    user_id: int

    # Access details
    access_type: str = ""  # "read", "download", "share"
    access_time: datetime = field(default_factory=datetime.utcnow)
    ip_address: str = ""
    user_agent: str = ""

    # Authorization
    was_authorized: bool = True
    security_level: SecurityLevel = SecurityLevel.PUBLIC


@dataclass
class ContentFingerprint:
    """Fingerprint of content for plagiarism detection"""
    fingerprint_id: str
    content_id: str

    # Fingerprint data
    ngrams: List[str] = field(default_factory=list)  # Character n-grams
    sentence_hashes: List[str] = field(default_factory=list)  # Sentence hashes
    paragraph_signatures: List[str] = field(default_factory=list)

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)
    version: int = 1


class CopyrightRegistrar:
    """
    Register and manage copyrights

    Features:
    - Copyright registration
    - Certificate generation
    - Blockchain verification
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def register_copyright(
        self,
        content_id: str,
        author_id: int,
        content: str,
        title: str,
        author_name: str,
        work_type: str = "novel"
    ) -> CopyrightCertificate:
        """Register copyright for content"""
        # Generate content hash
        content_hash = await self._generate_content_hash(content)

        # Generate content signature
        content_signature = await self._generate_signature(content, author_id)

        # Generate registration number
        registration_number = await self._generate_registration_number()

        certificate = CopyrightCertificate(
            certificate_id=f"cert_{random.randint(1000, 9999)}",
            content_id=content_id,
            author_id=author_id,
            registration_date=datetime.utcnow(),
            registration_number=registration_number,
            status=CopyrightStatus.REGISTERED,
            content_hash=content_hash,
            content_signature=content_signature,
            title=title,
            author_name=author_name,
            work_type=work_type,
            exclusive_rights=[
                "reproduction",
                "distribution",
                "derivative_works",
                "public_performance",
                "digital_transmission"
            ]
        )

        return certificate

    async def _generate_content_hash(self, content: str) -> str:
        """Generate SHA-256 hash of content"""
        return hashlib.sha256(content.encode()).hexdigest()

    async def _generate_signature(self, content: str, author_id: int) -> str:
        """Generate digital signature"""
        data = f"{content}:{author_id}:{datetime.utcnow().isoformat()}"
        return hashlib.sha512(data.encode()).hexdigest()

    async def _generate_registration_number(self) -> str:
        """Generate unique registration number"""
        timestamp = datetime.utcnow().strftime("%Y%m%d")
        unique = random.randint(10000, 99999)
        return f"REG-{timestamp}-{unique}"

    async def verify_ownership(
        self,
        certificate: CopyrightCertificate,
        claimed_content: str
    ) -> bool:
        """Verify content ownership"""
        current_hash = await self._generate_content_hash(claimed_content)
        return current_hash == certificate.content_hash


class WatermarkEmbedder:
    """
    Embed watermarks in content

    Features:
    - Visible watermarking
    - Invisible watermarking
    - Steganography
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def embed_watermark(
        self,
        content_id: str,
        content: str,
        watermark_type: WatermarkType,
        owner_id: int
    ) -> ContentWatermark:
        """Embed watermark in content"""
        watermark_data = ""

        if watermark_type == WatermarkType.VISIBLE:
            watermark_data = await self._embed_visible_watermark(content, owner_id)
        elif watermark_type == WatermarkType.INVISIBLE:
            watermark_data = await self._embed_invisible_watermark(content, owner_id)
        elif watermark_type == WatermarkType.FINGERPRINT:
            watermark_data = await self._generate_fingerprint(content, owner_id)
        elif watermark_type == WatermarkType.BLOCKCHAIN:
            watermark_data = await self._generate_blockchain_ref(content, owner_id)

        watermark = ContentWatermark(
            watermark_id=f"wm_{random.randint(1000, 9999)}",
            content_id=content_id,
            watermark_type=watermark_type,
            watermark_data=watermark_data,
            robustness=0.7
        )

        return watermark

    async def _embed_visible_watermark(self, content: str, owner_id: int) -> str:
        """Embed visible watermark"""
        watermark_text = f"\n\n© Copyright {datetime.utcnow().year}. All rights reserved. Owner ID: {owner_id}"
        return watermark_text

    async def _embed_invisible_watermark(self, content: str, owner_id: int) -> str:
        """Embed invisible watermark using zero-width characters"""
        # Encode owner ID in zero-width characters
        owner_str = str(owner_id)
        binary = bin(int(owner_str))[2:].zfill(8)

        # Use zero-width spaces for bits
        watermark_chars = []
        for bit in binary:
            if bit == '0':
                watermark_chars.append('\u200B')  # Zero-width space
            else:
                watermark_chars.append('\u200C')  # Zero-width non-joiner

        return ''.join(watermark_chars)

    async def _generate_fingerprint(self, content: str, owner_id: int) -> str:
        """Generate unique fingerprint"""
        data = f"{content[:100]}:{owner_id}:{datetime.utcnow().timestamp()}"
        return hashlib.md5(data.encode()).hexdigest()

    async def _generate_blockchain_ref(self, content: str, owner_id: int) -> str:
        """Generate blockchain reference"""
        content_hash = hashlib.sha256(content.encode()).hexdigest()
        timestamp = datetime.utcnow().timestamp()
        return f"bc:{content_hash[:16]}:{int(timestamp)}"

    async def detect_watermark(
        self,
        content: str,
        watermark_type: WatermarkType
    ) -> Optional[str]:
        """Detect watermark in content"""
        if watermark_type == WatermarkType.INVISIBLE:
            return await self._detect_invisible_watermark(content)
        elif watermark_type == WatermarkType.FINGERPRINT:
            return await self._detect_fingerprint(content)

        return None

    async def _detect_invisible_watermark(self, content: str) -> Optional[str]:
        """Detect invisible zero-width watermark"""
        # Extract zero-width characters
        zero_width_chars = []
        for char in content:
            if char in ['\u200B', '\u200C']:
                zero_width_chars.append(char)

        if len(zero_width_chars) < 8:
            return None

        # Convert back to binary
        binary = ''.join(['0' if c == '\u200B' else '1' for c in zero_width_chars[:8]])

        try:
            owner_id = str(int(binary, 2))
            return owner_id
        except:
            return None

    async def _detect_fingerprint(self, content: str) -> Optional[str]:
        """Detect fingerprint"""
        fingerprint = hashlib.md5(content[:100].encode()).hexdigest()
        return fingerprint


class PiracyDetector:
    """
    Detect piracy and unauthorized content

    Features:
    - Similarity detection
    - Plagiarism detection
    - Source tracking
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def detect_piracy(
        self,
        original_content: str,
        suspected_content: str,
        threshold: float = 0.7
    ) -> PiracyDetection:
        """Detect if content is pirated"""
        similarity = await self._calculate_similarity(original_content, suspected_content)

        detection = PiracyDetection(
            detection_id=f"piracy_{random.randint(1000, 9999)}",
            content_id="",  # Will be set by caller
            similarity_score=similarity,
            is_pirated=similarity >= threshold,
            confidence=min(1.0, similarity + 0.1)
        )

        if detection.is_pirated:
            detection.matched_sections = await self._find_matched_sections(
                original_content,
                suspected_content
            )

        return detection

    async def _calculate_similarity(self, content_a: str, content_b: str) -> float:
        """Calculate content similarity (0-1)"""
        # Simple similarity using n-gram overlap
        def get_ngrams(text: str, n: int = 3) -> Set[str]:
            words = text.lower().split()
            ngrams = set()
            for i in range(len(words) - n + 1):
                ngram = ' '.join(words[i:i+n])
                ngrams.add(ngram)
            return ngrams

        ngrams_a = get_ngrams(content_a)
        ngrams_b = get_ngrams(content_b)

        if not ngrams_a or not ngrams_b:
            return 0.0

        intersection = ngrams_a & ngrams_b
        union = ngrams_a | ngrams_b

        return len(intersection) / len(union)

    async def _find_matched_sections(
        self,
        original: str,
        suspected: str
    ) -> List[Dict[str, Any]]:
        """Find matching sections between texts"""
        matches = []

        # Split into paragraphs
        original_paras = original.split('\n\n')
        suspected_paras = suspected.split('\n\n')

        for i, para_a in enumerate(original_paras):
            for j, para_b in enumerate(suspected_paras):
                similarity = await self._calculate_similarity(para_a, para_b)

                if similarity > 0.5:
                    matches.append({
                        'original_paragraph': i,
                        'suspected_paragraph': j,
                        'similarity': similarity,
                        'original_text': para_a[:100] + "...",
                        'suspected_text': para_b[:100] + "..."
                    })

        return matches[:5]  # Top 5 matches


class ContentSecurityManager:
    """
    Manage content security and access control

    Features:
    - Access control
    - Security logging
    - Threat monitoring
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def check_access_permission(
        self,
        content_id: str,
        user_id: int,
        required_level: SecurityLevel,
        user_subscriptions: List[str]
    ) -> bool:
        """Check if user has access permission"""
        if required_level == SecurityLevel.PUBLIC:
            return True

        if required_level == SecurityLevel.REGISTERED_ONLY:
            return user_id > 0  # User is logged in

        if required_level == SecurityLevel.SUBSCRIBERS_ONLY:
            return "premium" in user_subscriptions or "vip" in user_subscriptions

        if required_level == SecurityLevel.PREMIUM:
            return "premium" in user_subscriptions

        if required_level == SecurityLevel.RESTRICTED:
            return "admin" in user_subscriptions

        return False

    async def log_access(
        self,
        content_id: str,
        user_id: int,
        access_type: str,
        ip_address: str = "",
        user_agent: str = "",
        was_authorized: bool = True
    ) -> AccessLog:
        """Log content access"""
        log = AccessLog(
            log_id=f"access_{random.randint(1000, 9999)}",
            content_id=content_id,
            user_id=user_id,
            access_type=access_type,
            ip_address=ip_address,
            user_agent=user_agent,
            was_authorized=was_authorized
        )

        return log

    async def detect_suspicious_activity(
        self,
        access_logs: List[AccessLog]
    ) -> List[SecurityIncident]:
        """Detect suspicious access patterns"""
        incidents = []

        # Check for multiple failed access attempts
        failed_attempts = [log for log in access_logs if not log.was_authorized]

        if len(failed_attempts) > 5:
            incident = SecurityIncident(
                incident_id=f"incident_{random.randint(1000, 9999)}",
                content_id=failed_attempts[0].content_id,
                threat_level=ThreatLevel.HIGH,
                incident_type="multiple_failed_access",
                description=f"Multiple failed access attempts: {len(failed_attempts)}",
                evidence=[f"Failed attempts from {len(set(log.user_id for log in failed_attempts))} users"]
            )
            incidents.append(incident)

        # Check for rapid downloads
        downloads = [log for log in access_logs if log.access_type == "download"]

        if len(downloads) > 20:
            incident = SecurityIncident(
                incident_id=f"incident_{random.randint(1000, 9999)}",
                content_id=downloads[0].content_id,
                threat_level=ThreatLevel.MEDIUM,
                incident_type="rapid_downloads",
                description=f"Rapid download activity: {len(downloads)} downloads",
                evidence=[f"Download rate: {len(downloads)} in recent period"]
            )
            incidents.append(incident)

        return incidents


class FingerprintGenerator:
    """
    Generate content fingerprints for plagiarism detection

    Features:
    - N-gram generation
    - Sentence hashing
    - Paragraph signatures
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def generate_fingerprint(
        self,
        content_id: str,
        content: str
    ) -> ContentFingerprint:
        """Generate content fingerprint"""
        ngrams = await self._generate_ngrams(content, n=5)
        sentence_hashes = await self._generate_sentence_hashes(content)
        paragraph_signatures = await self._generate_paragraph_signatures(content)

        fingerprint = ContentFingerprint(
            fingerprint_id=f"fp_{random.randint(1000, 9999)}",
            content_id=content_id,
            ngrams=ngrams[:100],  # Store first 100 n-grams
            sentence_hashes=sentence_hashes,
            paragraph_signatures=paragraph_signatures
        )

        return fingerprint

    async def _generate_ngrams(self, content: str, n: int = 5) -> List[str]:
        """Generate character n-grams"""
        words = content.lower().split()
        ngrams = []

        for i in range(len(words) - n + 1):
            ngram = ' '.join(words[i:i+n])
            ngrams.append(ngram)

        return ngrams

    async def _generate_sentence_hashes(self, content: str) -> List[str]:
        """Generate hashes for each sentence"""
        sentences = re.split(r'[.!?]+', content)
        hashes = []

        for sentence in sentences:
            if sentence.strip():
                sentence_hash = hashlib.md5(sentence.strip().encode()).hexdigest()
                hashes.append(sentence_hash)

        return hashes

    async def _generate_paragraph_signatures(self, content: str) -> List[str]:
        """Generate signatures for each paragraph"""
        paragraphs = content.split('\n\n')
        signatures = []

        for para in paragraphs:
            if para.strip():
                # Use first 100 chars as signature
                signature = para.strip()[:100]
                signatures.append(signature)

        return signatures


class CopyrightProtectionSystem:
    """
    Main copyright protection and content security system

    Features:
    - Copyright registration
    - Watermark embedding
    - Piracy detection
    - Access control
    - Security monitoring
    """

    def __init__(self, db: AsyncSession):
        self.db = db
        self.registrar = CopyrightRegistrar(db)
        self.watermark_embedder = WatermarkEmbedder(db)
        self.piracy_detector = PiracyDetector(db)
        self.security_manager = ContentSecurityManager(db)
        self.fingerprint_generator = FingerprintGenerator(db)

    async def register_copyright(
        self,
        content_id: str,
        author_id: int,
        content: str,
        title: str,
        author_name: str,
        work_type: str = "novel"
    ) -> CopyrightCertificate:
        """Register copyright for content"""
        return await self.registrar.register_copyright(
            content_id=content_id,
            author_id=author_id,
            content=content,
            title=title,
            author_name=author_name,
            work_type=work_type
        )

    async def embed_watermark(
        self,
        content_id: str,
        content: str,
        watermark_type: WatermarkType,
        owner_id: int
    ) -> ContentWatermark:
        """Embed watermark in content"""
        return await self.watermark_embedder.embed_watermark(
            content_id=content_id,
            content=content,
            watermark_type=watermark_type,
            owner_id=owner_id
        )

    async def detect_piracy(
        self,
        original_content: str,
        suspected_content: str,
        threshold: float = 0.7
    ) -> PiracyDetection:
        """Detect piracy"""
        return await self.piracy_detector.detect_piracy(
            original_content=original_content,
            suspected_content=suspected_content,
            threshold=threshold
        )

    async def check_access_permission(
        self,
        content_id: str,
        user_id: int,
        required_level: SecurityLevel,
        user_subscriptions: List[str]
    ) -> bool:
        """Check access permission"""
        return await self.security_manager.check_access_permission(
            content_id=content_id,
            user_id=user_id,
            required_level=required_level,
            user_subscriptions=user_subscriptions
        )

    async def log_access(
        self,
        content_id: str,
        user_id: int,
        access_type: str,
        ip_address: str = "",
        user_agent: str = "",
        was_authorized: bool = True
    ) -> AccessLog:
        """Log access attempt"""
        return await self.security_manager.log_access(
            content_id=content_id,
            user_id=user_id,
            access_type=access_type,
            ip_address=ip_address,
            user_agent=user_agent,
            was_authorized=was_authorized
        )

    async def detect_suspicious_activity(
        self,
        access_logs: List[AccessLog]
    ) -> List[SecurityIncident]:
        """Detect suspicious activity"""
        return await self.security_manager.detect_suspicious_activity(access_logs)

    async def generate_content_fingerprint(
        self,
        content_id: str,
        content: str
    ) -> ContentFingerprint:
        """Generate content fingerprint"""
        return await self.fingerprint_generator.generate_fingerprint(
            content_id=content_id,
            content=content
        )

    async def verify_ownership(
        self,
        certificate: CopyrightCertificate,
        claimed_content: str
    ) -> bool:
        """Verify content ownership"""
        return await self.registrar.verify_ownership(
            certificate=certificate,
            claimed_content=claimed_content
        )

    async def detect_watermark(
        self,
        content: str,
        watermark_type: WatermarkType
    ) -> Optional[str]:
        """Detect watermark in content"""
        return await self.watermark_embedder.detect_watermark(
            content=content,
            watermark_type=watermark_type
        )
