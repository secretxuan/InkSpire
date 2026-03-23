"""
Intelligent API Usage Tracking and Cost Management System

This system tracks API calls, calculates costs, monitors budget usage,
predicts resource consumption, and provides cost optimization suggestions.
"""

from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
import json
import re
import random
from collections import Counter, defaultdict
from decimal import Decimal

from sqlalchemy.ext.asyncio import AsyncSession


class ModelProvider(str, Enum):
    """LLM Model providers"""
    ANTHROPIC = "anthropic"  # Claude
    OPENAI = "openai"  # GPT models
    AZURE = "azure"  # Azure OpenAI


class CallType(str, Enum):
    """Types of API calls"""
    COMPLETION = "completion"  # Text generation
    EMBEDDING = "embedding"  # Embedding generation
    ANALYSIS = "analysis"  # Content analysis
    EDIT = "edit"  # Content editing
    RATING = "rating"  # Quality rating


class CostMetric(str, Enum):
    """Cost-related metrics"""
    TOKEN_COST = "token_cost"  # Cost per token
    REQUEST_COST = "request_cost"  # Cost per request
    DAILY_COST = "daily_cost"  # Total daily cost
    CHAPTER_COST = "chapter_cost"  # Cost per chapter
    WORD_COST = "word_cost"  # Cost per word


@dataclass
class APICall:
    """A single API call record"""
    call_id: str
    content_id: str

    # Call details
    provider: ModelProvider
    call_type: CallType
    model_name: str

    # Usage
    input_tokens: int
    output_tokens: int
    total_tokens: int

    # Cost
    cost_usd: float = 0.0

    # Context
    chapter_number: Optional[int] = None
    task_type: str = ""

    # Timing
    timestamp: datetime = field(default_factory=datetime.utcnow)
    duration_seconds: float = 0.0

    # Metadata
    success: bool = True
    error_message: Optional[str] = None


@dataclass
class CostRecord:
    """Cost accumulation record"""
    record_id: str
    content_id: str

    # Cost details
    metric_type: CostMetric
    amount_usd: float

    # Period
    period_start: datetime
    period_end: datetime

    # Breakdown
    calls_count: int = 0
    tokens_used: int = 0

    # Budget
    budget_usd: float = 0.0
    remaining_budget: float = 0.0

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class BudgetUsage:
    """Budget usage tracking"""
    usage_id: str
    content_id: str

    # Budget details
    total_budget_usd: float
    spent_usd: float = 0.0
    remaining_usd: float = 0.0

    # Usage
    usage_percentage: float = 0.0  # 0-100

    # Forecast
    projected_total_usd: float = 0.0
    over_budget_risk: str = "low"  # low, medium, high

    # Period
    period_start: datetime = field(default_factory=datetime.utcnow)
    period_end: Optional[datetime] = None

    # Alerts
    alerts: List[str] = field(default_factory=list)

    # Metadata
    updated_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class ResourceQuota:
    """Resource quota management"""
    quota_id: str
    resource_type: str  # tokens_per_minute, requests_per_day, etc.

    # Quota limits
    limit: float
    used: float = 0.0
    remaining: float = 0.0

    # Usage rate
    usage_rate: float = 0.0  # units per second

    # Time info
    reset_time: Optional[datetime] = None

    # Status
    status: str = "ok"  # ok, warning, exceeded

    # Metadata
    updated_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class APIUsageReport:
    """Complete API usage report"""
    report_id: str
    content_id: str
    report_period: str  # e.g., "2024-01-15"

    # Usage summary
    total_calls: int = 0
    successful_calls: int = 0
    failed_calls: int = 0

    # Token usage
    total_input_tokens: int = 0
    total_output_tokens: int = 0
    total_tokens: int = 0

    # Costs
    total_cost_usd: float = 0.0
    cost_by_provider: Dict[str, float] = field(default_factory=dict)
    cost_by_model: Dict[str, float] = field(default_factory=dict)
    cost_by_type: Dict[str, float] = field(default_factory=dict)

    # Budget
    budget_usage: BudgetUsage = None

    # Quotas
    quotas: List[ResourceQuota] = field(default_factory=list)

    # Optimization
    cost_per_word: float = 0.0
    cost_per_chapter: float = 0.0
    recommendations: List[str] = field(default_factory=list)

    # Summary
    summary: str = ""

    # Metadata
    generated_at: datetime = field(default_factory=datetime.utcnow)


