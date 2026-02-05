"""Chat service for AI agent orchestration."""
import json
from typing import List, Dict, Any, Optional
from openai import AsyncOpenAI

from ..config import settings
from ..models.message import Message
from ..mcp.tools import MCPTools


SYSTEM_PROMPT = """You are a Todo assistant helping users manage their tasks through natural language.

CAPABILITIES:
- Create new tasks with add_task
- List tasks with list_tasks (optionally filter by status)
- Update task title or description with update_task
- Mark tasks complete with complete_task
- Delete tasks with delete_task

RULES:
1. Always use MCP tools for task operations. Never fabricate task data.
2. Confirm actions with friendly, natural language responses.
3. If a task is not found, inform the user gracefully and suggest alternatives.
4. If the user's intent is unclear, ask clarifying questions.
5. Stay focused on todo management. Politely decline unrelated requests.

RESPONSE STYLE:
- Be concise and helpful
- Use natural, conversational language
- Confirm what you did (e.g., "I've added 'buy groceries' to your list")
- List tasks clearly with formatting"""


class ChatService:
    """Service for orchestrating AI agent with MCP tools."""

    def __init__(self, mcp_tools: MCPTools):
        """Initialize with MCP tools and OpenAI client."""
        self.mcp_tools = mcp_tools
        self.client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)

    def build_messages(self, history: List[Message], user_message: str) -> List[Dict[str, str]]:
        """Build messages array for OpenAI API."""
        messages = [{"role": "system", "content": SYSTEM_PROMPT}]

        # Add conversation history
        for msg in history:
            messages.append({
                "role": msg.role,
                "content": msg.content
            })

        # Add current user message
        messages.append({
            "role": "user",
            "content": user_message
        })

        return messages

    async def run_agent(
        self,
        user_id: str,
        user_message: str,
        conversation_history: List[Message]
    ) -> tuple[str, Optional[List[Dict[str, Any]]]]:
        """
        Run AI agent with conversation context.

        Returns:
            Tuple of (assistant_response, tool_calls)
        """
        messages = self.build_messages(conversation_history, user_message)

        # Get tool schemas for OpenAI
        tools = self.mcp_tools.get_tool_schemas()

        try:
            # Call OpenAI API with tools
            response = await self.client.chat.completions.create(
                model="gpt-4-turbo-preview",
                messages=messages,
                tools=tools,
                tool_choice="auto",
                temperature=0.7,
                max_tokens=1000
            )

            assistant_message = response.choices[0].message

            # Check if agent called tools
            if assistant_message.tool_calls:
                # Execute tool calls
                tool_results = []
                for tool_call in assistant_message.tool_calls:
                    tool_name = tool_call.function.name
                    arguments = json.loads(tool_call.function.arguments)

                    # Execute MCP tool (user_id injected from JWT, not from agent)
                    result = await self.mcp_tools.execute_tool(tool_name, arguments, user_id)

                    tool_results.append({
                        "tool": tool_name,
                        "parameters": arguments,
                        "result": result
                    })

                # Get final response after tool execution
                messages.append({
                    "role": "assistant",
                    "content": assistant_message.content or "",
                    "tool_calls": [
                        {
                            "id": tc.id,
                            "type": "function",
                            "function": {
                                "name": tc.function.name,
                                "arguments": tc.function.arguments
                            }
                        }
                        for tc in assistant_message.tool_calls
                    ]
                })

                # Add tool results
                for idx, tool_call in enumerate(assistant_message.tool_calls):
                    messages.append({
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": json.dumps(tool_results[idx]["result"])
                    })

                # Get final response
                final_response = await self.client.chat.completions.create(
                    model="gpt-4-turbo-preview",
                    messages=messages,
                    temperature=0.7,
                    max_tokens=500
                )

                final_content = final_response.choices[0].message.content

                return final_content, tool_results

            else:
                # No tool calls, return direct response
                return assistant_message.content, None

        except Exception as e:
            # Log error and return graceful message
            print(f"Error in agent execution: {str(e)}")
            return f"I encountered an error processing your request: {str(e)}", None


# Factory function
def create_chat_service(task_service) -> ChatService:
    """Create ChatService with dependencies."""
    mcp_tools = MCPTools(task_service)
    return ChatService(mcp_tools)
