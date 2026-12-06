-- Project: QueryIntel AI
-- Module: Commerce Database
-- Purpose: Create relational business tables

BEGIN;

-- ==========================================
-- TABLE 1: CUSTOMERS
-- ==========================================

CREATE TABLE commerce.customers (
    id BIGINT GENERATED ALWAYS AS IDENTITY
        PRIMARY KEY,

    name TEXT NOT NULL,

    email TEXT NOT NULL UNIQUE,

    city TEXT NOT NULL,

    state TEXT NOT NULL,

    created_at TIMESTAMPTZ NOT NULL
        DEFAULT NOW()
);


-- ==========================================
-- TABLE 2: CATEGORIES
-- ==========================================

CREATE TABLE commerce.categories (
    id BIGINT GENERATED ALWAYS AS IDENTITY
        PRIMARY KEY,

    name TEXT NOT NULL UNIQUE,

    description TEXT,

    created_at TIMESTAMPTZ NOT NULL
        DEFAULT NOW()
);

COMMIT;

