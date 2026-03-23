from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from contextlib import asynccontextmanager
import os
import time
import logging

from app.api.v1 import api_router
from app.db.session import engine, ensure_sqlite_schema_compatibility
from app.core.errors import (
    APIError,
    api_error_handler,
    http_exception_handler,
    general_exception_handler,
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan events for startup and shutdown"""
    # Startup
    logger.info("Starting up InkSpire API...")
    await ensure_sqlite_schema_compatibility()
    yield
    # Shutdown
    logger.info("Shutting down InkSpire API...")
    await engine.dispose()


# Configure CORS - MUST be before creating the app
origins = os.getenv(
    "CORS_ORIGINS",
    "http://localhost:3000,http://localhost:3001,http://localhost:3002",
).split(",")

# Create FastAPI app
app = FastAPI(
    title="InkSpire API",
    description="AI-Powered Novel Generation Platform",
    version="1.0.0",
    lifespan=lifespan,
)

# Add CORS middleware AFTER app creation
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"],
)


@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Log all requests with timing information"""
    start_time = time.time()

    # Log request
    logger.info(f"Request: {request.method} {request.url.path}")

    # Process request
    response = await call_next(request)

    # Calculate duration
    duration = time.time() - start_time

    # Log response
    logger.info(
        f"Response: {response.status_code} - "
        f"{request.method} {request.url.path} - "
        f"{duration:.3f}s"
    )

    # Add rate limit headers
    response.headers["X-Response-Time"] = f"{duration:.3f}s"

    return response

# Include API router
app.include_router(api_router, prefix="/api/v1")

# Register exception handlers
app.add_exception_handler(APIError, api_error_handler)
app.add_exception_handler(HTTPException, http_exception_handler)
app.add_exception_handler(Exception, general_exception_handler)


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Welcome to InkSpire API",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}
