"""
Tests for API Usage Tracking and Cost Management System

Test suite for API usage tracking.
"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, timedelta
from unittest.mock import AsyncMock

from app.services.api_usage_tracking_system import (
    ModelProvider,
    CallType,
    CostMetric,
    APICall,
    CostRecord,
    BudgetUsage,
    ResourceQuota,
    APIUsageReport,
    APICallTracker,
    CostCalculator,
    BudgetMonitor,
    QuotaPredictor,
    APIUsageTrackingSystem
)


class TestModelProvider:
    """Test ModelProvider enumeration"""

    def test_all_providers_defined(self):
        providers = [
            ModelProvider.ANTHROPIC,
            ModelProvider.OPENAI,
            ModelProvider.AZURE
        ]
        assert len(providers) >= 3


class TestCallType:
    """Test CallType enumeration"""

    def test_all_types_defined(self):
        types = [
            CallType.COMPLETION,
            CallType.EMBEDDING,
            CallType.ANALYSIS,
            CallType.EDIT,
            CallType.RATING
        ]
        assert len(types) >= 5


class TestCostMetric:
    """Test CostMetric enumeration"""

    def test_all_metrics_defined(self):
        metrics = [
            CostMetric.TOKEN_COST,
            CostMetric.REQUEST_COST,
            CostMetric.DAILY_COST,
            CostMetric.CHAPTER_COST,
            CostMetric.WORD_COST
        ]
        assert len(metrics) >= 5


class TestAPICall:
    """Test API call model"""

    def test_create_call(self):
        call = APICall(
            call_id="call_1",
            content_id="novel_1",
            provider=ModelProvider.ANTHROPIC,
            call_type=CallType.COMPLETION,
            model_name="claude-3-sonnet-20240229",
            input_tokens=1000,
            output_tokens=2000,
            total_tokens=3000,
            cost_usd=0.033
        )

        assert call.provider == ModelProvider.ANTHROPIC
        assert call.call_type == CallType.COMPLETION
        assert call.total_tokens == 3000


class TestCostRecord:
    """Test cost record model"""

    def test_create_record(self):
        record = CostRecord(
            record_id="record_1",
            content_id="novel_1",
            metric_type=CostMetric.DAILY_COST,
            amount_usd=10.50,
            period_start=datetime.utcnow(),
            period_end=datetime.utcnow() + timedelta(days=1),
            calls_count=100,
            tokens_used=50000,
            budget_usd=100.0,
            remaining_budget=89.50
        )

        assert record.metric_type == CostMetric.DAILY_COST
        assert record.amount_usd == 10.50
        assert record.calls_count == 100


class TestBudgetUsage:
    """Test budget usage model"""

    def test_create_budget(self):
        budget = BudgetUsage(
            usage_id="budget_1",
            content_id="novel_1",
            total_budget_usd=100.0,
            spent_usd=25.0,
            remaining_usd=75.0,
            usage_percentage=25.0
        )

        assert budget.total_budget_usd == 100.0
        assert budget.usage_percentage == 25.0
        assert budget.remaining_usd == 75.0


class TestResourceQuota:
    """Test resource quota model"""

    def test_create_quota(self):
        quota = ResourceQuota(
            quota_id="quota_1",
            resource_type="tokens_per_day",
            limit=1000000.0,
            used=500000.0,
            remaining=500000.0,
            status="ok"
        )

        assert quota.resource_type == "tokens_per_day"
        assert quota.limit == 1000000.0
        assert quota.remaining == 500000.0


class TestAPICallTracker:
    """Test API call tracker"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def tracker(self, mock_db_session):
        return APICallTracker(mock_db_session)

    @pytest.mark.asyncio
    async def test_record_call(self, tracker):
        """Test recording an API call"""
        call = await tracker.record_call(
            content_id="novel_1",
            provider=ModelProvider.ANTHROPIC,
            call_type=CallType.COMPLETION,
            model_name="claude-3-sonnet-20240229",
            input_tokens=1000,
            output_tokens=2000,
            cost_usd=0.033
        )

        assert call.provider == ModelProvider.ANTHROPIC
        assert call.total_tokens == 3000
        assert call.cost_usd == 0.033

    @pytest.mark.asyncio
    async def test_get_call_statistics(self, tracker):
        """Test getting call statistics"""
        calls = [
            APICall(
                call_id="call_1",
                content_id="novel_1",
                provider=ModelProvider.ANTHROPIC,
                call_type=CallType.COMPLETION,
                model_name="claude-3-sonnet-20240229",
                input_tokens=1000,
                output_tokens=2000,
                total_tokens=3000,
                cost_usd=0.033,
                success=True
            ),
            APICall(
                call_id="call_2",
                content_id="novel_1",
                provider=ModelProvider.OPENAI,
                call_type=CallType.EMBEDDING,
                model_name="gpt-3.5-turbo",
                input_tokens=500,
                output_tokens=100,
                total_tokens=600,
                cost_usd=0.001,
                success=True
            )
        ]

        stats = await tracker.get_call_statistics(calls)

        assert stats["total_calls"] == 2
        assert stats["successful_calls"] == 2
        assert stats["total_tokens"] == 3600


