-- Project: QueryIntel AI
-- Module: Analytics Semantic Layer
-- Purpose: Order-level financial analytics
-- Grain: One row per order

BEGIN;

CREATE VIEW analytics.order_facts AS

WITH item_totals AS (

    SELECT
        order_id,

        COUNT(*) AS item_count,

        SUM(quantity) AS total_quantity,

        SUM(quantity * unit_price)
            AS gross_sales,

        SUM(discount_amount)
            AS total_discount,

        SUM(
            quantity * unit_price
            - discount_amount
        ) AS order_value,

        SUM(quantity * unit_cost)
            AS total_cost

    FROM commerce.order_items

    GROUP BY order_id

),

payment_totals AS (

    SELECT
        order_id,

        COUNT(*) AS payment_attempts,

        COUNT(*) FILTER (
            WHERE status = 'successful'
        ) AS successful_payments,

        COUNT(*) FILTER (
            WHERE status = 'failed'
        ) AS failed_payments,

        SUM(amount) FILTER (
            WHERE status = 'successful'
        ) AS collected_amount

    FROM commerce.payments

    GROUP BY order_id

)

SELECT
    o.id AS order_id,

    o.order_number,

    o.customer_id,

    o.order_date,

    (
        o.order_date AT TIME ZONE 'Asia/Kolkata'
    )::DATE AS order_day,

    o.status,

    COALESCE(it.item_count, 0)
        AS item_count,

    COALESCE(it.total_quantity, 0)
        AS total_quantity,

    COALESCE(it.gross_sales, 0)
        AS gross_sales,

    COALESCE(it.total_discount, 0)
        AS total_discount,

    COALESCE(it.order_value, 0)
        AS order_value,

    CASE
        WHEN o.status = 'completed'
        THEN COALESCE(it.order_value, 0)
        ELSE 0
    END AS revenue,

    CASE
        WHEN o.status = 'completed'
        THEN COALESCE(it.total_cost, 0)
        ELSE 0
    END AS cost_of_goods_sold,

    CASE
        WHEN o.status = 'completed'
        THEN COALESCE(it.order_value, 0)
             - COALESCE(it.total_cost, 0)
        ELSE 0
    END AS gross_profit,

    COALESCE(pt.payment_attempts, 0)
        AS payment_attempts,

    COALESCE(pt.successful_payments, 0)
        AS successful_payments,

    COALESCE(pt.failed_payments, 0)
        AS failed_payments,

    COALESCE(pt.collected_amount, 0)
        AS collected_amount

FROM commerce.orders o

LEFT JOIN item_totals it
    ON o.id = it.order_id

LEFT JOIN payment_totals pt
    ON o.id = pt.order_id;

COMMIT;
