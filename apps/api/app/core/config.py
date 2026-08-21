from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_ROOT = Path(__file__).resolve().parents[4]


class Settings(BaseSettings):
    """Kinetiq API settings. Values come from the environment / .env."""

    app_name: str = "kinetiq"
    env: str = "development"
    api_url: str = "http://localhost:8001"

    database_url: str = "postgresql://localhost:5432/kinetiq"
    redis_url: str = "redis://localhost:6379"

    compile_output_dir: Path = PROJECT_ROOT / "output"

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
