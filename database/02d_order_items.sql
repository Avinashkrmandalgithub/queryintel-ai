-- Project: QueryIntel AI
-- Module: Commerce Database
-- Purpose: Create order items table

BEGIN;

CREATE TABLE commerce.order_items (
    id BIGINT GENERATED ALWAYS AS IDENTITY
        PRIMARY KEY,

    order_id BIGINT NOT NULL,

    product_id BIGINT NOT NULL,

    quantity INTEGER NOT NULL
        CHECK (quantity > 0),

    unit_price NUMERIC(12, 2) NOT NULL
        CHECK (unit_price >= 0),

    unit_cost NUMERIC(12, 2) NOT NULL
        CHECK (unit_cost >= 0),

    discount_amount NUMERIC(14, 2) NOT NULL
        DEFAULT 0,

    created_at TIMESTAMPTZ NOT NULL
        DEFAULT NOW(),

    CONSTRAINT chk_order_items_discount
        CHECK (
            discount_amount >= 0
            AND discount_amount <= quantity * unit_price
        ),

    CONSTRAINT fk_order_items_order
        FOREIGN KEY (order_id)
        REFERENCES commerce.orders(id)
        ON DELETE RESTRICT,

    CONSTRAINT fk_order_items_product
        FOREIGN KEY (product_id)
        REFERENCES commerce.products(id)
        ON DELETE RESTRICT
);

COMMIT;
