import psycopg

from fastapi import HTTPException
from psycopg_pool import PoolTimeout

from app.core.config import get_settings


def reserve_quota(request, scope: str):

    settings = get_settings()

    # Preserve existing development and test workflows.
    if settings.app_env == "development":
        return

    rules = {
        "ai_generation": (
            "day",
            settings.daily_ai_limit,
        ),
        "report_export": (
            "day",
            settings.daily_report_limit,
        ),
        "login": (
            "minute",
            settings.login_minute_limit,
        ),
    }

    if scope not in rules:
        raise ValueError("Invalid quota scope")

    window, limit = rules[scope]

    try:

        with request.app.state.app_pool.connection() as conn:

            result = conn.execute(
                """
                INSERT INTO app.request_quotas AS q (
                    scope,
                    window_start,
                    used
                )
                VALUES (
                    %s,
                    date_trunc(
                        %s,
                        timezone(
                            'UTC',
                            CURRENT_TIMESTAMP
                        )
                    ),
                    1
                )

                ON CONFLICT (scope, window_start)

                DO UPDATE
                SET used = q.used + 1
                WHERE q.used < %s

                RETURNING used
                """,
                (scope, window, limit),
            ).fetchone()

    except (psycopg.Error, PoolTimeout):

        raise HTTPException(
            status_code=503,
            detail="Request quota service unavailable",
        ) from None

    if result is None:

        raise HTTPException(
            status_code=429,
            detail="Application request limit reached.",
        )
