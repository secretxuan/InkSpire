"""Tests for Performance Optimization System"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from unittest.mock import AsyncMock
from app.services.performance_optimization_system import (
    PerformanceMetrics,
    CacheEntry,
    OptimizationSuggestion,
    QueryPlan,
    CacheStrategy,
    PerformanceOptimizationSystem
)


class TestCacheStrategy:
    def test_all_strategies(self):
        assert CacheStrategy.LRU == "lru"
        assert CacheStrategy.LFU == "lfu"
        assert CacheStrategy.WRITE_THROUGH == "write_through"
        assert CacheStrategy.WRITE_BACK == "write_back"


class TestPerformanceMetrics:
    def test_create_metrics(self):
        metrics = PerformanceMetrics(
            metrics_id="metrics_1",
            operation_type="chapter_load",
            avg_response_time=150.0,
            p95_response_time=300.0,
            cache_hit_rate=0.85
        )
        assert metrics.operation_type == "chapter_load"
        assert metrics.cache_hit_rate == 0.85


class TestCacheEntry:
    def test_create_entry(self):
        entry = CacheEntry(
            cache_id="cache_1",
            key="chapter_5",
            value="Chapter content...",
            size=1024,
            hit_count=10
        )
        assert entry.key == "chapter_5"
        assert entry.hit_count == 10


class TestOptimizationSuggestion:
    def test_create_suggestion(self):
        suggestion = OptimizationSuggestion(
            suggestion_id="sug_1",
            novel_id="novel_1",
            category="caching",
            priority="high",
            description="Implement Redis caching for chapters"
        )
        assert suggestion.category == "caching"
        assert suggestion.priority == "high"


class TestQueryPlan:
    def test_create_plan(self):
        plan = QueryPlan(
            plan_id="plan_1",
            query_name="fetch_chapter",
            tables_scanned=["chapters", "novels"],
            execution_time=50.0
        )
        assert plan.query_name == "fetch_chapter"
        assert plan.execution_time == 50.0


@pytest.mark.asyncio
async def test_get_performance_metrics():
    system = PerformanceOptimizationSystem(AsyncMock())
    metrics = await system.get_performance_metrics("chapter_load")
    assert metrics.operation_type == "chapter_load"


@pytest.mark.asyncio
async def test_cache_chapter():
    system = PerformanceOptimizationSystem(AsyncMock())
    entry = await system.cache_chapter("chapter_5", "Content here", 3600)
    assert entry.key == "chapter_5"


@pytest.mark.asyncio
async def test_get_cached_chapter():
    system = PerformanceOptimizationSystem(AsyncMock())
    cached = await system.get_cached_chapter("chapter_5")
    # Returns None if not in cache
    assert cached is None


@pytest.mark.asyncio
async def test_invalidate_cache():
    system = PerformanceOptimizationSystem(AsyncMock())
    count = await system.invalidate_cache("novel_1", "chapter_5")
    assert isinstance(count, int)


@pytest.mark.asyncio
async def test_optimize_database_query():
    system = PerformanceOptimizationSystem(AsyncMock())
    plan = await system.optimize_database_query("SELECT * FROM chapters")
    assert plan.query_name == "chapter_fetch"


@pytest.mark.asyncio
async def test_suggest_indexes():
    system = PerformanceOptimizationSystem(AsyncMock())
    indexes = await system.suggest_indexes("novel_1")
    assert isinstance(indexes, list)


@pytest.mark.asyncio
async def test_paginate_long_content():
    system = PerformanceOptimizationSystem(AsyncMock())
    pages = await system.paginate_long_content("Very long content...", 5000)
    assert isinstance(pages, list)


@pytest.mark.asyncio
async def test_preload_adjacent_chapters():
    system = PerformanceOptimizationSystem(AsyncMock())
    result = await system.preload_adjacent_chapters(5, "novel_1")
    assert result is True


@pytest.mark.asyncio
async def test_analyze_slow_queries():
    system = PerformanceOptimizationSystem(AsyncMock())
    slow_queries = await system.analyze_slow_queries(1000.0)
    assert isinstance(slow_queries, list)


@pytest.mark.asyncio
async def test_generate_optimization_report():
    system = PerformanceOptimizationSystem(AsyncMock())
    report = await system.generate_optimization_report("novel_1")
    assert "current_performance" in report
    assert "suggestions" in report


@pytest.mark.asyncio
async def test_implement_caching_strategy():
    system = PerformanceOptimizationSystem(AsyncMock())
    result = await system.implement_caching_strategy(CacheStrategy.LRU, 512)
    assert result is True


@pytest.mark.asyncio
async def test_monitor_memory_usage():
    system = PerformanceOptimizationSystem(AsyncMock())
    usage = await system.monitor_memory_usage("novel_1")
    assert "total_mb" in usage
    assert "chapters_cached" in usage


@pytest.mark.asyncio
async def test_compress_old_chapters():
    system = PerformanceOptimizationSystem(AsyncMock())
    compressed = await system.compress_old_chapters("novel_1", 50)
    assert isinstance(compressed, int)


@pytest.mark.asyncio
async def test_optimize_context_building():
    system = PerformanceOptimizationSystem(AsyncMock())
    optimization = await system.optimize_context_building("novel_1", 100)
    assert "original_time" in optimization
    assert "optimized_time" in optimization


@pytest.mark.asyncio
async def test_batch_load_chapters():
    system = PerformanceOptimizationSystem(AsyncMock())
    chapters = await system.batch_load_chapters([1, 2, 3, 4, 5], "novel_1")
    assert isinstance(chapters, dict)


@pytest.mark.asyncio
async def test_clear_old_cache_entries():
    system = PerformanceOptimizationSystem(AsyncMock())
    cleared = await system.clear_old_cache_entries(24)
    assert isinstance(cleared, int)
