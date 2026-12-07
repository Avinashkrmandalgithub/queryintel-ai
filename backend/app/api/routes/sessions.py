from contextlib import contextmanager
from time import perf_counter
from uuid import UUID

from app.schemas.session import RenameSessionRequest
from fastapi import Response

import psycopg

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Request,
    Query,
)

from psycopg_pool import PoolTimeout

from app.security.auth import get_current_user

from app.schemas.query import QueryRequest

from app.schemas.session import (
    CreateSessionRequest,
    SessionResponse,
    HistoryResponse,
    SessionQueryResponse,
)

from app.repositories.session_repository import (
    SessionRepository,
)

from app.api.routes.query import ask_question


router = APIRouter(
    prefix="/sessions",
    tags=["Chat Sessions"],
)


@contextmanager
def database_connection(request):

    try:

        with request.app.state.app_pool.connection() as conn:
            yield conn

    except (psycopg.Error, PoolTimeout):

        raise HTTPException(
            status_code=503,
            detail="Application database unavailable",
        )


@router.post(
    "",
    response_model=SessionResponse,
    status_code=201,
)
def create_session(
    payload: CreateSessionRequest,
    request: Request,
    user=Depends(get_current_user),
):

    with database_connection(request) as conn:

        return SessionRepository.create_session(
            conn,
            user["id"],
            payload.title,
        )


@router.get(
    "",
    response_model=list[SessionResponse],
)
def list_sessions(
    request: Request,
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    user=Depends(get_current_user),
):

    with database_connection(request) as conn:

        return SessionRepository.list_sessions(
            conn,
            user["id"],
            limit,
            offset,
        )


@router.get(
    "/{session_id}/history",
    response_model=list[HistoryResponse],
)
def get_history(
    session_id: UUID,
    request: Request,
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    user=Depends(get_current_user),
):

    with database_connection(request) as conn:

        session = SessionRepository.get_session(
            conn,
            session_id,
            user["id"],
        )

        if not session:

            raise HTTPException(
                status_code=404,
                detail="Session not found",
            )

        return SessionRepository.get_history(
            conn,
            session_id,
            user["id"],
            limit,
            offset,
        )


@router.post(
    "/{session_id}/ask",
    response_model=SessionQueryResponse,
)
def ask_in_session(
    session_id: UUID,
    payload: QueryRequest,
    request: Request,
    user=Depends(get_current_user),
):

    start_time = perf_counter()

    # Register the question before AI execution
    with database_connection(request) as conn:

        history = SessionRepository.start_query(
            conn,
            session_id,
            user["id"],
            payload.question,
            payload.selected_metric,
        )

        if not history:

            raise HTTPException(
                status_code=404,
                detail="Session not found",
            )

    history_id = history["id"]

    def elapsed():

        return round(
            (perf_counter() - start_time) * 1000,
            3,
        )

    try:

        # Reuse our existing secure AI pipeline
        result = ask_question(
            payload=payload,
            request=request,
            user=user,
        )

    except HTTPException as exc:

        status = (
            "rejected"
            if exc.status_code == 422
            else "failed"
        )

        with database_connection(request) as conn:

            SessionRepository.finish_query(
                conn=conn,
                history_id=history_id,
                session_id=session_id,
                user_id=user["id"],
                status=status,
                error_message=str(exc.detail),
                elapsed_ms=elapsed(),
            )

        raise

    except Exception:

        with database_connection(request) as conn:

            SessionRepository.finish_query(
                conn=conn,
                history_id=history_id,
                session_id=session_id,
                user_id=user["id"],
                status="failed",
                error_message="Internal query processing error",
                elapsed_ms=elapsed(),
            )

        raise HTTPException(
            status_code=500,
            detail="Internal query processing error",
        )

    status = {
        "generated": "success",
        "clarification_required": "clarification_required",
        "unsupported": "rejected",
    }[result.status]

    with database_connection(request) as conn:

        SessionRepository.finish_query(
            conn=conn,
            history_id=history_id,
            session_id=session_id,
            user_id=user["id"],
            status=status,
            result=result,
            elapsed_ms=elapsed(),
        )

    return SessionQueryResponse(
        **result.model_dump(),
        session_id=session_id,
        history_id=history_id,
    )

@router.patch(
    "/{session_id}",
    response_model=SessionResponse,
)
def rename_session(
    session_id: UUID,
    payload: RenameSessionRequest,
    request: Request,
    user=Depends(get_current_user),
):

    with database_connection(request) as conn:

        session = SessionRepository.rename_session(
            conn,
            session_id,
            user["id"],
            payload.title,
        )

        if not session:
            raise HTTPException(
                status_code=404,
                detail="Session not found",
            )

        return session


@router.delete(
    "/{session_id}",
    status_code=204,
    response_class=Response,
)
def delete_session(
    session_id: UUID,
    request: Request,
    user=Depends(get_current_user),
):

    with database_connection(request) as conn:

        deleted = SessionRepository.delete_session(
            conn,
            session_id,
            user["id"],
        )

        if not deleted:
            raise HTTPException(
                status_code=404,
                detail="Session not found",
            )

    return Response(status_code=204)