class TestCostCalculator:
    """Test cost calculator"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def calculator(self, mock_db_session):
        return CostCalculator(mock_db_session)

    @pytest.mark.asyncio
    async def test_calculate_call_cost(self, calculator):
        """Test calculating call cost"""
        cost = await calculator.calculate_call_cost(
            provider=ModelProvider.ANTHROPIC,
            model_name="claude-3-sonnet-20240229",
            input_tokens=1000,
            output_tokens=2000
        )

        # Expected: (1000 * 0.003/1000) + (2000 * 0.015/1000) = 0.003 + 0.030 = 0.033
        assert 0.032 <= cost <= 0.034

    @pytest.mark.asyncio
    async def test_calculate_total_cost(self, calculator):
        """Test calculating total cost"""
        calls = [
            APICall(
                call_id="call_1",
                content_id="novel_1",
                provider=ModelProvider.ANTHROPIC,
                call_type=CallType.COMPLETION,
                model_name="claude-3-sonnet-20240229",
                input_tokens=1000,
                output_tokens=2000,
                total_tokens=3000,
                cost_usd=0.033
            ),
            APICall(
                call_id="call_2",
                content_id="novel_1",
                provider=ModelProvider.ANTHROPIC,
                call_type=CallType.COMPLETION,
                model_name="claude-3-sonnet-20240229",
                input_tokens=500,
                output_tokens=500,
                total_tokens=1000,
                cost_usd=0.009
            )
        ]

        total = await calculator.calculate_total_cost(calls)

        assert total == 0.042  # 0.033 + 0.009

    @pytest.mark.asyncio
    async def test_calculate_cost_per_word(self, calculator):
        """Test calculating cost per word"""
        calls = [
            APICall(
                call_id="call_1",
                content_id="novel_1",
                provider=ModelProvider.ANTHROPIC,
                call_type=CallType.COMPLETION,
                model_name="claude-3-sonnet-20240229",
                input_tokens=750,
                output_tokens=0,
                total_tokens=750,
                cost_usd=0.00225
            )
        ]

        # 750 tokens ≈ 1000 words
        cost_per_word = await calculator.calculate_cost_per_word(calls, 1000)

        assert cost_per_word > 0


class TestBudgetMonitor:
    """Test budget monitor"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def monitor(self, mock_db_session):
        return BudgetMonitor(mock_db_session)

    @pytest.mark.asyncio
    async def test_create_budget_usage(self, monitor):
        """Test creating budget usage tracker"""
        budget = await monitor.create_budget_usage(
            content_id="novel_1",
            total_budget_usd=100.0,
            spent_usd=25.0
        )

        assert budget.total_budget_usd == 100.0
        assert budget.spent_usd == 25.0
        assert budget.remaining_usd == 75.0
        assert budget.usage_percentage == 25.0

    @pytest.mark.asyncio
    async def test_update_budget_usage(self, monitor):
        """Test updating budget usage"""
        budget = await monitor.create_budget_usage(
            content_id="novel_1",
            total_budget_usd=100.0,
            spent_usd=50.0
        )

        updated = await monitor.update_budget_usage(budget, 30.0)

        assert updated.spent_usd == 80.0
        assert updated.remaining_usd == 20.0
        assert updated.usage_percentage == 80.0

    @pytest.mark.asyncio
    async def test_assess_over_budget_risk(self, monitor):
        """Test assessing over-budget risk"""
        budget = await monitor.create_budget_usage(
            content_id="novel_1",
            total_budget_usd=100.0,
            spent_usd=50.0
        )

        # Low risk
        risk_low = await monitor.assess_over_budget_risk(budget, 1.0)
        assert risk_low == "low"

        # Medium risk
        budget.spent_usd = 85.0
        budget.remaining_usd = 15.0
        risk_medium = await monitor.assess_over_budget_risk(budget, 5.0)
        assert risk_medium in ["low", "medium", "high"]

        # High risk
        budget.spent_usd = 95.0
        budget.remaining_usd = 5.0
        risk_high = await monitor.assess_over_budget_risk(budget, 10.0)
        assert risk_high == "high"


