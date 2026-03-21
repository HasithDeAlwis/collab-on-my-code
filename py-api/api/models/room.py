"""Room model for managing coding session rooms."""

from sqlalchemy import String, Text
from sqlalchemy.orm import Mapped, mapped_column

from .base import BaseModel


class Room(BaseModel):
    """Room model representing a coding session.

    Attributes:
        id: 6-digit room code (primary key)
        question: Markdown content for the coding problem
        created_at: Timestamp when participant joined (inherited from BaseModel)
    """

    __tablename__ = "rooms"

    id: Mapped[str] = mapped_column(String(6), primary_key=True)
    question: Mapped[str] = mapped_column(Text, nullable=False)
