from pathlib import Path

import psycopg

from psycopg.conninfo import conninfo_to_dict
from dotenv import dotenv_values


ROOT_DIR = Path(__file__).resolve().parents[1]

env = dotenv_values(ROOT_DIR / ".env")

database_url = env.get("DATABASE_URL_UNPOOLED")

if not database_url:
    raise RuntimeError(
        "DATABASE_URL_UNPOOLED is missing."
    )

params = conninfo_to_dict(database_url)

params.update({
    "dbname": "queryintel",
    "connect_timeout": 15,
    "sslmode": "verify-full",
    "sslrootcert": "system",
})

host = params.get("host", "")

if not host.endswith(".neon.tech"):
    raise RuntimeError(
        "Invalid Neon database hostname."
    )


print("=" * 50)
print("QueryIntel AI - Neon Connectivity Test")
print("=" * 50)

print("Host:", host)
print("Database:", params["dbname"])


try:

    with psycopg.connect(**params) as conn:

        print("[PASS] Database connection established")

        with conn.cursor() as cursor:

            cursor.execute("""
                SELECT
                    current_database(),
                    current_user,
                    version()
            """)

            result = cursor.fetchone()

            print("Database:", result[0])
            print("User:", result[1])
            print("Version:", result[2])

            cursor.execute("SELECT 1")

            assert cursor.fetchone()[0] == 1

            print("[PASS] SQL execution successful")

    print("=" * 50)
    print("Neon connectivity test successful.")

except psycopg.Error as exc:

    print("[FAIL] Database connection failed")
    print("Error type:", type(exc).__name__)
    print("Error:", str(exc))

    raise SystemExit(1) from None
