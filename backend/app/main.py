from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.router import api_router
from app.core.config import get_settings
from app.db.connection import create_pool
from app.ai.context import get_database_schema
from app.api.routes.reports import router as reports_router


settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):

    app_pool = create_pool(settings, "app")
    analytics_pool = create_pool(settings, "analytics")

    try:

        app_pool.open(wait=True, timeout=10)

        analytics_pool.open(wait=True, timeout=10)

        app.state.app_pool = app_pool
        app.state.analytics_pool = analytics_pool

        print("Database connection pools initialized")

        app.state.database_schema = get_database_schema(
        app.state.analytics_pool
        )

        yield

    finally:

        analytics_pool.close()
        app_pool.close()

        print("Database connection pools closed")


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description=(
        "Intelligent, secure and ambiguity-aware "
        "Text-to-SQL analytics engine."
    ),
    lifespan=lifespan,
)


app.include_router(
    api_router,
    prefix="/api/v1",
)

app.include_router(
    reports_router,
    prefix="/api/v1",
)


@app.get("/", tags=["Root"])
def root():

    return {
        "service": settings.app_name,
        "version": settings.app_version,
        "status": "running",
        "documentation": "/docs",
    }
