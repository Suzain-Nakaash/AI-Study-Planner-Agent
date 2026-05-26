"""
Database Connection — SQLAlchemy Engine and Session Management

This module sets up the SQLAlchemy engine, session factory, and base class
for all ORM models. It also provides a dependency function for FastAPI.

Key Concepts:
    - Engine: The core interface to the database (handles connection pooling)
    - SessionLocal: A factory that creates new database sessions
    - Base: The declarative base class all ORM models inherit from
    - get_db(): A FastAPI dependency that provides a session per request

Usage in FastAPI routes:
    @router.get("/items")
    async def get_items(db: Session = Depends(get_db)):
        return db.query(Item).all()
"""

from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker, declarative_base, Session
from typing import Generator

from app.config.settings import get_settings


# ============================================================
# 1. Load database URL from settings
# ============================================================
settings = get_settings()

# SQLite-specific: check_same_thread=False is required for FastAPI
# because FastAPI runs in multiple threads but SQLite only allows
# one thread per connection by default.
connect_args = {}
if settings.DATABASE_URL.startswith("sqlite"):
    connect_args["check_same_thread"] = False

# ============================================================
# 2. Create the SQLAlchemy engine
# ============================================================
engine = create_engine(
    settings.DATABASE_URL,
    connect_args=connect_args,
    echo=settings.DEBUG,  # Log SQL queries when DEBUG=true
    pool_pre_ping=True,   # Check connections are alive before using them
)


# ============================================================
# 3. Enable WAL mode for SQLite (better concurrent read performance)
# ============================================================
@event.listens_for(engine, "connect")
def set_sqlite_pragma(dbapi_connection, connection_record):
    """Enable Write-Ahead Logging for better SQLite performance."""
    if settings.DATABASE_URL.startswith("sqlite"):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA journal_mode=WAL")
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()


# ============================================================
# 4. Create session factory
# ============================================================
SessionLocal = sessionmaker(
    autocommit=False,  # Require explicit commits
    autoflush=False,   # Don't auto-flush to DB (we control when)
    bind=engine,
)

# ============================================================
# 5. Create declarative base for ORM models
# ============================================================
Base = declarative_base()


# ============================================================
# 6. FastAPI dependency — yields a session per request
# ============================================================
def get_db() -> Generator[Session, None, None]:
    """
    FastAPI dependency that provides a database session.
    
    This is a generator function that:
    1. Creates a new session for each request
    2. Yields it to the route handler
    3. Closes it after the request completes (even on errors)
    
    Usage:
        @app.get("/items")
        def get_items(db: Session = Depends(get_db)):
            ...
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
