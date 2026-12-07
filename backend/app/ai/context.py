import json

from functools import lru_cache

from app.core.config import ROOT_DIR


GLOSSARY_PATH = (
    ROOT_DIR
    / "database"
    / "semantic"
    / "business_glossary.json"
)


ALLOWED_VIEWS = (
    "analytics.sales_facts",
    "analytics.order_facts",
    "analytics.customer_dim",
    "analytics.product_dim",
    "analytics.payment_facts",
)


@lru_cache(maxsize=1)
def load_glossary():

    with GLOSSARY_PATH.open(
        "r",
        encoding="utf-8"
    ) as file:

        glossary = json.load(file)

    if set(glossary["allowed_views"]) != set(ALLOWED_VIEWS):

        raise RuntimeError(
            "Glossary and allowed views do not match."
        )

    return glossary


def get_database_schema(pool):

    view_names = [
        name.split(".")[1]
        for name in ALLOWED_VIEWS
    ]

    with pool.connection() as conn:

        rows = conn.execute(
            """
            SELECT
                table_schema,
                table_name,
                column_name,
                data_type

            FROM information_schema.columns

            WHERE table_schema = 'analytics'
            AND table_name = ANY(%s)

            ORDER BY table_name, ordinal_position
            """,
            (view_names,),
        ).fetchall()

    schema = {}

    for row in rows:

        table = (
            f"{row['table_schema']}."
            f"{row['table_name']}"
        )

        schema.setdefault(table, []).append({
            "column": row["column_name"],
            "type": row["data_type"],
        })

    if set(schema) != set(ALLOWED_VIEWS):

        raise RuntimeError(
            "Required analytics views are missing."
        )

    return schema