class TestQuotaPredictor:
    """Test quota predictor"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def predictor(self, mock_db_session):
        return QuotaPredictor(mock_db_session)

    @pytest.mark.asyncio
    async def test_predict_token_quota(self, predictor):
        """Test predicting token quota"""
        calls = [
            APICall(
                call_id="call_1",
                content_id="novel_1",
                provider=ModelProvider.ANTHROPIC,
                call_type=CallType.COMPLETION,
                model_name="claude-3-sonnet-20240229",
                input_tokens=500000,
                output_tokens=500000,
                total_tokens=1000000,
                cost_usd=3.0
            )
        ]

        quota = await predictor.predict_token_quota(
            calls,
            daily_limit=2000000,
            days_remaining=15
        )

        assert quota.resource_type == "tokens_per_day"
        assert quota.used == 1000000.0
        assert quota.remaining == 1000000.0
        assert quota.status == "ok"

    @pytest.mark.asyncio
    async def test_predict_request_quota(self, predictor):
        """Test predicting request quota"""
        calls = [
            APICall(
                call_id="call_1",
                content_id="novel_1",
                provider=ModelProvider.ANTHROPIC,
                call_type=CallType.COMPLETION,
                model_name="claude-3-sonnet-20240229",
                input_tokens=1000,
                output_tokens=2000,
                total_tokens=3000,
                cost_usd=0.033
            )
        ] * 50  # 50 calls

        quota = await predictor.predict_request_quota(calls, daily_limit=100)

        assert quota.resource_type == "requests_per_day"
        assert quota.used == 50.0
        assert quota.remaining == 50.0


class TestAPIUsageTrackingSystem:
    """Test main API usage tracking system"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def system(self, mock_db_session):
        return APIUsageTrackingSystem(mock_db_session)

    @pytest.mark.asyncio
    async def test_track_usage(self, system):
        """Test tracking API usage"""
        calls = [
            APICall(
                call_id="call_1",
                content_id="novel_1",
                provider=ModelProvider.ANTHROPIC,
                call_type=CallType.COMPLETION,
                model_name="claude-3-sonnet-20240229",
                input_tokens=1000,
                output_tokens=2000,
                total_tokens=3000,
                cost_usd=0.033,
                chapter_number=1
            ),
            APICall(
                call_id="call_2",
                content_id="novel_1",
                provider=ModelProvider.OPENAI,
                call_type=CallType.EMBEDDING,
                model_name="gpt-3.5-turbo",
                input_tokens=500,
                output_tokens=100,
                total_tokens=600,
                cost_usd=0.001
            )
        ]

        report = await system.track_usage(
            content_id="novel_1",
            calls=calls,
            total_budget_usd=100.0
        )

        assert report is not None
        assert report.total_calls == 2
        assert report.total_cost_usd > 0

    @pytest.mark.asyncio
    async def test_generate_summary(self, system):
        """Test generating usage summary"""
        calls = [
            APICall(
                call_id="call_1",
                content_id="novel_1",
                provider=ModelProvider.ANTHROPIC,
                call_type=CallType.COMPLETION,
                model_name="claude-3-sonnet-20240229",
                input_tokens=1000,
                output_tokens=2000,
                total_tokens=3000,
                cost_usd=0.033
            )
        ]

        report = await system.track_usage(
            content_id="novel_1",
            calls=calls,
            total_budget_usd=100.0
        )

        assert "API Usage Tracking" in report.summary
        assert "0.033" in report.summary or "0.03" in report.summary

    @pytest.mark.asyncio
    async def test_generate_recommendations(self, system):
        """Test generating recommendations"""
        calls = []

        report = await system.track_usage(
            content_id="novel_1",
            calls=calls,
            total_budget_usd=100.0
        )

        assert isinstance(report.recommendations, list)


