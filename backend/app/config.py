from functools import lru_cache
from pathlib import Path

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "FactoryLens API"
    api_prefix: str = "/api"
    database_url: str = "sqlite:///./factorylens.db"
    upload_dir: Path = Path("./uploads")
    cors_origins: str = "http://localhost:5173"

    gemini_api_key: str | None = None
    gemini_chat_model: str = "gemini-3.5-flash"
    gemini_embedding_model: str = "gemini-embedding-2"
    gemini_embedding_dimension: int = 768
    gemini_temperature: float = 0.2
    allow_local_embedding_fallback: bool = True
    local_embedding_dimension: int = 512
    chat_history_messages: int = 10
    max_upload_mb: int = 30

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    @property
    def cors_origin_list(self) -> list[str]:
        return [item.strip() for item in self.cors_origins.split(",") if item.strip()]

    @field_validator("gemini_api_key", mode="before")
    @classmethod
    def blank_key_to_none(cls, value: object) -> object:
        return None if value == "" else value


@lru_cache
def get_settings() -> Settings:
    settings = Settings()
    settings.upload_dir.mkdir(parents=True, exist_ok=True)
    return settings
