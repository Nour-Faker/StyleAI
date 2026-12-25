from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """App settings, read from environment variables or `.env`."""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    database_url: str = "sqlite:///./styleai.db"

    ollama_url: str = "http://localhost:11434"
    ollama_model: str = "ministral-3:3b"

    upload_dir: str = "./uploads"
    max_upload_size_mb: int = 10
    weather_cache_ttl_seconds: int = 1800
    cors_origins: list[str] = ["http://localhost:3000"]

    # Used until the user picks a city
    default_city: str = "Paris"
    default_latitude: float = 48.8566
    default_longitude: float = 2.3522


@lru_cache
def get_settings() -> Settings:
    return Settings()