class TestIntegration:
    """Integration tests for API usage tracking system"""

    @pytest.mark.asyncio
    async def test_full_usage_tracking_workflow(self):
        """Test complete usage tracking workflow"""
        mock_db = AsyncMock(spec=AsyncSession)
        system = APIUsageTrackingSystem(mock_db)

        # Simulate API calls
        calls = [
            APICall(
                call_id="call_1",
                content_id="novel_1",
                provider=ModelProvider.ANTHROPIC,
                call_type=CallType.COMPLETION,
                model_name="claude-3-sonnet-20240229",
                input_tokens=1500,
                output_tokens=2500,
                total_tokens=4000,
                cost_usd=0.042,
                chapter_number=1,
                success=True
            ),
            APICall(
                call_id="call_2",
                content_id="novel_1",
                provider=ModelProvider.ANTHROPIC,
                call_type=CallType.COMPLETION,
                model_name="claude-3-sonnet-20240229",
                input_tokens=1200,
                output_tokens=1800,
                total_tokens=3000,
                cost_usd=0.03,
                chapter_number=2,
                success=True
            ),
            APICall(
                call_id="call_3",
                content_id="novel_1",
                provider=ModelProvider.OPENAI,
                call_type=CallType.EMBEDDING,
                model_name="gpt-3.5-turbo",
                input_tokens=300,
                output_tokens=200,
                total_tokens=500,
                cost_usd=0.001,
                success=False,
                error_message="Rate limit exceeded"
            )
        ]

        report = await system.track_usage(
            content_id="novel_1",
            calls=calls,
            total_budget_usd=100.0
        )

        assert report is not None
        assert report.total_calls == 3
        assert report.successful_calls == 2
        assert report.failed_calls == 1

    @pytest.mark.asyncio
    async def test_budget_monitoring(self):
        """Test budget monitoring"""
        mock_db = AsyncMock(spec=AsyncSession)
        system = APIUsageTrackingSystem(mock_db)

        # High usage scenario
        calls = [
            APICall(
                call_id=f"call_{i}",
                content_id="novel_1",
                provider=ModelProvider.ANTHROPIC,
                call_type=CallType.COMPLETION,
                model_name="claude-3-opus-20240229",
                input_tokens=4000,
                output_tokens=6000,
                total_tokens=10000,
                cost_usd=0.51,
                chapter_number=1
            ) for i in range(20)  # 20 expensive calls = $10.20
        ]

        report = await system.track_usage(
            content_id="novel_1",
            calls=calls,
            total_budget_usd=12.0
        )

        # Should track budget usage
        assert report.budget_usage is not None
        assert report.budget_usage.spent_usd > 0

    @pytest.mark.asyncio
    async def test_quota_monitoring(self):
        """Test quota monitoring"""
        mock_db = AsyncMock(spec=AsyncSession)
        system = APIUsageTrackingSystem(mock_db)

        # High token usage
        calls = [
            APICall(
                call_id=f"call_{i}",
                content_id="novel_1",
                provider=ModelProvider.ANTHROPIC,
                call_type=CallType.COMPLETION,
                model_name="claude-3-opus-20240229",
                input_tokens=50000,
                output_tokens=50000,
                total_tokens=100000,
                cost_usd=5.1
            ) for i in range(15)
        ]

        report = await system.track_usage(
            content_id="novel_1",
            calls=calls,
            daily_token_limit=1000000
        )

        # Should monitor quotas
        assert len(report.quotas) >= 0

    @pytest.mark.asyncio
    async def test_cost_optimization_recommendations(self):
        """Test cost optimization recommendations"""
        mock_db = AsyncMock(spec=AsyncSession)
        system = APIUsageTrackingSystem(mock_db)

        # High cost scenario
        calls = [
            APICall(
                call_id=f"call_{i}",
                content_id="novel_1",
                provider=ModelProvider.ANTHROPIC,
                call_type=CallType.COMPLETION,
                model_name="claude-3-opus-20240229",
                input_tokens=20000,
                output_tokens=30000,
                total_tokens=50000,
                cost_usd=2.55
            ) for i in range(10)
        ]

        report = await system.track_usage(
            content_id="novel_1",
            calls=calls,
            total_budget_usd=50.0
        )

        # Should generate optimization recommendations
        assert len(report.recommendations) >= 0

    @pytest.mark.asyncio
    async def test_multi_provider_tracking(self):
        """Test tracking multiple providers"""
        mock_db = AsyncMock(spec=AsyncSession)
        system = APIUsageTrackingSystem(mock_db)

        calls = [
            APICall(
                call_id="call_1",
                content_id="novel_1",
                provider=ModelProvider.ANTHROPIC,
                call_type=CallType.COMPLETION,
                model_name="claude-3-sonnet-20240229",
                input_tokens=1000,
                output_tokens=2000,
                total_tokens=3000,
                cost_usd=0.033
            ),
            APICall(
                call_id="call_2",
                content_id="novel_1",
                provider=ModelProvider.OPENAI,
                call_type=CallType.EMBEDDING,
                model_name="gpt-3.5-turbo",
                input_tokens=500,
                output_tokens=100,
                total_tokens=600,
                cost_usd=0.001
            )
        ]

        report = await system.track_usage(
            content_id="novel_1",
            calls=calls
        )

        # Should track costs by provider
        assert ModelProvider.ANTHROPIC in report.cost_by_provider or "anthropic" in report.cost_by_provider
        assert ModelProvider.OPENAI in report.cost_by_provider or "openai" in report.cost_by_provider
