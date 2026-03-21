"""SQLAlchemy models package.

This package contains all database models for the code editor application.
Import the Base class here to register all models with SQLAlchemy.
"""

from .base import Base, TimestampMixin, SoftDeleteMixin, BaseModel
from .room import Room
from .participant import Participant, ParticipantRole

__all__ = [
    "Base",
    "TimestampMixin",
    "SoftDeleteMixin",
    "BaseModel",
    "Room",
    "Participant",
    "ParticipantRole",
]


def get_model_registry():
    """Get all registered SQLAlchemy models."""
    return Base.registry._class_registry


def create_all_tables(engine):
    """Create all tables defined by the models."""
    Base.metadata.create_all(bind=engine)


def drop_all_tables(engine):
    """Drop all tables defined by the models."""
    Base.metadata.drop_all(bind=engine)
