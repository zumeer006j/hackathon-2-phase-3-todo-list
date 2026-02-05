"""Conversation service for managing chat sessions and messages."""
from typing import Optional, List
from uuid import UUID
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from ..models.conversation import Conversation
from ..models.message import Message


class ConversationService:
    """Service for conversation and message operations."""

    async def create_conversation(self, db: AsyncSession, user_id: str) -> Conversation:
        """Create a new conversation."""
        conversation = Conversation(user_id=user_id)
        db.add(conversation)
        await db.commit()
        await db.refresh(conversation)
        return conversation

    async def get_conversation(
        self, db: AsyncSession, conversation_id: UUID, user_id: str
    ) -> Optional[Conversation]:
        """Get conversation by ID with user validation."""
        statement = select(Conversation).where(
            Conversation.id == conversation_id,
            Conversation.user_id == user_id
        )
        result = await db.execute(statement)
        return result.scalar_one_or_none()

    async def get_or_create_conversation(
        self, db: AsyncSession, conversation_id: Optional[UUID], user_id: str
    ) -> Conversation:
        """Get existing conversation or create new one."""
        if conversation_id:
            conversation = await self.get_conversation(db, conversation_id, user_id)
            if not conversation:
                raise ValueError("Conversation not found or does not belong to user")
            return conversation
        else:
            return await self.create_conversation(db, user_id)

    async def load_conversation_history(
        self, db: AsyncSession, conversation_id: UUID, limit: int = 50
    ) -> List[Message]:
        """Load last N messages from conversation in chronological order."""
        statement = (
            select(Message)
            .where(Message.conversation_id == conversation_id)
            .order_by(Message.created_at.desc())
            .limit(limit)
        )
        result = await db.execute(statement)
        messages = result.scalars().all()
        # Reverse to get chronological order (oldest first)
        return list(reversed(messages))

    async def store_message(
        self,
        db: AsyncSession,
        conversation_id: UUID,
        user_id: str,
        role: str,
        content: str,
        tool_calls: Optional[dict] = None
    ) -> Message:
        """Store a new message in the conversation."""
        message = Message(
            conversation_id=conversation_id,
            user_id=user_id,
            role=role,
            content=content,
            tool_calls=tool_calls
        )
        db.add(message)

        # Update conversation updated_at timestamp
        statement = select(Conversation).where(Conversation.id == conversation_id)
        result = await db.execute(statement)
        conversation = result.scalar_one()
        conversation.touch()

        await db.commit()
        await db.refresh(message)
        return message

    async def format_history_for_agent(self, messages: List[Message]) -> str:
        """Format conversation history for agent prompt."""
        formatted = []
        for msg in messages:
            if msg.role == "user":
                formatted.append(f"User: {msg.content}")
            else:
                formatted.append(f"Assistant: {msg.content}")
        return "\n".join(formatted)


# Singleton instance
conversation_service = ConversationService()
