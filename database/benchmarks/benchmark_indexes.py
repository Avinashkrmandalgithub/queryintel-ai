"""
Project: QueryIntel AI
Module: Database Performance Engineering
Purpose: Measure query performance before and after indexing
"""

import sys
import json

from pathlib import Path
from statistics import median
from getpass import getpass

import psycopg


WARMUP_RUNS = 2
BENCHMARK_RUNS = 7

RESULTS_DIR = Path(__file__).resolve().parent

QUERIES = {

    "customer_order_history": """
        SELECT id, order_number, order_date, status
        FROM commerce.orders
        WHERE customer_id = (
            SELECT id
            FROM commerce.customers
            WHERE email = 'customer00001@example.com'
        )
    """,

    "completed_orders_by_date": """
        SELECT id, order_number, order_date
        FROM commerce.orders
        WHERE status = 'completed'
        AND order_date >= '2026-11-15 00:00:00+05:30'
        AND order_date < '2026-11-16 00:00:00+05:30'
    """,

    "successful_payment_collection": """
        SELECT SUM(amount)
        FROM commerce.payments
        WHERE status = 'successful'
        AND paid_at >= '2026-11-15 00:00:00+05:30'
        AND paid_at < '2026-11-16 00:00:00+05:30'
    """,

    "product_sales_lookup": """
        SELECT SUM(quantity)
        FROM commerce.order_items
        WHERE product_id = (
            SELECT id
            FROM commerce.products
            WHERE sku = 'CAT01-001'
        )
    """
}

def benchmark_query(cursor, query):

    execution_times = []
    planning_times = []
    shared_hits = []
    shared_reads = []

    explain_query = (
        "EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON) "
        + query
    )

    # Warm-up runs
    for _ in range(WARMUP_RUNS):

        cursor.execute(explain_query)
        cursor.fetchone()

    # Measured runs
    for _ in range(BENCHMARK_RUNS):

        cursor.execute(explain_query)

        result = cursor.fetchone()[0][0]

        plan = result["Plan"]

        execution_times.append(
            result["Execution Time"]
        )

        planning_times.append(
            result["Planning Time"]
        )

        shared_hits.append(
            plan.get("Shared Hit Blocks", 0)
        )

        shared_reads.append(
            plan.get("Shared Read Blocks", 0)
        )

    return {
        "execution_times_ms": execution_times,
        "median_execution_ms": median(execution_times),
        "median_planning_ms": median(planning_times),
        "median_shared_hits": median(shared_hits),
        "median_shared_reads": median(shared_reads),
        "execution_plan": result["Plan"]
    }

def get_custom_indexes(cursor):

    cursor.execute("""
        SELECT indexname
        FROM pg_indexes
        WHERE schemaname = 'commerce'
        AND LEFT(indexname, 4) = 'idx_'
        ORDER BY indexname
    """)

    return [
        row[0]
        for row in cursor.fetchall()
    ]


def get_index_storage(cursor):

    cursor.execute("""
        SELECT COALESCE(
            SUM(pg_relation_size(indexrelid)),
            0
        )
        FROM pg_stat_user_indexes
        WHERE schemaname = 'commerce'
        AND LEFT(indexrelname, 4) = 'idx_'
    """)

    return int(cursor.fetchone()[0])


def get_custom_indexes(cursor):

    cursor.execute("""
        SELECT indexname
        FROM pg_indexes
        WHERE schemaname = 'commerce'
        AND LEFT(indexname, 4) = 'idx_'
        ORDER BY indexname
    """)

    return [
        row[0]
        for row in cursor.fetchall()
    ]


def get_index_storage(cursor):

    cursor.execute("""
        SELECT COALESCE(
            SUM(pg_relation_size(indexrelid)),
            0
        )
        FROM pg_stat_user_indexes
        WHERE schemaname = 'commerce'
        AND LEFT(indexrelname, 4) = 'idx_'
    """)

    return int(cursor.fetchone()[0])


def main():

    if len(sys.argv) != 2 or sys.argv[1] not in (
        "before", "after"
    ):

        raise SystemExit(
            "Usage: python benchmark_indexes.py before|after"
        )

    mode = sys.argv[1]

    password = getpass("PostgreSQL password: ")

    results = {}

    with psycopg.connect(
        host="127.0.0.1",
        port=5433,
        dbname="queryintel_benchmark",
        user="queryintel_admin",
        password=password,
        connect_timeout=10,
        autocommit=True,
        prepare_threshold=None,
        options="-c default_transaction_read_only=on"
    ) as conn:

        with conn.cursor() as cur:

            print(f"Benchmark mode: {mode}")

            indexes = get_custom_indexes(cur)

            print(f"Custom indexes: {len(indexes)}")

            if mode == "before" and indexes:

                raise RuntimeError(
                    "Custom indexes already exist."
                )

            if mode == "after" and len(indexes) != 8:

                raise RuntimeError(
                    "Expected eight custom indexes."
                )

            results["mode"] = mode

            results["custom_indexes"] = indexes

            results["index_storage_bytes"] = (
                get_index_storage(cur)
            )

            results["queries"] = {}

            for name, query in QUERIES.items():

                print(f"\nBenchmarking: {name}")

                result = benchmark_query(cur, query)

                results["queries"][name] = result

                print(
                    "Median execution time: "
                    f"{result['median_execution_ms']:.3f} ms"
                )

    output_file = RESULTS_DIR / f"results_{mode}.json"

    output_file.write_text(
        json.dumps(results, indent=4),
        encoding="utf-8"
    )

    print(f"\nResults saved: {output_file}")


if __name__ == "__main__":
    main()
