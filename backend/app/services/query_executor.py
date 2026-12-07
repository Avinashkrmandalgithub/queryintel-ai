from datetime import date, datetime, time
from decimal import Decimal
from time import perf_counter
from uuid import UUID

from psycopg.rows import tuple_row

from app.security.sql_validator import (
    validate_sql,
    MAX_ROWS,
)


def serialize_value(value):

    if isinstance(value, Decimal):
        return str(value)

    if isinstance(value, (datetime, date, time)):
        return value.isoformat()

    if isinstance(value, UUID):
        return str(value)

    return value


def execute_query(pool, generated_sql: str) -> dict:

    # Independent SQL security validation
    safe_sql = validate_sql(generated_sql)

    with pool.connection() as conn:

        with conn.transaction():

            # Explicit transaction-level protection
            conn.execute("SET TRANSACTION READ ONLY")

            conn.execute(
                "SET LOCAL statement_timeout = '5s'"
            )

            conn.execute(
                "SET LOCAL lock_timeout = '2s'"
            )

            conn.execute(
                "SET LOCAL search_path = pg_catalog"
            )

            conn.execute(
                "SET LOCAL TIME ZONE 'Asia/Kolkata'"
            )

            identity = conn.execute(
                "SELECT current_user AS username"
            ).fetchone()

            if identity["username"] != "queryintel_ai_reader":
                raise RuntimeError(
                    "Invalid analytics execution role."
                )

            start_time = perf_counter()

            with conn.cursor(
                row_factory=tuple_row
            ) as cur:

                cur.execute(safe_sql)

                columns = [
                    column.name
                    for column in cur.description
                ]

                records = cur.fetchmany(
                    MAX_ROWS + 1
                )

            execution_time_ms = round(
                (perf_counter() - start_time) * 1000,
                3,
            )

    truncated = len(records) > MAX_ROWS

    rows = [
        [
            serialize_value(value)
            for value in record
        ]
        for record in records[:MAX_ROWS]
    ]

    return {
        "sql": safe_sql,
        "columns": columns,
        "rows": rows,
        "row_count": len(rows),
        "truncated": truncated,
        "execution_time_ms": execution_time_ms,
        "executed": True,
    }
