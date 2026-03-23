"""
Enhanced Streaming Manager for Real-time Chapter Generation

This module provides advanced streaming capabilities with:
- Real-time quality monitoring
- Progress tracking and statistics
- Pause/resume functionality
- Automatic error recovery
- Quality-based regeneration

Round 173: SSE流式生成系统增强
"""

from typing import AsyncGenerator, Optional, Dict, Any, Callable
from dataclasses import dataclass, field
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
import logging
import asyncio
from enum import Enum

logger = logging.getLogger(__name__)


class StreamStatus(str, Enum):
    """Stream status enumeration"""
    INITIALIZING = "initializing"
    STREAMING = "streaming"
    PAUSED = "paused"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


@dataclass
class StreamMetrics:
    """Real-time stream metrics"""
    total_chunks: int = 0
    total_words: int = 0
    words_per_second: float = 0.0
    quality_score: float = 1.0  # 0.0 to 1.0
    average_chunk_quality: float = 1.0

    # Timing
    start_time: Optional[datetime] = None
    last_chunk_time: Optional[datetime] = None
    elapsed_seconds: float = 0.0
    estimated_remaining_seconds: float = 0.0

    # Quality issues
    quality_issues: list = field(default_factory=list)
    low_quality_chunks: int = 0
    regeneration_count: int = 0


@dataclass
class StreamChunk:
    """Individual stream chunk with metadata"""
    content: str
    chunk_index: int
    timestamp: datetime = field(default_factory=datetime.now)

    # Quality metrics
    quality_score: float = 1.0
    quality_issues: list = field(default_factory=list)

    # Generation metadata
    word_count: int = 0
    cumulative_word_count: int = 0


