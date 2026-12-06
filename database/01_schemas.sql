-- Project: QueryIntel AI
-- Module: Database Engineering
-- Purpose: Initialize database schemas

BEGIN;

-- Stores original e-commerce business data
CREATE SCHEMA IF NOT EXISTS commerce;

-- Stores controlled AI-facing analytical views
CREATE SCHEMA IF NOT EXISTS analytics;

-- Stores application users, query history and evaluations
CREATE SCHEMA IF NOT EXISTS app;

COMMIT;
