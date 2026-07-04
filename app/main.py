"""
main.py
-------
FastAPI application entry point. Defines the HTTP API for the address
book: create, read, update, delete, and proximity search.

"""

import logging

from fastapi import Depends, FastAPI, HTTPException, Query, status
from sqlalchemy.orm import Session

from app import crud, schemas
from app.database import Base, engine, get_db
from app.logging_config import configure_logging

configure_logging()

logger = logging.getLogger(__name__)

"""Create tables on startup if they don't already exist."""
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Address Book API",
    description="A minimal CRUD API for managing addresses with geolocation-based search.",
    version="1.0.0",
)


@app.get("/", tags=["Health"])
def root():
    """Simple health-check / welcome endpoint."""
    return {"message": "Address Book API is running. Visit /docs for the API documentation."}


@app.post(
    "/addresses/",
    response_model=schemas.AddressRead,
    status_code=status.HTTP_201_CREATED,
    tags=["Addresses"],
)
def create_address(address: schemas.AddressCreate, db: Session = Depends(get_db)):
    """Create a new address.

    Coordinates are validated by the `AddressCreate` schema
    (latitude in [-90, 90], longitude in [-180, 180]).
    """
    return crud.create_address(db, address)


@app.get("/addresses/", response_model=list[schemas.AddressRead], tags=["Addresses"])
def list_addresses(
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(100, ge=1, le=500, description="Max number of records to return"),
    db: Session = Depends(get_db),
):
    """List all addresses, with basic pagination."""
    return crud.get_addresses(db, skip=skip, limit=limit)


@app.get(
    "/addresses/nearby",
    response_model=list[schemas.AddressWithDistance],
    tags=["Addresses"],
)
def search_nearby_addresses(
    latitude: float = Query(..., ge=-90, le=90, description="Latitude of the search origin"),
    longitude: float = Query(..., ge=-180, le=180, description="Longitude of the search origin"),
    radius_km: float = Query(10.0, gt=0, description="Search radius in kilometres"),
    db: Session = Depends(get_db),
):
    """Return all addresses within `radius_km` of the given coordinates,
    sorted by ascending distance.

    NOTE: This route is declared before `/addresses/{address_id}` so
    that the literal path "/addresses/nearby" is not swallowed by the
    `{address_id}` path parameter.
    """
    return crud.get_addresses_within_distance(db, latitude, longitude, radius_km)


@app.get("/addresses/{address_id}", response_model=schemas.AddressRead, tags=["Addresses"])
def get_address(address_id: int, db: Session = Depends(get_db)):
    """Fetch a single address by id."""
    db_address = crud.get_address(db, address_id)
    if db_address is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Address not found")
    return db_address


@app.put("/addresses/{address_id}", response_model=schemas.AddressRead, tags=["Addresses"])
def update_address(
    address_id: int, address_update: schemas.AddressUpdate, db: Session = Depends(get_db)
):
    """Update an existing address. Only fields provided in the request
    body are changed."""
    db_address = crud.update_address(db, address_id, address_update)
    if db_address is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Address not found")
    return db_address


@app.delete("/addresses/{address_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Addresses"])
def delete_address(address_id: int, db: Session = Depends(get_db)):
    """Delete an address by id."""
    deleted = crud.delete_address(db, address_id)
    if not deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Address not found")
    return None
