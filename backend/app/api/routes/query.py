
from time import perf_counter

import psycopg

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Request,
)

from google.genai.errors import APIError
from psycopg_pool import PoolTimeout
from pydantic import ValidationError

from app.security.auth import get_current_user

from app.schemas.query import (
    QueryRequest,
    QueryResponse,
)

from app.ai.context import get_database_schema
from app.ai.clarification import detect_ambiguity
from app.ai.sql_generator import generate_sql

from app.security.sql_validator import (
    SQLValidationError,
)

from app.services.query_executor import execute_query


router = APIRouter(
    prefix="/query",
    tags=["AI Query Engine"],
)


@router.post(
    "/generate",
    response_model=QueryResponse,
)
def generate_query(
    payload: QueryRequest,
    request: Request,
    user=Depends(get_current_user),
):

    start_time = perf_counter()

    try:

        ambiguity = detect_ambiguity(
            payload.question
        )

        if ambiguity:

            if not payload.selected_metric:

                return QueryResponse(
                    status="clarification_required",
                    sql=None,
                    explanation="The requested metric is ambiguous.",
                    clarification_question=ambiguity["question"],
                    options=ambiguity["options"],
                    chart_type="table",
                    latency_ms=round(
                        (perf_counter() - start_time) * 1000,
                        3,
                    ),
                )

            if payload.selected_metric not in ambiguity["options"]:

                raise HTTPException(
                    status_code=422,
                    detail="Invalid metric selection",
                )

        elif payload.selected_metric is not None:

            raise HTTPException(
                status_code=422,
                detail="Metric selection is not required",
            )

        schema = get_database_schema(
            request.app.state.analytics_pool
        )

        return generate_sql(
            question=payload.question,
            database_schema=schema,
            selected_metric=payload.selected_metric,
        )

    except APIError as exc:

        print("Gemini error code:", exc.code)
        print("Gemini error status:", exc.status)

        if exc.code == 429:

            raise HTTPException(
                status_code=429,
                detail="Gemini free-tier quota or rate limit exceeded",
            )

        if exc.code in (401, 403):

            raise HTTPException(
                status_code=503,
                detail="Gemini API authentication or access failed",
            )

        if exc.code == 404:

            raise HTTPException(
                status_code=503,
                detail="Configured Gemini model is unavailable",
            )

        if exc.code in (500, 502, 503, 504):

            raise HTTPException(
                status_code=503,
                detail="Gemini service is temporarily unavailable",
                headers={"Retry-After": "5"},
            )

        raise HTTPException(
            status_code=502,
            detail="Gemini API request failed",
        )

    except (psycopg.Error, PoolTimeout):

        raise HTTPException(
            status_code=503,
            detail="Analytics database unavailable",
        )

    except (ValidationError, RuntimeError):

        raise HTTPException(
            status_code=502,
            detail="AI query generation failed",
        )


# Complete question-to-answer endpoint
@router.post(
    "/ask",
    response_model=QueryResponse,
)
def ask_question(
    payload: QueryRequest,
    request: Request,
    user=Depends(get_current_user),
):

    start_time = perf_counter()

    result = generate_query(
        payload=payload,
        request=request,
        user=user,
    )

    # Clarification and unsupported requests
    # must never reach database execution.
    if result.status != "generated":

        result.total_latency_ms = round(
            (perf_counter() - start_time) * 1000,
            3,
        )

        return result

    try:

        execution = execute_query(
            pool=request.app.state.analytics_pool,
            generated_sql=result.sql or "",
        )

        return result.model_copy(
            update={
                **execution,
                "total_latency_ms": round(
                    (perf_counter() - start_time) * 1000,
                    3,
                ),
            }
        )

    except SQLValidationError:

        raise HTTPException(
            status_code=422,
            detail="Generated SQL failed security validation",
        )

    except psycopg.errors.QueryCanceled:

        raise HTTPException(
            status_code=504,
            detail="Database query exceeded execution timeout",
        )

    except PoolTimeout:

        raise HTTPException(
            status_code=503,
            detail="Database connection unavailable",
        )

    except psycopg.Error:

        raise HTTPException(
            status_code=422,
            detail="Generated SQL could not be executed",
        )

    except RuntimeError:

        raise HTTPException(
            status_code=503,
            detail="Secure execution unavailable",
        )
