"""Smoke tests for newly wired novel feature endpoints."""

import pytest
from httpx import ASGITransport, AsyncClient

from app.main import app


FEATURE_ENDPOINTS = [
    "/api/v1/novels/1/characters/test/appearances",
    "/api/v1/novels/1/foreshadowings/unpaid",
    "/api/v1/novels/1/world-settings",
    "/api/v1/novels/1/timeline",
]


@pytest.mark.asyncio
async def test_feature_endpoints_registered_in_openapi():
    """Ensure the newly added routes are exposed in the API schema."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/openapi.json")

    assert response.status_code == 200
    paths = response.json()["paths"]

    assert "/api/v1/novels/{novel_id}/characters/{character_name}/appearances" in paths
    assert "/api/v1/novels/{novel_id}/foreshadowings/unpaid" in paths
    assert "/api/v1/novels/{novel_id}/world-settings" in paths
    assert "/api/v1/novels/{novel_id}/timeline" in paths


@pytest.mark.asyncio
@pytest.mark.parametrize("endpoint", FEATURE_ENDPOINTS)
async def test_feature_endpoints_require_authentication(endpoint: str):
    """All newly wired endpoints should reject anonymous requests."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get(endpoint)

    assert response.status_code in (401, 403)
