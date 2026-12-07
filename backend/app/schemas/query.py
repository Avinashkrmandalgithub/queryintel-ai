
from typing import Any, Literal

from pydantic import BaseModel, Field, ConfigDict


class QueryRequest(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    question: str = Field(
        min_length=3,
        max_length=2000,
    )

    selected_metric: str | None = Field(
        default=None,
        max_length=100,
    )


class SQLGenerationResult(BaseModel):

    model_config = ConfigDict(extra="forbid")

    status: Literal[
        "generated",
        "clarification_required",
        "unsupported",
    ]

    sql: str | None

    explanation: str

    clarification_question: str | None

    options: list[str]

    chart_type: Literal[
        "table",
        "bar",
        "line",
        "pie",
        "metric",
    ]


class QueryResponse(SQLGenerationResult):

    model_name: str | None = None

    input_tokens: int = 0

    output_tokens: int = 0

    latency_ms: float = 0

    executed: bool = False

    columns: list[str] = Field(
        default_factory=list
    )

    rows: list[list[Any]] = Field(
        default_factory=list
    )

    row_count: int = 0

    truncated: bool = False

    execution_time_ms: float = 0

    total_latency_ms: float = 0
