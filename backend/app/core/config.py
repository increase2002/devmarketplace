"""
Application configuration
"""
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings"""

    # App
    app_name: str = "DevMarketplace API"
    app_version: str = "0.1.0"
    app_env: str = "development"  # development / production

    # Database
    database_url: str = "postgresql://postgres:postgres@localhost:5432/devmarketplace"

    # Redis
    redis_url: str = "redis://localhost:6379/0"

    # JWT
    jwt_secret: str = "change-me-in-production"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 15
    refresh_token_expire_days: int = 7

    # MinIO (S3-compatible object storage)
    minio_endpoint: str = "localhost:9000"
    minio_access_key: str = "minioadmin"
    minio_secret_key: str = "minioadmin"
    minio_bucket: str = "devmarketplace"
    minio_public_url: str = "http://localhost:9000/devmarketplace"

    # Sandbox
    sandbox_timeout_seconds: int = 300
    sandbox_memory_limit_mb: int = 512
    sandbox_cpu_limit: float = 0.5

    # CORS
    cors_origins: list[str] = ["http://localhost:5173", "http://localhost:3000"]

    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()