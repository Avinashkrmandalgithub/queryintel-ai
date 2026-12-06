-- Project: QueryIntel AI
-- Module: Synthetic Data Engineering
-- Purpose: Create deterministic business test data

BEGIN;

-- ==========================================
-- 1. CUSTOMERS
-- ==========================================

INSERT INTO commerce.customers
    (name, email, city, state, created_at)
VALUES
    (
        'Avinash Mandal',
        'avinash@example.com',
        'Kolkata',
        'West Bengal',
        '2026-01-10 10:00:00+05:30'
    ),
    (
        'Fajle Alam',
        'fajle@example.com',
        'Mumbai',
        'Maharashtra',
        '2026-02-15 11:00:00+05:30'
    ),
    (
        'Aryeon Hossain',
        'aryeon@example.com',
        'Patna',
        'Bihar',
        '2026-03-20 12:00:00+05:30'
    ),
    (
        'Swastika Barai',
        'swastika@example.com',
        'Kolkata',
        'West Bengal',
        '2026-04-25 13:00:00+05:30'
    );

    -- ==========================================
-- 2. CATEGORIES
-- ==========================================

INSERT INTO commerce.categories
    (name, description)
VALUES
    ('Electronics', 'Electronic devices and accessories'),
    ('Furniture', 'Home and office furniture');

-- ==========================================
-- 3. PRODUCTS
-- ==========================================

INSERT INTO commerce.products (
    category_id,
    sku,
    name,
    selling_price,
    cost_price,
    is_active
)
VALUES
    (
        (SELECT id FROM commerce.categories
         WHERE name = 'Electronics'),
        'ELEC-001',
        'Laptop',
        55000,
        42000,
        TRUE
    ),
    (
        (SELECT id FROM commerce.categories
         WHERE name = 'Electronics'),
        'ELEC-002',
        'Keyboard',
        2200,
        1300,
        TRUE
    ),
    (
        (SELECT id FROM commerce.categories
         WHERE name = 'Electronics'),
        'ELEC-003',
        'Mouse',
        1200,
        750,
        TRUE
    ),
    (
        (SELECT id FROM commerce.categories
         WHERE name = 'Furniture'),
        'FURN-001',
        'Office Chair',
        8000,
        5000,
        TRUE
    );

    -- ==========================================
-- 4. ORDERS
-- ==========================================

INSERT INTO commerce.orders (
    customer_id,
    order_number,
    order_date,
    status
)
VALUES
    (
        (SELECT id FROM commerce.customers
         WHERE email = 'avinash@example.com'),
        'ORD-2026-0001',
        '2026-11-10 10:30:00+05:30',
        'completed'
    ),
    (
        (SELECT id FROM commerce.customers
         WHERE email = 'fajle@example.com'),
        'ORD-2026-0002',
        '2026-11-15 14:00:00+05:30',
        'completed'
    ),
    (
        (SELECT id FROM commerce.customers
         WHERE email = 'avinash@example.com'),
        'ORD-2026-0003',
        '2026-11-20 12:00:00+05:30',
        'cancelled'
    ),
    (
        (SELECT id FROM commerce.customers
         WHERE email = 'aryeon@example.com'),
        'ORD-2026-0004',
        '2026-11-25 16:00:00+05:30',
        'pending'
    );

    -- ==========================================
-- 5. ORDER ITEMS
-- ==========================================

INSERT INTO commerce.order_items (
    order_id,
    product_id,
    quantity,
    unit_price,
    unit_cost,
    discount_amount
)
VALUES
    (
        (SELECT id FROM commerce.orders
         WHERE order_number = 'ORD-2026-0001'),
        (SELECT id FROM commerce.products
         WHERE sku = 'ELEC-001'),
        1, 48000, 38000, 1000
    ),
    (
        (SELECT id FROM commerce.orders
         WHERE order_number = 'ORD-2026-0001'),
        (SELECT id FROM commerce.products
         WHERE sku = 'ELEC-002'),
        2, 2000, 1200, 200
    ),
    (
        (SELECT id FROM commerce.orders
         WHERE order_number = 'ORD-2026-0002'),
        (SELECT id FROM commerce.products
         WHERE sku = 'ELEC-003'),
        3, 1000, 700, 0
    ),
    (
        (SELECT id FROM commerce.orders
         WHERE order_number = 'ORD-2026-0003'),
        (SELECT id FROM commerce.products
         WHERE sku = 'ELEC-002'),
        1, 2000, 1200, 100
    ),
    (
        (SELECT id FROM commerce.orders
         WHERE order_number = 'ORD-2026-0004'),
        (SELECT id FROM commerce.products
         WHERE sku = 'ELEC-002'),
        1, 2000, 1200, 100
    );

    -- ==========================================
-- 6. PAYMENTS
-- ==========================================

INSERT INTO commerce.payments (
    order_id,
    transaction_reference,
    amount,
    payment_method,
    status,
    paid_at
)
VALUES
    (
        (SELECT id FROM commerce.orders
         WHERE order_number = 'ORD-2026-0001'),
        'TXN-001',
        50800,
        'upi',
        'failed',
        NULL
    ),
    (
        (SELECT id FROM commerce.orders
         WHERE order_number = 'ORD-2026-0001'),
        'TXN-002',
        30000,
        'credit_card',
        'successful',
        '2026-11-10 10:35:00+05:30'
    ),
    (
        (SELECT id FROM commerce.orders
         WHERE order_number = 'ORD-2026-0001'),
        'TXN-003',
        20800,
        'upi',
        'successful',
        '2026-11-10 10:40:00+05:30'
    ),
    (
        (SELECT id FROM commerce.orders
         WHERE order_number = 'ORD-2026-0002'),
        'TXN-004',
        3000,
        'upi',
        'successful',
        '2026-11-15 14:05:00+05:30'
    ),
    (
        (SELECT id FROM commerce.orders
         WHERE order_number = 'ORD-2026-0003'),
        'TXN-005',
        1900,
        'debit_card',
        'failed',
        NULL
    ),
    (
        (SELECT id FROM commerce.orders
         WHERE order_number = 'ORD-2026-0004'),
        'TXN-006',
        1900,
        'cash_on_delivery',
        'pending',
        NULL
    );

COMMIT;
