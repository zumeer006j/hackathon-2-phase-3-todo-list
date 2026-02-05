"""Message model for conversation turns."""
from sqlmodel import Field, SQLModel, Relationship, Column
from sqlalchemy.dialects.postgresql import JSONB
from datetime import datetime
from uuid import UUID, uuid4
from typing import Optional, Literal, TYPE_CHECKING
from pydantic import validator

if TYPE_CHECKING:
    from .conversation import Conversation


class Message(SQLModel, table=True):
    """Represents a single turn in a conversation."""

    __tablename__ = "messages"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    conversation_id: UUID = Field(foreign_key="conversations.id", index=True, nullable=False)
    user_id: str = Field(index=True, max_length=255, nullable=False)
    role: Literal["user", "assistant"] = Field(nullable=False)
    content: str = Field(nullable=False)
    tool_calls: Optional[dict] = Field(default=None, sa_column=Column(JSONB))
    created_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)

    # Relationship
    conversation: Optional["Conversation"] = Relationship(back_populates="messages")

    @validator("content")
    def content_not_empty(cls, v):
        """Validate content is not empty."""
        if not v or not v.strip():
            raise ValueError("Message content cannot be empty")
        return v

    @validator("tool_calls")
    def tool_calls_only_for_assistant(cls, v, values):
        """Validate tool_calls only for assistant messages."""
        if v is not None and values.get("role") == "user":
            raise ValueError("User messages cannot have tool_calls")
        return v

    class Config:
        json_schema_extra = {
            "example": {
                "id": "660e8400-e29b-41d4-a716-446655440001",
                "conversation_id": "550e8400-e29b-41d4-a716-446655440000",
                "user_id": "user_123",
                "role": "user",
                "content": "Add a task to buy groceries",
                "tool_calls": None,
                "created_at": "2026-02-05T19:45:00Z"
            }
        }
