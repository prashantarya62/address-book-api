"""
models.py
---------
SQLAlchemy ORM model(s).

Only one table is required for this assignment: `addresses`.
"""

from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, Float, Integer, String

from app.database import Base


class Address(Base):
    """Represents a single postal address with geographic coordinates."""

    __tablename__ = "addresses"

    id = Column(Integer, primary_key=True, index=True)

    street = Column(String, nullable=False)
    city = Column(String, nullable=False, index=True)
    state = Column(String, nullable=True)
    postal_code = Column(String, nullable=False, index=True)
    country = Column(String, nullable=False)

    """Geographic coordinates - required for the "nearby search" feature."""
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)

    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )
