"""MCP tool definitions for todo management."""
from typing import Optional, List, Dict, Any


class MCPTools:
    """MCP tools for AI agent to interact with todo tasks."""

    def __init__(self, task_service):
        """Initialize with task service dependency."""
        self.task_service = task_service

    def get_tool_schemas(self) -> List[Dict[str, Any]]:
        """Return OpenAI function schemas for all MCP tools."""
        return [
            {
                "type": "function",
                "function": {
                    "name": "add_task",
                    "description": "Create a new todo task for the user",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "title": {
                                "type": "string",
                                "description": "Task title (required)"
                            },
                            "description": {
                                "type": "string",
                                "description": "Optional task description"
                            }
                        },
                        "required": ["title"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "list_tasks",
                    "description": "List user's todo tasks, optionally filtered by completion status",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "status": {
                                "type": "string",
                                "enum": ["all", "incomplete", "completed"],
                                "description": "Filter by completion status (default: incomplete)"
                            }
                        }
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "update_task",
                    "description": "Update an existing task's title or description",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "task_id": {
                                "type": "string",
                                "description": "UUID of the task to update"
                            },
                            "title": {
                                "type": "string",
                                "description": "New task title (optional)"
                            },
                            "description": {
                                "type": "string",
                                "description": "New task description (optional)"
                            }
                        },
                        "required": ["task_id"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "complete_task",
                    "description": "Mark a task as completed",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "task_id": {
                                "type": "string",
                                "description": "UUID of the task to complete"
                            }
                        },
                        "required": ["task_id"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "delete_task",
                    "description": "Permanently delete a task",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "task_id": {
                                "type": "string",
                                "description": "UUID of the task to delete"
                            }
                        },
                        "required": ["task_id"]
                    }
                }
            }
        ]

    async def execute_tool(self, tool_name: str, arguments: dict, user_id: str) -> dict:
        """
        Execute MCP tool with given arguments.

        Args:
            tool_name: Name of the tool to execute
            arguments: Tool parameters
            user_id: User ID from JWT (injected, not from agent)

        Returns:
            Tool execution result
        """
        try:
            if tool_name == "add_task":
                return await self._add_task(user_id, **arguments)
            elif tool_name == "list_tasks":
                return await self._list_tasks(user_id, **arguments)
            elif tool_name == "update_task":
                return await self._update_task(user_id, **arguments)
            elif tool_name == "complete_task":
                return await self._complete_task(user_id, **arguments)
            elif tool_name == "delete_task":
                return await self._delete_task(user_id, **arguments)
            else:
                return {"success": False, "error": f"Unknown tool: {tool_name}"}
        except Exception as e:
            return {"success": False, "error": str(e)}

    async def _add_task(self, user_id: str, title: str, description: Optional[str] = None) -> dict:
        """Add a new task."""
        try:
            task = await self.task_service.create_task(user_id, title, description)
            return {
                "success": True,
                "task_id": str(task.id),
                "title": task.title,
                "description": task.description
            }
        except Exception as e:
            return {"success": False, "error": f"Failed to create task: {str(e)}"}

    async def _list_tasks(self, user_id: str, status: str = "incomplete") -> dict:
        """List tasks with optional status filter."""
        try:
            # Map status to completed filter
            if status == "completed":
                completed = True
            elif status == "incomplete":
                completed = False
            else:  # "all"
                completed = None

            tasks = await self.task_service.get_tasks(user_id, completed=completed)

            return {
                "success": True,
                "tasks": [
                    {
                        "id": str(task.id),
                        "title": task.title,
                        "description": task.description,
                        "completed": task.completed
                    }
                    for task in tasks
                ]
            }
        except Exception as e:
            return {"success": False, "error": f"Failed to list tasks: {str(e)}"}

    async def _update_task(self, user_id: str, task_id: str, title: Optional[str] = None,
                          description: Optional[str] = None) -> dict:
        """Update task fields."""
        try:
            updates = {}
            if title is not None:
                updates["title"] = title
            if description is not None:
                updates["description"] = description

            if not updates:
                return {"success": False, "error": "No updates provided"}

            task = await self.task_service.update_task(user_id, task_id, updates)
            if not task:
                return {"success": False, "error": "Task not found"}

            return {
                "success": True,
                "task_id": str(task.id),
                "title": task.title,
                "description": task.description
            }
        except Exception as e:
            return {"success": False, "error": f"Failed to update task: {str(e)}"}

    async def _complete_task(self, user_id: str, task_id: str) -> dict:
        """Mark task as completed."""
        try:
            task = await self.task_service.complete_task(user_id, task_id)
            if not task:
                return {"success": False, "error": "Task not found"}

            return {
                "success": True,
                "task_id": str(task.id),
                "title": task.title,
                "completed": task.completed
            }
        except Exception as e:
            return {"success": False, "error": f"Failed to complete task: {str(e)}"}

    async def _delete_task(self, user_id: str, task_id: str) -> dict:
        """Delete task permanently."""
        try:
            success = await self.task_service.delete_task(user_id, task_id)
            if not success:
                return {"success": False, "error": "Task not found"}

            return {
                "success": True,
                "task_id": task_id,
                "message": "Task deleted successfully"
            }
        except Exception as e:
            return {"success": False, "error": f"Failed to delete task: {str(e)}"}
