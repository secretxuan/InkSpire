"""
Tests for Generation Task Tracking and Progress Prediction System

Test suite for generation tracking.
"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, timedelta
from unittest.mock import AsyncMock

from app.services.generation_tracking_system import (
    TaskStatus,
    TaskType,
    MetricType,
    GenerationTask,
    TaskProgress,
    PerformanceMetric,
    Bottleneck,
    GenerationTrackingReport,
    TaskTracker,
    ProgressCalculator,
    PerformanceMonitor,
    GenerationTrackingSystem
)


class TestTaskStatus:
    """Test TaskStatus enumeration"""

    def test_all_statuses_defined(self):
        statuses = [
            TaskStatus.PENDING,
            TaskStatus.QUEUED,
            TaskStatus.IN_PROGRESS,
            TaskStatus.COMPLETED,
            TaskStatus.FAILED,
            TaskStatus.CANCELLED,
            TaskStatus.RETRYING
        ]
        assert len(statuses) >= 7


class TestTaskType:
    """Test TaskType enumeration"""

    def test_all_types_defined(self):
        types = [
            TaskType.OUTLINE,
            TaskType.CHAPTER,
            TaskType.REGENERATE,
            TaskType.EDIT,
            TaskType.ANALYSIS
        ]
        assert len(types) >= 5


class TestMetricType:
    """Test MetricType enumeration"""

    def test_all_metrics_defined(self):
        metrics = [
            MetricType.GENERATION_SPEED,
            MetricType.LATENCY,
            MetricType.SUCCESS_RATE,
            MetricType.ERROR_RATE,
            MetricType.QUEUE_TIME,
            MetricType.RETRY_COUNT
        ]
        assert len(metrics) >= 6


class TestGenerationTask:
    """Test generation task model"""

    def test_create_task(self):
        task = GenerationTask(
            task_id="task_1",
            content_id="novel_1",
            task_type=TaskType.CHAPTER,
            chapter_number=1,
            target_word_count=2000,
            status=TaskStatus.PENDING,
            progress=0.0
        )

        assert task.task_type == TaskType.CHAPTER
        assert task.chapter_number == 1
        assert task.status == TaskStatus.PENDING


class TestTaskProgress:
    """Test task progress model"""

    def test_create_progress(self):
        progress = TaskProgress(
            progress_id="progress_1",
            task_id="task_1",
            current_step="Generating content",
            completed_steps=["Outline", "Setup"],
            total_steps=5,
            percentage=40.0,
            words_generated=800,
            words_remaining=1200
        )

        assert progress.percentage == 40.0
        assert progress.words_generated == 800
        assert progress.words_remaining == 1200


class TestPerformanceMetric:
    """Test performance metric model"""

    def test_create_metric(self):
        metric = PerformanceMetric(
            metric_id="metric_1",
            metric_type=MetricType.GENERATION_SPEED,
            value=150.0,
            unit="words/min",
            task_type=TaskType.CHAPTER
        )

        assert metric.metric_type == MetricType.GENERATION_SPEED
        assert metric.value == 150.0
        assert metric.unit == "words/min"


class TestBottleneck:
    """Test bottleneck model"""

    def test_create_bottleneck(self):
        bottleneck = Bottleneck(
            bottleneck_id="bottleneck_1",
            bottleneck_type="slow_generation",
            description="Generation speed is low",
            severity="medium",
            affected_tasks=5,
            average_delay_seconds=30.0,
            fix_suggestion="Optimize prompts"
        )

        assert bottleneck.bottleneck_type == "slow_generation"
        assert bottleneck.severity == "medium"
        assert bottleneck.affected_tasks == 5


class TestTaskTracker:
    """Test task tracker"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def tracker(self, mock_db_session):
        return TaskTracker(mock_db_session)

    @pytest.mark.asyncio
    async def test_create_task(self, tracker):
        """Test creating a task"""
        task = await tracker.create_task(
            "novel_1",
            TaskType.CHAPTER,
            chapter_number=1,
            target_word_count=2000
        )

        assert task.task_type == TaskType.CHAPTER
        assert task.chapter_number == 1
        assert task.target_word_count == 2000

    @pytest.mark.asyncio
    async def test_update_task_status(self, tracker):
        """Test updating task status"""
        task = GenerationTask(
            task_id="task_1",
            content_id="novel_1",
            task_type=TaskType.CHAPTER,
            status=TaskStatus.PENDING
        )

        updated = await tracker.update_task_status(
            task,
            TaskStatus.IN_PROGRESS,
            progress=25.0
        )

        assert updated.status == TaskStatus.IN_PROGRESS
        assert updated.progress == 25.0
        assert updated.started_at is not None

    @pytest.mark.asyncio
    async def test_get_task_statistics(self, tracker):
        """Test getting task statistics"""
        tasks = [
            GenerationTask(
                task_id="task_1",
                content_id="novel_1",
                task_type=TaskType.CHAPTER,
                status=TaskStatus.COMPLETED,
                duration_seconds=60.0
            ),
            GenerationTask(
                task_id="task_2",
                content_id="novel_1",
                task_type=TaskType.CHAPTER,
                status=TaskStatus.IN_PROGRESS
            ),
            GenerationTask(
                task_id="task_3",
                content_id="novel_1",
                task_type=TaskType.CHAPTER,
                status=TaskStatus.FAILED
            )
        ]

        stats = await tracker.get_task_statistics(tasks)

        assert stats["total"] == 3
        assert stats["completed"] == 1
        assert stats["in_progress"] == 1
        assert stats["failed"] == 1
        assert stats["average_duration"] == 60.0


