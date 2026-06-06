"""
Database connection management
Supports SQLite for local development, PostgreSQL for production
"""
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

import os

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./devmarketplace.db")

if DATABASE_URL.startswith("sqlite"):
    # SQLite: no connection pool needed
    engine = create_engine(
        DATABASE_URL,
        connect_args={"check_same_thread": False},
    )
else:
    # PostgreSQL: use connection pool
    engine = create_engine(
        DATABASE_URL,
        pool_pre_ping=True,
        pool_size=5,
        max_overflow=10,
    )

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    """Dependency for getting database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """Create all tables"""
    from app.models.models import (
        User, Session, Category, Tag, AssetTag,
        Asset, AssetVersion, Order, Review, Favorite,
        SandboxRun, Notification
    )
    Base.metadata.create_all(bind=engine)
