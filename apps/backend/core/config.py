from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional

class Settings(BaseSettings):
    APP_NAME: str = "DigitalSecretary"
    APP_URL: str = "http://localhost:8000"
    FRONTEND_URL: str = "http://localhost:5173"
    
    SECRET_KEY: str
    JWT_SECRET_KEY: str
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 15
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    DATABASE_URL: str
    
    SMTP_HOST: Optional[str] = None
    SMTP_PORT: int = 587
    SMTP_USERNAME: Optional[str] = None
    SMTP_PASSWORD: Optional[str] = None
    SMTP_USE_TLS: bool = True
    EMAIL_FROM: str = "noreply@digitalsecretary.com"
    EMAIL_FROM_NAME: str = "Digital Secretary"

    OPENAI_API_KEY: Optional[str] = None
    LOG_LEVEL: str = "INFO"
    
    model_config = SettingsConfigDict(env_file="../../.env.development", env_file_encoding="utf-8", extra="ignore")

settings = Settings()
