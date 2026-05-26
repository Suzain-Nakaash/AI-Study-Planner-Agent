"""
Application Settings — Environment Variable Configuration

This module uses pydantic-settings to load and validate all environment
variables at startup. If a required variable is missing, the app will
fail fast with a clear error message.

Usage:
    from app.config.settings import get_settings
    
    settings = get_settings()
    print(settings.OPENAI_API_KEY)
"""

from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Application settings loaded from environment variables and .env file.
    
    Each field maps directly to an environment variable. Pydantic validates
    types automatically — for example, DEBUG will be converted to a bool.
    """

    # ---- OpenAI Configuration ----
    OPENAI_API_KEY: str = "sk-placeholder-key"
    MODEL_NAME: str = "gpt-4o-mini"

    # ---- Database Configuration ----
    DATABASE_URL: str = "sqlite:///./study_planner.db"

    # ---- JWT Authentication ----
    SECRET_KEY: str = "change-this-in-production"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440  # 24 hours

    # ---- Application Settings ----
    DEBUG: bool = True
    APP_NAME: str = "AI Study Planner Agent"
    APP_VERSION: str = "1.0.0"

    # Tell pydantic-settings to read from a .env file in the working directory
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",  # Ignore extra env vars not defined here
    )


@lru_cache()
def get_settings() -> Settings:
    """
    Cached settings loader.
    
    Using @lru_cache ensures the .env file is only read once,
    and the same Settings instance is reused across the entire app.
    This is a common pattern in FastAPI applications.
    
    Returns:
        Settings: The validated application settings.
    """
    return Settings()
