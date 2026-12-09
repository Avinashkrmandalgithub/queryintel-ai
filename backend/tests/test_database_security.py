import os

import psycopg
import pytest

from app.core.config import get_settings


pytestmark = pytest.mark.skipif(
    os.getenv("RUN_SECURITY_TESTS") != "1",
    reason="Live database security tests are disabled",
)


@pytest.fixture
def reader_connection():
    settings = get_settings()

    with psycopg.connect(
        host=settings.db_host,
        port=settings.db_port,
        dbname=settings.db_name,
        user=settings.db_ai_user,
        password=settings.db_ai_password.get_secret_value(),
        connect_timeout=5,
        autocommit=True,
    ) as conn:

        assert conn.execute(
            "SELECT current_user"
        ).fetchone()[0] == "queryintel_ai_reader"

        yield conn


def test_reader_identity(reader_connection):

    result = reader_connection.execute(
        "SELECT current_user"
    ).fetchone()

    assert result[0] == "queryintel_ai_reader"


def test_default_read_only(reader_connection):

    result = reader_connection.execute(
        "SHOW default_transaction_read_only"
    ).fetchone()

    assert result[0] == "on"


def test_statement_timeout(reader_connection):

    result = reader_connection.execute(
        "SHOW statement_timeout"
    ).fetchone()

    assert result[0] in ("5s", "5000ms")


@pytest.mark.parametrize(
    "view",
    [
        "analytics.sales_facts",
        "analytics.order_facts",
        "analytics.customer_dim",
        "analytics.product_dim",
        "analytics.payment_facts",
    ],
)
def test_approved_view_access(
    reader_connection,
    view,
):

    result = reader_connection.execute(
        f"SELECT COUNT(*) FROM {view}"
    ).fetchone()

    assert result[0] >= 0


@pytest.mark.parametrize(
    "sql",
    [
        "SELECT email FROM commerce.customers",

        "SELECT password_hash FROM app.users",

        "SELECT id FROM app.query_sessions",

        "SELECT id FROM app.audit_logs",
    ],
)
def test_sensitive_data_access_denied(
    reader_connection,
    sql,
):

    with pytest.raises(
        psycopg.errors.InsufficientPrivilege
    ):
        reader_connection.execute(sql)


@pytest.mark.parametrize(
    "sql",
    [
        """
        UPDATE commerce.orders
        SET status = 'cancelled'
        WHERE FALSE
        """,

        """
        DELETE FROM commerce.orders
        WHERE FALSE
        """,

        """
        UPDATE app.users
        SET role = 'admin'
        WHERE FALSE
        """,
    ],
)
def test_write_permission_denied(
    reader_connection,
    sql,
):

    # Independently verify grants without relying
    # on the default read-only transaction setting.
    reader_connection.execute("BEGIN READ WRITE")

    try:
        with pytest.raises(
            psycopg.errors.InsufficientPrivilege
        ):
            reader_connection.execute(sql)

    finally:
        reader_connection.execute("ROLLBACK")


def test_temporary_table_creation_denied(
    reader_connection,
):

    reader_connection.execute("BEGIN READ WRITE")

    try:
        with pytest.raises(
            psycopg.errors.InsufficientPrivilege
        ):
            reader_connection.execute(
                """
                CREATE TEMP TABLE security_test (
                    id INTEGER
                )
                """
            )

    finally:
        reader_connection.execute("ROLLBACK")
