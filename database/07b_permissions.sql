-- Project: QueryIntel AI
-- Purpose: Restrict runtime database access
-- Execute in both project databases

BEGIN;

-- Remove unnecessary public access

REVOKE ALL ON SCHEMA public FROM PUBLIC;

REVOKE ALL
ON SCHEMA commerce, analytics, app
FROM PUBLIC;


-- Prevent raw business data access

REVOKE ALL ON SCHEMA commerce
FROM queryintel_ai_reader, queryintel_app;

REVOKE ALL ON ALL TABLES IN SCHEMA commerce
FROM PUBLIC, queryintel_ai_reader, queryintel_app;

REVOKE ALL ON ALL SEQUENCES IN SCHEMA commerce
FROM PUBLIC, queryintel_ai_reader, queryintel_app;


-- Prevent AI access to application data

REVOKE ALL ON SCHEMA app
FROM queryintel_ai_reader;

REVOKE ALL ON ALL TABLES IN SCHEMA app
FROM PUBLIC, queryintel_ai_reader;


-- Reset analytics privileges

REVOKE ALL ON SCHEMA analytics
FROM queryintel_ai_reader, queryintel_app;

REVOKE ALL ON ALL TABLES IN SCHEMA analytics
FROM PUBLIC, queryintel_ai_reader, queryintel_app;


-- Allow only approved analytics views

GRANT USAGE ON SCHEMA analytics
TO queryintel_ai_reader;

GRANT SELECT ON
    analytics.sales_facts,
    analytics.order_facts,
    analytics.customer_dim,
    analytics.product_dim,
    analytics.payment_facts
TO queryintel_ai_reader;

COMMIT;
