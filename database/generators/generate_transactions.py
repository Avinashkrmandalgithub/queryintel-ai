"""
Project: QueryIntel AI
Module: Synthetic Data Engineering
Purpose: Generate orders, order items and payments
"""

import random

from datetime import datetime, timedelta, timezone
from decimal import Decimal, ROUND_HALF_UP
from getpass import getpass
from time import perf_counter

import psycopg


# Configuration
SEED = 43
ORDER_COUNT = 50000

rng = random.Random(SEED)

IST = timezone(timedelta(hours=5, minutes=30))

START_DATE = datetime(2025, 1, 1, tzinfo=IST)
END_DATE = datetime(2026, 12, 1, tzinfo=IST)

MONEY = Decimal("0.01")


ORDER_STATUSES = [
    "completed",
    "shipped",
    "processing",
    "confirmed",
    "cancelled",
    "pending",
]

STATUS_WEIGHTS = [70, 8, 5, 4, 8, 5]


PAYMENT_METHODS = [
    "upi",
    "credit_card",
    "debit_card",
    "net_banking",
    "wallet",
]

PAYMENT_WEIGHTS = [50, 20, 15, 10, 5]

def money(value):
    return Decimal(value).quantize(
        MONEY,
        rounding=ROUND_HALF_UP
    )


def bulk_insert(cursor, copy_query, records):

    with cursor.copy(copy_query) as copy:

        for record in records:
            copy.write_row(record)


def choose_payment_method():

    return rng.choices(
        PAYMENT_METHODS,
        weights=PAYMENT_WEIGHTS,
        k=1
    )[0]


def generate_order_dates():

    total_days = (END_DATE - START_DATE).days

    dates = [
        START_DATE + timedelta(days=i)
        for i in range(total_days)
    ]

    weights = [
        2.5 if date.month in (10, 11) else 1.0
        for date in dates
    ]

    selected_dates = rng.choices(
        dates,
        weights=weights,
        k=ORDER_COUNT
    )

    return [
        date + timedelta(
            hours=rng.randint(8, 22),
            minutes=rng.randint(0, 59)
        )
        for date in selected_dates
    ]


def generate_orders(customer_ids):

    orders = []

    order_dates = generate_order_dates()

    frequent_buyers = rng.sample(
        customer_ids,
        len(customer_ids) // 5
    )

    for i, order_date in enumerate(
        order_dates,
        start=1
    ):

        if rng.random() < 0.60:
            customer_id = rng.choice(frequent_buyers)
        else:
            customer_id = rng.choice(customer_ids)

        status = rng.choices(
            ORDER_STATUSES,
            weights=STATUS_WEIGHTS,
            k=1
        )[0]

        order_number = f"BENCH-ORD-{i:06d}"

        order = (
            customer_id,
            order_number,
            order_date,
            status,
            order_date,
        )

        orders.append(order)

    return orders

def generate_payments(
    order_id,
    order_number,
    status,
    order_date,
    total_amount
):

    payments = []

    def add_payment(
        amount,
        payment_status,
        minutes,
        method=None
    ):

        attempt_number = len(payments) + 1

        transaction_reference = (
            f"TXN-{order_number}-{attempt_number}"
        )

        created_at = order_date + timedelta(
            minutes=minutes
        )

        paid_at = (
            created_at
            if payment_status == "successful"
            else None
        )

        payments.append((
            order_id,
            transaction_reference,
            amount,
            method or choose_payment_method(),
            payment_status,
            paid_at,
            created_at,
        ))

    # Cancelled order
    if status == "cancelled":

        add_payment(total_amount, "failed", 1)

        return payments

    # Pending order
    if status == "pending":

        add_payment(
            total_amount,
            "pending",
            1,
            "cash_on_delivery"
        )

        return payments

    # Simulate a failed payment followed by retry
    if rng.random() < 0.20:

        add_payment(total_amount, "failed", 1)

    # Simulate split payments
    if rng.random() < 0.05:

        first_amount = money(
            total_amount * Decimal("0.60")
        )

        second_amount = total_amount - first_amount

        add_payment(first_amount, "successful", 5)

        add_payment(second_amount, "successful", 10)

    else:

        add_payment(total_amount, "successful", 5)

    return payments

