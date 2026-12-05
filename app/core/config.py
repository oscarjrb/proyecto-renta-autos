# Lee el archivo .env y deja la configuración en el objeto settings
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

ENV_PATH = Path(__file__).resolve().parents[2] / ".env"

class Settings(BaseSettings):
    APP_NAME: str = "Aethelit Rent a Car"
    DEBUG: bool = False
    SECRET_KEY: str  # obligatoria, va en el .env

    DB_HOST: str
    DB_PORT: int = 3306
    DB_NAME: str
    DB_USER: str
    DB_PASSWORD: str

    model_config = SettingsConfigDict(env_file=ENV_PATH, env_file_encoding="utf-8", extra="ignore")


settings = Settings()