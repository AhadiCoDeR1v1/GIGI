"""
Database session management and engine initialization for GIGI.
Provides connection pooling and session context managers.
"""

from typing import Generator
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from gigi.config import DATABASE_URL
from gigi.db.models import Base

# SQLite engine with check_same_thread=False for multi-threaded FastAPI / CLI access
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {},
    echo=False
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def init_db() -> None:
    """Initializes the database by creating all missing tables."""
    Base.metadata.create_all(bind=engine)

def get_db() -> Generator[Session, None, None]:
    """FastAPI dependency / generator yielding a database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
