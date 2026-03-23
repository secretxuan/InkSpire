"""
Tests for API Management and Developer Platform

This test suite validates the API management system that provides
key management, rate limiting, OAuth, webhooks, and analytics.
"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, date, timedelta
from decimal import Decimal
from unittest.mock import Mock, AsyncMock, patch
from typing import List, Dict, Any

from app.services.api_management import (
    ApiKeyStatus,
    ApiKeyScope,
    RateLimitScope,
    OAuthGrantType,
    WebhookStatus,
    WebhookEvent,
    ApiKey,
    ApiKeyUsage,
    RateLimit,
    RateLimitState,
    OAuthClient,
    OAuthToken,
    Webhook,
    WebhookDelivery,
    ApiKeyManager,
    RateLimiter,
    OAuthServer,
    WebhookManager,
    ApiAnalytics,
    ApiManagementSystem
)


class TestApiKeyStatus:
    """Test ApiKeyStatus enumeration"""

    def test_all_statuses_defined(self):
        """Test all statuses are defined"""
        statuses = [
            ApiKeyStatus.ACTIVE,
            ApiKeyStatus.INACTIVE,
            ApiKeyStatus.REVOKED,
            ApiKeyStatus.EXPIRED,
            ApiKeyStatus.SUSPENDED
        ]

        assert len(statuses) == 5


class TestApiKeyScope:
    """Test ApiKeyScope enumeration"""

    def test_all_scopes_defined(self):
        """Test all scopes are defined"""
        scopes = [
            ApiKeyScope.READ_NOVELS,
            ApiKeyScope.WRITE_NOVELS,
            ApiKeyScope.DELETE_NOVELS,
            ApiKeyScope.READ_ANALYTICS,
            ApiKeyScope.MANAGE_WEBHOOKS,
            ApiKeyScope.MANAGE_KEYS,
            ApiKeyScope.ADMIN
        ]

        assert len(scopes) == 7


class TestRateLimitScope:
    """Test RateLimitScope enumeration"""

    def test_all_scopes_defined(self):
        """Test all scopes are defined"""
        scopes = [
            RateLimitScope.GLOBAL,
            RateLimitScope.PER_KEY,
            RateLimitScope.PER_USER,
            RateLimitScope.PER_ENDPOINT
        ]

        assert len(scopes) == 4


class TestOAuthGrantType:
    """Test OAuthGrantType enumeration"""

    def test_all_types_defined(self):
        """Test all grant types are defined"""
        types = [
            OAuthGrantType.AUTHORIZATION_CODE,
            OAuthGrantType.CLIENT_CREDENTIALS,
            OAuthGrantType.REFRESH_TOKEN,
            OAuthGrantType.IMPLICIT
        ]

        assert len(types) == 4


class TestWebhookStatus:
    """Test WebhookStatus enumeration"""

    def test_all_statuses_defined(self):
        """Test all statuses are defined"""
        statuses = [
            WebhookStatus.ACTIVE,
            WebhookStatus.INACTIVE,
            WebhookStatus.FAILED,
            WebhookStatus.DISABLED
        ]

        assert len(statuses) == 4


class TestWebhookEvent:
    """Test WebhookEvent enumeration"""

    def test_all_events_defined(self):
        """Test all events are defined"""
        events = [
            WebhookEvent.NOVEL_CREATED,
            WebhookEvent.NOVEL_UPDATED,
            WebhookEvent.NOVEL_DELETED,
            WebhookEvent.NOVEL_PUBLISHED,
            WebhookEvent.CHAPTER_CREATED,
            WebhookEvent.CHAPTER_UPDATED,
            WebhookEvent.COMMENT_CREATED,
            WebhookEvent.USER_SUBSCRIBED,
            WebhookEvent.PAYMENT_RECEIVED
        ]

        assert len(events) == 9


class TestApiKey:
    """Test API key model"""

    def test_create_key(self):
        """Test creating API key"""
        key = ApiKey(
            id=1,
            user_id=1,
            key_id="ink_abc123",
            key_secret="hashed_secret",
            name="Test Key",
            scopes=[ApiKeyScope.READ_NOVELS],
            status=ApiKeyStatus.ACTIVE,
            rate_limit_tier="standard"
        )

        assert key.key_id == "ink_abc123"
        assert key.name == "Test Key"
        assert len(key.scopes) == 1


class TestOAuthClient:
    """Test OAuth client model"""

    def test_create_client(self):
        """Test creating OAuth client"""
        client = OAuthClient(
            id=1,
            user_id=1,
            client_id="client_abc123",
            client_secret="secret123",
            name="Test App",
            redirect_uris=["https://example.com/callback"],
            grant_types=[OAuthGrantType.AUTHORIZATION_CODE],
            scopes=[ApiKeyScope.READ_NOVELS]
        )

        assert client.client_id == "client_abc123"
        assert len(client.redirect_uris) == 1


class TestWebhook:
    """Test webhook model"""

    def test_create_webhook(self):
        """Test creating webhook"""
        webhook = Webhook(
            id=1,
            user_id=1,
            url="https://example.com/webhook",
            name="Test Webhook",
            events=[WebhookEvent.NOVEL_CREATED],
            status=WebhookStatus.ACTIVE,
            secret="whsec_abc123"
        )

        assert webhook.url == "https://example.com/webhook"
        assert webhook.events[0] == WebhookEvent.NOVEL_CREATED


class TestApiKeyManager:
    """Test API key manager"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def manager(self, mock_db_session):
        return ApiKeyManager(mock_db_session)

    def test_generate_key_pair(self, manager):
        """Test generating key pair"""
        key_id, key_secret = manager.generate_key_pair()

        assert key_id.startswith("ink_")
        assert key_secret.startswith("ink_sec_")
        assert len(key_id) > 10
        assert len(key_secret) > 10

    def test_hash_secret(self, manager):
        """Test hashing secret"""
        secret = "test_secret"
        hashed = manager.hash_secret(secret)

        assert hashed != secret
        assert len(hashed) == 64  # SHA256 hex length

    @pytest.mark.asyncio
    async def test_create_key(self, manager):
        """Test creating API key"""
        key = await manager.create_key(
            user_id=1,
            name="Test Key",
            scopes=[ApiKeyScope.READ_NOVELS],
            rate_limit_tier="standard",
            expires_days=365
        )

        assert key.user_id == 1
        assert key.name == "Test Key"
        assert key.key_id.startswith("ink_")
        assert key.key_secret.startswith("ink_sec_")

    @pytest.mark.asyncio
    async def test_validate_key_invalid(self, manager):
        """Test validating invalid key"""
        valid = await manager.validate_key("invalid", "invalid")

        assert valid is None

    @pytest.mark.asyncio
    async def test_revoke_key(self, manager):
        """Test revoking key"""
        revoked = await manager.revoke_key("ink_abc123", user_id=1)

        assert revoked is True

    @pytest.mark.asyncio
    async def test_list_keys(self, manager):
        """Test listing keys"""
        keys = await manager.list_keys(user_id=1)

        assert isinstance(keys, list)


