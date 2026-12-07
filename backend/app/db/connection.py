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

    return ConnectionPool(
        kwargs={
            "host": settings.db_host,
            "port": settings.db_port,
            "dbname": settings.db_name,
            "user": username,
            "password": password,
            "connect_timeout": 5,
            "row_factory": dict_row,
        },
        min_size=settings.db_pool_min_size,
        max_size=settings.db_pool_max_size,
        timeout=5,
        open=False,
        name=f"queryintel-{role}-pool",
    )   
