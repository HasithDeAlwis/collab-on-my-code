"""Participant model for managing room participants (teachers and students)."""

from datetime import datetime
from typing import Optional
from sqlalchemy import String, Text, DateTime, Boolean, Enum, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column
import enum
import uuid

from .base import BaseModel


class ParticipantRole(enum.Enum):
    """Enum for participant roles."""

    TEACHER = "teacher"
    STUDENT = "student"


class Participant(BaseModel):
    """Participant model representing a teacher or student in a room.

    Attributes:
        id: UUID primary key
        room_id: Foreign key to rooms table
        name: Display name of the participant
        role: Either 'teacher' or 'student'
        code: Current Python code
        last_output: Output from last code execution
        last_run_at: Timestamp of last code execution
        is_active: Whether the participant is currently active (for reconnection handling)
        created_at: Timestamp when participant joined (inherited from BaseModel)
    """

    __tablename__ = "participants"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    room_id: Mapped[str] = mapped_column(
        String(6), ForeignKey("rooms.id"), nullable=False
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[ParticipantRole] = mapped_column(Enum(ParticipantRole), nullable=False)
    code: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    last_output: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    last_run_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