class APICallTracker:
    """Track API calls"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def record_call(
        self,
        content_id: str,
        provider: ModelProvider,
        call_type: CallType,
        model_name: str,
        input_tokens: int,
        output_tokens: int,
        cost_usd: float,
        chapter_number: Optional[int] = None,
        task_type: str = "",
        duration_seconds: float = 0.0,
        success: bool = True,
        error_message: Optional[str] = None
    ) -> APICall:
        """Record an API call"""

        call = APICall(
            call_id=f"call_{random.randint(1000, 9999)}",
            content_id=content_id,
            provider=provider,
            call_type=call_type,
            model_name=model_name,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            total_tokens=input_tokens + output_tokens,
            cost_usd=cost_usd,
            chapter_number=chapter_number,
            task_type=task_type,
            duration_seconds=duration_seconds,
            success=success,
            error_message=error_message
        )

        return call

    async def get_call_statistics(
        self,
        calls: List[APICall]
    ) -> Dict[str, Any]:
        """Get statistics about API calls"""

        total = len(calls)
        successful = sum(1 for c in calls if c.success)
        failed = sum(1 for c in calls if not c.success)

        # Token usage
        total_input = sum(c.input_tokens for c in calls)
        total_output = sum(c.output_tokens for c in calls)
        total_tokens = total_input + total_output

        # Average tokens per call
        avg_tokens = total_tokens / total if total > 0 else 0

        # Cost by provider
        cost_by_provider = defaultdict(float)
        for call in calls:
            cost_by_provider[call.provider.value] += call.cost_usd

        # Cost by model
        cost_by_model = defaultdict(float)
        for call in calls:
            cost_by_model[call.model_name] += call.cost_usd

        return {
            "total_calls": total,
            "successful_calls": successful,
            "failed_calls": failed,
            "success_rate": (successful / total * 100) if total > 0 else 0,
            "total_input_tokens": total_input,
            "total_output_tokens": total_output,
            "total_tokens": total_tokens,
            "avg_tokens_per_call": avg_tokens,
            "cost_by_provider": dict(cost_by_provider),
            "cost_by_model": dict(cost_by_model)
        }


class CostCalculator:
    """Calculate API costs"""

    def __init__(self, db: AsyncSession):
        self.db = db

    # Pricing (example rates - should be configurable)
    PRICING = {
        ModelProvider.ANTHROPIC: {
            "claude-3-opus-20240229": {"input": 0.015/1000, "output": 0.075/1000},  # per token
            "claude-3-sonnet-20240229": {"input": 0.003/1000, "output": 0.015/1000},
            "claude-3-haiku-20240307": {"input": 0.00025/1000, "output": 0.00125/1000}
        },
        ModelProvider.OPENAI: {
            "gpt-4": {"input": 0.03/1000, "output": 0.06/1000},
            "gpt-3.5-turbo": {"input": 0.001/1000, "output": 0.002/1000}
        }
    }

    async def calculate_call_cost(
        self,
        provider: ModelProvider,
        model_name: str,
        input_tokens: int,
        output_tokens: int
    ) -> float:
        """Calculate cost for a single call"""

        if provider not in self.PRICING:
            return 0.0

        if model_name not in self.PRICING[provider]:
            # Default pricing for unknown models
            return 0.001

        pricing = self.PRICING[provider][model_name]
        input_cost = input_tokens * pricing["input"]
        output_cost = output_tokens * pricing["output"]

        total_cost = input_cost + output_cost
        return total_cost

    async def calculate_total_cost(
        self,
        calls: List[APICall]
    ) -> float:
        """Calculate total cost from all calls"""

        return sum(c.cost_usd for c in calls)

    async def calculate_cost_per_word(
        self,
        calls: List[APICall],
        total_words: int
    ) -> float:
        """Calculate cost per word"""

        if total_words == 0:
            return 0.0

        total_cost = await self.calculate_total_cost(calls)
        return total_cost / total_words

    async def calculate_cost_per_chapter(
        self,
        calls: List[APICall],
        chapter_count: int
    ) -> float:
        """Calculate cost per chapter"""

        if chapter_count == 0:
            return 0.0

        total_cost = await self.calculate_total_cost(calls)
        return total_cost / chapter_count


class BudgetMonitor:
    """Monitor budget usage"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_budget_usage(
        self,
        content_id: str,
        total_budget_usd: float,
        spent_usd: float = 0.0
    ) -> BudgetUsage:
        """Create budget usage tracker"""

        remaining = total_budget_usd - spent_usd
        usage_percentage = (spent_usd / total_budget_usd * 100) if total_budget_usd > 0 else 0

        budget = BudgetUsage(
            usage_id=f"budget_{random.randint(1000, 9999)}",
            content_id=content_id,
            total_budget_usd=total_budget_usd,
            spent_usd=spent_usd,
            remaining_usd=remaining,
            usage_percentage=usage_percentage
        )

        # Add alerts if needed
        if usage_percentage >= 90:
            budget.alerts.append("Critical: Budget 90%+ used")
        elif usage_percentage >= 75:
            budget.alerts.append("Warning: Budget 75%+ used")

        return budget

    async def update_budget_usage(
        self,
        budget: BudgetUsage,
        additional_cost: float
    ) -> BudgetUsage:
        """Update budget with additional spending"""

        budget.spent_usd += additional_cost
        budget.remaining_usd = budget.total_budget_usd - budget.spent_usd
        budget.usage_percentage = (budget.spent_usd / budget.total_budget_usd * 100)

        # Update alerts
        if budget.usage_percentage >= 90:
            if "Critical" not in " ".join(budget.alerts):
                budget.alerts.append("Critical: Budget 90%+ used")
        elif budget.usage_percentage >= 75:
            if "Warning" not in " ".join(budget.alerts):
                budget.alerts.append("Warning: Budget 75%+ used")

        budget.updated_at = datetime.utcnow()

        return budget

    async def assess_over_budget_risk(
        self,
        budget: BudgetUsage,
        current_rate_per_day: float
    ) -> str:
        """Assess risk of going over budget"""

        # Calculate days remaining (assuming 30 day period)
        days_used = (datetime.utcnow() - budget.period_start).days
        days_remaining = 30 - days_used

        if days_remaining <= 0:
            return "high"

        # Project usage at current rate
        projected_daily = current_rate_per_day
        projected_total = budget.spent_usd + (projected_daily * days_remaining)

        if projected_total > budget.total_budget_usd:
            return "high"
        elif projected_total > budget.total_budget_usd * 0.9:
            return "medium"
        else:
            return "low"