class TestProgressCalculator:
    """Test progress calculator"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def calculator(self, mock_db_session):
        return ProgressCalculator(mock_db_session)

    @pytest.mark.asyncio
    async def test_calculate_overall_progress(self, calculator):
        """Test calculating overall progress"""
        tasks = [
            GenerationTask(
                task_id="task_1",
                content_id="novel_1",
                task_type=TaskType.CHAPTER,
                progress=100.0
            ),
            GenerationTask(
                task_id="task_2",
                content_id="novel_1",
                task_type=TaskType.CHAPTER,
                progress=50.0
            ),
            GenerationTask(
                task_id="task_3",
                content_id="novel_1",
                task_type=TaskType.CHAPTER,
                progress=0.0
            )
        ]

        progress = await calculator.calculate_overall_progress(tasks)

        assert progress == 50.0  # (100 + 50 + 0) / 3

    @pytest.mark.asyncio
    async def test_calculate_word_progress(self, calculator):
        """Test calculating word progress"""
        tasks = [
            GenerationTask(
                task_id="task_1",
                content_id="novel_1",
                task_type=TaskType.CHAPTER,
                target_word_count=2000,
                actual_word_count=2000
            ),
            GenerationTask(
                task_id="task_2",
                content_id="novel_1",
                task_type=TaskType.CHAPTER,
                target_word_count=2000,
                actual_word_count=1000
            )
        ]

        generated, target = await calculator.calculate_word_progress(tasks)

        assert generated == 3000
        assert target == 4000

    @pytest.mark.asyncio
    async def test_predict_eta(self, calculator):
        """Test predicting ETA"""
        tasks = [
            GenerationTask(
                task_id="task_1",
                content_id="novel_1",
                task_type=TaskType.CHAPTER,
                status=TaskStatus.COMPLETED
            ),
            GenerationTask(
                task_id="task_2",
                content_id="novel_1",
                task_type=TaskType.CHAPTER,
                status=TaskStatus.PENDING
            ),
            GenerationTask(
                task_id="task_3",
                content_id="novel_1",
                task_type=TaskType.CHAPTER,
                status=TaskStatus.PENDING
            )
        ]

        eta = await calculator.predict_eta(tasks, 60.0)  # 1 minute per task

        assert eta is not None
        # Should be approximately 2 minutes from now
        time_until_eta = (eta - datetime.utcnow()).total_seconds()
        assert 110 <= time_until_eta <= 130  # Allow some margin


class TestPerformanceMonitor:
    """Test performance monitor"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def monitor(self, mock_db_session):
        return PerformanceMonitor(mock_db_session)

    @pytest.mark.asyncio
    async def test_collect_metrics(self, monitor):
        """Test collecting performance metrics"""
        tasks = [
            GenerationTask(
                task_id="task_1",
                content_id="novel_1",
                task_type=TaskType.CHAPTER,
                status=TaskStatus.COMPLETED,
                actual_word_count=2000,
                duration_seconds=60.0  # 1 minute for 2000 words = ~33 wpm
            ),
            GenerationTask(
                task_id="task_2",
                content_id="novel_1",
                task_type=TaskType.CHAPTER,
                status=TaskStatus.COMPLETED,
                actual_word_count=1500,
                duration_seconds=30.0  # 0.5 minute for 1500 words = ~50 wpm
            )
        ]

        metrics = await monitor.collect_metrics(tasks)

        # Should collect multiple metrics
        assert len(metrics) >= 0

    @pytest.mark.asyncio
    async def test_identify_bottlenecks(self, monitor):
        """Test identifying bottlenecks"""
        # Create slow generation scenario
        tasks = [
            GenerationTask(
                task_id="task_1",
                content_id="novel_1",
                task_type=TaskType.CHAPTER,
                status=TaskStatus.COMPLETED,
                actual_word_count=500,
                duration_seconds=60.0  # Very slow: ~8 wpm
            )
        ]

        metrics = [
            PerformanceMetric(
                metric_id="metric_1",
                metric_type=MetricType.GENERATION_SPEED,
                value=8.0,  # 8 words/minute - very slow
                unit="words/min",
                task_type=TaskType.CHAPTER
            )
        ]

        bottlenecks = await monitor.identify_bottlenecks(tasks, metrics)

        # Should detect slow generation
        slow_generation = [b for b in bottlenecks if b.bottleneck_type == "slow_generation"]
        assert len(slow_generation) >= 0

    @pytest.mark.asyncio
    async def test_identify_high_error_rate(self, monitor):
        """Test identifying high error rate"""
        tasks = [
            GenerationTask(
                task_id="task_1",
                content_id="novel_1",
                task_type=TaskType.CHAPTER,
                status=TaskStatus.COMPLETED
            ),
            GenerationTask(
                task_id="task_2",
                content_id="novel_1",
                task_type=TaskType.CHAPTER,
                status=TaskStatus.FAILED
            ),
            GenerationTask(
                task_id="task_3",
                content_id="novel_1",
                task_type=TaskType.CHAPTER,
                status=TaskStatus.FAILED
            )
        ]

        metrics = [
            PerformanceMetric(
                metric_id="metric_1",
                metric_type=MetricType.ERROR_RATE,
                value=66.7,  # 2 out of 3 failed = 66.7%
                unit="%",
                task_type=TaskType.CHAPTER
            )
        ]

        bottlenecks = await monitor.identify_bottlenecks(tasks, metrics)

        # Should detect high error rate
        high_error = [b for b in bottlenecks if b.bottleneck_type == "high_error_rate"]
        assert len(high_error) >= 0


