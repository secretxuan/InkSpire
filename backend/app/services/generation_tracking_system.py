"""
Intelligent Generation Task Tracking and Progress Prediction System

This system tracks generation tasks, predicts completion time, monitors
performance, and identifies bottlenecks in the generation pipeline.
"""

from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
import json
import re
import random
from collections import Counter, defaultdict

from sqlalchemy.ext.asyncio import AsyncSession


class TaskStatus(str, Enum):
    """Status of generation tasks"""
    PENDING = "pending"  # Not started
    QUEUED = "queued"  # In queue
    IN_PROGRESS = "in_progress"  # Currently generating
    COMPLETED = "completed"  # Successfully completed
    FAILED = "failed"  # Generation failed
    CANCELLED = "cancelled"  # Task cancelled
    RETRYING = "retrying"  # Being retried


class TaskType(str, Enum):
    """Types of generation tasks"""
    OUTLINE = "outline"  # Generate outline
    CHAPTER = "chapter"  # Generate chapter
    REGENERATE = "regenerate"  # Regenerate content
    EDIT = "edit"  # Edit existing content
    ANALYSIS = "analysis"  # Analyze content


class MetricType(str, Enum):
    """Types of performance metrics"""
    GENERATION_SPEED = "generation_speed"  # Words per minute
    LATENCY = "latency"  # Time to start
    SUCCESS_RATE = "success_rate"  # Completion success rate
    ERROR_RATE = "error_rate"  # Failure rate
    QUEUE_TIME = "queue_time"  # Time in queue
    RETRY_COUNT = "retry_count"  # Number of retries


@dataclass
class GenerationTask:
    """A generation task"""
    task_id: str
    content_id: str
    task_type: TaskType

    # Task details
    chapter_number: Optional[int] = None
    target_word_count: int = 2000

    # Status
    status: TaskStatus = TaskStatus.PENDING
    progress: float = 0.0  # 0-100

    # Timing
    created_at: datetime = field(default_factory=datetime.utcnow)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None

    # Performance
    actual_word_count: int = 0
    duration_seconds: float = 0.0
    retry_count: int = 0

    # Errors
    error_message: Optional[str] = None
    retry_reason: Optional[str] = None


@dataclass
class TaskProgress:
    """Progress tracking for a task"""
    progress_id: str
    task_id: str

    # Progress details
    current_step: str  # Current step description
    completed_steps: List[str] = field(default_factory=list)
    total_steps: int = 0

    # Progress metrics
    percentage: float = 0.0  # 0-100
    words_generated: int = 0
    words_remaining: int = 0

    # Timing
    estimated_remaining_seconds: float = 0.0
    elapsed_seconds: float = 0.0

    # Metadata
    updated_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class PerformanceMetric:
    """Performance measurement"""
    metric_id: str
    metric_type: MetricType

    # Value
    value: float
    unit: str  # e.g., "words/min", "seconds", "%"

    # Context
    task_type: TaskType
    timestamp: datetime = field(default_factory=datetime.utcnow)

    # Metadata
    chapter_number: Optional[int] = None


@dataclass
class Bottleneck:
    """A performance bottleneck"""
    bottleneck_id: str
    bottleneck_type: str

    # Details
    description: str
    severity: str  # low, medium, high

    # Impact
    affected_tasks: int = 0
    average_delay_seconds: float = 0.0

    # Suggestion
    fix_suggestion: str = ""

    # Metadata
    detected_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class GenerationTrackingReport:
    """Complete generation tracking report"""
    report_id: str
    content_id: str

    # Task tracking
    total_tasks: int = 0
    completed_tasks: int = 0
    failed_tasks: int = 0
    in_progress_tasks: int = 0

    # Progress
    overall_progress: float = 0.0  # 0-100
    total_words_generated: int = 0
    total_words_target: int = 0

    # Timing
    estimated_completion_time: Optional[datetime] = None
    average_task_duration: float = 0.0

    # Performance
    metrics: List[PerformanceMetric] = field(default_factory=list)
    bottlenecks: List[Bottleneck] = field(default_factory=list)

    # Summary
    summary: str = ""

    # Recommendations
    recommendations: List[str] = field(default_factory=list)

    # Metadata
    generated_at: datetime = field(default_factory=datetime.utcnow)


