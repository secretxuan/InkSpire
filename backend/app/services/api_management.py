"""
API Management and Developer Platform

This system provides comprehensive API management including
key management, rate limiting, OAuth 2.0, webhooks, and developer portal.
"""

from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from datetime import datetime, date, timedelta
from enum import Enum
import json
import secrets
import hashlib
from collections import deque
from decimal import Decimal

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, func, desc


class ApiKeyStatus(str, Enum):
    """API key status"""
    ACTIVE = "active"
    INACTIVE = "inactive"
    REVOKED = "revoked"
    EXPIRED = "expired"
    SUSPENDED = "suspended"


class ApiKeyScope(str, Enum):
    """API key scopes/permissions"""
    READ_NOVELS = "read:novels"
    WRITE_NOVELS = "write:novels"
    DELETE_NOVELS = "delete:novels"
    READ_ANALYTICS = "read:analytics"
    MANAGE_WEBHOOKS = "manage:webhooks"
    MANAGE_KEYS = "manage:keys"
    ADMIN = "admin"


class RateLimitScope(str, Enum):
    """Rate limit scopes"""
    GLOBAL = "global"
    PER_KEY = "per_key"
    PER_USER = "per_user"
    PER_ENDPOINT = "per_endpoint"


class OAuthGrantType(str, Enum):
    """OAuth grant types"""
    AUTHORIZATION_CODE = "authorization_code"
    CLIENT_CREDENTIALS = "client_credentials"
    REFRESH_TOKEN = "refresh_token"
    IMPLICIT = "implicit"


class WebhookStatus(str, Enum):
    """Webhook status"""
    ACTIVE = "active"
    INACTIVE = "inactive"
    FAILED = "failed"
    DISABLED = "disabled"


class WebhookEvent(str, Enum):
    """Webhook event types"""
    NOVEL_CREATED = "novel.created"
    NOVEL_UPDATED = "novel.updated"
    NOVEL_DELETED = "novel.deleted"
    NOVEL_PUBLISHED = "novel.published"
    CHAPTER_CREATED = "chapter.created"
    CHAPTER_UPDATED = "chapter.updated"
    COMMENT_CREATED = "comment.created"
    USER_SUBSCRIBED = "user.subscribed"
    PAYMENT_RECEIVED = "payment.received"


@dataclass
class ApiKey:
    """API key"""
    id: int
    user_id: int
    key_id: str  # Public key identifier
    key_secret: str  # Secret key (hashed)
    name: str
    scopes: List[ApiKeyScope]
    status: ApiKeyStatus
    rate_limit_tier: str = "standard"  # free, standard, premium, enterprise

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)
    last_used_at: Optional[datetime] = None
    expires_at: Optional[datetime] = None
    revoked_at: Optional[datetime] = None

    # Usage tracking
    total_calls: int = 0
    calls_this_month: int = 0
    calls_today: int = 0

    # IP restrictions
    allowed_ips: List[str] = field(default_factory=list)

    # Notes
    description: str = ""


@dataclass
class ApiKeyUsage:
    """API key usage statistics"""
    key_id: str
    date: date

    # Call statistics
    total_calls: int = 0
    successful_calls: int = 0
    failed_calls: int = 0

    # Response times
    avg_response_time_ms: float = 0.0
    p95_response_time_ms: float = 0.0
    p99_response_time_ms: float = 0.0

    # Endpoint breakdown
    endpoint_calls: Dict[str, int] = field(default_factory=dict)

    # Error breakdown
    error_codes: Dict[str, int] = field(default_factory=dict)


@dataclass
class RateLimit:
    """Rate limit configuration"""
    scope: RateLimitScope
    scope_id: Optional[str]  # key_id, user_id, or endpoint

    requests_per_minute: int = 60
    requests_per_hour: int = 1000
    requests_per_day: int = 10000

    # Advanced settings
    burst_allowance: int = 10  # Allow short bursts
    refill_rate: float = 1.0  # Tokens per second


@dataclass
class RateLimitState:
    """Rate limit state"""
    limit_id: str
    tokens: float  # Current token count
    last_refill: datetime

    # Statistics
    total_requests: int = 0
    rejected_requests: int = 0


