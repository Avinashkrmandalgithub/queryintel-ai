import csv
import io
import logging

from uuid import UUID

import psycopg

from botocore.exceptions import BotoCoreError, ClientError
from app.services.quota import reserve_quota
from psycopg_pool import PoolTimeout

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Request,
)

from fastapi.responses import Response

from app.security.auth import get_current_user
from app.services.storage import store_report


router = APIRouter(
    prefix="/reports",
    tags=["Reports"],
)

logger = logging.getLogger(__name__)

MAX_REPORT_SIZE = 1024 * 1024


def safe_csv_value(value):

    if value is None:
        return ""

    if isinstance(value, str):

        stripped = value.lstrip()

        if (
            stripped.startswith(("=", "+", "-", "@"))
            or value.startswith(("\t", "\r", "\n"))
        ):
            return "'" + value

    return value


def generate_csv(columns, rows):

    output = io.StringIO(newline="")

    writer = csv.writer(
        output,
        quoting=csv.QUOTE_ALL,
    )

    writer.writerow([
        safe_csv_value(column)
        for column in columns
    ])

    for row in rows:

        writer.writerow([
            safe_csv_value(value)
            for value in row
        ])

    return output.getvalue().encode("utf-8-sig")


@router.post("/{session_id}/{history_id}/export")
def export_report(
    session_id: UUID,
    history_id: UUID,
    request: Request,
    current_user=Depends(get_current_user),
):

    user_id = (
        current_user["id"]
        if isinstance(current_user, dict)
        else current_user.id
    )

    try:

        with request.app.state.app_pool.connection() as conn:

            result = conn.execute(
                """
                SELECT h.result_payload
                FROM app.query_history h
                JOIN app.query_sessions s
                    ON s.id = h.session_id
                WHERE h.id = %s
                  AND s.id = %s
                  AND s.user_id = %s
                  AND s.deleted_at IS NULL
                  AND h.status = 'success'
                """,
                (history_id, session_id, user_id),
            ).fetchone()

    except (psycopg.Error, PoolTimeout):

        raise HTTPException(
            status_code=503,
            detail="Database temporarily unavailable",
        )

    if result is None:

        raise HTTPException(
            status_code=404,
            detail="Report not found",
        )

    payload = result["result_payload"]

    if not payload or not payload.get("executed"):

        raise HTTPException(
            status_code=422,
            detail="No executed result available",
        )

    columns = payload.get("columns", [])
    rows = payload.get("rows", [])

    if not columns:

        raise HTTPException(
            status_code=422,
            detail="No report columns available",
        )

    content = generate_csv(columns, rows)

    if len(content) > MAX_REPORT_SIZE:

        raise HTTPException(
            status_code=413,
            detail="Report exceeds maximum size",
        )

    filename = f"queryintel-{history_id}.csv"

    key = (
        f"reports/{user_id}/"
        f"{session_id}/{filename}"
    )

    reserve_quota(request, "report_export")

    try:

        stored_content = store_report(
            key=key,
            content=content,
        )

    except (
        BotoCoreError,
        ClientError,
        RuntimeError,
    ):

        logger.error("Report storage operation failed")

        raise HTTPException(
            status_code=503,
            detail="Report storage temporarily unavailable",
        )

    return Response(
        content=stored_content,
        media_type="text/csv",
        headers={
            "Content-Disposition":
                f'attachment; filename="{filename}"',
            "Cache-Control": "no-store",
            "X-Content-Type-Options": "nosniff",
        },
    )