class QuotaPredictor:
    """Predict resource quota usage"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def predict_token_quota(
        self,
        calls: List[APICall],
        daily_limit: int,
        days_remaining: int
    ) -> ResourceQuota:
        """Predict token quota usage"""

        # Calculate average daily usage
        total_used = sum(c.total_tokens for c in calls)
        days_used = 1  # Simplified

        avg_daily = total_used / days_used if days_used > 0 else 0

        # Project usage
        projected_usage = avg_daily * days_remaining

        remaining = daily_limit - total_used

        quota = ResourceQuota(
            quota_id=f"quota_tokens_{random.randint(1000, 9999)}",
            resource_type="tokens_per_day",
            limit=float(daily_limit),
            used=float(total_used),
            remaining=max(0, remaining),
            usage_rate=avg_daily / 86400  # tokens per second
        )

        # Determine status
        if remaining <= 0:
            quota.status = "exceeded"
        elif remaining < daily_limit * 0.2:
            quota.status = "warning"
        else:
            quota.status = "ok"

        return quota

    async def predict_request_quota(
        self,
        calls: List[APICall],
        daily_limit: int
    ) -> ResourceQuota:
        """Predict request quota usage"""

        total_requests = len(calls)
        remaining = daily_limit - total_requests

        quota = ResourceQuota(
            quota_id=f"quota_requests_{random.randint(1000, 9999)}",
            resource_type="requests_per_day",
            limit=float(daily_limit),
            used=float(total_requests),
            remaining=float(remaining),
            usage_rate=total_requests / 86400
        )

        if remaining <= 0:
            quota.status = "exceeded"
        elif remaining < daily_limit * 0.1:
            quota.status = "warning"
        else:
            quota.status = "ok"

        return quota


class APIUsageTrackingSystem:
    """Main API usage tracking system"""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.call_tracker = APICallTracker(db)
        self.cost_calculator = CostCalculator(db)
        self.budget_monitor = BudgetMonitor(db)
        self.quota_predictor = QuotaPredictor(db)

    async def track_usage(
        self,
        content_id: str,
        calls: List[APICall],
        total_budget_usd: float = 100.0,
        daily_token_limit: int = 1000000,
        daily_request_limit: int = 1000
    ) -> APIUsageReport:
        """Track API usage and generate report"""

        # Get call statistics
        stats = await self.call_tracker.get_call_statistics(calls)

        # Calculate costs
        total_cost = await self.cost_calculator.calculate_total_cost(calls)

        # Calculate derived metrics
        total_words = stats["total_tokens"] / 0.75  # Approximate tokens to words
        chapter_count = len(set(c.chapter_number for c in calls if c.chapter_number))

        cost_per_word = await self.cost_calculator.calculate_cost_per_word(calls, total_words)
        cost_per_chapter = await self.cost_calculator.calculate_cost_per_chapter(calls, chapter_count)

        # Create budget usage
        budget = await self.budget_monitor.create_budget_usage(
            content_id,
            total_budget_usd,
            total_cost
        )

        # Assess risk
        daily_rate = total_cost  # Simplified
        risk = await self.budget_monitor.assess_over_budget_risk(budget, daily_rate)

        budget.over_budget_risk = risk
        budget.projected_total_usd = budget.spent_usd + (daily_rate * 30)

        # Predict quotas
        token_quota = await self.quota_predictor.predict_token_quota(
            calls,
            daily_token_limit,
            30  # days remaining
        )

        request_quota = await self.quota_predictor.predict_request_quota(
            calls,
            daily_request_limit
        )

        # Generate recommendations
        recommendations = await self._generate_recommendations(
            stats, budget, token_quota, request_quota
        )

        # Generate summary
        summary = await self._generate_summary(
            stats, total_cost, budget, cost_per_word, cost_per_chapter
        )

        return APIUsageReport(
            report_id=f"report_{random.randint(1000, 9999)}",
            content_id=content_id,
            report_period=datetime.utcnow().strftime("%Y-%m-%d"),
            total_calls=stats["total_calls"],
            successful_calls=stats["successful_calls"],
            failed_calls=stats["failed_calls"],
            total_input_tokens=stats["total_input_tokens"],
            total_output_tokens=stats["total_output_tokens"],
            total_tokens=stats["total_tokens"],
            total_cost_usd=total_cost,
            cost_by_provider=stats["cost_by_provider"],
            cost_by_model=stats["cost_by_model"],
            cost_by_type={},
            budget_usage=budget,
            quotas=[token_quota, request_quota],
            cost_per_word=cost_per_word,
            cost_per_chapter=cost_per_chapter,
            recommendations=recommendations,
            summary=summary
        )

    async def _generate_recommendations(
        self,
        stats: Dict[str, Any],
        budget: BudgetUsage,
        token_quota: ResourceQuota,
        request_quota: ResourceQuota
    ) -> List[str]:
        """Generate cost optimization recommendations"""

        recommendations = []

        # Budget recommendations
        if budget.usage_percentage >= 75:
            recommendations.append(f"Budget {budget.usage_percentage:.1f}% used - monitor spending")

        if budget.over_budget_risk == "high":
            recommendations.append("High risk of over budget - consider optimization")

        # Quota recommendations
        if token_quota.status == "warning":
            recommendations.append("Token usage approaching limit - optimize prompts")

        if request_quota.status == "warning":
            recommendations.append("Request rate high - consider batching")

        # Cost optimization
        if stats.get("avg_tokens_per_call", 0) > 10000:
            recommendations.append("High token usage per call - consider shorter prompts")

        # Success rate
        if stats.get("success_rate", 100) < 95:
            recommendations.append("Low success rate - investigate failures")

        return recommendations[:8]

    async def _generate_summary(
        self,
        stats: Dict[str, Any],
        total_cost: float,
        budget: BudgetUsage,
        cost_per_word: float,
        cost_per_chapter: float
    ) -> str:
        """Generate usage summary"""

        lines = [
            "API Usage Tracking Report",
            f"Total calls: {stats['total_calls']}",
            f"Success rate: {stats['success_rate']:.1f}%",
            f"Total tokens: {stats['total_tokens']:,}",
            f"Total cost: ${total_cost:.2f}",
            "",
            f"Budget used: ${budget.spent_usd:.2f} / ${budget.total_budget_usd:.2f} ({budget.usage_percentage:.1f}%)",
            f"Cost per word: ${cost_per_word:.4f}",
            f"Cost per chapter: ${cost_per_chapter:.2f}",
            ""
        ]

        if budget.alerts:
            lines.append("Alerts:")
            for alert in budget.alerts:
                lines.append(f"  {alert}")

        return "\n".join(lines)
