"""
database.py
------------
SQLAlchemy engine, session factory, and declarative base.
 
it only wires up the connection to SQLite and exposes a `get_db` dependency for FastAPI
routes to use.
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

from app.config import settings

engine = create_engine(
    settings.DATABASE_URL,
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    """
    Ensures the session is always closed, even if an exception occurs
    while handling the request.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