def generate_order_items_and_payments(
    orders,
    order_ids,
    products
):

    order_items = []
    payments = []

    # Exactly 150,000 order lines
    item_counts = [1, 2, 3, 4, 5] * (
        ORDER_COUNT // 5
    )

    rng.shuffle(item_counts)

    for order, item_count in zip(
        orders,
        item_counts
    ):

        _, order_number, order_date, status, _ = order

        order_id = order_ids[order_number]

        selected_products = rng.sample(
            products,
            item_count
        )

        total_amount = Decimal("0.00")

        for product in selected_products:

            product_id, current_price, current_cost = product

            quantity = rng.randint(1, 4)

            price_factor = (
                Decimal(rng.randint(80, 110)) / 100
            )

            cost_factor = (
                Decimal(rng.randint(90, 105)) / 100
            )

            unit_price = money(
                current_price * price_factor
            )

            unit_cost = money(
                current_cost * cost_factor
            )

            discount_percent = rng.choice(
                [0, 0, 0, 5, 10, 15, 20]
            )

            gross_amount = quantity * unit_price

            discount_amount = money(
                gross_amount
                * Decimal(discount_percent)
                / 100
            )

            line_total = gross_amount - discount_amount

            total_amount += line_total

            order_items.append((
                order_id,
                product_id,
                quantity,
                unit_price,
                unit_cost,
                discount_amount,
                order_date,
            ))

        order_payments = generate_payments(
            order_id,
            order_number,
            status,
            order_date,
            total_amount
        )

        payments.extend(order_payments)

    return order_items, payments


def main():

    start_time = perf_counter()

    password = getpass("PostgreSQL password: ")

    with psycopg.connect(
        host="127.0.0.1",
        port=5433,
        dbname="queryintel_benchmark",
        user="queryintel_admin",
        password=password,
        connect_timeout=10,
    ) as conn:

        with conn.cursor() as cur:

            print("Connected to benchmark database")

            # Prevent duplicate data generation
            cur.execute("""
                SELECT
                    EXISTS (
                        SELECT 1 FROM commerce.orders
                    )
                    OR EXISTS (
                        SELECT 1 FROM commerce.order_items
                    )
                    OR EXISTS (
                        SELECT 1 FROM commerce.payments
                    )
            """)

            if cur.fetchone()[0]:

                raise RuntimeError(
                    "Benchmark transactions already exist."
                )

            # Fetch customers
            cur.execute("""
                SELECT id
                FROM commerce.customers
                ORDER BY email
            """)

            customer_ids = [
                row[0] for row in cur.fetchall()
            ]

            # Fetch active products
            cur.execute("""
                SELECT
                    id,
                    selling_price,
                    cost_price
                FROM commerce.products
                WHERE is_active = TRUE
                ORDER BY sku
            """)

            products = cur.fetchall()

            # Validate catalog
            if (
                len(customer_ids) != 5000
                or len(products) != 500
            ):

                raise RuntimeError(
                    "Catalog validation failed. "
                    "Run and verify the catalog generator first."
                )

            print("Catalog validated")

            # Generate orders
            print("Generating orders...")

            orders = generate_orders(customer_ids)

            bulk_insert(
                cur,
                """
                COPY commerce.orders (
                    customer_id,
                    order_number,
                    order_date,
                    status,
                    created_at
                ) FROM STDIN
                """,
                orders,
            )

            print(f"Orders loaded: {len(orders)}")

            # Retrieve actual order IDs
            cur.execute("""
                SELECT order_number, id
                FROM commerce.orders
            """)

            order_ids = dict(cur.fetchall())

            # Generate related records
            print("Generating order items and payments...")

            order_items, payments = (
                generate_order_items_and_payments(
                    orders,
                    order_ids,
                    products
                )
            )

            # Validate record counts
            if len(order_items) != 150000:

                raise RuntimeError(
                    "Unexpected order item count."
                )

            # Insert order items
            bulk_insert(
                cur,
                """
                COPY commerce.order_items (
                    order_id,
                    product_id,
                    quantity,
                    unit_price,
                    unit_cost,
                    discount_amount,
                    created_at
                ) FROM STDIN
                """,
                order_items,
            )

            print(
                f"Order items loaded: {len(order_items)}"
            )

            # Insert payments
            bulk_insert(
                cur,
                """
                COPY commerce.payments (
                    order_id,
                    transaction_reference,
                    amount,
                    payment_method,
                    status,
                    paid_at,
                    created_at
                ) FROM STDIN
                """,
                payments,
            )

            print(f"Payments loaded: {len(payments)}")

    elapsed = perf_counter() - start_time

    print("-" * 45)
    print("Transaction generation completed")
    print(f"Orders: {len(orders):,}")
    print(f"Order items: {len(order_items):,}")
    print(f"Payments: {len(payments):,}")
    print(f"Total time: {elapsed:.2f} seconds")


if __name__ == "__main__":
    main()
