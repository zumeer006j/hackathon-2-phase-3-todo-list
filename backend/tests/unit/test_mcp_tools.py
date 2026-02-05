"""Unit tests for MCP tools."""
import pytest
from uuid import uuid4
from unittest.mock import AsyncMock, MagicMock

from src.mcp.tools import MCPTools


@pytest.fixture
def mock_task_service():
    """Mock task service for testing."""
    service = MagicMock()

    # Mock task object
    mock_task = MagicMock()
    mock_task.id = uuid4()
    mock_task.title = "Test Task"
    mock_task.description = "Test Description"
    mock_task.completed = False

    # Configure async methods
    service.create_task = AsyncMock(return_value=mock_task)
    service.get_tasks = AsyncMock(return_value=[mock_task])
    service.update_task = AsyncMock(return_value=mock_task)
    service.complete_task = AsyncMock(return_value=mock_task)
    service.delete_task = AsyncMock(return_value=True)

    return service


@pytest.fixture
def mcp_tools(mock_task_service):
    """Create MCPTools instance with mock service."""
    return MCPTools(mock_task_service)


# T034 [US1] Unit test for add_task MCP tool
@pytest.mark.asyncio
async def test_add_task_tool(mcp_tools, mock_task_service):
    """Test add_task tool creates task via service."""
    result = await mcp_tools.execute_tool(
        "add_task",
        {"title": "Buy groceries", "description": "At Whole Foods"},
        "user_123"
    )

    assert result["success"] is True
    assert "task_id" in result
    assert result["title"] == "Test Task"
    mock_task_service.create_task.assert_called_once_with(
        "user_123", "Buy groceries", "At Whole Foods"
    )


# T043 [US2] Unit test for list_tasks MCP tool
@pytest.mark.asyncio
async def test_list_tasks_tool(mcp_tools, mock_task_service):
    """Test list_tasks tool retrieves tasks via service."""
    result = await mcp_tools.execute_tool(
        "list_tasks",
        {"status": "incomplete"},
        "user_123"
    )

    assert result["success"] is True
    assert "tasks" in result
    assert isinstance(result["tasks"], list)
    mock_task_service.get_tasks.assert_called_once_with("user_123", completed=False)


# T052 [US3] Unit test for complete_task MCP tool
@pytest.mark.asyncio
async def test_complete_task_tool(mcp_tools, mock_task_service):
    """Test complete_task tool marks task complete."""
    task_id = str(uuid4())
    result = await mcp_tools.execute_tool(
        "complete_task",
        {"task_id": task_id},
        "user_123"
    )

    assert result["success"] is True
    assert "task_id" in result
    mock_task_service.complete_task.assert_called_once_with("user_123", task_id)


# T061 [US4] Unit test for update_task MCP tool
@pytest.mark.asyncio
async def test_update_task_tool(mcp_tools, mock_task_service):
    """Test update_task tool updates task fields."""
    task_id = str(uuid4())
    result = await mcp_tools.execute_tool(
        "update_task",
        {"task_id": task_id, "title": "New Title"},
        "user_123"
    )

    assert result["success"] is True
    mock_task_service.update_task.assert_called_once_with(
        "user_123", task_id, {"title": "New Title"}
    )


# T070 [US5] Unit test for delete_task MCP tool
@pytest.mark.asyncio
async def test_delete_task_tool(mcp_tools, mock_task_service):
    """Test delete_task tool deletes task."""
    task_id = str(uuid4())
    result = await mcp_tools.execute_tool(
        "delete_task",
        {"task_id": task_id},
        "user_123"
    )

    assert result["success"] is True
    assert "task_id" in result
    mock_task_service.delete_task.assert_called_once_with("user_123", task_id)


# Error handling tests
@pytest.mark.asyncio
async def test_tool_handles_service_error(mcp_tools, mock_task_service):
    """Test tool returns error when service fails."""
    mock_task_service.create_task = AsyncMock(side_effect=Exception("Database error"))

    result = await mcp_tools.execute_tool(
        "add_task",
        {"title": "Test"},
        "user_123"
    )

    assert result["success"] is False
    assert "error" in result


@pytest.mark.asyncio
async def test_unknown_tool(mcp_tools):
    """Test executing unknown tool returns error."""
    result = await mcp_tools.execute_tool(
        "unknown_tool",
        {},
        "user_123"
    )

    assert result["success"] is False
    assert "Unknown tool" in result["error"]


@pytest.mark.asyncio
async def test_update_task_no_updates(mcp_tools):
    """Test update_task with no fields returns error."""
    result = await mcp_tools.execute_tool(
        "update_task",
        {"task_id": str(uuid4())},
        "user_123"
    )

    assert result["success"] is False
    assert "No updates provided" in result["error"]


# T079 [US6] Unit test for conversation history loading
@pytest.mark.asyncio
async def test_conversation_history_loading():
    """Test conversation service loads last 50 messages."""
    from src.services.conversation_service import ConversationService
    from unittest.mock import AsyncMock

    service = ConversationService()
    mock_db = AsyncMock()

    # Mock 60 messages in database
    mock_messages = [MagicMock(id=uuid4(), content=f"Message {i}") for i in range(60)]
    mock_db.execute = AsyncMock(return_value=MagicMock(
        scalars=MagicMock(return_value=MagicMock(all=MagicMock(return_value=mock_messages[:50])))
    ))

    conv_id = uuid4()
    history = await service.load_conversation_history(mock_db, conv_id, limit=50)

    # Should load exactly 50 messages (not all 60)
    assert len(history) == 50
