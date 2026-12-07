-- Project: QueryIntel AI
-- Module: Analytics Semantic Layer
-- Purpose: Standardize sales and profitability metrics
-- Grain: One row per completed order item

BEGIN;

CREATE VIEW analytics.sales_facts AS

SELECT
    oi.id AS order_item_id,

    o.id AS order_id,

    o.order_number,

    o.customer_id,

    o.order_date,

    (
        o.order_date AT TIME ZONE 'Asia/Kolkata'
    )::DATE AS sales_date,

    p.id AS product_id,

    p.sku,

    p.name AS product_name,

    c.id AS category_id,

    c.name AS category_name,

    oi.quantity,

    oi.unit_price,

    oi.unit_cost,

    oi.discount_amount,

    (oi.quantity * oi.unit_price)
        AS gross_sales,

    (oi.quantity * oi.unit_price
        - oi.discount_amount)
        AS revenue,

    (oi.quantity * oi.unit_cost)
        AS cost_of_goods_sold,

    (oi.quantity * oi.unit_price
        - oi.discount_amount
        - oi.quantity * oi.unit_cost)
        AS gross_profit

FROM commerce.order_items oi

JOIN commerce.orders o
    ON oi.order_id = o.id

JOIN commerce.products p
    ON oi.product_id = p.id

JOIN commerce.categories c
    ON p.category_id = c.id

WHERE o.status = 'completed';

COMMIT;