@dataclass
class OAuthClient:
    """OAuth 2.0 client application"""
    id: int
    user_id: int
    client_id: str
    client_secret: str  # Hashed
    name: str
    description: str = ""

    # OAuth settings
    redirect_uris: List[str] = field(default_factory=list)
    grant_types: List[OAuthGrantType] = field(default_factory=list)
    scopes: List[ApiKeyScope] = field(default_factory=list)

    # Status
    is_active: bool = True
    created_at: datetime = field(default_factory=datetime.utcnow)

    # Usage
    authorization_count: int = 0


@dataclass
class OAuthToken:
    """OAuth token"""
    id: int
    client_id: str
    user_id: Optional[int]  # Null for client credentials
    token_type: str  # access_token, refresh_token
    token: str  # Hashed

    scopes: List[ApiKeyScope]
    expires_at: datetime

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)
    revoked_at: Optional[datetime] = None


@dataclass
class Webhook:
    """Webhook configuration"""
    id: int
    user_id: int
    url: str
    name: str
    events: List[WebhookEvent]
    status: WebhookStatus

    # Security
    secret: str  # HMAC signing secret

    # Configuration
    retry_attempts: int = 3
    timeout_seconds: int = 30

    # Statistics
    total_deliveries: int = 0
    successful_deliveries: int = 0
    failed_deliveries: int = 0
    last_delivery_at: Optional[datetime] = None

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class WebhookDelivery:
    """Webhook delivery attempt"""
    id: int
    webhook_id: int
    event_type: WebhookEvent
    payload: Dict[str, Any]

    # Delivery info
    attempt_number: int
    status_code: Optional[int] = None
    response_body: Optional[str] = None

    # Timing
    created_at: datetime = field(default_factory=datetime.utcnow)
    delivered_at: Optional[datetime] = None

    # Result
    success: bool = False
    error_message: Optional[str] = None


