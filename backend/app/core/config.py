from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    APP_NAME: str = "InvestIQ"
    APP_VERSION: str = "0.1.0"
    APP_ENV: str = "development"
    DEBUG: bool = True

    DATABASE_HOST: str = "localhost"
    DATABASE_PORT: int = 5432
    DATABASE_NAME: str = "investiq"
    DATABASE_USER: str = "investiq_app"
    DATABASE_PASSWORD: str

        # Market Data Configuration
    INDIA_MARKET_DATA_PROVIDER: str = "MOCK"
    US_MARKET_DATA_PROVIDER: str = "MOCK"
    MARKET_DATA_TIMEOUT: int = 30

    # Stock discovery providers
    INDIA_STOCK_DISCOVERY_PROVIDER: str = "MOCK"
    US_STOCK_DISCOVERY_PROVIDER: str = "MOCK"

    # Vector Database Configuration
    QDRANT_STORAGE_PATH: str = "storage/qdrant"
    QDRANT_COLLECTION_NAME: str = "investiq_documents"
    QDRANT_VECTOR_SIZE: int = 384

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()