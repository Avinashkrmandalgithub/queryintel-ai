import psycopg

from fastapi import APIRouter, HTTPException, Request
from psycopg_pool import PoolTimeout

from app.core.config import get_settings
from app.schemas.health import (
    HealthResponse,
    ReadinessResponse,
)


router = APIRouter(
    prefix="/health",
    tags=["Health"],
)


@router.get("", response_model=HealthResponse)
def health_check():

    settings = get_settings()

    return HealthResponse(
        status="healthy",
        service=settings.app_name,
        version=settings.app_version,
    )


@router.get("/ready", response_model=ReadinessResponse)
def readiness_check(request: Request):

    try:

        with request.app.state.app_pool.connection() as conn:

            conn.execute(
                "SELECT 1 FROM app.users LIMIT 1"
            ).fetchone()

        with request.app.state.analytics_pool.connection() as conn:

            conn.execute(
                "SELECT 1 FROM analytics.sales_facts LIMIT 1"
            ).fetchone()

    except (psycopg.Error, PoolTimeout):

        raise HTTPException(
            status_code=503,
            detail="Database service unavailable",
        )

    return ReadinessResponse(
        status="ready",
        application_database="connected",
        analytics_database="connected",
    )
