import logging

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
from app.services.quota import reserve_quota

from app.schemas.query import (
    QueryRequest,
    QueryResponse,
)

from app.ai.clarification import detect_ambiguity
from app.ai.sql_generator import generate_sql

from app.security.sql_validator import (
    SQLValidationError,
)

from app.services.query_executor import execute_query


logger = logging.getLogger(__name__)


router = APIRouter(
    prefix="/query",
    tags=["AI Query Engine"],
)


# ----------------------------------------
# Generate SQL from natural language
# ----------------------------------------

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

        # Detect deterministic business ambiguity
        ambiguity = detect_ambiguity(
            payload.question
        )

        if ambiguity:

            if not payload.selected_metric:

                return QueryResponse(
                    status="clarification_required",
                    sql=None,
                    explanation=(
                        "The requested metric is ambiguous."
                    ),
                    clarification_question=(
                        ambiguity["question"]
                    ),
                    options=ambiguity["options"],
                    chart_type="table",
                    latency_ms=round(
                        (perf_counter() - start_time) * 1000,
                        3,
                    ),
                )

            if (
                payload.selected_metric
                not in ambiguity["options"]
            ):

                raise HTTPException(
                    status_code=422,
                    detail="Invalid metric selection",
                )

        elif payload.selected_metric is not None:

            raise HTTPException(
                status_code=422,
                detail="Metric selection is not required",
            )

        # Reuse schema metadata loaded at application startup
        database_schema = getattr(
            request.app.state,
            "database_schema",
            None,
        )

        if not database_schema:

            logger.error(
                "Cached database schema is unavailable"
            )

            raise HTTPException(
                status_code=503,
                detail=(
                    "Analytics schema is not initialized"
                ),
            )

        # Generate structured SQL using Gemini
        reserve_quota(request, "ai_generation")
        return generate_sql(
            question=payload.question,
            database_schema=database_schema,
            selected_metric=payload.selected_metric,
        )

    # ----------------------------------------
    # Gemini API error handling
    # ----------------------------------------

    except APIError as exc:

        logger.warning(
            "Gemini API failure: code=%s, status=%s",
            exc.code,
            exc.status,
        )

        # Free-tier quota or rate limit
        if exc.code == 429:

            raise HTTPException(
                status_code=429,
                detail=(
                    "Gemini free-tier quota or rate limit exceeded"
                ),
            ) from exc

        # Invalid API configuration or permissions
        if exc.code in (401, 403):

            raise HTTPException(
                status_code=503,
                detail=(
                    "Gemini API authentication or access failed"
                ),
            ) from exc

        # Configured model unavailable
        if exc.code == 404:

            raise HTTPException(
                status_code=503,
                detail=(
                    "Configured Gemini model is unavailable"
                ),
            ) from exc

        # Temporary provider failure after SDK retry handling
        if exc.code in (500, 502, 503, 504):

            raise HTTPException(
                status_code=503,
                detail=(
                    "Gemini service is temporarily unavailable"
                ),
                headers={
                    "Retry-After": "5"
                },
            ) from exc

        raise HTTPException(
            status_code=502,
            detail="Gemini API request failed",
        ) from exc

    # ----------------------------------------
    # Database error handling
    # ----------------------------------------

    except (psycopg.Error, PoolTimeout) as exc:

        logger.error(
            "Analytics database failure: %s",
            type(exc).__name__,
        )

        raise HTTPException(
            status_code=503,
            detail="Analytics database unavailable",
        ) from exc

    # ----------------------------------------
    # Invalid AI response
    # ----------------------------------------

    except (ValidationError, RuntimeError) as exc:

        logger.error(
            "AI query generation failed: %s",
            type(exc).__name__,
        )

        raise HTTPException(
            status_code=502,
            detail="AI query generation failed",
        ) from exc


# ----------------------------------------
# Complete question-to-answer pipeline
# ----------------------------------------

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

    # Generate SQL or request clarification
    result = generate_query(
        payload=payload,
        request=request,
        user=user,
    )

    # Clarification and unsupported requests must
    # never reach database execution.
    if result.status != "generated":

        result.total_latency_ms = round(
            (perf_counter() - start_time) * 1000,
            3,
        )

        return result

    try:

        # Validate and execute SQL using restricted
        # analytics database connection pool.
        execution = execute_query(
            pool=request.app.state.analytics_pool,
            generated_sql=result.sql or "",
        )

        total_latency = round(
            (perf_counter() - start_time) * 1000,
            3,
        )

        # Combine AI response and execution results
        return result.model_copy(
            update={
                **execution,
                "total_latency_ms": total_latency,
            }
        )

    # ----------------------------------------
    # SQL security validation
    # ----------------------------------------

    except SQLValidationError as exc:

        logger.warning(
            "Generated SQL rejected by security validator"
        )

        raise HTTPException(
            status_code=422,
            detail=(
                "Generated SQL failed security validation"
            ),
        ) from exc

    # ----------------------------------------
    # Database execution timeout
    # ----------------------------------------

    except psycopg.errors.QueryCanceled as exc:

        logger.warning(
            "Analytics query execution timed out"
        )

        raise HTTPException(
            status_code=504,
            detail=(
                "Database query exceeded execution timeout"
            ),
        ) from exc

    # ----------------------------------------
    # Connection pool failure
    # ----------------------------------------

    except PoolTimeout as exc:

        logger.error(
            "Analytics connection pool unavailable"
        )

        raise HTTPException(
            status_code=503,
            detail="Database connection unavailable",
        ) from exc

    except psycopg.OperationalError as exc:

        logger.error(
            "Analytics database connection failed"
        )

        raise HTTPException(
            status_code=503,
            detail="Analytics database unavailable",
        ) from exc

    # ----------------------------------------
    # SQL execution error
    # ----------------------------------------

    except psycopg.Error as exc:

        logger.warning(
            "SQL execution failed: %s",
            type(exc).__name__,
        )

        raise HTTPException(
            status_code=422,
            detail="Generated SQL could not be executed",
        ) from exc

    # ----------------------------------------
    # Secure execution failure
    # ----------------------------------------

    except RuntimeError as exc:

        logger.error(
            "Secure query execution unavailable"
        )

        raise HTTPException(
            status_code=503,
            detail="Secure execution unavailable",
        ) from exc
