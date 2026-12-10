from functools import lru_cache
from pathlib import Path

from pydantic import SecretStr, Field
from pydantic_settings import (
    BaseSettings,
    SettingsConfigDict,
)


ROOT_DIR = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):

    app_name: str = "QueryIntel AI"
    app_version: str = "0.1.0"
    app_env: str = "development"

    db_host: str = "127.0.0.1"
    db_port: int = 5433
    db_name: str = "queryintel"

    db_app_user: str = "queryintel_app"
    db_app_password: SecretStr

    db_ai_user: str = "queryintel_ai_reader"
    db_ai_password: SecretStr

    db_pool_min_size: int = Field(default=1, ge=1)
    db_pool_max_size: int = Field(default=5, ge=1, le=10)

    jwt_secret_key: SecretStr = Field(min_length=32)

    jwt_access_token_expire_minutes: int = Field(
        default=30,
        ge=5,
        le=60,
    )

    # openai_api_key: SecretStr | None = None
    # openai_model: str = "gpt-6-luna"

    gemini_api_key: SecretStr | None = None
    gemini_model: str = "gemini-3.5-flash-lite"

    # Production resource protection
    allow_registration: bool = False

    # Daily limits
    daily_ai_limit: int = Field(default=10, ge=1)

    daily_report_limit: int = Field(default=20, ge=1)

    login_minute_limit: int = Field(default=30, ge=1)

    model_config = SettingsConfigDict(
        env_file=ROOT_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
