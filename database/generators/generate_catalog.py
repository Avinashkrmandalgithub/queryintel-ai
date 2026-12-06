"""
Project: QueryIntel AI
Module: Synthetic Data Engineering
Purpose: Generate customers, categories and products
"""

import random

from datetime import datetime, timedelta, timezone
from getpass import getpass

import psycopg
from faker import Faker


# Configuration
SEED = 42

CUSTOMER_COUNT = 5000
PRODUCTS_PER_CATEGORY = 25

rng = random.Random(SEED)

fake = Faker("en_IN")
fake.seed_instance(SEED)

IST = timezone(timedelta(hours=5, minutes=30))

BASE_DATE = datetime(2024, 1, 1, tzinfo=IST)


LOCATIONS = [
    ("Kolkata", "West Bengal"),
    ("Mumbai", "Maharashtra"),
    ("Delhi", "Delhi"),
    ("Bengaluru", "Karnataka"),
    ("Hyderabad", "Telangana"),
    ("Chennai", "Tamil Nadu"),
    ("Patna", "Bihar"),
    ("Pune", "Maharashtra"),
    ("Jaipur", "Rajasthan"),
    ("Lucknow", "Uttar Pradesh"),
]


CATEGORIES = [
    ("Electronics", "Laptop"),
    ("Mobiles", "Smartphone"),
    ("Computers", "Monitor"),
    ("Fashion", "Shirt"),
    ("Footwear", "Shoes"),
    ("Furniture", "Chair"),
    ("Home Appliances", "Mixer"),
    ("Kitchenware", "Cookware"),
    ("Beauty", "Skincare Kit"),
    ("Sports", "Sports Kit"),
    ("Books", "Book"),
    ("Stationery", "Notebook"),
    ("Toys", "Toy Set"),
    ("Gaming", "Controller"),
    ("Accessories", "Backpack"),
    ("Automotive", "Car Accessory"),
    ("Fitness", "Dumbbell Set"),
    ("Travel", "Suitcase"),
    ("Home Decor", "Decor Set"),
    ("Garden", "Garden Tool"),
]


def generate_customers():

    customers = []

    for i in range(1, CUSTOMER_COUNT + 1):

        city, state = rng.choice(LOCATIONS)

        created_at = BASE_DATE + timedelta(
            days=rng.randint(0, 364)
        )

        customer = (
            fake.name(),
            f"customer{i:05d}@example.com",
            city,
            state,
            created_at,
        )

        customers.append(customer)

    return customers


def generate_categories():

    return [
        (
            name,
            f"Synthetic catalog for {name}",
            BASE_DATE,
        )
        for name, _ in CATEGORIES
    ]


def generate_products(category_ids):

    products = []

    for category_number, (category, product_type) in enumerate(
        CATEGORIES, start=1
    ):

        category_id = category_ids[category]

        for i in range(1, PRODUCTS_PER_CATEGORY + 1):

            sku = f"CAT{category_number:02d}-{i:03d}"

            name = f"{product_type} Model {i:02d}"

            selling_price = rng.randint(500, 75000)

            cost_percentage = rng.randint(55, 85)

            cost_price = (
                selling_price * cost_percentage // 100
            )

            product = (
                category_id,
                sku,
                name,
                selling_price,
                cost_price,
                True,
                BASE_DATE,
            )

            products.append(product)

    return products


def bulk_insert(cursor, copy_query, records):

    with cursor.copy(copy_query) as copy:

        for record in records:
            copy.write_row(record)


def main():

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

            # Prevent accidental duplicate generation
            cur.execute("""
                SELECT
                    EXISTS (
                        SELECT 1 FROM commerce.customers
                    )
                    OR EXISTS (
                        SELECT 1 FROM commerce.categories
                    )
                    OR EXISTS (
                        SELECT 1 FROM commerce.products
                    )
            """)

            if cur.fetchone()[0]:
                raise RuntimeError(
                    "Benchmark catalog already contains data."
                )

            # Generate and insert customers
            customers = generate_customers()

            bulk_insert(
                cur,
                """
                COPY commerce.customers (
                    name,
                    email,
                    city,
                    state,
                    created_at
                ) FROM STDIN
                """,
                customers,
            )

            # Generate and insert categories
            categories = generate_categories()

            bulk_insert(
                cur,
                """
                COPY commerce.categories (
                    name,
                    description,
                    created_at
                ) FROM STDIN
                """,
                categories,
            )

            # Retrieve actual category IDs
            cur.execute("""
                SELECT name, id
                FROM commerce.categories
            """)

            category_ids = dict(cur.fetchall())

            # Generate and insert products
            products = generate_products(category_ids)

            bulk_insert(
                cur,
                """
                COPY commerce.products (
                    category_id,
                    sku,
                    name,
                    selling_price,
                    cost_price,
                    is_active,
                    created_at
                ) FROM STDIN
                """,
                products,
            )

    print(f"Customers inserted: {len(customers)}")
    print(f"Categories inserted: {len(categories)}")
    print(f"Products inserted: {len(products)}")

    print("Catalog generation completed successfully")


if __name__ == "__main__":
    main()
