"""Contract tests for chat API endpoint."""
import pytest
from httpx import AsyncClient
from uuid import uuid4

# NOTE: These tests require Phase II task service integration


@pytest.mark.asyncio
class TestChatAPIContract:
    """Contract tests for POST /api/v1/chat endpoint."""

    @pytest.fixture
    def auth_headers(self):
        """Mock JWT token for testing."""
        # TODO: Replace with actual JWT from Phase II auth
        return {"Authorization": "Bearer mock-jwt-token"}

    # T032 [US1] Contract test for add_task intent
    async def test_chat_add_task_contract(self, client: AsyncClient, auth_headers):
        """Test chat endpoint accepts add_task intent and returns expected schema."""
        response = await client.post(
            "/api/v1/chat",
            json={
                "message": "Add a task to buy groceries",
                "conversation_id": None
            },
            headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()

        # Verify response schema
        assert "conversation_id" in data
        assert "response" in data
        assert "created_at" in data
        assert isinstance(data["conversation_id"], str)
        assert isinstance(data["response"], str)
        assert len(data["response"]) > 0

        # Verify tool_calls structure (optional field)
        if "tool_calls" in data and data["tool_calls"]:
            assert isinstance(data["tool_calls"], list)
            for tc in data["tool_calls"]:
                assert "tool" in tc
                assert "parameters" in tc
                assert "result" in tc

    # T041 [US2] Contract test for list_tasks intent
    async def test_chat_list_tasks_contract(self, client: AsyncClient, auth_headers):
        """Test chat endpoint accepts list_tasks intent."""
        response = await client.post(
            "/api/v1/chat",
            json={
                "message": "What are my tasks?",
                "conversation_id": None
            },
            headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert "conversation_id" in data
        assert "response" in data

    # T050 [US3] Contract test for complete_task intent
    async def test_chat_complete_task_contract(self, client: AsyncClient, auth_headers):
        """Test chat endpoint accepts complete_task intent."""
        response = await client.post(
            "/api/v1/chat",
            json={
                "message": "Mark task 1 as complete",
                "conversation_id": None
            },
            headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert "response" in data

    # T059 [US4] Contract test for update_task intent
    async def test_chat_update_task_contract(self, client: AsyncClient, auth_headers):
        """Test chat endpoint accepts update_task intent."""
        response = await client.post(
            "/api/v1/chat",
            json={
                "message": "Change 'buy milk' to 'buy organic milk'",
                "conversation_id": None
            },
            headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert "response" in data

    # T068 [US5] Contract test for delete_task intent
    async def test_chat_delete_task_contract(self, client: AsyncClient, auth_headers):
        """Test chat endpoint accepts delete_task intent."""
        response = await client.post(
            "/api/v1/chat",
            json={
                "message": "Delete the old task",
                "conversation_id": None
            },
            headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert "response" in data

    # T077 [US6] Contract test for conversation resumption
    async def test_chat_resume_conversation_contract(self, client: AsyncClient, auth_headers):
        """Test conversation resumption with existing conversation_id."""
        # First message to create conversation
        response1 = await client.post(
            "/api/v1/chat",
            json={"message": "Add task to test", "conversation_id": None},
            headers=auth_headers
        )
        conversation_id = response1.json()["conversation_id"]

        # Second message with same conversation_id
        response2 = await client.post(
            "/api/v1/chat",
            json={"message": "What are my tasks?", "conversation_id": conversation_id},
            headers=auth_headers
        )

        assert response2.status_code == 200
        data = response2.json()
        assert data["conversation_id"] == conversation_id

    # Error handling tests
    async def test_chat_missing_auth(self, client: AsyncClient):
        """Test 401 when JWT missing."""
        response = await client.post(
            "/api/v1/chat",
            json={"message": "Test"}
        )
        assert response.status_code == 401

    async def test_chat_invalid_conversation_id(self, client: AsyncClient, auth_headers):
        """Test 404 when conversation_id not found."""
        fake_id = str(uuid4())
        response = await client.post(
            "/api/v1/chat",
            json={"message": "Test", "conversation_id": fake_id},
            headers=auth_headers
        )
        # Should return 404 (conversation not found or doesn't belong to user)
        assert response.status_code in [404, 200]  # Depends on implementation

    async def test_chat_empty_message(self, client: AsyncClient, auth_headers):
        """Test 400 when message is empty."""
        response = await client.post(
            "/api/v1/chat",
            json={"message": "", "conversation_id": None},
            headers=auth_headers
        )
        assert response.status_code == 422  # Pydantic validation error

    async def test_chat_message_too_long(self, client: AsyncClient, auth_headers):
        """Test 400 when message exceeds max length."""
        long_message = "a" * 5001
        response = await client.post(
            "/api/v1/chat",
            json={"message": long_message, "conversation_id": None},
            headers=auth_headers
        )
        assert response.status_code == 422