class ApiKeyManager:
    """
    Manage API keys

    Features:
    - Key generation
    - Key validation
    - Key rotation
    - Access control
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    def generate_key_pair(self) -> Tuple[str, str]:
        """
        Generate API key pair

        Returns:
            (key_id, key_secret)
        """
        # Generate key identifier (public)
        key_id = f"ink_{secrets.token_urlsafe(16)}"

        # Generate secret key (private)
        key_secret = f"ink_sec_{secrets.token_urlsafe(32)}"

        return key_id, key_secret

    def hash_secret(self, secret: str) -> str:
        """
        Hash secret key

        Args:
            secret: Secret key

        Returns:
            Hashed secret
        """
        return hashlib.sha256(secret.encode()).hexdigest()

    async def create_key(
        self,
        user_id: int,
        name: str,
        scopes: List[ApiKeyScope],
        rate_limit_tier: str = "standard",
        expires_days: Optional[int] = None
    ) -> ApiKey:
        """
        Create API key

        Args:
            user_id: User ID
            name: Key name
            scopes: Key permissions
            rate_limit_tier: Rate limit tier
            expires_days: Days until expiry

        Returns:
            Created API key
        """
        key_id, key_secret = self.generate_key_pair()

        # Calculate expiry
        expires_at = None
        if expires_days:
            expires_at = datetime.utcnow() + timedelta(days=expires_days)

        key = ApiKey(
            id=0,
            user_id=user_id,
            key_id=key_id,
            key_secret=self.hash_secret(key_secret),
            name=name,
            scopes=scopes,
            status=ApiKeyStatus.ACTIVE,
            rate_limit_tier=rate_limit_tier,
            expires_at=expires_at
        )

        # In production, save to database
        # Return with unhashed secret for one-time display
        key.key_secret = key_secret

        return key

    async def validate_key(
        self,
        key_id: str,
        key_secret: str
    ) -> Optional[ApiKey]:
        """
        Validate API key

        Args:
            key_id: Key identifier
            key_secret: Secret key

        Returns:
            API key if valid, None otherwise
        """
        # In production, query database and verify
        return None

    async def revoke_key(
        self,
        key_id: str,
        user_id: int
    ) -> bool:
        """
        Revoke API key

        Args:
            key_id: Key identifier
            user_id: User ID

        Returns:
            True if revoked
        """
        # In production, update database
        return True

    async def list_keys(
        self,
        user_id: int
    ) -> List[ApiKey]:
        """
        List user's API keys

        Args:
            user_id: User ID

        Returns:
            List of API keys
        """
        # In production, query database
        return []


class RateLimiter:
    """
    Rate limiting engine

    Features:
    - Token bucket algorithm
    - Sliding window
    - Hierarchical limits
    - Burst handling
    """

    def __init__(self, db: AsyncSession):
        self.db = db
        self.states: Dict[str, RateLimitState] = {}
        self.limits: Dict[str, RateLimit] = {}

    def get_limit_id(
        self,
        scope: RateLimitScope,
        scope_id: Optional[str]
    ) -> str:
        """
        Get limit identifier

        Args:
            scope: Rate limit scope
            scope_id: Scope identifier

        Returns:
            Limit ID
        """
        return f"{scope.value}:{scope_id or 'global'}"

    async def check_rate_limit(
        self,
        scope: RateLimitScope,
        scope_id: Optional[str] = None,
        tokens: int = 1
    ) -> Tuple[bool, Dict[str, Any]]:
        """
        Check and consume rate limit

        Args:
            scope: Rate limit scope
            scope_id: Scope identifier
            tokens: Tokens to consume

        Returns:
            (allowed, rate_limit_info)
        """
        limit_id = self.get_limit_id(scope, scope_id)

        # Get or create state
        if limit_id not in self.states:
            self.states[limit_id] = RateLimitState(
                limit_id=limit_id,
                tokens=1000.0,  # Default
                last_refill=datetime.utcnow()
            )

        state = self.states[limit_id]

        # Refill tokens based on time passed
        now = datetime.utcnow()
        time_passed = (now - state.last_refill).total_seconds()
        tokens_to_add = time_passed * 1.0  # 1 token per second

        state.tokens = min(1000.0, state.tokens + tokens_to_add)
        state.last_refill = now

        # Check if enough tokens
        if state.tokens >= tokens:
            state.tokens -= tokens
            state.total_requests += 1

            return True, {
                "allowed": True,
                "tokens_remaining": int(state.tokens),
                "limit": 1000,
                "reset_at": now + timedelta(seconds=state.tokens)
            }
        else:
            state.rejected_requests += 1

            return False, {
                "allowed": False,
                "tokens_remaining": int(state.tokens),
                "limit": 1000,
                "reset_at": now + timedelta(seconds=state.tokens)
            }

    async def get_rate_limit_status(
        self,
        scope: RateLimitScope,
        scope_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Get current rate limit status

        Args:
            scope: Rate limit scope
            scope_id: Scope identifier

        Returns:
            Rate limit status
        """
        limit_id = self.get_limit_id(scope, scope_id)

        if limit_id not in self.states:
            return {
                "limit": 1000,
                "remaining": 1000,
                "reset_at": datetime.utcnow()
            }

        state = self.states[limit_id]

        return {
            "limit": 1000,
            "remaining": int(state.tokens),
            "reset_at": state.last_refill + timedelta(seconds=state.tokens),
            "total_requests": state.total_requests,
            "rejected_requests": state.rejected_requests
        }


