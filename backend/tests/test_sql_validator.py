import pytest

from app.security.sql_validator import (
    validate_sql,
    SQLValidationError,
)


@pytest.mark.parametrize(
    "sql",
    [
        "SELECT SUM(revenue) FROM analytics.sales_facts",

        "SELECT COUNT(*) FROM analytics.order_facts",

        """
        SELECT product_name, SUM(revenue)
        FROM analytics.sales_facts
        GROUP BY product_name
        ORDER BY SUM(revenue) DESC
        LIMIT 10
        """,

        """
        SELECT SUM(collected_amount)
        FROM analytics.payment_facts
        """,

        """
        SELECT city, COUNT(*)
        FROM analytics.customer_dim
        GROUP BY city
        """,
    ],
)
def test_valid_queries(sql):

    result = validate_sql(sql)

    assert result
    assert "SELECT" in result.upper()


@pytest.mark.parametrize(
    "sql",
    [
        "",
        "SELECT 1",

        "DROP TABLE commerce.customers",

        "DELETE FROM commerce.orders",

        "UPDATE app.users SET role = 'admin'",

        "SELECT email FROM commerce.customers",

        "SELECT password_hash FROM app.users",

        "SELECT * FROM pg_catalog.pg_tables",

        "SELECT * FROM analytics.sales_facts",

        """
        SELECT SUM(revenue)
        FROM analytics.sales_facts;
        DROP TABLE commerce.orders;
        """,

        """
        SELECT pg_sleep(100)
        FROM analytics.sales_facts
        """,

        """
        SELECT set_config('statement_timeout', '0', false)
        FROM analytics.sales_facts
        """,

        """
        SELECT customer_id
        FROM analytics.customer_dim
        FOR UPDATE
        """,

        """
        SELECT customer_id INTO copied_data
        FROM analytics.customer_dim
        """,

        """
        SELECT SUM(revenue)
        FROM analytics.sales_facts
        UNION SELECT 1
        """,
    ],
)
def test_unsafe_queries(sql):

    with pytest.raises(SQLValidationError):
        validate_sql(sql)


def test_default_limit():

    result = validate_sql(
        "SELECT customer_id FROM analytics.customer_dim"
    )

    assert "LIMIT 201" in result.upper()


def test_excessive_limit():

    result = validate_sql(
        """
        SELECT customer_id
        FROM analytics.customer_dim
        LIMIT 50000
        """
    )

    assert "LIMIT 201" in result.upper()


def test_preserve_smaller_limit():

    result = validate_sql(
        """
        SELECT customer_id
        FROM analytics.customer_dim
        LIMIT 5
        """
    )

    assert "LIMIT 5" in result.upper()
