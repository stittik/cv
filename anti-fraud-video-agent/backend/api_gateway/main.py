"""
Anti-Fraud Video Agent - API Gateway
Main FastAPI application entry point
"""

from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import JSONResponse
from prometheus_client import make_asgi_app
import sentry_sdk
from sentry_sdk.integrations.fastapi import FastApiIntegration
from loguru import logger
import sys

from api_gateway.config import settings
from api_gateway.routes import (
    transaction_router,
    verification_router,
    admin_router,
    health_router,
    webhook_router
)
from api_gateway.middleware import (
    RateLimitMiddleware,
    RequestLoggingMiddleware,
    AuthenticationMiddleware
)
from services.database.postgres import init_db, close_db
from services.database.mongodb import init_mongo, close_mongo
from services.database.redis_client import init_redis, close_redis
from services.vault.client import init_vault


# Configure logging
logger.remove()
logger.add(
    sys.stdout,
    format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan> - <level>{message}</level>",
    level=settings.LOG_LEVEL
)
logger.add(
    "logs/api_{time:YYYY-MM-DD}.log",
    rotation="00:00",
    retention="30 days",
    level="INFO"
)


# Initialize Sentry for error tracking
if settings.SENTRY_DSN:
    sentry_sdk.init(
        dsn=settings.SENTRY_DSN,
        environment=settings.ENVIRONMENT,
        traces_sample_rate=settings.SENTRY_TRACES_SAMPLE_RATE,
        integrations=[FastApiIntegration()]
    )


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager"""
    # Startup
    logger.info("🚀 Starting Anti-Fraud Video Agent API Gateway")
    
    # Initialize databases
    await init_db()
    logger.info("✅ PostgreSQL connected")
    
    await init_mongo()
    logger.info("✅ MongoDB connected")
    
    await init_redis()
    logger.info("✅ Redis connected")
    
    # Initialize Vault
    await init_vault()
    logger.info("✅ Vault connected")
    
    logger.info(f"🌐 API Gateway running on {settings.API_HOST}:{settings.API_PORT}")
    logger.info(f"📊 Environment: {settings.ENVIRONMENT}")
    
    yield
    
    # Shutdown
    logger.info("🛑 Shutting down Anti-Fraud Video Agent API Gateway")
    await close_db()
    await close_mongo()
    await close_redis()
    logger.info("✅ All connections closed")


# Create FastAPI application
app = FastAPI(
    title="Anti-Fraud Video Agent API",
    description="Production-ready fraud prevention system for Indian banks with AI-powered video verification",
    version="1.0.0",
    docs_url="/docs" if settings.DEBUG else None,
    redoc_url="/redoc" if settings.DEBUG else None,
    lifespan=lifespan
)


# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=settings.CORS_ALLOW_CREDENTIALS,
    allow_methods=settings.CORS_ALLOW_METHODS.split(","),
    allow_headers=settings.CORS_ALLOW_HEADERS.split(","),
)


# GZip Compression
app.add_middleware(GZipMiddleware, minimum_size=1000)


# Custom Middleware
app.add_middleware(RequestLoggingMiddleware)
if settings.RATE_LIMIT_ENABLED:
    app.add_middleware(RateLimitMiddleware)


# Include routers
app.include_router(health_router, prefix="/health", tags=["Health"])
app.include_router(transaction_router, prefix="/api/v1/transaction", tags=["Transaction"])
app.include_router(verification_router, prefix="/api/v1/verification", tags=["Verification"])
app.include_router(webhook_router, prefix="/api/v1/webhook", tags=["Webhook"])
app.include_router(admin_router, prefix="/api/v1/admin", tags=["Admin"])


# Prometheus metrics endpoint
if settings.PROMETHEUS_ENABLED:
    metrics_app = make_asgi_app()
    app.mount("/metrics", metrics_app)


# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": "Internal server error",
            "message": str(exc) if settings.DEBUG else "An unexpected error occurred",
            "request_id": request.state.request_id if hasattr(request.state, "request_id") else None
        }
    )


# Root endpoint
@app.get("/")
async def root():
    return {
        "service": "Anti-Fraud Video Agent API",
        "version": "1.0.0",
        "status": "operational",
        "environment": settings.ENVIRONMENT,
        "docs": "/docs" if settings.DEBUG else "disabled"
    }


# API Info endpoint
@app.get("/api/v1/info")
async def api_info():
    return {
        "service": "Anti-Fraud Video Agent",
        "version": "1.0.0",
        "description": "AI-powered video verification for high-value transactions",
        "features": [
            "Liveness Detection (PAD Level 2)",
            "Face Matching against KYC",
            "Voice Biometrics",
            "Secret Question Verification",
            "Intent Verification",
            "Real-time Decision Engine",
            "HITL Escalation"
        ],
        "supported_languages": ["en-IN", "hi-IN"],
        "min_verification_amount": settings.MIN_VERIFICATION_AMOUNT,
        "verification_timeout": settings.VERIFICATION_TIMEOUT_SECONDS,
        "max_concurrent_verifications": settings.MAX_CONCURRENT_VERIFICATIONS
    }


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "main:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=settings.API_RELOAD,
        workers=settings.API_WORKERS if not settings.API_RELOAD else 1,
        log_level=settings.LOG_LEVEL.lower()
    )
