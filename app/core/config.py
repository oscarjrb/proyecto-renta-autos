"""Leer .env y crear un objeto con esa info, que pueda usarse en toda el app"""

from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parents[2]
ENV_PATH = BASE_DIR / ".env"


class Settings(BaseSettings):
    """Leyendo el .env"""
    APP_NAME: str = "Mi Proyecto"
    DEBUG: bool = False
    SECRET_KEY: str = "aethelit-dev-secret-key-2026"

    DB_HOST: str
    DB_PORT: int = 3306
    DB_NAME: str
    DB_USER: str
    DB_PASSWORD: str

    model_config = SettingsConfigDict(
        env_file=str(ENV_PATH) if ENV_PATH.exists() else ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()