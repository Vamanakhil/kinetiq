from __future__ import annotations

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Kinetiq API settings. Values come from the environment / .env."""

    app_name: str = "kinetiq"
    env: str = "development"
    api_url: str = "http://localhost:8000"

    database_url: str = "postgresql://localhost:5432/kinetiq"
    redis_url: str = "redis://localhost:6379"

    otel_service_name: str = "kinetiq"
    otel_exporter_otlp_endpoint: str = "http://localhost:4318"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_prefix="KINETIQ_",
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