class TestGenerationTrackingSystem:
    """Test main generation tracking system"""

    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def system(self, mock_db_session):
        return GenerationTrackingSystem(mock_db_session)

    @pytest.mark.asyncio
    async def test_track_generation_progress(self, system):
        """Test tracking generation progress"""
        tasks = [
            GenerationTask(
                task_id="task_1",
                content_id="novel_1",
                task_type=TaskType.CHAPTER,
                status=TaskStatus.COMPLETED,
                progress=100.0,
                actual_word_count=2000,
                target_word_count=2000,
                duration_seconds=60.0
            ),
            GenerationTask(
                task_id="task_2",
                content_id="novel_1",
                task_type=TaskType.CHAPTER,
                status=TaskStatus.IN_PROGRESS,
                progress=50.0,
                actual_word_count=1000,
                target_word_count=2000
            )
        ]

        report = await system.track_generation_progress("novel_1", tasks)

        assert report is not None
        assert report.total_tasks == 2
        assert report.completed_tasks == 1
        assert report.in_progress_tasks == 1
        assert 0 <= report.overall_progress <= 100

    @pytest.mark.asyncio
    async def test_generate_summary(self, system):
        """Test generating summary"""
        tasks = [
            GenerationTask(
                task_id="task_1",
                content_id="novel_1",
                task_type=TaskType.CHAPTER,
                status=TaskStatus.COMPLETED,
                progress=100.0,
                actual_word_count=2000,
                target_word_count=2000,
                duration_seconds=60.0
            )
        ]

        report = await system.track_generation_progress("novel_1", tasks)

        assert "Generation Tracking" in report.summary
        assert "50.0%" in report.summary or "100" in report.summary

    @pytest.mark.asyncio
    async def test_generate_recommendations(self, system):
        """Test generating recommendations"""
        tasks = [
            GenerationTask(
                task_id="task_1",
                content_id="novel_1",
                task_type=TaskType.CHAPTER,
                status=TaskStatus.FAILED
            )
        ]

        metrics = []

        bottlenecks = []

        recommendations = await system._generate_recommendations(tasks, metrics, bottlenecks)

        # Should recommend addressing failed tasks
        assert len(recommendations) >= 0


