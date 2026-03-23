"""Tests for Health Monitoring"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from unittest.mock import AsyncMock

from app.services.health_monitoring_system import SystemHealth, HealthMonitoringSystem, HealthStatus


@pytest.mark.asyncio
async def test_check_service_health():
    system = HealthMonitoringSystem(AsyncMock())
    health = await system.check_service_health("api")
    assert health.service_name == "api"
    assert health.status == HealthStatus.HEALTHY


@pytest.mark.asyncio
async def test_get_all_health():
    system = HealthMonitoringSystem(AsyncMock())
    health_list = await system.get_all_health()
    assert len(health_list) >= 4
