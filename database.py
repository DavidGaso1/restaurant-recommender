import os
import logging
from typing import Generator

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session, DeclarativeBase

# Load environment variables
load_dotenv()

# Configure Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# --- Database Configuration ---

# Construct the Database URL securely. 
# It is better to fail if variables are missing than to use a broken default.
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+psycopg2://REC:password@127.0.0.1/restaurant_recommendation"
)

# Handle SQLite specific logic (if you switch databases for testing)
connect_args = {}
if "sqlite" in DATABASE_URL:
    connect_args = {"check_same_thread": False}

# Create SQLAlchemy engine
engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    pool_size=5,
    max_overflow=10,
    echo=os.getenv("SQL_ECHO", "false").lower() == "true",
    connect_args=connect_args
)

# Create session factory
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

# --- ORM Base Class (SQLAlchemy 2.0 Style) ---
class Base(DeclarativeBase):
    pass

# --- Dependency Injection ---

def get_db() -> Generator[Session, None, None]:
    """
    Dependency injection for database sessions in FastAPI.
    Yields a database session and closes it after the request is done.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# --- Utility Functions ---

def init_db():
    """Initialize database - create all tables."""
    try:
        Base.metadata.create_all(bind=engine)
        logger.info("✓ Database tables created successfully")
    except Exception as e:
        logger.error(f"✗ Failed to create database tables: {e}")
        raise

def drop_all_tables():
    """Drop all tables - WARNING: This is destructive!"""
    try:
        Base.metadata.drop_all(bind=engine)
        logger.warning("✓ All database tables dropped")
    except Exception as e:
        logger.error(f"✗ Failed to drop tables: {e}")
        raise