"""Database configuration and engine setup for SQLAlchemy."""

import os
import logging
from contextlib import contextmanager
from typing import Generator

from sqlalchemy import create_engine, Engine, text
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import QueuePool
from dotenv import load_dotenv

load_dotenv()

# Configure logging for SQLAlchemy
logging.getLogger("sqlalchemy.engine").setLevel(logging.INFO)


class DatabaseConfig:
    """Database configuration class."""

    def __init__(self) -> None:
        self.database_url = self._get_database_url()
        self.echo = self._get_echo_setting()

    def _get_database_url(self) -> str:
        """Get database URL from environment or use default."""
        return os.getenv(
            "DATABASE_URL",
            "postgresql://postgres:postgres@localhost:5432/app_development",
        )

    def _get_echo_setting(self) -> bool:
        """Get SQLAlchemy echo setting for debugging."""
        return os.getenv("SQLALCHEMY_ECHO", "false").lower() == "true"


db_config = DatabaseConfig()

engine: Engine = create_engine(
    db_config.database_url,
    echo=db_config.echo,
    poolclass=QueuePool,
    pool_size=10,
    max_overflow=20,
    pool_pre_ping=True,
    pool_recycle=3600,
    connect_args={"connect_timeout": 10, "application_name": "code_editor_api"},
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_session() -> Session:
    """Create a new database session."""
    return SessionLocal()


@contextmanager
def get_db_session() -> Generator[Session, None, None]:
    """
    Context manager for database sessions.

    Provides automatic session lifecycle management:
    - Creates a session
    - Commits on success
    - Rolls back on exception
    - Always closes the session

    Usage:
        with get_db_session() as session:
            # Your database operations here
            room = Room(name="Test Room")
            session.add(room)
            # Automatically commits here
    """
    session = SessionLocal()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def test_connection() -> bool:
    """
    Test database connection.

    Returns:
        bool: True if connection successful, False otherwise
    """
    try:
        with get_db_session() as session:
            session.execute(text("SELECT 1"))
        return True
    except Exception as e:
        logging.error(f"Database connection failed: {e}")
        return False


def get_engine() -> Engine:
    """Get the SQLAlchemy engine instance."""
    return engine


def get_session_factory() -> sessionmaker:
    """Get the session factory for custom session management."""
    return SessionLocal
