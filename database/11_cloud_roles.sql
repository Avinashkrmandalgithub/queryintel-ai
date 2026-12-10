BEGIN;

-- Create restricted application roles
CREATE ROLE queryintel_app
    LOGIN
    CONNECTION LIMIT 10;

CREATE ROLE queryintel_ai_reader
    LOGIN
    CONNECTION LIMIT 10;


-- Database privileges
REVOKE CONNECT, TEMPORARY
ON DATABASE queryintel
FROM PUBLIC;

GRANT CONNECT
ON DATABASE queryintel
TO queryintel_app, queryintel_ai_reader;


-- Schema restrictions
REVOKE ALL
ON SCHEMA public, commerce, analytics, app
FROM PUBLIC;

REVOKE ALL
ON SCHEMA commerce, analytics, app
FROM queryintel_app, queryintel_ai_reader;


-- Application permissions
GRANT USAGE
ON SCHEMA app
TO queryintel_app;

GRANT SELECT
ON app.users
TO queryintel_app;

GRANT INSERT (name, email, password_hash)
ON app.users
TO queryintel_app;

GRANT UPDATE (name, email, password_hash)
ON app.users
TO queryintel_app;

GRANT SELECT, INSERT, UPDATE
ON app.query_sessions
TO queryintel_app;

GRANT SELECT, INSERT, UPDATE
ON app.query_history
TO queryintel_app;

GRANT INSERT
ON app.audit_logs
TO queryintel_app;


-- AI reader permissions
GRANT USAGE
ON SCHEMA analytics
TO queryintel_ai_reader;

GRANT SELECT
ON
    analytics.sales_facts,
    analytics.order_facts,
    analytics.customer_dim,
    analytics.product_dim,
    analytics.payment_facts
TO queryintel_ai_reader;


-- AI execution safeguards
ALTER ROLE queryintel_ai_reader
SET default_transaction_read_only = on;

ALTER ROLE queryintel_ai_reader
SET statement_timeout = '5s';

ALTER ROLE queryintel_ai_reader
SET lock_timeout = '2s';

ALTER ROLE queryintel_ai_reader
SET idle_in_transaction_session_timeout = '10s';

ALTER ROLE queryintel_ai_reader
SET work_mem = '4MB';

ALTER ROLE queryintel_ai_reader
SET search_path = pg_catalog;

COMMIT;
