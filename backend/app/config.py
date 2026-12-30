from pydantic_settings import BaseSettings, SettingsConfigDict
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    APP_NAME: str = "VERIFAI – AI Trust Marketplace API"
    APP_ENV: str = "development"
    DEBUG: bool = True
    DEMO_MODE: bool = True

    # Database: defaults to local SQLite for zero-setup dev; set DATABASE_URL for PostgreSQL in production
    DATABASE_URL: str = f"sqlite:///{BASE_DIR / 'verifai.db'}"

    # Security (override via environment variables in production!)
    SECRET_KEY: str = "verifai-dev-secret-change-in-production-min-32-chars"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    ALGORITHM: str = "HS256"

    # CORS
    CORS_ORIGINS: str = "http://localhost:3000,http://127.0.0.1:3000"

    # File uploads
    UPLOAD_DIR: str = str(BASE_DIR / "uploads")
    MAX_UPLOAD_MB: int = 10

    # Payment sandbox
    PAYMENT_PROVIDER: str = "razorpay_sandbox"
    PAYMENT_WEBHOOK_SECRET: str = "dev-webhook-secret-change-in-prod"


settings = Settings()
Path(settings.UPLOAD_DIR).mkdir(parents=True, exist_ok=True)
