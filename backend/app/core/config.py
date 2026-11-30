from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "EnergySense AI"
    app_env: str = "development"
    app_version: str = "1.0.0"

    api_host: str = "127.0.0.1"
    api_port: int = 8001
    api_v1_prefix: str = "/api/v1"

    cors_origins_raw: str = "http://localhost:5173"

    site_id: str = "home_001"

    influxdb_url: str = "http://localhost:8086"
    influxdb_token: str = ""
    influxdb_org: str = "energysense"
    influxdb_bucket: str = "energy"

    model_config = SettingsConfigDict(
        env_file=".env",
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
    return Settings()


settings = get_settings()