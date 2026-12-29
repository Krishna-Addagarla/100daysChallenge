"""
100 Days Challenge - Configuration Module
Loads environment variables and provides app-wide settings.
"""

import os
from pathlib import Path

from pydantic import field_validator, model_validator
from pydantic_settings import BaseSettings

BACKEND_DIR = Path(__file__).resolve().parents[2]
ON_VERCEL = bool(os.environ.get("VERCEL"))
# These are in the public repository, so anyone could forge a login with them
PLACEHOLDER_KEYS = {"dev-secret-key-not-for-production-use", "change-me"}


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

    # Who may create an account: emails separated by commas, or * for everyone.
    # Empty means everyone on your own computer, and nobody on a live site.
    ALLOWED_EMAILS: str = ""

    # CORS
    FRONTEND_URL: str = "http://localhost:3000"

    @field_validator("DATABASE_URL")
    @classmethod
    def clean_database_url(cls, url: str) -> str:
        """Accept the address exactly as Supabase shows it, and anchor SQLite to the backend folder."""
        url = url.strip()
        for start in ("postgres://", "postgresql://", "postgresql+asyncpg://"):
            if url.startswith(start):
                # Options such as ?sslmode=require are for other drivers. SSL is set in database.py
                return "postgresql+asyncpg://" + url[len(start):].split("?")[0]
        prefix = "sqlite+aiosqlite:///./"
        if url.startswith(prefix):
            return f"sqlite+aiosqlite:///{(BACKEND_DIR / url[len(prefix):]).as_posix()}"
        return url

    @field_validator("FRONTEND_URL")
    @classmethod
    def no_trailing_slash(cls, url: str) -> str:
        """Browsers send the address without a slash, and the two must be identical."""
        return url.strip().rstrip("/")

    @model_validator(mode="after")
    def check_live_settings(self) -> "Settings":
        """Refuse to start a live site that would be unsafe or would lose data."""
        if ON_VERCEL:
            self.DEBUG = False
            if self.DATABASE_URL.startswith("sqlite"):
                raise ValueError("DATABASE_URL is missing. Vercel does not keep a local database file.")
        if not self.DEBUG and (self.SECRET_KEY in PLACEHOLDER_KEYS or len(self.SECRET_KEY) < 32):
            raise ValueError("SECRET_KEY must be your own random text of at least 32 characters.")
        return self

    def may_register(self, email: str) -> bool:
        allowed = {e.strip().lower() for e in self.ALLOWED_EMAILS.split(",") if e.strip()}
        if not allowed:
            return self.DEBUG
        return "*" in allowed or email.lower() in allowed

    model_config = {
        "validate_default": True,
        "env_file": BACKEND_DIR / ".env",
        "env_file_encoding": "utf-8",
        "case_sensitive": True,
        "hide_input_in_errors": True,  # never print secrets in the logs
        "extra": "ignore",  # an older .env may still list settings that are gone
    }


settings = Settings()
