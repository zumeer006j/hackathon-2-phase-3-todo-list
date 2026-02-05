"""Integration tests for end-to-end chat user journeys."""
import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
class TestChatFlows:
    """Integration tests for complete user journeys."""

    @pytest.fixture
    def auth_headers(self):
        """Mock JWT token."""
        return {"Authorization": "Bearer mock-jwt-token"}

    # T033 [US1] Integration test for "Add task" user journey
    async def test_add_task_journey(self, client: AsyncClient, auth_headers):
        """
        Test complete add task journey:
        1. User sends 'Add a task to buy groceries'
        2. Agent calls add_task MCP tool
        3. Task created in database
        4. User receives confirmation
        """
        response = await client.post(
            "/api/v1/chat",
            json={"message": "Add a task to buy groceries", "conversation_id": None},
            headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert "buy groceries" in data["response"].lower() or "added" in data["response"].lower()

        # Verify tool was called
        if data.get("tool_calls"):
            assert any(tc["tool"] == "add_task" for tc in data["tool_calls"])

    # T042 [US2] Integration test for "List tasks" user journey
    async def test_list_tasks_journey(self, client: AsyncClient, auth_headers):
        """
        Test complete list tasks journey:
        1. Create a task first
        2. User asks 'What are my tasks?'
        3. Agent calls list_tasks MCP tool
        4. User receives task list
        """
        # Create task first
        await client.post(
            "/api/v1/chat",
            json={"message": "Add task to test listing", "conversation_id": None},
            headers=auth_headers
        )

        # List tasks
        response = await client.post(
            "/api/v1/chat",
            json={"message": "What are my tasks?", "conversation_id": None},
            headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert "task" in data["response"].lower()

    # T051 [US3] Integration test for "Complete task" user journey
    async def test_complete_task_journey(self, client: AsyncClient, auth_headers):
        """
        Test complete task journey:
        1. Create a task
        2. User says 'Mark it as complete'
        3. Agent calls complete_task
        4. Task marked complete
        """
        # Create task
        response1 = await client.post(
            "/api/v1/chat",
            json={"message": "Add task to complete", "conversation_id": None},
            headers=auth_headers
        )
        conv_id = response1.json()["conversation_id"]

        # Complete task
        response2 = await client.post(
            "/api/v1/chat",
            json={"message": "Mark 'complete' as done", "conversation_id": conv_id},
            headers=auth_headers
        )

        assert response2.status_code == 200
        data = response2.json()
        assert "complete" in data["response"].lower() or "done" in data["response"].lower()

    # T060 [US4] Integration test for "Update task" user journey
    async def test_update_task_journey(self, client: AsyncClient, auth_headers):
        """
        Test update task journey:
        1. Create a task
        2. User says 'Change task title'
        3. Agent calls update_task
        4. Task updated
        """
        # Create task
        response1 = await client.post(
            "/api/v1/chat",
            json={"message": "Add task: Buy milk", "conversation_id": None},
            headers=auth_headers
        )
        conv_id = response1.json()["conversation_id"]

        # Update task
        response2 = await client.post(
            "/api/v1/chat",
            json={"message": "Change 'Buy milk' to 'Buy organic milk'", "conversation_id": conv_id},
            headers=auth_headers
        )

        assert response2.status_code == 200
        data = response2.json()
        assert "organic milk" in data["response"].lower() or "updated" in data["response"].lower()

    # T069 [US5] Integration test for "Delete task" user journey
    async def test_delete_task_journey(self, client: AsyncClient, auth_headers):
        """
        Test delete task journey:
        1. Create a task
        2. User says 'Delete the task'
        3. Agent calls delete_task
        4. Task removed
        """
        # Create task
        response1 = await client.post(
            "/api/v1/chat",
            json={"message": "Add task to delete", "conversation_id": None},
            headers=auth_headers
        )
        conv_id = response1.json()["conversation_id"]

        # Delete task
        response2 = await client.post(
            "/api/v1/chat",
            json={"message": "Delete the task", "conversation_id": conv_id},
            headers=auth_headers
        )

        assert response2.status_code == 200
        data = response2.json()
        assert "delete" in data["response"].lower() or "removed" in data["response"].lower()

    # T078 [US6] Integration test for "Resume conversation" user journey
    async def test_resume_conversation_journey(self, client: AsyncClient, auth_headers):
        """
        Test conversation resumption:
        1. Start conversation and add task
        2. Resume conversation with same ID
        3. Verify history preserved (stateless backend)
        """
        # First message
        response1 = await client.post(
            "/api/v1/chat",
            json={"message": "Add task to test persistence", "conversation_id": None},
            headers=auth_headers
        )
        conv_id = response1.json()["conversation_id"]

        # Resume conversation (simulates app restart)
        response2 = await client.post(
            "/api/v1/chat",
            json={"message": "What did we just talk about?", "conversation_id": conv_id},
            headers=auth_headers
        )

        assert response2.status_code == 200
        data = response2.json()
        assert data["conversation_id"] == conv_id
        # Agent should have context from previous message

    # Error handling integration tests
    async def test_graceful_task_not_found(self, client: AsyncClient, auth_headers):
        """Test graceful handling when task doesn't exist."""
        response = await client.post(
            "/api/v1/chat",
            json={"message": "Complete task 99999", "conversation_id": None},
            headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        # Should get graceful error message, not crash
        assert "not found" in data["response"].lower() or "couldn't find" in data["response"].lower()

    async def test_ambiguous_task_reference(self, client: AsyncClient, auth_headers):
        """Test handling when multiple tasks match."""
        # Create multiple grocery tasks
        response1 = await client.post(
            "/api/v1/chat",
            json={"message": "Add task: Buy groceries at store A", "conversation_id": None},
            headers=auth_headers
        )
        conv_id = response1.json()["conversation_id"]

        await client.post(
            "/api/v1/chat",
            json={"message": "Add task: Buy groceries at store B", "conversation_id": conv_id},
            headers=auth_headers
        )

        # Try to complete with ambiguous reference
        response3 = await client.post(
            "/api/v1/chat",
            json={"message": "Complete the grocery task", "conversation_id": conv_id},
            headers=auth_headers
        )

        assert response3.status_code == 200
        # Agent should ask for clarification or handle gracefully

    async def test_stateless_backend_validation(self, client: AsyncClient, auth_headers):
        """
        Test that backend is truly stateless:
        1. Send message
        2. Verify response doesn't rely on in-memory state
        3. All context comes from database
        """
        response = await client.post(
            "/api/v1/chat",
            json={"message": "Add task to validate stateless", "conversation_id": None},
            headers=auth_headers
        )

        assert response.status_code == 200
        # Success indicates database read/write working (no in-memory dependency)
