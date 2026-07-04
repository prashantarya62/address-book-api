"""
schemas.py
----------
Pydantic models used for request validation and response serialisation.
"""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator


class AddressBase(BaseModel):
    """Fields shared by create/update/read operations."""

    street: str = Field(..., min_length=1, max_length=200, description="Street name and number")
    city: str = Field(..., min_length=1, max_length=100)
    state: str | None = Field(default=None, max_length=100)
    postal_code: str = Field(..., min_length=1, max_length=20)
    country: str = Field(..., min_length=1, max_length=100)

    latitude: float = Field(..., ge=-90, le=90, description="Latitude in decimal degrees (-90 to 90)")
    longitude: float = Field(..., ge=-180, le=180, description="Longitude in decimal degrees (-180 to 180)")

    @field_validator("street", "city", "postal_code", "country")
    @classmethod
    def not_blank(cls, value: str) -> str:
        """Reject strings that are empty once whitespace is stripped."""
        if not value or not value.strip():
            raise ValueError("must not be blank")
        return value.strip()


class AddressCreate(AddressBase):
    """Schema used when creating a new address (POST)."""

    pass


class AddressUpdate(BaseModel):
    """Schema used for partial updates (PATCH-style semantics via PUT).

    All fields are optional here so clients can update just the fields
    they need; validation on individual fields still applies when they
    are provided.
    """

    street: str | None = Field(default=None, min_length=1, max_length=200)
    city: str | None = Field(default=None, min_length=1, max_length=100)
    state: str | None = Field(default=None, max_length=100)
    postal_code: str | None = Field(default=None, min_length=1, max_length=20)
    country: str | None = Field(default=None, min_length=1, max_length=100)
    latitude: float | None = Field(default=None, ge=-90, le=90)
    longitude: float | None = Field(default=None, ge=-180, le=180)


class AddressRead(AddressBase):
    """Schema returned to clients, includes DB-generated fields."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
    updated_at: datetime


class AddressWithDistance(AddressRead):
    """Used for nearby-search results, adds the computed distance."""

    distance_km: float = Field(..., description="Distance from the query point, in kilometres")