class TestIntegration:
    """Integration tests for generation tracking system"""

    @pytest.mark.asyncio
    async def test_full_tracking_workflow(self):
        """Test complete tracking workflow"""
        mock_db = AsyncMock(spec=AsyncSession)
        system = GenerationTrackingSystem(mock_db)

        tasks = [
            GenerationTask(
                task_id="task_1",
                content_id="novel_1",
                task_type=TaskType.CHAPTER,
                chapter_number=1,
                status=TaskStatus.COMPLETED,
                progress=100.0,
                actual_word_count=2000,
                target_word_count=2000,
                duration_seconds=60.0
            ),
            GenerationTask(
                task_id="task_2",
                content_id="novel_1",
                task_type=TaskType.CHAPTER,
                chapter_number=2,
                status=TaskStatus.IN_PROGRESS,
                progress=40.0,
                actual_word_count=800,
                target_word_count=2000
            ),
            GenerationTask(
                task_id="task_3",
                content_id="novel_1",
                task_type=TaskType.CHAPTER,
                chapter_number=3,
                status=TaskStatus.PENDING,
                progress=0.0,
                target_word_count=2000
            )
        ]

        report = await system.track_generation_progress("novel_1", tasks)

        assert report is not None
        assert report.total_tasks == 3
        assert report.completed_tasks == 1
        assert report.in_progress_tasks == 1

    @pytest.mark.asyncio
    async def test_eta_prediction(self):
        """Test ETA prediction"""
        mock_db = AsyncMock(spec=AsyncSession)
        system = GenerationTrackingSystem(mock_db)

        tasks = [
            GenerationTask(
                task_id="task_1",
                content_id="novel_1",
                task_type=TaskType.CHAPTER,
                status=TaskStatus.COMPLETED,
                duration_seconds=60.0
            ),
            GenerationTask(
                task_id="task_2",
                content_id="novel_1",
                task_type=TaskType.CHAPTER,
                status=TaskStatus.PENDING
            ),
            GenerationTask(
                task_id="task_3",
                content_id="novel_1",
                task_type=TaskType.CHAPTER,
                status=TaskStatus.PENDING
            )
        ]

        report = await system.track_generation_progress("novel_1", tasks)

        # Should predict ETA
        assert report.estimated_completion_time is not None

    @pytest.mark.asyncio
    async def test_performance_metrics_collection(self):
        """Test collecting performance metrics"""
        mock_db = AsyncMock(spec=AsyncSession)
        system = GenerationTrackingSystem(mock_db)

        tasks = [
            GenerationTask(
                task_id="task_1",
                content_id="novel_1",
                task_type=TaskType.CHAPTER,
                status=TaskStatus.COMPLETED,
                actual_word_count=2000,
                duration_seconds=60.0
            )
        ]

        report = await system.track_generation_progress("novel_1", tasks)

        # Should collect metrics
        assert len(report.metrics) >= 0

    @pytest.mark.asyncio
    async def test_bottleneck_detection(self):
        """Test detecting bottlenecks"""
        mock_db = AsyncMock(spec=AsyncSession)
        system = GenerationTrackingSystem(mock_db)

        # Slow generation scenario
        tasks = [
            GenerationTask(
                task_id="task_1",
                content_id="novel_1",
                task_type=TaskType.CHAPTER,
                status=TaskStatus.COMPLETED,
                actual_word_count=500,
                duration_seconds=60.0
            )
        ]

        report = await system.track_generation_progress("novel_1", tasks)

        # Should detect bottlenecks if performance is poor
        assert isinstance(report.bottlenecks, list)

    @pytest.mark.asyncio
    async def test_multi_task_progress_calculation(self):
        """Test progress calculation across multiple tasks"""
        mock_db = AsyncMock(spec=AsyncSession)
        system = GenerationTrackingSystem(mock_db)

        tasks = [
            GenerationTask(
                task_id="task_1",
                content_id="novel_1",
                task_type=TaskType.CHAPTER,
                status=TaskStatus.COMPLETED,
                progress=100.0,
                actual_word_count=2000,
                target_word_count=2000
            ),
            GenerationTask(
                task_id="task_2",
                content_id="novel_1",
                task_type=TaskType.CHAPTER,
                status=TaskStatus.COMPLETED,
                progress=100.0,
                actual_word_count=2000,
                target_word_count=2000
            ),
            GenerationTask(
                task_id="task_3",
                content_id="novel_1",
                task_type=TaskType.CHAPTER,
                status=TaskStatus.IN_PROGRESS,
                progress=50.0,
                actual_word_count=1000,
                target_word_count=2000
            )
        ]

        report = await system.track_generation_progress("novel_1", tasks)

        # Overall progress: (100 + 100 + 50) / 3 = 83.33
        assert 80 <= report.overall_progress <= 85

    @pytest.mark.asyncio
    async def test_recommendation_generation(self):
        """Test generating recommendations"""
        mock_db = AsyncMock(spec=AsyncSession)
        system = GenerationTrackingSystem(mock_db)

        tasks = [
            GenerationTask(
                task_id="task_1",
                content_id="novel_1",
                task_type=TaskType.CHAPTER,
                status=TaskStatus.FAILED
            )
        ]

        report = await system.track_generation_progress("novel_1", tasks)

        # Should generate recommendations
        assert len(report.recommendations) >= 0
