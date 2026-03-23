"""
Streaming utilities for SSE (Server-Sent Events)

This module provides utilities for streaming generation progress to the frontend
using Server-Sent Events (SSE).
"""

import json
from typing import AsyncGenerator, Optional
from fastapi import Request
from fastapi.responses import StreamingResponse


async def stream_generation(
    generator,
    request: Request,
    event_type: str = "message"
) -> StreamingResponse:
    """
    Wrap an async generator in SSE format

    Args:
        generator: Async generator yielding text chunks
        request: FastAPI request object
        event_type: SSE event type

    Returns:
        StreamingResponse with SSE formatting
    """

    async def event_stream():
        try:
            async for chunk in generator:
                # Check if client disconnected
                if await request.is_disconnected():
                    if hasattr(generator, "aclose"):
                        await generator.aclose()
                    break

                # Format as SSE
                data = json.dumps({"chunk": chunk})
                yield f"event: {event_type}\n"
                yield f"data: {data}\n\n"

            # Send completion event
            yield f"event: {event_type}\n"
            yield f"data: {json.dumps({'status': 'complete'})}\n\n"

        except Exception as e:
            # Send error event
            error_data = json.dumps({"status": "error", "error": str(e)})
            yield f"event: {event_type}\n"
            yield f"data: {error_data}\n\n"
        finally:
            if hasattr(generator, "aclose"):
                try:
                    await generator.aclose()
                except Exception:
                    pass

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",  # Disable nginx buffering
        }
    )


async def stream_progress(
    progress_updates: AsyncGenerator[dict, None],
    request: Request
) -> StreamingResponse:
    """
    Stream progress updates for long-running tasks

    Args:
        progress_updates: Async generator yielding progress dicts
        request: FastAPI request object

    Returns:
        StreamingResponse with SSE formatting
    """

    async def event_stream():
        try:
            async for update in progress_updates:
                # Check if client disconnected
                if await request.is_disconnected():
                    break

                # Format as SSE
                data = json.dumps(update)
                yield f"event: progress\n"
                yield f"data: {data}\n\n"

            # Send completion event
            yield f"event: progress\n"
            yield f"data: {json.dumps({'status': 'complete'})}\n\n"

        except Exception as e:
            # Send error event
            error_data = json.dumps({"status": "error", "error": str(e)})
            yield f"event: progress\n"
            yield f"data: {error_data}\n\n"

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        }
    )


def parse_stream_event(line: str) -> Optional[dict]:
    """
    Parse an SSE event line

    Args:
        line: A single line from SSE stream

    Returns:
        Parsed data dict or None
    """
    if line.startswith("data: "):
        data_str = line[6:]  # Remove "data: " prefix
        try:
            return json.loads(data_str)
        except json.JSONDecodeError:
            return None
    return None
