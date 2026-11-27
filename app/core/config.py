"""Leer .env y crear un objeto con esa info, que pueda usarse en toda el app"""

from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    """Leyendo el .env"""
    APP_NAME: str = "Mi Proyecto"
    DEBUG: bool = False
    SECRET_KEY: str = "clave-desarrollo-aethelit"

    DB_HOST: str
    DB_PORT: int = 3306
    DB_NAME: str
    DB_USER: str
    DB_PASSWORD: str

    model_config = SettingsConfigDict(env_file=".env")

settings = Settings()