class OAuthServer:
    """
    OAuth 2.0 authorization server

    Features:
    - Authorization code flow
    - Client credentials flow
    - Token issuance
    - Token refresh
    - Token revocation
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    def generate_client_id(self) -> str:
        """
        Generate OAuth client ID

        Returns:
            Client ID
        """
        return f"client_{secrets.token_urlsafe(16)}"

    def generate_client_secret(self) -> str:
        """
        Generate OAuth client secret

        Returns:
            Client secret
        """
        return secrets.token_urlsafe(32)

    async def register_client(
        self,
        user_id: int,
        name: str,
        redirect_uris: List[str],
        grant_types: List[OAuthGrantType],
        scopes: List[ApiKeyScope]
    ) -> OAuthClient:
        """
        Register OAuth client

        Args:
            user_id: User ID
            name: Client name
            redirect_uris: Redirect URIs
            grant_types: Allowed grant types
            scopes: Allowed scopes

        Returns:
            Registered client
        """
        client_id = self.generate_client_id()
        client_secret = self.generate_client_secret()

        client = OAuthClient(
            id=0,
            user_id=user_id,
            client_id=client_id,
            client_secret=client_secret,  # Will be hashed in production
            name=name,
            redirect_uris=redirect_uris,
            grant_types=grant_types,
            scopes=scopes
        )

        # In production, save to database
        return client

    async def issue_token(
        self,
        client_id: str,
        grant_type: OAuthGrantType,
        scopes: List[ApiKeyScope],
        user_id: Optional[int] = None
    ) -> OAuthToken:
        """
        Issue OAuth token

        Args:
            client_id: Client ID
            grant_type: Grant type
            scopes: Requested scopes
            user_id: User ID (for authorization code flow)

        Returns:
            OAuth token
        """
        # Generate access token
        access_token = f"access_{secrets.token_urlsafe(32)}"

        # Set expiry (1 hour default)
        expires_at = datetime.utcnow() + timedelta(hours=1)

        token = OAuthToken(
            id=0,
            client_id=client_id,
            user_id=user_id,
            token_type="access_token",
            token=access_token,
            scopes=scopes,
            expires_at=expires_at
        )

        # In production, save to database
        return token

    async def validate_token(
        self,
        token: str
    ) -> Optional[OAuthToken]:
        """
        Validate OAuth token

        Args:
            token: Access token

        Returns:
            Token data if valid
        """
        # In production, query database
        return None

    async def revoke_token(
        self,
        token: str
    ) -> bool:
        """
        Revoke OAuth token

        Args:
            token: Token to revoke

        Returns:
            True if revoked
        """
        # In production, update database
        return True


class WebhookManager:
    """
    Manage webhooks

    Features:
    - Webhook registration
    - Event delivery
    - Retry logic
    - Signature verification
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    def generate_webhook_secret(self) -> str:
        """
        Generate webhook secret

        Returns:
            Webhook secret
        """
        return f"whsec_{secrets.token_urlsafe(32)}"

    async def create_webhook(
        self,
        user_id: int,
        url: str,
        name: str,
        events: List[WebhookEvent]
    ) -> Webhook:
        """
        Create webhook

        Args:
            user_id: User ID
            url: Webhook URL
            name: Webhook name
            events: Events to subscribe

        Returns:
            Created webhook
        """
        secret = self.generate_webhook_secret()

        webhook = Webhook(
            id=0,
            user_id=user_id,
            url=url,
            name=name,
            events=events,
            status=WebhookStatus.ACTIVE,
            secret=secret
        )

        # In production, save to database
        return webhook

    async def deliver_event(
        self,
        webhook_id: int,
        event_type: WebhookEvent,
        payload: Dict[str, Any]
    ) -> WebhookDelivery:
        """
        Deliver webhook event

        Args:
            webhook_id: Webhook ID
            event_type: Event type
            payload: Event payload

        Returns:
            Delivery record
        """
        delivery = WebhookDelivery(
            id=0,
            webhook_id=webhook_id,
            event_type=event_type,
            payload=payload,
            attempt_number=1
        )

        # In production, send HTTP request
        # Update delivery status

        return delivery

    async def verify_signature(
        self,
        payload: str,
        signature: str,
        secret: str
    ) -> bool:
        """
        Verify webhook signature

        Args:
            payload: Raw payload
            signature: Signature header
            secret: Webhook secret

        Returns:
            True if signature valid
        """
        # In production, compute HMAC and compare
        return True

    async def retry_failed_delivery(
        self,
        delivery_id: int
    ) -> bool:
        """
        Retry failed webhook delivery

        Args:
            delivery_id: Delivery ID

        Returns:
            True if retry scheduled
        """
        # In production, schedule retry
        return True


