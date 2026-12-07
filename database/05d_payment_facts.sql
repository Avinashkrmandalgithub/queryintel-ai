-- Project: QueryIntel AI
-- Purpose: Successful payment collection analytics
-- Grain: One row per successful payment

BEGIN;

CREATE VIEW analytics.payment_facts AS

SELECT
    p.id AS payment_id,
    p.order_id,
    o.customer_id,
    o.order_number,
    o.status AS order_status,
    p.payment_method,
    p.amount AS collected_amount,
    p.paid_at,

    (
        p.paid_at AT TIME ZONE 'Asia/Kolkata'
    )::DATE AS payment_date

FROM commerce.payments p

JOIN commerce.orders o
    ON p.order_id = o.id

WHERE p.status = 'successful';

COMMIT;
