-- Project: QueryIntel AI
-- Module: Commerce Database
-- Purpose: Create products table

BEGIN;

CREATE TABLE commerce.products (
    id BIGINT GENERATED ALWAYS AS IDENTITY
        PRIMARY KEY,

    category_id BIGINT NOT NULL,

    sku TEXT NOT NULL UNIQUE,

    name TEXT NOT NULL,

    description TEXT,

    selling_price NUMERIC(12, 2) NOT NULL
        CHECK (selling_price >= 0),

    cost_price NUMERIC(12, 2) NOT NULL
        CHECK (cost_price >= 0),

    is_active BOOLEAN NOT NULL DEFAULT TRUE,

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT fk_products_category
        FOREIGN KEY (category_id)
        REFERENCES commerce.categories(id)
        ON DELETE RESTRICT
);

COMMIT;
