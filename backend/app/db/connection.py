import certifi

from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool

from app.core.config import Settings


def create_pool(
    settings: Settings,
    role: str,
) -> ConnectionPool:

    if settings.db_pool_min_size > settings.db_pool_max_size:
        raise ValueError("Invalid database pool size")

    if role == "app":

        username = settings.db_app_user
        password = settings.db_app_password.get_secret_value()
        expected_user = "queryintel_app"

    elif role == "analytics":

        username = settings.db_ai_user
        password = settings.db_ai_password.get_secret_value()
        expected_user = "queryintel_ai_reader"

    else:
        raise ValueError("Invalid database role")

    if username != expected_user:
        raise ValueError("Unexpected runtime database user")

    local_database = settings.db_host in {
        "localhost",
        "127.0.0.1",
        "::1",
        "db",
    }

    production = settings.app_env != "development"

    connection_kwargs = {
        "host": settings.db_host,
        "port": settings.db_port,
        "dbname": settings.db_name,
        "user": username,
        "password": password,
        "connect_timeout": 5,
        "row_factory": dict_row,
    }

    if production or not local_database:

        connection_kwargs.update({
            "sslmode": "verify-full",
            "sslrootcert": certifi.where(),
        })

    else:

        connection_kwargs["sslmode"] = "disable"

    return ConnectionPool(
        kwargs=connection_kwargs,
        min_size=settings.db_pool_min_size,
        max_size=settings.db_pool_max_size,
        timeout=5,
        max_idle=60,
        max_lifetime=300,
        check=ConnectionPool.check_connection,
        open=False,
        name=f"queryintel-{role}-pool",
    )
