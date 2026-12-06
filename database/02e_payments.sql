-- Project: QueryIntel AI
-- Module: Commerce Database
-- Purpose: Create payment transactions table

BEGIN;

CREATE TABLE commerce.payments (
    id BIGINT GENERATED ALWAYS AS IDENTITY
        PRIMARY KEY,

    order_id BIGINT NOT NULL,

    transaction_reference TEXT NOT NULL UNIQUE,

    amount NUMERIC(14, 2) NOT NULL
        CHECK (amount > 0),

    payment_method TEXT NOT NULL
        CHECK (
            payment_method IN (
                'upi',
                'credit_card',
                'debit_card',
                'net_banking',
                'wallet',
                'cash_on_delivery'
            )
        ),

    status TEXT NOT NULL DEFAULT 'pending'
        CHECK (
            status IN (
                'pending',
                'successful',
                'failed'
            )
        ),

    paid_at TIMESTAMPTZ,

    created_at TIMESTAMPTZ NOT NULL
        DEFAULT NOW(),

    CONSTRAINT chk_payment_timestamp
        CHECK (
            (status = 'successful' AND paid_at IS NOT NULL)
            OR
            (status <> 'successful' AND paid_at IS NULL)
        ),

    CONSTRAINT fk_payments_order
        FOREIGN KEY (order_id)
        REFERENCES commerce.orders(id)
        ON DELETE RESTRICT
);

COMMIT;
