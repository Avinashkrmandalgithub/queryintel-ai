from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field, ConfigDict

from app.schemas.query import QueryResponse


class CreateSessionRequest(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    title: str = Field(
        default="New conversation",
        min_length=1,
        max_length=100,
    )


class SessionResponse(BaseModel):

    id: UUID
    title: str
    created_at: datetime
    updated_at: datetime


class HistoryResponse(BaseModel):

    id: UUID
    session_id: UUID
    question: str
    clarified_question: str | None
    generated_sql: str | None
    status: str
    error_message: str | None
    result_payload: QueryResponse | None
    created_at: datetime


class SessionQueryResponse(QueryResponse):

    session_id: UUID
    history_id: UUID

class RenameSessionRequest(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    title: str = Field(
        min_length=1,
        max_length=100,
    )
