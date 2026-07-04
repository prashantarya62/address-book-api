"""
config.py
---------
Centralised application configuration.

"""

import os


class Settings:
    """Simple settings container.
    SQLite database file. Overridable via env var for testing."""
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./address_book.db")

    # Logging
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")


settings = Settings()
