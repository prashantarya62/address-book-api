"""
crud.py
-------
Database access functions ("CRUD" = Create, Read, Update, Delete).
"""

import logging

from haversine import haversine, Unit
from sqlalchemy.orm import Session

from app import models, schemas

logger = logging.getLogger(__name__)


def get_address(db: Session, address_id: int) -> models.Address | None:
    """Fetch a single address by primary key, or None if not found."""
    return db.query(models.Address).filter(models.Address.id == address_id).first()


def get_addresses(db: Session, skip: int = 0, limit: int = 100) -> list[models.Address]:
    """Fetch a paginated list of all addresses."""
    return db.query(models.Address).offset(skip).limit(limit).all()


def create_address(db: Session, address: schemas.AddressCreate) -> models.Address:
    """Insert a new address row."""
    db_address = models.Address(**address.model_dump())
    db.add(db_address)
    db.commit()
    db.refresh(db_address)
    logger.info("Created address id=%s in %s", db_address.id, db_address.city)
    return db_address


def update_address(
    db: Session, address_id: int, address_update: schemas.AddressUpdate
) -> models.Address | None:
    """Update only the fields provided in `address_update`.

    Returns the updated address, or None if no address with the given
    id exists.
    """
    db_address = get_address(db, address_id)
    if db_address is None:
        return None

    update_data = address_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_address, field, value)

    db.commit()
    db.refresh(db_address)
    logger.info("Updated address id=%s (fields: %s)", address_id, list(update_data.keys()))
    return db_address


def delete_address(db: Session, address_id: int) -> bool:
    """Delete an address by id. Returns True if a row was deleted."""
    db_address = get_address(db, address_id)
    if db_address is None:
        return False

    db.delete(db_address)
    db.commit()
    logger.info("Deleted address id=%s", address_id)
    return True


def get_addresses_within_distance(
    db: Session, latitude: float, longitude: float, radius_km: float
) -> list[schemas.AddressWithDistance]:
    """Return all addresses within `radius_km` of the given point.
        The results are sorted by ascending distance."""
    all_addresses = db.query(models.Address).all()
    results: list[schemas.AddressWithDistance] = []
    for addr in all_addresses:
        distance = haversine((latitude, longitude), (addr.latitude, addr.longitude), unit=Unit.KILOMETERS)
        if distance <= radius_km:
            results.append(
                schemas.AddressWithDistance(
                    **schemas.AddressRead.model_validate(addr).model_dump(),
                    distance_km=round(distance, 3),
                )
            )

    results.sort(key=lambda a: a.distance_km)
    logger.info(
        "Nearby search at (%s, %s) radius=%skm returned %d result(s)",
        latitude, longitude, radius_km, len(results),
    )
    return results
