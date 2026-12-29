"""
100 Days Challenge - Configuration Module
Loads environment variables and provides app-wide settings.
"""

from pathlib import Path

from pydantic import field_validator
from pydantic_settings import BaseSettings

BACKEND_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # App
    APP_NAME: str = "100 Days Challenge"
    APP_VERSION: str = "0.1.0"
    DEBUG: bool = True

    # Database
    DATABASE_URL: str = "sqlite+aiosqlite:///./ai_mentor_os.db"

    # JWT Authentication
    SECRET_KEY: str = "dev-secret-key-not-for-production-use"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # CORS
    FRONTEND_URL: str = "http://localhost:3000"

    @field_validator("DATABASE_URL")
    @classmethod
    def anchor_sqlite_path(cls, url: str) -> str:
        """Always use the database in the backend folder, wherever the server is started from."""
        prefix = "sqlite+aiosqlite:///./"
        if url.startswith(prefix):
            return f"sqlite+aiosqlite:///{(BACKEND_DIR / url[len(prefix):]).as_posix()}"
        return url

    model_config = {
        "validate_default": True,
        "env_file": BACKEND_DIR / ".env",
        "env_file_encoding": "utf-8",
        "case_sensitive": True,
        "extra": "ignore",  # an older .env may still list settings that are gone
    }


settings = Settings()
