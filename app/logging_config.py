"""
logging_config.py
------------------

Using Python's standard `logging` module (rather than print statements)
gives us log levels, timestamps, and the ability to redirect output to
files/log aggregators later without touching business logic.
"""

import logging
import sys

from app.config import settings


def configure_logging() -> None:
    """Configure the root logger for the application.

    Called once on application startup (see app/main.py).
    """
    logging.basicConfig(
        level=getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO),
        format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        handlers=[logging.StreamHandler(sys.stdout)],
    )