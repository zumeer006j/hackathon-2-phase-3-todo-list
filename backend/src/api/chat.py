"""Chat API endpoint."""
from typing import Optional, List, Dict, Any
from uuid import UUID
from time import time
from pydantic import BaseModel, Field
from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlmodel.ext.asyncio.session import AsyncSession
from slowapi import Limiter
from slowapi.util import get_remote_address

from .dependencies import get_db, get_current_user
from ..services.conversation_service import conversation_service
from ..services.chat_service import create_chat_service
from ..config import settings
from ..utils.logger import setup_logger, log_chat_request

# Logger
logger = setup_logger()


# Rate limiter
limiter = Limiter(key_func=get_remote_address)

# Router
router = APIRouter(prefix="/api/v1", tags=["chat"])


# Request/Response models
class ChatRequest(BaseModel):
    """Chat request schema."""
    message: str = Field(..., min_length=1, max_length=5000)
    conversation_id: Optional[UUID] = None

    class Config:
        json_schema_extra = {
            "example": {
                "message": "Add a task to buy groceries",
                "conversation_id": None
            }
        }


class ToolCall(BaseModel):
    """Tool call result schema."""
    tool: str
    parameters: Dict[str, Any]
    result: Dict[str, Any]


class ChatResponse(BaseModel):
    """Chat response schema."""
    conversation_id: UUID
    response: str
    tool_calls: Optional[List[ToolCall]] = None
    created_at: str

    class Config:
        json_schema_extra = {
            "example": {
                "conversation_id": "550e8400-e29b-41d4-a716-446655440000",
                "response": "I've added 'buy groceries' to your todo list.",
                "tool_calls": [
                    {
                        "tool": "add_task",
                        "parameters": {"title": "buy groceries"},
                        "result": {"success": True, "task_id": "..."}
                    }
                ],
                "created_at": "2026-02-05T19:45:00Z"
            }
        }


@router.post("/chat", response_model=ChatResponse)
@limiter.limit(f"{settings.RATE_LIMIT_PER_MINUTE}/minute")
async def chat_endpoint(
    request: ChatRequest,
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Send chat message and receive AI assistant response.

    - **message**: User's message in natural language (1-5000 chars)
    - **conversation_id**: Optional UUID to continue existing conversation

    Returns AI response with conversation_id and optional tool_calls.
    """
    start_time = time()

    try:
        # Log request
        log_chat_request(
            user_id,
            str(request.conversation_id) if request.conversation_id else "new",
            request.message
        )

        # Get or create conversation
        conversation = await conversation_service.get_or_create_conversation(
            db, request.conversation_id, user_id
        )

        # Load conversation history (last 50 messages)
        history = await conversation_service.load_conversation_history(
            db, conversation.id
        )

        # Store user message
        await conversation_service.store_message(
            db, conversation.id, user_id, "user", request.message
        )

        # NOTE: In production, inject actual task_service here
        # For now, this is a placeholder showing the structure
        # You'll need to implement task_service based on Phase II
        class MockTaskService:
            """Mock task service for demonstration."""
            async def create_task(self, user_id, title, description=None):
                from uuid import uuid4
                from datetime import datetime
                class MockTask:
                    def __init__(self):
                        self.id = uuid4()
                        self.title = title
                        self.description = description
                        self.completed = False
                        self.created_at = datetime.utcnow()
                return MockTask()

            async def get_tasks(self, user_id, completed=None):
                return []

            async def update_task(self, user_id, task_id, updates):
                return None

            async def complete_task(self, user_id, task_id):
                return None

            async def delete_task(self, user_id, task_id):
                return False

        task_service = MockTaskService()

        # Run AI agent
        chat_service = create_chat_service(task_service)
        assistant_response, tool_calls = await chat_service.run_agent(
            user_id, request.message, history
        )

        # Store assistant response
        assistant_msg = await conversation_service.store_message(
            db,
            conversation.id,
            user_id,
            "assistant",
            assistant_response,
            tool_calls={"tool_calls": tool_calls} if tool_calls else None
        )

        # Log completion time
        duration_ms = (time() - start_time) * 1000
        logger.info(
            f"Chat completed | user_id={user_id} | conv_id={conversation.id} | "
            f"duration={duration_ms:.2f}ms | tools={len(tool_calls) if tool_calls else 0}"
        )

        # Format response
        return ChatResponse(
            conversation_id=conversation.id,
            response=assistant_response,
            tool_calls=[ToolCall(**tc) for tc in tool_calls] if tool_calls else None,
            created_at=assistant_msg.created_at.isoformat()
        )

    except ValueError as e:
        # Conversation not found or doesn't belong to user
        logger.warning(f"Conversation not found | user_id={user_id} | error={str(e)}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except Exception as e:
        # Internal server error
        logger.error(f"Chat endpoint error | user_id={user_id} | error={str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected error occurred. Please try again."
        )
