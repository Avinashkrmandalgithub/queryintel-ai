import re

import sqlglot

from sqlglot import exp, ErrorLevel
from sqlglot.errors import SqlglotError

from app.ai.context import ALLOWED_VIEWS


MAX_ROWS = 200
MAX_SQL_LENGTH = 10000
MAX_AST_NODES = 500


class SQLValidationError(ValueError):
    pass


# Explicit allowlist of supported SQL syntax
ALLOWED_NODES = {
    "Select",
    "From",
    "Table",
    "TableAlias",
    "Identifier",
    "Column",
    "Alias",
    "Literal",
    "Star",
    "Distinct",

    "Where",
    "Group",
    "Having",
    "Order",
    "Ordered",
    "Limit",
    "Join",

    "Sum",
    "Count",
    "Avg",
    "Min",
    "Max",
    "Round",
    "Coalesce",
    "Nullif",
    "Filter",

    "EQ",
    "NEQ",
    "GT",
    "GTE",
    "LT",
    "LTE",

    "And",
    "Or",
    "Not",
    "Is",
    "In",
    "Between",
    "Like",
    "ILike",

    "Add",
    "Sub",
    "Mul",
    "Div",
    "Neg",
    "Paren",

    "Case",
    "If",
    "Boolean",
    "Null",

    "CurrentDate",
    "DateTrunc",
    "TimestampTrunc",
    "Extract",
    "TimeToStr",
    "Interval",
    "Var",

    "Cast",
    "DataType",
    "DataTypeParam",
}


ALLOWED_DATA_TYPES = {
    "DATE",
    "TIMESTAMP",
    "TIMESTAMPTZ",
    "TEXT",
    "VARCHAR",
    "INT",
    "BIGINT",
    "DECIMAL",
    "DOUBLE",
    "FLOAT",
    "BOOLEAN",
}


ALLOWED_DATE_UNITS = {
    "DAY",
    "WEEK",
    "MONTH",
    "QUARTER",
    "YEAR",
    "HOUR",
    "MINUTE",
    "SECOND",
    "DOW",
    "DOY",
}


def validate_sql(sql: str) -> str:

    if not sql or not sql.strip():
        raise SQLValidationError("SQL query is empty.")

    if len(sql) > MAX_SQL_LENGTH:
        raise SQLValidationError("SQL query is too long.")

    # Parse every statement, not just the first one
    try:
        statements = sqlglot.parse(
            sql,
            read="postgres",
            error_level=ErrorLevel.RAISE,
        )

    except SqlglotError as exc:
        raise SQLValidationError(
            "Invalid PostgreSQL syntax."
        ) from exc

    if len(statements) != 1:
        raise SQLValidationError(
            "Only one SQL statement is permitted."
        )

    tree = statements[0]

    if not isinstance(tree, exp.Select):
        raise SQLValidationError(
            "Only SELECT queries are permitted."
        )

    nodes = list(tree.walk())

    if len(nodes) > MAX_AST_NODES:
        raise SQLValidationError(
            "SQL query is too complex."
        )

    tables = list(tree.find_all(exp.Table))

    if not tables:
        raise SQLValidationError(
            "An approved analytics view is required."
        )

    # Validate all database objects
    for table in tables:

        if not isinstance(table.this, exp.Identifier):
            raise SQLValidationError(
                "Table functions are not permitted."
            )

        if table.catalog:
            raise SQLValidationError(
                "Catalog-qualified access is not permitted."
            )

        full_name = f"{table.db}.{table.name}"

        if full_name not in ALLOWED_VIEWS:
            raise SQLValidationError(
                "Unauthorized database object."
            )

    # Validate the complete syntax tree
    for node in nodes:

        node_type = type(node).__name__

        if node_type not in ALLOWED_NODES:
            raise SQLValidationError(
                f"Unsupported SQL operation: {node_type}"
            )

        # V1 supports a single flat SELECT
        if isinstance(node, exp.Select) and node is not tree:
            raise SQLValidationError(
                "Nested SELECT queries are not supported."
            )

        # Restrict identifiers
        if isinstance(node, exp.Identifier):

            if not re.fullmatch(
                r"[A-Za-z_][A-Za-z0-9_]{0,62}",
                node.name,
            ):
                raise SQLValidationError(
                    "Unsupported SQL identifier."
                )

        # Allow COUNT(*) but block SELECT *
        if isinstance(node, exp.Star):

            if not isinstance(node.parent, exp.Count):
                raise SQLValidationError(
                    "Wildcard projection is not permitted."
                )

        # Restrict type casts
        if isinstance(node, exp.DataType):

            if node.this.name not in ALLOWED_DATA_TYPES:
                raise SQLValidationError(
                    "Unsupported data type."
                )

        if isinstance(node, exp.Var):

            if node.name.upper() not in ALLOWED_DATE_UNITS:
                raise SQLValidationError(
                    "Unsupported SQL variable."
                )

    # Reject unexpected SELECT modifiers
    allowed_select_args = {
        "expressions",
        "from",
        "from_",
        "joins",
        "where",
        "group",
        "having",
        "order",
        "limit",
        "distinct",
    }

    for key, value in tree.args.items():

        if value and key not in allowed_select_args:
            raise SQLValidationError(
                "Unsupported SELECT modifier."
            )

    # Enforce a maximum result limit.
    # Fetch one additional row to detect truncation.
    existing_limit = tree.args.get("limit")

    if existing_limit is not None:

        limit_value = existing_limit.expression

        if (
            not isinstance(limit_value, exp.Literal)
            or limit_value.is_string
            or not limit_value.this.isdigit()
        ):
            raise SQLValidationError(
                "LIMIT must be a non-negative integer."
            )

        safe_limit = min(
            int(limit_value.this),
            MAX_ROWS + 1,
        )

    else:
        safe_limit = MAX_ROWS + 1

    tree = tree.limit(safe_limit)

    # Execute normalized AST-generated SQL,
    # never the original unvalidated model output.
    try:
        return tree.sql(
            dialect="postgres",
            comments=False,
            unsupported_level=ErrorLevel.RAISE,
        )

    except SqlglotError as exc:
        raise SQLValidationError(
            "SQL normalization failed."
        ) from exc
