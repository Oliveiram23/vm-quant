from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    # App
    APP_NAME: str = "VM Quant GEX Dashboard"
    DEBUG: bool = True
    ENVIRONMENT: str = "development"

    # Database
    DATABASE_URL: str = "postgresql+asyncpg://quant:quantpass@db:5432/vmquant"

    # Redis
    REDIS_URL: str = "redis://redis:6379/0"

    # Tastytrade
    TASTY_CLIENT_SECRET: str
    TASTY_REFRESH_TOKEN: str
    TASTY_BASE_URL: str = "https://api.cert.tastyworks.com"  # Sandbox

    # Security
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ALGORITHM: str = "HS256"

    # Cache
    CACHE_TTL_SECONDS: int = 300

    # GEX
    MAX_DTE: int = 45
    MIN_OI: int = 50

    class Config:
        env_file = ".env"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
