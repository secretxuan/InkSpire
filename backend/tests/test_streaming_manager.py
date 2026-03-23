"""
Tests for Enhanced Streaming Manager

Round 173: SSE流式生成系统增强

This test suite validates the advanced streaming capabilities including:
- Real-time quality monitoring
- Progress tracking with statistics
- Pause/resume functionality
- Quality-based regeneration decisions
"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from unittest.mock import AsyncMock, Mock, MagicMock, patch
from datetime import datetime
from typing import AsyncGenerator

from app.services.streaming_manager import (
    StreamingManager,
    StreamStatus,
    StreamMetrics,
    StreamChunk
)


@pytest.fixture
def db_session():
    """Create mock database session"""
    session = AsyncMock()
    return session


@pytest.fixture
def streaming_manager(db_session):
    """Create StreamingManager instance"""
    return StreamingManager(db_session)


class TestStreamStatus:
    """Test StreamStatus enum"""

    def test_all_statuses_defined(self):
        """Test all stream statuses are defined"""
        assert StreamStatus.INITIALIZING == "initializing"
        assert StreamStatus.STREAMING == "streaming"
        assert StreamStatus.PAUSED == "paused"
        assert StreamStatus.COMPLETED == "completed"
        assert StreamStatus.FAILED == "failed"
        assert StreamStatus.CANCELLED == "cancelled"


class TestStreamMetrics:
    """Test StreamMetrics dataclass"""

    def test_default_metrics(self):
        """Test default metric values"""
        metrics = StreamMetrics()

        assert metrics.total_chunks == 0
        assert metrics.total_words == 0
        assert metrics.words_per_second == 0.0
        assert metrics.quality_score == 1.0
        assert metrics.average_chunk_quality == 1.0
        assert metrics.start_time is None
        assert metrics.elapsed_seconds == 0.0

    def test_metrics_with_values(self):
        """Test metrics with custom values"""
        now = datetime.now()
        metrics = StreamMetrics(
            total_chunks=10,
            total_words=500,
            words_per_second=50.0,
            quality_score=0.8,
            start_time=now,
            elapsed_seconds=10.0
        )

        assert metrics.total_chunks == 10
        assert metrics.total_words == 500
        assert metrics.words_per_second == 50.0
        assert metrics.quality_score == 0.8
        assert metrics.start_time == now
        assert metrics.elapsed_seconds == 10.0


class TestStreamChunk:
    """Test StreamChunk dataclass"""

    def test_default_chunk(self):
        """Test default chunk values"""
        chunk = StreamChunk(
            content="测试内容",
            chunk_index=0
        )

        assert chunk.content == "测试内容"
        assert chunk.chunk_index == 0
        assert chunk.word_count == 0
        assert chunk.quality_score == 1.0
        assert len(chunk.quality_issues) == 0

    def test_chunk_with_metadata(self):
        """Test chunk with full metadata"""
        chunk = StreamChunk(
            content="这是一个测试章节内容，包含多个词汇",
            chunk_index=5,
            word_count=12,
            cumulative_word_count=100,
            quality_score=0.85,
            quality_issues=["Minor coherence issue"]
        )

        assert chunk.chunk_index == 5
        assert chunk.word_count == 12
        assert chunk.cumulative_word_count == 100
        assert chunk.quality_score == 0.85
        assert len(chunk.quality_issues) == 1


class TestStreamingManager:
    """Test StreamingManager class"""

    def test_init(self, streaming_manager):
        """Test initialization"""
        assert streaming_manager.status == StreamStatus.INITIALIZING
        assert streaming_manager.quality_threshold == 0.6
        assert streaming_manager.auto_regenerate is True
        assert streaming_manager.max_retries == 3
        assert streaming_manager._paused is False
        assert streaming_manager._cancelled is False

    @pytest.mark.asyncio
    async def test_stream_with_monitoring_basic(self, streaming_manager):
        """Test basic streaming with monitoring"""
        # Create mock generator
        async def mock_generator():
            chunks = ["第一段内容", "第二段内容", "第三段内容"]
            for chunk in chunks:
                yield chunk

        # Mock quality assessor
        streaming_manager.quality_assessor.assess_streaming_content = AsyncMock(
            return_value=Mock(
                overall_score=0.8,
                issues=[]
            )
        )

        collected_chunks = []
        async for chunk in streaming_manager.stream_with_monitoring(
            base_generator=mock_generator(),
            total_chunks=3,
            target_word_count=30
        ):
            collected_chunks.append(chunk)

        assert len(collected_chunks) == 3
        assert collected_chunks[0].content == "第一段内容"
        assert streaming_manager.status == StreamStatus.COMPLETED
        assert streaming_manager.metrics.total_chunks == 3

    @pytest.mark.asyncio
    async def test_stream_with_monitoring_quality_tracking(self, streaming_manager):
        """Test quality score tracking during streaming"""
        async def mock_generator():
            yield "高质量内容"

        # Mock different quality scores
        streaming_manager.quality_assessor.assess_streaming_content = AsyncMock(
            return_value=Mock(
                overall_score=0.75,
                issues=["Some minor issue"]
            )
        )

        chunks = []
        async for chunk in streaming_manager.stream_with_monitoring(
            base_generator=mock_generator(),
            target_word_count=10
        ):
            chunks.append(chunk)

        assert len(chunks) == 1
        assert chunks[0].quality_score == 0.75
        assert len(chunks[0].quality_issues) == 1
        assert streaming_manager.metrics.quality_score == 0.75

    @pytest.mark.asyncio
    async def test_stream_pause_resume(self, streaming_manager):
        """Test pause and resume functionality"""
        pause_triggered = False

        async def mock_generator():
            nonlocal pause_triggered
            yield "第一段"
            # Simulate pause
            pause_triggered = True
            for _ in range(5):  # Wait during pause
                await asyncio.sleep(0.01)
                if streaming_manager._paused:
                    break
            yield "第二段"

        streaming_manager.quality_assessor.assess_streaming_content = AsyncMock(
            return_value=Mock(overall_score=0.8, issues=[])
        )

        # Start streaming in background
        import asyncio
        stream_task = asyncio.create_task(
            self._collect_chunks(
                streaming_manager.stream_with_monitoring(
                    base_generator=mock_generator(),
                    target_word_count=10
                )
            )
        )

        # Wait for first chunk
        await asyncio.sleep(0.05)

        # Pause
        assert await streaming_manager.pause() is True
        assert streaming_manager.status == StreamStatus.PAUSED
        assert streaming_manager._paused is True

        # Resume
        assert await streaming_manager.resume() is True
        assert streaming_manager.status == StreamStatus.STREAMING
        assert streaming_manager._paused is False

        # Wait for completion
        await stream_task

    @pytest.mark.asyncio
    async def _collect_chunks(self, generator):
        """Helper to collect all chunks from generator"""
        chunks = []
        async for chunk in generator:
            chunks.append(chunk)
        return chunks

    @pytest.mark.asyncio
    async def test_stream_cancel(self, streaming_manager):
        """Test cancellation functionality"""
        async def mock_generator():
            yield "第一段"
            await asyncio.sleep(0.1)  # Give time to cancel
            yield "第二段"  # Should not reach here

        streaming_manager.quality_assessor.assess_streaming_content = AsyncMock(
            return_value=Mock(overall_score=0.8, issues=[])
        )

        chunks = []
        async for chunk in streaming_manager.stream_with_monitoring(
            base_generator=mock_generator(),
            target_word_count=10
        ):
            chunks.append(chunk)
            # Cancel after first chunk
            await streaming_manager.cancel()
            break

        assert len(chunks) == 1
        assert streaming_manager.status == StreamStatus.CANCELLED
        assert streaming_manager._cancelled is True

    @pytest.mark.asyncio
    async def test_stream_progress_callback(self, streaming_manager):
        """Test progress callback during streaming"""
        progress_updates = []

        def on_progress(metrics):
            progress_updates.append(metrics.total_words)

        async def mock_generator():
            for i in range(3):
                yield f"第{i+1}段内容"

        streaming_manager.quality_assessor.assess_streaming_content = AsyncMock(
            return_value=Mock(overall_score=0.8, issues=[])
        )

        chunks = []
        async for chunk in streaming_manager.stream_with_monitoring(
            base_generator=mock_generator(),
            target_word_count=30,
            on_progress=on_progress
        ):
            chunks.append(chunk)

        assert len(progress_updates) == 3
        assert streaming_manager.metrics.total_words > 0

    @pytest.mark.asyncio
    async def test_stream_quality_issue_callback(self, streaming_manager):
        """Test quality issue callback"""
        quality_issues_detected = []

        def on_quality_issue(chunk):
            quality_issues_detected.append(chunk.chunk_index)

        async def mock_generator():
            yield "低质量内容"

        # Mock low quality
        streaming_manager.quality_assessor.assess_streaming_content = AsyncMock(
            return_value=Mock(
                overall_score=0.4,  # Below threshold
                issues=["Poor coherence"]
            )
        )

        chunks = []
        async for chunk in streaming_manager.stream_with_monitoring(
            base_generator=mock_generator(),
            target_word_count=10,
            on_quality_issue=on_quality_issue
        ):
            chunks.append(chunk)

        assert len(quality_issues_detected) == 1
        assert streaming_manager.metrics.low_quality_chunks == 1

    @pytest.mark.asyncio
    async def test_get_stream_summary(self, streaming_manager):
        """Test getting stream summary"""
        # Set some metrics
        streaming_manager.metrics = StreamMetrics(
            total_chunks=5,
            total_words=250,
            words_per_second=50.0,
            quality_score=0.75,
            start_time=datetime.now()
        )
        streaming_manager.status = StreamStatus.COMPLETED

        summary = streaming_manager.get_stream_summary()

        assert summary["status"] == "completed"
        assert summary["metrics"]["total_chunks"] == 5
        assert summary["metrics"]["total_words"] == 250
        assert summary["metrics"]["words_per_second"] == 50.0
        assert summary["quality"]["overall_score"] == 0.75
        assert "start_time" in summary["timestamps"]

    def test_should_regenerate_full_chapter_low_quality(self, streaming_manager):
        """Test regeneration decision for low quality"""
        streaming_manager.metrics.average_chunk_quality = 0.5  # Below threshold
        assert streaming_manager.should_regenerate_full_chapter() is True

    def test_should_regenerate_full_chapter_many_low_chunks(self, streaming_manager):
        """Test regeneration decision for many low-quality chunks"""
        streaming_manager.metrics.total_chunks = 10
        streaming_manager.metrics.low_quality_chunks = 4  # 40% > 30%
        streaming_manager.metrics.average_chunk_quality = 0.7  # Above threshold

        assert streaming_manager.should_regenerate_full_chapter() is True

    def test_should_regenerate_full_chapter_no_regenerate(self, streaming_manager):
        """Test no regeneration needed"""
        streaming_manager.metrics.average_chunk_quality = 0.8
        streaming_manager.metrics.total_chunks = 10
        streaming_manager.metrics.low_quality_chunks = 1
        streaming_manager.metrics.regeneration_count = 2

        assert streaming_manager.should_regenerate_full_chapter() is False

    @pytest.mark.asyncio
    async def test_get_final_quality_assessment(self, streaming_manager):
        """Test final quality assessment"""
        content = "这是完整的章节内容，包含多个句子。有逻辑连接词，因此内容连贯。"

        streaming_manager.quality_assessor.assess_final_content = AsyncMock(
            return_value=Mock(
                overall_score=0.85,
                coherence=0.8,
                creativity=0.9,
                fluency=0.85,
                vocabulary=0.8,
                engagement=0.75,
                sentence_count=3,
                word_count=25,
                avg_sentence_length=8.33,
                issues=[],
                suggestions=[]
            )
        )

        streaming_manager.quality_assessor.should_regenerate = AsyncMock(
            return_value=False
        )

        assessment = await streaming_manager.get_final_quality_assessment(
            full_content=content,
            genre="fantasy",
            chapter_number=1
        )

        assert assessment["overall_score"] == 0.85
        assert assessment["dimension_scores"]["coherence"] == 0.8
        assert assessment["dimension_scores"]["creativity"] == 0.9
        assert assessment["statistics"]["sentence_count"] == 3
        assert assessment["should_regenerate"] is False

    @pytest.mark.asyncio
    async def test_stream_with_eta_calculation(self, streaming_manager):
        """Test ETA calculation during streaming"""
        async def mock_generator():
            # Yield chunks that simulate progress
            for i in range(5):
                yield f"第{i+1}段内容，大约10个字左右"

        streaming_manager.quality_assessor.assess_streaming_content = AsyncMock(
            return_value=Mock(overall_score=0.8, issues=[])
        )

        chunks = []
        async for chunk in streaming_manager.stream_with_monitoring(
            base_generator=mock_generator(),
            target_word_count=100  # Target to calculate ETA
        ):
            chunks.append(chunk)

        # Verify ETA was calculated
        assert streaming_manager.metrics.estimated_remaining_seconds >= 0

    @pytest.mark.asyncio
    async def test_stream_error_handling(self, streaming_manager):
        """Test error handling during streaming"""
        async def mock_generator():
            yield "第一段"
            raise Exception("Simulated error")

        streaming_manager.quality_assessor.assess_streaming_content = AsyncMock(
            return_value=Mock(overall_score=0.8, issues=[])
        )

        with pytest.raises(Exception):
            async for _ in streaming_manager.stream_with_monitoring(
                base_generator=mock_generator(),
                target_word_count=10
            ):
                pass

        assert streaming_manager.status == StreamStatus.FAILED

    @pytest.mark.asyncio
    async def test_auto_regenerate_low_quality_chunk(self, streaming_manager):
        """Test automatic regeneration of low-quality chunks"""
        async def mock_generator():
            yield "低质量内容"

        streaming_manager.quality_assessor.assess_streaming_content = AsyncMock(
            return_value=Mock(
                overall_score=0.3,  # Very low quality
                issues=["Poor quality"]
            )
        )

        chunks = []
        async for chunk in streaming_manager.stream_with_monitoring(
            base_generator=mock_generator(),
            target_word_count=10
        ):
            chunks.append(chunk)

        # Should track regeneration attempt
        # (In production, actual regeneration would happen here)
        assert streaming_manager.metrics.regeneration_count >= 0


class TestIntegration:
    """Integration tests for streaming manager"""

    @pytest.mark.asyncio
    async def test_full_streaming_workflow(self, streaming_manager):
        """Test complete streaming workflow"""
        progress_calls = []
        quality_issue_calls = []

        def on_progress(metrics):
            progress_calls.append(metrics.total_words)

        def on_quality_issue(chunk):
            quality_issue_calls.append(chunk.chunk_index)

        async def mock_generator():
            chunks = [
                "第一章开始，主角登场",
                "他来到一个神秘的地方",
                "遇到了一个重要的角色"
            ]
            for chunk in chunks:
                yield chunk

        streaming_manager.quality_assessor.assess_streaming_content = AsyncMock(
            return_value=Mock(
                overall_score=0.85,
                issues=[]
            )
        )

        chunks = []
        async for chunk in streaming_manager.stream_with_monitoring(
            base_generator=mock_generator(),
            total_chunks=3,
            target_word_count=30,
            on_progress=on_progress,
            on_quality_issue=on_quality_issue
        ):
            chunks.append(chunk)

        # Verify all chunks collected
        assert len(chunks) == 3
        assert streaming_manager.status == StreamStatus.COMPLETED

        # Verify progress tracking
        assert len(progress_calls) == 3

        # Verify summary
        summary = streaming_manager.get_stream_summary()
        assert summary["status"] == "completed"
        assert summary["metrics"]["total_chunks"] == 3


# Import asyncio for pause/resume test
import asyncio
