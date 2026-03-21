"""Database utilities and dependency injection for Flask routes."""

import logging
from functools import wraps
from typing import Callable

from flask import g
from sqlalchemy import inspect
from sqlalchemy.orm import Session

from config.database import get_db_session, test_connection, get_engine
from .models import create_all_tables, Base

logger = logging.getLogger(__name__)


def get_db() -> Session:
    """
    Get database session for Flask request context.

    This function provides a database session that is tied to the Flask
    request context. The session is automatically closed after the request.

    Usage in Flask routes:
        @app.route('/rooms')
        def get_rooms():
            db = get_db()
            # Use db for queries
            return jsonify(results)

    Returns:
        Session: SQLAlchemy database session
    """
    if "db_session" not in g:
        g.db_session = get_db_session().__enter__()
    return g.db_session


def close_db(error=None) -> None:
    """Close database session at the end of request."""
    db_session = g.pop("db_session", None)
    if db_session is not None:
        try:
            if error is None:
                db_session.commit()
            else:
                db_session.rollback()
        except Exception as e:
            logger.error(f"Error closing database session: {e}")
            db_session.rollback()
        finally:
            db_session.close()


def with_db_session(f: Callable) -> Callable:
    """
    Decorator that provides a database session to the decorated function.

    The session is automatically managed (commit/rollback/close).

    Usage:
        @app.route('/rooms')
        @with_db_session
        def get_rooms(db: Session):
            rooms = db.query(Room).all()
            return jsonify([room.to_dict() for room in rooms])

    Args:
        f: The function to decorate

    Returns:
        The decorated function with db parameter injected
    """

    @wraps(f)
    def decorated_function(*args, **kwargs):
        with get_db_session() as db:
            return f(db=db, *args, **kwargs)

    return decorated_function


def is_database_initialized(engine=None) -> bool:
    """
    Check if database has been properly initialized with required tables.

    This function uses SQLAlchemy's metadata inspection to determine if the
    database schema has been created. It checks whether any tables defined
    in the application's models exist in the database.

    Args:
        engine: SQLAlchemy engine instance (optional, will get default if not provided)

    Returns:
        bool: True if database appears to be initialized, False otherwise

    Note:
        In future versions, this can be enhanced to check for an Alembic
        version table for more robust migration tracking.
    """
    if engine is None:
        engine = get_engine()

    try:
        inspector = inspect(engine)
        existing_tables = inspector.get_table_names()

        # Get expected tables from SQLAlchemy metadata
        # Base.metadata contains all registered model tables
        expected_tables = list(Base.metadata.tables.keys())

        # If no models are defined yet, consider it initialized
        # (prevents unnecessary table creation attempts)
        if not expected_tables:
            logger.info("No models defined yet - skipping table creation")
            return True

        # Check if all expected tables exist
        missing_tables = [t for t in expected_tables if t not in existing_tables]

        if missing_tables:
            logger.info(
                f"Database not fully initialized. Missing tables: {missing_tables}"
            )
            return False

        logger.info(f"Database initialized with {len(existing_tables)} tables")
        return True

    except Exception as e:
        logger.warning(f"Could not determine database state: {e}")
        # Assume not initialized if we can't determine state
        return False


def ensure_database_ready(app=None) -> None:
    """
    Ensure database is ready for use, only initializing if necessary.

    This function provides smart database initialization that:
    - Tests database connectivity
    - Checks if database schema already exists
    - Only creates tables if they don't exist
    - Registers Flask teardown handlers

    This is production-safe and avoids redundant operations on every startup.

    Args:
        app: Flask application instance (optional)

    Raises:
        Exception: If database connection or initialization fails

    Example:
        >>> app = Flask(__name__)
        >>> ensure_database_ready(app)
        Database already initialized - skipping table creation
    """
    try:
        # Test database connection first
        if not test_connection():
            raise Exception("Failed to connect to database")

        logger.info("Database connection established successfully")

        # Get engine for state checking and potential initialization
        engine = get_engine()

        # Check if database is already initialized
        if is_database_initialized(engine):
            logger.info("Database already initialized - skipping table creation")
        else:
            # Database needs initialization
            logger.info("Database not initialized - creating tables")
            create_all_tables(engine)
            logger.info("Database tables created successfully")

        # Register Flask teardown handler if app provided
        if app:
            app.teardown_appcontext(close_db)
            logger.info("Database teardown handler registered")

    except Exception as e:
        logger.error(f"Database initialization failed: {e}")
        raise


def check_db_health() -> dict:
    """
    Check database health and return status information.

    Returns:
        dict: Database health status
    """
    try:
        connection_ok = test_connection()

        if connection_ok:
            return {
                "status": "healthy",
                "message": "Database connection successful",
                "connected": True,
            }
        else:
            return {
                "status": "unhealthy",
                "message": "Database connection failed",
                "connected": False,
            }

    except Exception as e:
        return {
            "status": "error",
            "message": f"Database health check failed: {str(e)}",
            "connected": False,
        }