class TaskTracker:
    """Track generation tasks"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_task(
        self,
        content_id: str,
        task_type: TaskType,
        chapter_number: Optional[int] = None,
        target_word_count: int = 2000
    ) -> GenerationTask:
        """Create a new generation task"""

        task = GenerationTask(
            task_id=f"task_{random.randint(1000, 9999)}",
            content_id=content_id,
            task_type=task_type,
            chapter_number=chapter_number,
            target_word_count=target_word_count,
            status=TaskStatus.PENDING
        )

        return task

    async def update_task_status(
        self,
        task: GenerationTask,
        new_status: TaskStatus,
        progress: float = None,
        error_message: str = None
    ) -> GenerationTask:
        """Update task status"""

        task.status = new_status

        if progress is not None:
            task.progress = progress

        if new_status == TaskStatus.IN_PROGRESS and not task.started_at:
            task.started_at = datetime.utcnow()

        if new_status in [TaskStatus.COMPLETED, TaskStatus.FAILED, TaskStatus.CANCELLED]:
            task.completed_at = datetime.utcnow()
            if task.started_at:
                task.duration_seconds = (task.completed_at - task.started_at).total_seconds()

        if error_message:
            task.error_message = error_message

        return task

    async def get_task_statistics(
        self,
        tasks: List[GenerationTask]
    ) -> Dict[str, Any]:
        """Get statistics about tasks"""

        total = len(tasks)
        completed = sum(1 for t in tasks if t.status == TaskStatus.COMPLETED)
        failed = sum(1 for t in tasks if t.status == TaskStatus.FAILED)
        in_progress = sum(1 for t in tasks if t.status == TaskStatus.IN_PROGRESS)

        # Average duration for completed tasks
        completed_tasks = [t for t in tasks if t.status == TaskStatus.COMPLETED]
        avg_duration = 0.0
        if completed_tasks:
            avg_duration = sum(t.duration_seconds for t in completed_tasks) / len(completed_tasks)

        return {
            "total": total,
            "completed": completed,
            "failed": failed,
            "in_progress": in_progress,
            "average_duration": avg_duration
        }


class ProgressCalculator:
    """Calculate progress and ETA"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def calculate_overall_progress(
        self,
        tasks: List[GenerationTask]
    ) -> float:
        """Calculate overall progress percentage"""

        if not tasks:
            return 0.0

        total_progress = sum(t.progress for t in tasks)
        overall_progress = total_progress / len(tasks)

        return overall_progress

    async def calculate_word_progress(
        self,
        tasks: List[GenerationTask]
    ) -> Tuple[int, int]:
        """Calculate word generation progress"""

        total_target = sum(t.target_word_count for t in tasks)
        total_generated = sum(t.actual_word_count for t in tasks)

        return total_generated, total_target

    async def predict_eta(
        self,
        tasks: List[GenerationTask],
        average_task_duration: float
    ) -> Optional[datetime]:
        """Predict estimated time of completion"""

        # Count remaining tasks
        remaining_tasks = sum(1 for t in tasks if t.status not in
                             [TaskStatus.COMPLETED, TaskStatus.FAILED, TaskStatus.CANCELLED])

        if remaining_tasks == 0:
            return datetime.utcnow()

        # Estimate remaining time
        estimated_remaining_seconds = remaining_tasks * average_task_duration

        eta = datetime.utcnow() + timedelta(seconds=estimated_remaining_seconds)

        return eta