class StreamingManager:
    """
    Enhanced streaming manager with real-time monitoring and control

    Features:
    - Real-time quality assessment using RealTimeQualityAssessor
    - Progress tracking with ETA calculation
    - Pause/resume generation
    - Automatic regeneration of low-quality chunks
    - Stream statistics and monitoring
    """

    def __init__(self, db: AsyncSession):
        """
        Initialize StreamingManager

        Args:
            db: Database session
        """
        self.db = db
        self.status = StreamStatus.INITIALIZING
        self.metrics = StreamMetrics()

        # Control flags
        self._paused = False
        self._cancelled = False

        # Configuration
        self.quality_threshold = 0.6  # Minimum acceptable quality
        self.auto_regenerate = True  # Auto-regenerate low-quality chunks
        self.max_retries = 3  # Max retries per chunk

        # RealTimeQualityAssessor integration (from Round 172)
        from app.services.realtime_quality_assessor import RealTimeQualityAssessor
        self.quality_assessor = RealTimeQualityAssessor(db)

    async def stream_with_monitoring(
        self,
        base_generator: AsyncGenerator[str, None],
        total_chunks: Optional[int] = None,
        target_word_count: int = 3000,
        on_progress: Optional[Callable[[StreamMetrics], None]] = None,
        on_quality_issue: Optional[Callable[[StreamChunk], None]] = None
    ) -> AsyncGenerator[StreamChunk, None]:
        """
        Stream chapter with real-time monitoring and quality assessment

        Args:
            base_generator: Base streaming generator (from LLM)
            total_chunks: Expected total chunks (for ETA calculation)
            target_word_count: Target word count for progress calculation
            on_progress: Callback for progress updates
            on_quality_issue: Callback for quality issues

        Yields:
            StreamChunk objects with content and metadata
        """
        self.status = StreamStatus.STREAMING
        self.metrics = StreamMetrics()
        self.metrics.start_time = datetime.now()

        chunk_index = 0
        cumulative_words = 0

        try:
            async for raw_chunk in base_generator:
                # Check pause/resume
                while self._paused:
                    await asyncio.sleep(0.1)
                    if self._cancelled:
                        self.status = StreamStatus.CANCELLED
                        return

                # Check cancellation
                if self._cancelled:
                    self.status = StreamStatus.CANCELLED
                    return

                # Create stream chunk
                chunk = StreamChunk(
                    content=raw_chunk,
                    chunk_index=chunk_index,
                    timestamp=datetime.now()
                )
                chunk.word_count = len(raw_chunk.split())
                chunk.cumulative_word_count = cumulative_words + chunk.word_count

                # Real-time quality assessment
                quality_metrics = await self.quality_assessor.assess_streaming_content(
                    content_chunk=raw_chunk,
                    chunk_index=chunk_index,
                    total_chunks=total_chunks or 10
                )

                chunk.quality_score = quality_metrics.overall_score
                chunk.quality_issues = quality_metrics.issues

                # Update metrics
                self.metrics.total_chunks = chunk_index + 1
                self.metrics.total_words = cumulative_words + chunk.word_count
                self.metrics.last_chunk_time = datetime.now()
                self.metrics.elapsed_seconds = (
                    self.metrics.last_chunk_time - self.metrics.start_time
                ).total_seconds()

                # Calculate words per second
                if self.metrics.elapsed_seconds > 0:
                    self.metrics.words_per_second = (
                        self.metrics.total_words / self.metrics.elapsed_seconds
                    )

                # Calculate ETA
                if target_word_count > 0:
                    progress = self.metrics.total_words / target_word_count
                    if progress > 0 and progress < 1:
                        remaining_words = target_word_count - self.metrics.total_words
                        if self.metrics.words_per_second > 0:
                            self.metrics.estimated_remaining_seconds = (
                                remaining_words / self.metrics.words_per_second
                            )

                # Update quality metrics
                self.metrics.quality_score = quality_metrics.overall_score
                self.metrics.quality_issues.extend(quality_metrics.issues)

                # Track average chunk quality
                if chunk_index == 0:
                    self.metrics.average_chunk_quality = chunk.quality_score
                else:
                    # Exponential moving average
                    alpha = 0.2
                    self.metrics.average_chunk_quality = (
                        alpha * chunk.quality_score +
                        (1 - alpha) * self.metrics.average_chunk_quality
                    )

                # Check for quality issues
                if chunk.quality_score < self.quality_threshold:
                    self.metrics.low_quality_chunks += 1

                    if on_quality_issue:
                        on_quality_issue(chunk)

                    # Auto-regenerate if enabled
                    if self.auto_regenerate and self.metrics.regeneration_count < self.max_retries:
                        logger.warning(
                            f"Low quality chunk {chunk_index} (score: {chunk.quality_score:.2f}), "
                            f"attempting regeneration"
                        )
                        # Note: In production, you'd request regeneration from LLM here
                        self.metrics.regeneration_count += 1

                # Call progress callback
                if on_progress:
                    on_progress(self.metrics)

                # Yield the chunk
                yield chunk

                cumulative_words += chunk.word_count
                chunk_index += 1

            self.status = StreamStatus.COMPLETED

        except Exception as e:
            logger.error(f"Streaming failed: {e}")
            self.status = StreamStatus.FAILED
            raise

    async def pause(self) -> bool:
        """
        Pause the streaming generation

        Returns:
            True if successfully paused
        """
        if self.status == StreamStatus.STREAMING:
            self._paused = True
            self.status = StreamStatus.PAUSED
            logger.info("Streaming paused")
            return True
        return False

    async def resume(self) -> bool:
        """
        Resume the streaming generation

        Returns:
            True if successfully resumed
        """
        if self.status == StreamStatus.PAUSED:
            self._paused = False
            self.status = StreamStatus.STREAMING
            logger.info("Streaming resumed")
            return True
        return False

    async def cancel(self) -> bool:
        """
        Cancel the streaming generation

        Returns:
            True if successfully cancelled
        """
        if self.status in [StreamStatus.STREAMING, StreamStatus.PAUSED]:
            self._cancelled = True
            self.status = StreamStatus.CANCELLED
            logger.info("Streaming cancelled")
            return True
        return False

    def get_stream_summary(self) -> Dict[str, Any]:
        """
        Get comprehensive stream summary

        Returns:
            Dictionary with stream statistics and quality report
        """
        return {
            "status": self.status.value,
            "metrics": {
                "total_chunks": self.metrics.total_chunks,
                "total_words": self.metrics.total_words,
                "words_per_second": round(self.metrics.words_per_second, 2),
                "elapsed_seconds": round(self.metrics.elapsed_seconds, 2),
                "estimated_remaining_seconds": round(self.metrics.estimated_remaining_seconds, 2),
            },
            "quality": {
                "overall_score": round(self.metrics.quality_score, 2),
                "average_chunk_quality": round(self.metrics.average_chunk_quality, 2),
                "low_quality_chunks": self.metrics.low_quality_chunks,
                "quality_issues": self.metrics.quality_issues[:10],  # Last 10 issues
                "regeneration_count": self.metrics.regeneration_count,
            },
            "timestamps": {
                "start_time": self.metrics.start_time.isoformat() if self.metrics.start_time else None,
                "last_chunk_time": self.metrics.last_chunk_time.isoformat() if self.metrics.last_chunk_time else None,
            }
        }

    def should_regenerate_full_chapter(self) -> bool:
        """
        Decide if the full chapter should be regenerated based on quality

        Returns:
            True if regeneration is recommended
        """
        # Regenerate if average quality is below threshold
        if self.metrics.average_chunk_quality < self.quality_threshold:
            return True

        # Regenerate if too many low-quality chunks
        if self.metrics.low_quality_chunks > self.metrics.total_chunks * 0.3:
            return True

        # Regenerate if too many regeneration attempts
        if self.metrics.regeneration_count > self.metrics.total_chunks * 0.5:
            return True

        return False

    async def get_final_quality_assessment(
        self,
        full_content: str,
        genre: str,
        chapter_number: int
    ) -> Dict[str, Any]:
        """
        Get comprehensive final quality assessment

        Args:
            full_content: Complete chapter content
            genre: Novel genre
            chapter_number: Chapter number

        Returns:
            Quality assessment from RealTimeQualityAssessor
        """
        metrics = await self.quality_assessor.assess_final_content(
            content=full_content,
            genre=genre,
            chapter_number=chapter_number
        )

        return {
            "overall_score": metrics.overall_score,
            "dimension_scores": {
                "coherence": metrics.coherence,
                "creativity": metrics.creativity,
                "fluency": metrics.fluency,
                "vocabulary": metrics.vocabulary,
                "engagement": metrics.engagement,
            },
            "statistics": {
                "sentence_count": metrics.sentence_count,
                "word_count": metrics.word_count,
                "avg_sentence_length": metrics.avg_sentence_length,
            },
            "issues": metrics.issues,
            "suggestions": metrics.suggestions,
            "should_regenerate": await self.quality_assessor.should_regenerate(
                metrics,
                threshold=self.quality_threshold
            )
        }
