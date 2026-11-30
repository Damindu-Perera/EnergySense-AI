"""
Application configuration for EnergySense AI backend.

Settings are loaded from environment variables and the local .env file.
"""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Central application settings."""

    # Application
    app_name: str = "EnergySense AI"
    app_env: str = "development"
    app_version: str = "1.0.0"

    # API
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    api_v1_prefix: str = "/api/v1"

    # CORS
    cors_origins_raw: str = "http://localhost:5173,http://127.0.0.1:5173"

    # InfluxDB
    influxdb_url: str = "http://localhost:8086"
    influxdb_token: str = ""
    influxdb_org: str = "energysense"
    influxdb_bucket: str = "energy"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    @property
    def cors_origins(self) -> list[str]:
        """Convert comma-separated CORS origins into a list."""

        return [
            origin.strip()
            for origin in self.cors_origins_raw.split(",")
            if origin.strip()
        ]


@lru_cache
def get_settings() -> Settings:
    """
    Return cached application settings.

    Settings are loaded once and reused throughout the application.
    """

    return Settings()


settings = get_settings()