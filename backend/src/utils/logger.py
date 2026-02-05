"""Structured logging utilities."""
import logging
import sys
from typing import Any, Dict

from ..config import settings


def setup_logger(name: str = "todo_ai_chat") -> logging.Logger:
    """Setup structured logger with JSON formatting."""
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, settings.LOG_LEVEL))

    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)

    return logger


def log_chat_request(user_id: str, conversation_id: str, message_preview: str):
    """Log chat request with context."""
    logger = setup_logger()
    logger.info(
        f"Chat request | user_id={user_id} | conv_id={conversation_id} | "
        f"message='{message_preview[:50]}...'"
    )


def log_tool_call(user_id: str, tool_name: str, success: bool, duration_ms: float):
    """Log MCP tool call execution."""
    logger = setup_logger()
    status = "SUCCESS" if success else "FAILURE"
    logger.info(
        f"Tool call: {tool_name} | user_id={user_id} | status={status} | "
        f"duration={duration_ms:.2f}ms"
    )


def log_agent_error(user_id: str, error: str, context: Dict[str, Any]):
    """Log agent execution error with context."""
    logger = setup_logger()
    logger.error(
        f"Agent error | user_id={user_id} | error={error} | context={context}"
    )