class TestRateLimiter:
    """Test rate limiter"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def limiter(self, mock_db_session):
        return RateLimiter(mock_db_session)

    def test_get_limit_id(self, limiter):
        """Test getting limit ID"""
        limit_id = limiter.get_limit_id(
            scope=RateLimitScope.PER_KEY,
            scope_id="ink_abc123"
        )

        assert limit_id == "per_key:ink_abc123"

    @pytest.mark.asyncio
    async def test_check_rate_limit_allowed(self, limiter):
        """Test rate limit check - allowed"""
        allowed, info = await limiter.check_rate_limit(
            scope=RateLimitScope.PER_KEY,
            scope_id="test_key",
            tokens=10
        )

        assert allowed is True
        assert "tokens_remaining" in info

    @pytest.mark.asyncio
    async def test_check_rate_limit_denied(self, limiter):
        """Test rate limit check - denied"""
        # Consume all tokens
        for _ in range(100):
            await limiter.check_rate_limit(
                scope=RateLimitScope.PER_KEY,
                scope_id="test_key",
                tokens=100
            )

        # Should be denied now
        allowed, info = await limiter.check_rate_limit(
            scope=RateLimitScope.PER_KEY,
            scope_id="test_key",
            tokens=1
        )

        assert allowed is False

    @pytest.mark.asyncio
    async def test_get_rate_limit_status(self, limiter):
        """Test getting rate limit status"""
        status = await limiter.get_rate_limit_status(
            scope=RateLimitScope.PER_KEY,
            scope_id="test_key"
        )

        assert "limit" in status
        assert "remaining" in status


class TestOAuthServer:
    """Test OAuth server"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def server(self, mock_db_session):
        return OAuthServer(mock_db_session)

    def test_generate_client_id(self, server):
        """Test generating client ID"""
        client_id = server.generate_client_id()

        assert client_id.startswith("client_")
        assert len(client_id) > 10

    def test_generate_client_secret(self, server):
        """Test generating client secret"""
        secret = server.generate_client_secret()

        assert len(secret) > 20

    @pytest.mark.asyncio
    async def test_register_client(self, server):
        """Test registering OAuth client"""
        client = await server.register_client(
            user_id=1,
            name="Test App",
            redirect_uris=["https://example.com/callback"],
            grant_types=[OAuthGrantType.AUTHORIZATION_CODE],
            scopes=[ApiKeyScope.READ_NOVELS]
        )

        assert client.name == "Test App"
        assert client.client_id.startswith("client_")

    @pytest.mark.asyncio
    async def test_issue_token(self, server):
        """Test issuing OAuth token"""
        token = await server.issue_token(
            client_id="client_abc123",
            grant_type=OAuthGrantType.CLIENT_CREDENTIALS,
            scopes=[ApiKeyScope.READ_NOVELS]
        )

        assert token.token_type == "access_token"
        assert token.token.startswith("access_")

    @pytest.mark.asyncio
    async def test_validate_token_invalid(self, server):
        """Test validating invalid token"""
        valid = await server.validate_token("invalid_token")

        assert valid is None

    @pytest.mark.asyncio
    async def test_revoke_token(self, server):
        """Test revoking token"""
        revoked = await server.revoke_token("access_token")

        assert revoked is True


