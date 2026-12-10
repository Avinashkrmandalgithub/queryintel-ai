
from types import SimpleNamespace

from app.api.routes import query as query_routes

from app.schemas.query import (
    QueryRequest,
    QueryResponse,
)


def test_generate_query_uses_cached_schema(monkeypatch):

    cached_schema = {
        "analytics.sales_facts": [
            {
                "column": "revenue",
                "type": "numeric",
            }
        ]
    }

    request = SimpleNamespace(
        app=SimpleNamespace(
            state=SimpleNamespace(
                database_schema=cached_schema,
            )
        )
    )

    def fake_generate_sql(
        question,
        database_schema,
        selected_metric=None,
    ):

        assert database_schema is cached_schema

        assert question == "What is our total revenue?"

        assert selected_metric is None

        return QueryResponse(
            status="generated",

            sql=(
                "SELECT SUM(revenue) "
                "FROM analytics.sales_facts"
            ),

            explanation="Calculates total revenue.",

            clarification_question=None,

            options=[],

            chart_type="metric",

            model_name="mock-model",

            executed=False,
        )

    monkeypatch.setattr(
        query_routes,
        "generate_sql",
        fake_generate_sql,
    )

    result = query_routes.generate_query(
        payload=QueryRequest(
            question="What is our total revenue?"
        ),
        request=request,
        user={"role": "analyst"},
    )

    assert result.status == "generated"

    assert result.sql == (
        "SELECT SUM(revenue) "
        "FROM analytics.sales_facts"
    )

    assert result.model_name == "mock-model"

    assert result.executed is False
