-- Project: QueryIntel AI
-- Module: Database Optimization
-- Purpose: Optimize analytical queries and joins

BEGIN;

-- 1. Product category lookups
CREATE INDEX idx_products_category_id
ON commerce.products(category_id);

-- 2. Customer order history
CREATE INDEX idx_orders_customer_id
ON commerce.orders(customer_id);

-- 3. Date-based analytical queries
CREATE INDEX idx_orders_order_date
ON commerce.orders(order_date);

-- 4. Status and date-based analytics
CREATE INDEX idx_orders_status_date
ON commerce.orders(status, order_date);

-- 5. Order item lookups
CREATE INDEX idx_order_items_order_id
ON commerce.order_items(order_id);

-- 6. Product sales analysis
CREATE INDEX idx_order_items_product_id
ON commerce.order_items(product_id);

-- 7. Order payment history
CREATE INDEX idx_payments_order_id
ON commerce.payments(order_id);

-- 8. Successful payment analytics
CREATE INDEX idx_payments_successful_paid_at
ON commerce.payments(paid_at)
WHERE status = 'successful';

COMMIT;