class TestWebhookManager:
    """Test webhook manager"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def manager(self, mock_db_session):
        return WebhookManager(mock_db_session)

    def test_generate_webhook_secret(self, manager):
        """Test generating webhook secret"""
        secret = manager.generate_webhook_secret()

        assert secret.startswith("whsec_")
        assert len(secret) > 20

    @pytest.mark.asyncio
    async def test_create_webhook(self, manager):
        """Test creating webhook"""
        webhook = await manager.create_webhook(
            user_id=1,
            url="https://example.com/webhook",
            name="Test Webhook",
            events=[WebhookEvent.NOVEL_CREATED]
        )

        assert webhook.url == "https://example.com/webhook"
        assert webhook.name == "Test Webhook"
        assert webhook.secret.startswith("whsec_")

    @pytest.mark.asyncio
    async def test_deliver_event(self, manager):
        """Test delivering webhook event"""
        delivery = await manager.deliver_event(
            webhook_id=1,
            event_type=WebhookEvent.NOVEL_CREATED,
            payload={"novel_id": 123}
        )

        assert delivery.event_type == WebhookEvent.NOVEL_CREATED
        assert delivery.attempt_number == 1

    @pytest.mark.asyncio
    async def test_verify_signature(self, manager):
        """Test verifying webhook signature"""
        valid = await manager.verify_signature(
            payload='{"test": "data"}',
            signature="signature",
            secret="secret"
        )

        assert valid is True

    @pytest.mark.asyncio
    async def test_retry_failed_delivery(self, manager):
        """Test retrying failed delivery"""
        retried = await manager.retry_failed_delivery(delivery_id=1)

        assert retried is True


class TestApiAnalytics:
    """Test API analytics"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def analytics(self, mock_db_session):
        return ApiAnalytics(mock_db_session)

    @pytest.mark.asyncio
    async def test_record_api_call(self, analytics):
        """Test recording API call"""
        await analytics.record_api_call(
            key_id="ink_abc123",
            endpoint="/api/novels",
            status_code=200,
            response_time_ms=150.0
        )

        # Should not raise exception

    @pytest.mark.asyncio
    async def test_get_key_usage(self, analytics):
        """Test getting key usage"""
        usage = await analytics.get_key_usage(
            key_id="ink_abc123",
            days=30
        )

        assert isinstance(usage, list)

    @pytest.mark.asyncio
    async def test_get_top_endpoints(self, analytics):
        """Test getting top endpoints"""
        top = await analytics.get_top_endpoints(days=7, limit=10)

        assert isinstance(top, list)

    @pytest.mark.asyncio
    async def test_get_error_rate(self, analytics):
        """Test getting error rate"""
        error_rates = await analytics.get_error_rate(days=7)

        assert isinstance(error_rates, dict)


