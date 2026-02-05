"""Health check endpoints."""
from fastapi import APIRouter, Depends
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlmodel import select

from .dependencies import get_db
from ..models.conversation import Conversation

router = APIRouter(prefix="/api/v1", tags=["health"])


@router.get("/health")
async def health_check():
    """Basic health check."""
    return {
        "status": "healthy",
        "service": "todo-ai-chat",
        "version": "1.0.0"
    }


@router.get("/health/db")
async def health_check_db(db: AsyncSession = Depends(get_db)):
    """Health check with database connectivity test."""
    try:
        # Simple query to verify DB connection
        await db.execute(select(Conversation).limit(1))
        return {
            "status": "healthy",
            "database": "connected",
            "service": "todo-ai-chat"
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "database": "disconnected",
            "error": str(e)
        }
