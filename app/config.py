from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    database_url: str = "sqlite+aiosqlite:///./bank.db"
    jwt_secret_key: str = "super-secret-development-key"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60
    app_name: str = "Async Banking API"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
