-- Project: QueryIntel AI
-- Purpose: Create restricted runtime roles
-- Execute once per PostgreSQL cluster

BEGIN;

CREATE ROLE queryintel_app
    WITH LOGIN
    NOSUPERUSER
    NOCREATEDB
    NOCREATEROLE
    NOREPLICATION
    NOBYPASSRLS
    CONNECTION LIMIT 10;

CREATE ROLE queryintel_ai_reader
    WITH LOGIN
    NOSUPERUSER
    NOCREATEDB
    NOCREATEROLE
    NOREPLICATION
    NOBYPASSRLS
    CONNECTION LIMIT 10;


-- Restrict access to project databases

REVOKE CONNECT, TEMPORARY
ON DATABASE queryintel, queryintel_benchmark
FROM PUBLIC;

GRANT CONNECT ON DATABASE queryintel
TO queryintel_app;

GRANT CONNECT
ON DATABASE queryintel, queryintel_benchmark
TO queryintel_ai_reader;


-- AI reader safety defaults

ALTER ROLE queryintel_ai_reader
SET default_transaction_read_only = ON;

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


-- Application role permissions
-- Execute in the primary queryintel database

GRANT USAGE ON SCHEMA app
TO queryintel_app;

GRANT SELECT ON app.users
TO queryintel_app;

GRANT INSERT (name, email, password_hash)
ON app.users TO queryintel_app;

GRANT UPDATE (name, email, password_hash)
ON app.users TO queryintel_app;

GRANT SELECT, INSERT, UPDATE
ON app.query_sessions, app.query_history
TO queryintel_app;

GRANT INSERT ON app.audit_logs
TO queryintel_app;

COMMIT;
