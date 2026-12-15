
"""Main FastAPI application for EnergySense AI."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.app.core.config import settings
from backend.app.api.energy import router as energy_router
from backend.app.api.forecast import router as forecast_router


app = FastAPI(
    title=settings.app_name,
    description="Smart Energy Monitoring, Forecasting & Optimization Platform API",
    version=settings.app_version,
    docs_url="/docs",
    redoc_url="/redoc",
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(
    energy_router,
    prefix="/api/v1",
)

app.include_router(
    forecast_router,
    prefix="/api/v1",
)


@app.get("/", tags=["Root"])
def root():
    """Root endpoint providing basic application information."""

    return {
        "name": settings.app_name,
        "version": settings.app_version,
        "environment": settings.app_env,
        "message": "EnergySense AI API is running",
        "docs": "/docs",
    }


@app.get("/api/v1/health", tags=["Health"])
def health_check():
    """Basic application health check."""

    return {
        "status": "healthy",
        "application": settings.app_name,
        "version": settings.app_version,
        "environment": settings.app_env,
    }