class ApiAnalytics:
    """
    API usage analytics

    Features:
    - Usage statistics
    - Performance metrics
    - Error tracking
    - Billing metrics
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def record_api_call(
        self,
        key_id: str,
        endpoint: str,
        status_code: int,
        response_time_ms: float
    ) -> None:
        """
        Record API call

        Args:
            key_id: API key ID
            endpoint: API endpoint
            status_code: HTTP status code
            response_time_ms: Response time
        """
        # In production, record analytics
        pass

    async def get_key_usage(
        self,
        key_id: str,
        days: int = 30
    ) -> List[ApiKeyUsage]:
        """
        Get API key usage

        Args:
            key_id: Key ID
            days: Number of days

        Returns:
            Usage statistics
        """
        # In production, query database
        return []

    async def get_top_endpoints(
        self,
        days: int = 7,
        limit: int = 10
    ) -> List[Tuple[str, int]]:
        """
        Get top endpoints by call count

        Args:
            days: Number of days
            limit: Max results

        Returns:
            List of (endpoint, call_count)
        """
        # In production, aggregate analytics
        return []

    async def get_error_rate(
        self,
        days: int = 7
    ) -> Dict[str, float]:
        """
        Get error rate by endpoint

        Args:
            days: Number of days

        Returns:
            Error rates
        """
        # In production, calculate error rates
        return {}


class ApiManagementSystem:
    """
    Main API management system

    Features:
    - Unified API management
    - Developer portal
    - API monetization
    - Compliance and audit
    """

    def __init__(self, db: AsyncSession):
        self.db = db
        self.keys = ApiKeyManager(db)
        self.rate_limiter = RateLimiter(db)
        self.oauth = OAuthServer(db)
        self.webhooks = WebhookManager(db)
        self.analytics = ApiAnalytics(db)

    async def create_api_key(
        self,
        user_id: int,
        name: str,
        scopes: List[ApiKeyScope],
        tier: str = "standard"
    ) -> ApiKey:
        """
        Create API key

        Args:
            user_id: User ID
            name: Key name
            scopes: Key permissions
            tier: Rate limit tier

        Returns:
            Created API key
        """
        return await self.keys.create_key(
            user_id=user_id,
            name=name,
            scopes=scopes,
            rate_limit_tier=tier
        )

    async def validate_and_consume(
        self,
        key_id: str,
        key_secret: str,
        endpoint: str,
        scopes_required: List[ApiKeyScope] = None
    ) -> Tuple[bool, Optional[ApiKey], Dict[str, Any]]:
        """
        Validate API key and consume rate limit

        Args:
            key_id: Key ID
            key_secret: Secret key
            endpoint: API endpoint
            scopes_required: Required scopes

        Returns:
            (is_valid, api_key, rate_limit_info)
        """
        # Validate key
        key = await self.keys.validate_key(key_id, key_secret)
        if not key:
            return False, None, {"error": "Invalid API key"}

        # Check scopes
        if scopes_required:
            has_scopes = all(scope in key.scopes for scope in scopes_required)
            if not has_scopes:
                return False, key, {"error": "Insufficient permissions"}

        # Check rate limit
        allowed, limit_info = await self.rate_limiter.check_rate_limit(
            scope=RateLimitScope.PER_KEY,
            scope_id=key_id
        )

        if not allowed:
            return False, key, limit_info

        return True, key, limit_info

    async def register_oauth_client(
        self,
        user_id: int,
        name: str,
        redirect_uris: List[str],
        grant_types: List[OAuthGrantType],
        scopes: List[ApiKeyScope]
    ) -> OAuthClient:
        """
        Register OAuth client

        Args:
            user_id: User ID
            name: Client name
            redirect_uris: Redirect URIs
            grant_types: Grant types
            scopes: Allowed scopes

        Returns:
            Registered client
        """
        return await self.oauth.register_client(
            user_id=user_id,
            name=name,
            redirect_uris=redirect_uris,
            grant_types=grant_types,
            scopes=scopes
        )

    async def create_webhook(
        self,
        user_id: int,
        url: str,
        name: str,
        events: List[WebhookEvent]
    ) -> Webhook:
        """
        Create webhook

        Args:
            user_id: User ID
            url: Webhook URL
            name: Webhook name
            events: Events to subscribe

        Returns:
            Created webhook
        """
        return await self.webhooks.create_webhook(
            user_id=user_id,
            url=url,
            name=name,
            events=events
        )

    async def get_api_usage_report(
        self,
        user_id: int,
        days: int = 30
    ) -> Dict[str, Any]:
        """
        Get API usage report

        Args:
            user_id: User ID
            days: Number of days

        Returns:
            Usage report
        """
        # Get user's keys
        keys = await self.keys.list_keys(user_id)

        # Aggregate usage
        total_calls = 0
        key_usage = []

        for key in keys:
            usage = await self.analytics.get_key_usage(key.key_id, days)
            key_usage.append({
                "key_id": key.key_id,
                "key_name": key.name,
                "usage": usage
            })

            total_calls += sum(u.total_calls for u in usage)

        return {
            "period_days": days,
            "total_calls": total_calls,
            "keys": key_usage,
            "top_endpoints": await self.analytics.get_top_endpoints(days)
        }
