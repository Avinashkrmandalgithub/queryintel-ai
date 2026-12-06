-- Project: QueryIntel AI
-- Module: Commerce Database
-- Purpose: Create customer orders table

BEGIN;

CREATE TABLE commerce.orders (
    id BIGINT GENERATED ALWAYS AS IDENTITY
        PRIMARY KEY,

    customer_id BIGINT NOT NULL,

    order_number TEXT NOT NULL UNIQUE,

    order_date TIMESTAMPTZ NOT NULL
        DEFAULT NOW(),

    status TEXT NOT NULL DEFAULT 'pending'
        CHECK (
            status IN (
                'pending',
                'confirmed',
                'processing',
                'shipped',
                'completed',
                'cancelled'
            )
        ),

    created_at TIMESTAMPTZ NOT NULL
        DEFAULT NOW(),

    CONSTRAINT fk_orders_customer
        FOREIGN KEY (customer_id)
        REFERENCES commerce.customers(id)
        ON DELETE RESTRICT
);

COMMIT;
