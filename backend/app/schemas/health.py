from pydantic import BaseModel


class HealthResponse(BaseModel):

    status: str
    service: str
    version: str


class ReadinessResponse(BaseModel):

    status: str
    application_database: str
    analytics_database: str
