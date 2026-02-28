from __future__ import annotations

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """App settings loaded from environment.

    Notes:
      - DATABASE_URL is the primary DB URL.
      - TEST_DATABASE_URL is optional and intended for pytest.
      - ENV can be set to "test" to force test-friendly DB behavior.
    """

    database_url: str = "postgresql+psycopg://postgres:postgres@db:5432/postgres"
    test_database_url: str | None = None
    env: str = "prod"  # "prod" | "test"


settings = Settings()