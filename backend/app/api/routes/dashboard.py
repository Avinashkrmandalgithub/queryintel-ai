import psycopg

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Request,
)

from psycopg_pool import PoolTimeout

from app.security.auth import get_current_user
from app.schemas.dashboard import DashboardResponse


router = APIRouter(
    prefix="/dashboard",
    tags=["Dashboard"],
)


@router.get(
    "/overview",
    response_model=DashboardResponse,
)
def dashboard_overview(
    request: Request,
    user=Depends(get_current_user),
):

    try:

        with request.app.state.analytics_pool.connection() as conn:

            with conn.transaction():

                conn.execute(
                    """
                    SET TRANSACTION
                    ISOLATION LEVEL REPEATABLE READ,
                    READ ONLY
                    """
                )

                conn.execute(
                    "SET LOCAL statement_timeout = '5s'"
                )

                conn.execute(
                    "SET LOCAL search_path = pg_catalog"
                )

                identity = conn.execute(
                    "SELECT current_user AS username"
                ).fetchone()

                if identity["username"] != "queryintel_ai_reader":
                    raise HTTPException(
                        status_code=503,
                        detail="Invalid analytics database role",
                    )

                # Business summary
                summary = conn.execute(
                    """
                    SELECT
                        COALESCE(SUM(revenue), 0)
                            AS total_revenue,

                        COALESCE(SUM(gross_profit), 0)
                            AS gross_profit,

                        COUNT(*) AS total_orders,

                        COUNT(*) FILTER (
                            WHERE status = 'completed'
                        ) AS completed_orders,

                        COUNT(DISTINCT customer_id) FILTER (
                            WHERE status = 'completed'
                        ) AS active_customers,

                        COALESCE(
                            AVG(order_value) FILTER (
                                WHERE status = 'completed'
                            ),
                            0
                        ) AS average_order_value,

                        COALESCE(
                            SUM(total_quantity) FILTER (
                                WHERE status = 'completed'
                            ),
                            0
                        ) AS units_sold

                    FROM analytics.order_facts
                    """
                ).fetchone()

                # Latest 12 months containing sales
                revenue_trends = conn.execute(
                    """
                    SELECT
                        TO_CHAR(sales_date, 'YYYY-MM')
                            AS month,

                        SUM(revenue) AS revenue,

                        SUM(gross_profit) AS gross_profit

                    FROM analytics.sales_facts

                    GROUP BY month

                    ORDER BY month DESC

                    LIMIT 12
                    """
                ).fetchall()

                # Top five products by revenue
                top_products = conn.execute(
                    """
                    SELECT
                        product_name,
                        sku,
                        SUM(revenue) AS revenue,
                        SUM(quantity) AS units_sold

                    FROM analytics.sales_facts

                    GROUP BY
                        product_id,
                        product_name,
                        sku

                    ORDER BY revenue DESC, product_id

                    LIMIT 5
                    """
                ).fetchall()

        return DashboardResponse(
            summary=summary,
            revenue_trends=list(reversed(revenue_trends)),
            top_products=top_products,
        )

    except psycopg.errors.QueryCanceled:

        raise HTTPException(
            status_code=504,
            detail="Dashboard query timed out",
        )

    except (psycopg.Error, PoolTimeout):

        raise HTTPException(
            status_code=503,
            detail="Analytics database unavailable",
        )