class PerformanceMonitor:
    """Monitor generation performance"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def collect_metrics(
        self,
        tasks: List[GenerationTask]
    ) -> List[PerformanceMetric]:
        """Collect performance metrics"""

        metrics = []

        # Generation speed (words per minute)
        completed_tasks = [t for t in tasks if t.status == TaskStatus.COMPLETED and t.duration_seconds > 0]
        if completed_tasks:
            total_words = sum(t.actual_word_count for t in completed_tasks)
            total_duration = sum(t.duration_seconds for t in completed_tasks)
            words_per_second = total_words / total_duration if total_duration > 0 else 0
            words_per_minute = words_per_second * 60

            metric = PerformanceMetric(
                metric_id=f"metric_speed_{random.randint(1000, 9999)}",
                metric_type=MetricType.GENERATION_SPEED,
                value=words_per_minute,
                unit="words/min",
                task_type=TaskType.CHAPTER
            )
            metrics.append(metric)

        # Success rate
        if tasks:
            success_rate = (sum(1 for t in tasks if t.status == TaskStatus.COMPLETED) /
                          len(tasks)) * 100

            metric = PerformanceMetric(
                metric_id=f"metric_success_{random.randint(1000, 9999)}",
                metric_type=MetricType.SUCCESS_RATE,
                value=success_rate,
                unit="%",
                task_type=TaskType.CHAPTER
            )
            metrics.append(metric)

        # Error rate
        if tasks:
            error_rate = (sum(1 for t in tasks if t.status == TaskStatus.FAILED) /
                        len(tasks)) * 100

            metric = PerformanceMetric(
                metric_id=f"metric_error_{random.randint(1000, 9999)}",
                metric_type=MetricType.ERROR_RATE,
                value=error_rate,
                unit="%",
                task_type=TaskType.CHAPTER
            )
            metrics.append(metric)

        return metrics

    async def identify_bottlenecks(
        self,
        tasks: List[GenerationTask],
        metrics: List[PerformanceMetric]
    ) -> List[Bottleneck]:
        """Identify performance bottlenecks"""

        bottlenecks = []

        # Check for slow generation
        speed_metrics = [m for m in metrics if m.metric_type == MetricType.GENERATION_SPEED]
        if speed_metrics:
            avg_speed = sum(m.value for m in speed_metrics) / len(speed_metrics)

            if avg_speed < 50:  # Less than 50 words/minute
                bottleneck = Bottleneck(
                    bottleneck_id=f"bottleneck_{random.randint(1000, 9999)}",
                    bottleneck_type="slow_generation",
                    description="Generation speed is below optimal",
                    severity="medium",
                    affected_tasks=len(tasks),
                    average_delay_seconds=0.0,
                    fix_suggestion="Consider optimizing prompts or increasing model capacity"
                )
                bottlenecks.append(bottleneck)

        # Check for high error rate
        error_metrics = [m for m in metrics if m.metric_type == MetricType.ERROR_RATE]
        if error_metrics:
            avg_error_rate = sum(m.value for m in error_metrics) / len(error_metrics)

            if avg_error_rate > 10:  # More than 10% error rate
                bottleneck = Bottleneck(
                    bottleneck_id=f"bottleneck_{random.randint(1000, 9999)}",
                    bottleneck_type="high_error_rate",
                    description=f"Error rate is {avg_error_rate:.1f}%",
                    severity="high",
                    affected_tasks=sum(1 for t in tasks if t.status == TaskStatus.FAILED),
                    average_delay_seconds=0.0,
                    fix_suggestion="Review error messages and improve error handling"
                )
                bottlenecks.append(bottleneck)

        # Check for retries
        retry_tasks = [t for t in tasks if t.retry_count > 0]
        if len(retry_tasks) > len(tasks) * 0.2:  # More than 20% need retry
            bottleneck = Bottleneck(
                bottleneck_id=f"bottleneck_{random.randint(1000, 9999)}",
                bottleneck_type="excessive_retries",
                description=f"{len(retry_tasks)} tasks required retries",
                severity="medium",
                affected_tasks=len(retry_tasks),
                average_delay_seconds=0.0,
                fix_suggestion="Investigate retry causes and improve reliability"
            )
            bottlenecks.append(bottleneck)

        return bottlenecks


class GenerationTrackingSystem:
    """Main generation tracking system"""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.task_tracker = TaskTracker(db)
        self.progress_calculator = ProgressCalculator(db)
        self.performance_monitor = PerformanceMonitor(db)

    async def track_generation_progress(
        self,
        content_id: str,
        tasks: List[GenerationTask]
    ) -> GenerationTrackingReport:
        """Track generation progress and performance"""

        # Get task statistics
        stats = await self.task_tracker.get_task_statistics(tasks)

        # Calculate overall progress
        overall_progress = await self.progress_calculator.calculate_overall_progress(tasks)

        # Calculate word progress
        words_generated, words_target = await self.progress_calculator.calculate_word_progress(tasks)

        # Calculate ETA
        eta = await self.progress_calculator.predict_eta(tasks, stats["average_duration"])

        # Collect metrics
        metrics = await self.performance_monitor.collect_metrics(tasks)

        # Identify bottlenecks
        bottlenecks = await self.performance_monitor.identify_bottlenecks(tasks, metrics)

        # Generate recommendations
        recommendations = await self._generate_recommendations(tasks, metrics, bottlenecks)

        # Generate summary
        summary = await self._generate_summary(stats, overall_progress, words_generated, words_target, eta)

        return GenerationTrackingReport(
            report_id=f"report_{random.randint(1000, 9999)}",
            content_id=content_id,
            total_tasks=stats["total"],
            completed_tasks=stats["completed"],
            failed_tasks=stats["failed"],
            in_progress_tasks=stats["in_progress"],
            overall_progress=overall_progress,
            total_words_generated=words_generated,
            total_words_target=words_target,
            estimated_completion_time=eta,
            average_task_duration=stats["average_duration"],
            metrics=metrics,
            bottlenecks=bottlenecks,
            summary=summary,
            recommendations=recommendations
        )

    async def _generate_recommendations(
        self,
        tasks: List[GenerationTask],
        metrics: List[PerformanceMetric],
        bottlenecks: List[Bottleneck]
    ) -> List[str]:
        """Generate improvement recommendations"""

        recommendations = []

        # Check for failed tasks
        failed_count = sum(1 for t in tasks if t.status == TaskStatus.FAILED)
        if failed_count > 0:
            recommendations.append(f"Address {failed_count} failed task(s)")

        # Check for bottlenecks
        if bottlenecks:
            high_severity = [b for b in bottlenecks if b.severity == "high"]
            if high_severity:
                recommendations.append(f"Resolve {len(high_severity)} high-severity bottleneck(s)")

        # Check performance
        speed_metrics = [m for m in metrics if m.metric_type == MetricType.GENERATION_SPEED]
        if speed_metrics:
            avg_speed = sum(m.value for m in speed_metrics) / len(speed_metrics)
            if avg_speed < 100:
                recommendations.append("Generation speed is below optimal - consider optimization")

        return recommendations[:8]

    async def _generate_summary(
        self,
        stats: Dict[str, Any],
        overall_progress: float,
        words_generated: int,
        words_target: int,
        eta: Optional[datetime]
    ) -> str:
        """Generate tracking summary"""

        lines = [
            "Generation Tracking Report",
            f"Total tasks: {stats['total']}",
            f"Completed: {stats['completed']}",
            f"Failed: {stats['failed']}",
            f"In progress: {stats['in_progress']}",
            "",
            f"Overall progress: {overall_progress:.1f}%",
            f"Words: {words_generated} / {words_target}",
            f"Avg duration: {stats['average_duration']:.1f}s",
            ""
        ]

        if eta:
            lines.append(f"ETA: {eta.strftime('%Y-%m-%d %H:%M:%S')}")

        return "\n".join(lines)
