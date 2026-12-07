-- Project: QueryIntel AI
-- Module: Analytics Semantic Layer
-- Purpose: Create controlled analytical dimensions

BEGIN;

-- ==========================================
-- CUSTOMER DIMENSION
-- Grain: One row per customer
-- ==========================================

CREATE VIEW analytics.customer_dim AS

SELECT
    id AS customer_id,

    city,

    state,

    created_at AS registered_at,

    (
        created_at AT TIME ZONE 'Asia/Kolkata'
    )::DATE AS registration_date

FROM commerce.customers;

-- ==========================================
-- PRODUCT DIMENSION
-- Grain: One row per product
-- ==========================================

CREATE VIEW analytics.product_dim AS

SELECT
    p.id AS product_id,

    p.sku,

    p.name AS product_name,

    c.id AS category_id,

    c.name AS category_name,

    p.selling_price AS current_selling_price,

    p.cost_price AS current_cost_price,

    p.is_active,

    p.created_at AS product_created_at

FROM commerce.products p

JOIN commerce.categories c
    ON p.category_id = c.id;

COMMIT;
