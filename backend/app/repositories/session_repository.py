from psycopg.types.json import Jsonb


class SessionRepository:

    # ----------------------------------------
    # Create conversation
    # ----------------------------------------

    @staticmethod
    def create_session(conn, user_id, title):

        return conn.execute(
            """
            INSERT INTO app.query_sessions (
                user_id,
                title
            )
            VALUES (%s, %s)
            RETURNING
                id,
                title,
                created_at,
                updated_at
            """,
            (user_id, title),
        ).fetchone()

    # ----------------------------------------
    # List active conversations
    # ----------------------------------------

    @staticmethod
    def list_sessions(conn, user_id, limit, offset):

        return conn.execute(
            """
            SELECT
                id,
                title,
                created_at,
                updated_at
            FROM app.query_sessions
            WHERE user_id = %s
              AND deleted_at IS NULL
            ORDER BY updated_at DESC, id DESC
            LIMIT %s OFFSET %s
            """,
            (user_id, limit, offset),
        ).fetchall()

    # ----------------------------------------
    # Retrieve owned active conversation
    # ----------------------------------------

    @staticmethod
    def get_session(conn, session_id, user_id):

        return conn.execute(
            """
            SELECT
                id,
                title,
                created_at,
                updated_at
            FROM app.query_sessions
            WHERE id = %s
              AND user_id = %s
              AND deleted_at IS NULL
            """,
            (session_id, user_id),
        ).fetchone()

    # ----------------------------------------
    # Start a new analytics query
    # ----------------------------------------

    @staticmethod
    def start_query(
        conn,
        session_id,
        user_id,
        question,
        selected_metric=None,
    ):

        clarified_question = (
            f"{question} [Selected metric: {selected_metric}]"
            if selected_metric
            else None
        )

        return conn.execute(
            """
            INSERT INTO app.query_history (
                session_id,
                question,
                clarified_question,
                status
            )
            SELECT
                id,
                %s,
                %s,
                'pending'
            FROM app.query_sessions
            WHERE id = %s
              AND user_id = %s
              AND deleted_at IS NULL
            RETURNING id
            """,
            (
                question,
                clarified_question,
                session_id,
                user_id,
            ),
        ).fetchone()

    # ----------------------------------------
    # Save query result and audit event
    # ----------------------------------------

    @staticmethod
    def finish_query(
        conn,
        history_id,
        session_id,
        user_id,
        status,
        result=None,
        error_message=None,
        elapsed_ms=0,
    ):

        payload = (
            Jsonb(result.model_dump(mode="json"))
            if result is not None
            else None
        )

        updated = conn.execute(
            """
            UPDATE app.query_history AS h
            SET
                status = %s,
                generated_sql = %s,
                model_name = %s,
                execution_time_ms = %s,
                total_latency_ms = %s,
                row_count = %s,
                input_tokens = %s,
                output_tokens = %s,
                error_message = %s,
                result_payload = %s
            FROM app.query_sessions AS s
            WHERE h.id = %s
              AND h.session_id = s.id
              AND s.id = %s
              AND s.user_id = %s
            RETURNING h.id
            """,
            (
                status,
                result.sql if result is not None else None,
                result.model_name if result is not None else None,
                result.execution_time_ms if result is not None else None,
                elapsed_ms,
                result.row_count if result is not None else None,
                result.input_tokens if result is not None else None,
                result.output_tokens if result is not None else None,
                error_message,
                payload,
                history_id,
                session_id,
                user_id,
            ),
        ).fetchone()

        if not updated:
            raise RuntimeError("History record unavailable")

        # Update conversation activity timestamp.
        # Already-started queries may finish after soft deletion.
        conn.execute(
            """
            UPDATE app.query_sessions
            SET updated_at = NOW()
            WHERE id = %s
              AND user_id = %s
            """,
            (session_id, user_id),
        )

        severity = {
            "failed": "error",
            "rejected": "warning",
        }.get(status, "info")

        # Record query activity for security auditing
        conn.execute(
            """
            INSERT INTO app.audit_logs (
                user_id,
                event_type,
                severity,
                details
            )
            VALUES (%s, %s, %s, %s)
            """,
            (
                user_id,
                "query_" + status,
                severity,
                Jsonb({
                    "session_id": str(session_id),
                    "history_id": str(history_id),
                    "status": status,
                    "latency_ms": elapsed_ms,
                }),
            ),
        )

    # ----------------------------------------
    # Retrieve active conversation history
    # ----------------------------------------

    @staticmethod
    def get_history(
        conn,
        session_id,
        user_id,
        limit,
        offset,
    ):

        return conn.execute(
            """
            SELECT
                h.id,
                h.session_id,
                h.question,
                h.clarified_question,
                h.generated_sql,
                h.status,
                h.error_message,
                h.result_payload,
                h.created_at
            FROM app.query_history AS h
            INNER JOIN app.query_sessions AS s
                ON h.session_id = s.id
            WHERE s.id = %s
              AND s.user_id = %s
              AND s.deleted_at IS NULL
            ORDER BY h.created_at DESC, h.id DESC
            LIMIT %s OFFSET %s
            """,
            (
                session_id,
                user_id,
                limit,
                offset,
            ),
        ).fetchall()

    # ----------------------------------------
    # Rename active conversation
    # ----------------------------------------

    @staticmethod
    def rename_session(conn, session_id, user_id, title):

        return conn.execute(
            """
            UPDATE app.query_sessions
            SET
                title = %s,
                updated_at = NOW()
            WHERE id = %s
              AND user_id = %s
              AND deleted_at IS NULL
            RETURNING
                id,
                title,
                created_at,
                updated_at
            """,
            (
                title,
                session_id,
                user_id,
            ),
        ).fetchone()

    # ----------------------------------------
    # Soft-delete conversation
    # ----------------------------------------

    @staticmethod
    def delete_session(conn, session_id, user_id):

        return conn.execute(
            """
            UPDATE app.query_sessions
            SET
                deleted_at = NOW(),
                updated_at = NOW()
            WHERE id = %s
              AND user_id = %s
              AND deleted_at IS NULL
            RETURNING id
            """,
            (
                session_id,
                user_id,
            ),
        ).fetchone()