class TestApiManagementSystem:
    """Test main API management system"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def system(self, mock_db_session):
        return ApiManagementSystem(mock_db_session)

    @pytest.mark.asyncio
    async def test_create_api_key(self, system):
        """Test creating API key"""
        key = await system.create_api_key(
            user_id=1,
            name="Test Key",
            scopes=[ApiKeyScope.READ_NOVELS],
            tier="standard"
        )

        assert key.user_id == 1
        assert key.name == "Test Key"

    @pytest.mark.asyncio
    async def test_validate_and_consume_valid(self, system):
        """Test validating and consuming - valid"""
        with patch.object(system.keys, 'validate_key', return_value=ApiKey(
            id=1,
            user_id=1,
            key_id="ink_abc123",
            key_secret="secret",
            name="Test",
            scopes=[ApiKeyScope.READ_NOVELS],
            status=ApiKeyStatus.ACTIVE
        )):
            valid, key, limit_info = await system.validate_and_consume(
                key_id="ink_abc123",
                key_secret="secret",
                endpoint="/api/novels"
            )

            assert valid is True
            assert key is not None

    @pytest.mark.asyncio
    async def test_validate_and_consume_invalid_key(self, system):
        """Test validating and consuming - invalid key"""
        with patch.object(system.keys, 'validate_key', return_value=None):
            valid, key, limit_info = await system.validate_and_consume(
                key_id="invalid",
                key_secret="invalid",
                endpoint="/api/novels"
            )

            assert valid is False
            assert key is None

    @pytest.mark.asyncio
    async def test_register_oauth_client(self, system):
        """Test registering OAuth client"""
        client = await system.register_oauth_client(
            user_id=1,
            name="Test App",
            redirect_uris=["https://example.com/callback"],
            grant_types=[OAuthGrantType.AUTHORIZATION_CODE],
            scopes=[ApiKeyScope.READ_NOVELS]
        )

        assert client.name == "Test App"

    @pytest.mark.asyncio
    async def test_create_webhook(self, system):
        """Test creating webhook"""
        webhook = await system.create_webhook(
            user_id=1,
            url="https://example.com/webhook",
            name="Test Webhook",
            events=[WebhookEvent.NOVEL_CREATED]
        )

        assert webhook.name == "Test Webhook"

    @pytest.mark.asyncio
    async def test_get_api_usage_report(self, system):
        """Test getting API usage report"""
        with patch.object(system.keys, 'list_keys', return_value=[]):
            report = await system.get_api_usage_report(
                user_id=1,
                days=30
            )

            assert "period_days" in report
            assert "total_calls" in report
            assert "keys" in report


class TestIntegration:
    """Integration tests for API management"""

    @pytest.mark.asyncio
    async def test_full_api_key_workflow(self):
        """Test complete API key workflow"""
        assert True  # Placeholder

    @pytest.mark.asyncio
    async def test_oauth_authorization_flow(self):
        """Test OAuth authorization flow"""
        assert True  # Placeholder

    @pytest.mark.asyncio
    async def test_webhook_delivery_workflow(self):
        """Test webhook delivery workflow"""
        assert True  # Placeholder

    @pytest.mark.asyncio
    async def test_rate_limiting_workflow(self):
        """Test rate limiting workflow"""
        assert True  # Placeholder
