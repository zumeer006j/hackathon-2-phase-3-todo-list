# Research: Todo AI Chatbot

**Phase**: 0 (Research)
**Date**: 2026-02-05
**Feature**: Todo AI Chatbot
**Purpose**: Resolve technical unknowns and establish best practices for implementation

---

## 1. OpenAI Agents SDK Integration

### Decision
Use **OpenAI Agents SDK** with FastAPI async handlers, integrating MCP tools via the agents' tool-calling mechanism.

### Rationale
- OpenAI Agents SDK provides native tool-calling support compatible with MCP
- Async/await pattern in FastAPI aligns with OpenAI SDK's async client
- Agent SDK handles prompt construction, tool selection, and response generation
- Built-in error handling and retry logic for API failures

### Alternatives Considered
- **LangChain**: More abstraction than needed; MCP integration less direct
- **Custom OpenAI API calls**: Too low-level; would need to implement tool-calling logic manually
- **AutoGPT**: Overly autonomous; we need deterministic tool execution

### Implementation Notes
```python
from openai import AsyncOpenAI
from openai.types.beta import Assistant, Thread

# Initialize client with API key from environment
client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)

# Create assistant with system prompt and tools
assistant = await client.beta.assistants.create(
    name="Todo Assistant",
    instructions=SYSTEM_PROMPT,
    model="gpt-4-turbo-preview",
    tools=[
        {"type": "function", "function": add_task_schema},
        {"type": "function", "function": list_tasks_schema},
        # ... other MCP tools
    ]
)

# Run assistant on thread with user message
run = await client.beta.threads.runs.create_and_poll(
    thread_id=conversation_id,
    assistant_id=assistant.id
)
```

**Key Gotchas**:
- Assistant instances should be cached/reused, not created per request
- Thread IDs map 1:1 with our conversation_ids
- Tool results must be submitted back to runs for agent to continue
- Rate limiting: 10,000 TPM (tokens per minute) on gpt-4-turbo-preview

---

## 2. MCP SDK Python Implementation

### Decision
Use **MCP SDK for Python** to define tools as decorated Python functions, with JSON schema validation for parameters.

### Rationale
- MCP SDK provides standardized tool definition format
- Automatic schema generation from Python type hints
- Built-in parameter validation reduces boilerplate
- Direct integration with OpenAI function-calling format

### Alternatives Considered
- **Manual function schemas**: Error-prone, no type safety
- **Pydantic-only validation**: MCP SDK already includes Pydantic integration
- **FastAPI dependency injection for tools**: Breaks MCP abstraction

### Implementation Notes
```python
from mcp import Tool, tool

@tool(
    name="add_task",
    description="Create a new todo task for the user"
)
def add_task(
    user_id: str,
    title: str,
    description: str | None = None
) -> dict:
    """
    Add a task to the user's todo list.

    Args:
        user_id: ID of the user (from JWT, auto-injected)
        title: Task title (required)
        description: Optional task description

    Returns:
        {"success": true, "task_id": "...", "title": "..."}
    """
    result = task_service.create_task(user_id, title, description)
    return {"success": True, "task_id": result.id, "title": result.title}
```

**Key Gotchas**:
- Tools must be synchronous or properly wrapped async functions
- user_id should be injected from context, not from agent (security)
- Return values must be JSON-serializable (no SQLModel instances directly)
- Error handling: return `{"success": False, "error": "message"}` instead of raising

---

## 3. ChatKit Frontend Integration

### Decision
Use **OpenAI ChatKit** React components with custom API adapter for FastAPI backend.

### Rationale
- ChatKit provides production-ready chat UI (messages, input, typing indicators)
- Customizable message rendering for tool calls
- Built-in error states and retry logic
- Designed for OpenAI-style conversational AI

### Alternatives Considered
- **Custom React chat UI**: Significant development effort, reinventing wheel
- **Vercel AI SDK**: Tightly coupled to Vercel deployment
- **Stream Chat**: Overkill for single-user AI chat; designed for multi-user messaging

### Implementation Notes
```typescript
import { ChatProvider, ChatMessages, ChatInput } from '@openai/chatkit-react'

function ChatInterface() {
  const apiAdapter = {
    async sendMessage(message: string, conversationId?: string) {
      const res = await fetch('/api/v1/chat', {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${getToken()}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({ message, conversation_id: conversationId })
      })
      return await res.json()
    }
  }

  return (
    <ChatProvider adapter={apiAdapter}>
      <ChatMessages />
      <ChatInput placeholder="Ask me to manage your todos..." />
    </ChatProvider>
  )
}
```

**Key Gotchas**:
- ChatKit expects specific response format (conversation_id, response, created_at)
- Custom adapter needed to map FastAPI responses to ChatKit format
- Tool calls should be rendered as action confirmations, not raw JSON
- Handle 429 rate limiting with exponential backoff

---

## 4. Stateless Conversation Management

### Decision
**Load last 50 messages** from database on each request, store new messages synchronously before and after agent execution.

### Rationale
- Balances context quality (enough history for continuity) with performance
- 50 messages ≈ 25 turns ≈ 5-10 minutes of conversation (typical session)
- GPT-4 context window (128K tokens) easily handles 50 messages + system prompt
- Synchronous storage ensures durability (no lost messages on crash)

### Alternatives Considered
- **Load all messages**: Performance degrades with long conversations (100+ messages)
- **Load last 10 messages**: Too little context; agent forgets earlier tasks
- **Async message storage**: Risk of message loss if server crashes between agent response and storage

### Implementation Notes
```python
# Efficient query with indexed ORDER BY and LIMIT
messages = await db.execute(
    select(Message)
    .where(Message.conversation_id == conversation_id)
    .order_by(Message.created_at.desc())
    .limit(50)
)
history = list(reversed(messages.scalars().all()))  # Oldest first

# Format for agent prompt
formatted_history = "\n".join([
    f"User: {msg.content}" if msg.role == "user" else f"Assistant: {msg.content}"
    for msg in history
])
```

**Indexes Required**:
- `CREATE INDEX idx_messages_conv_created ON messages(conversation_id, created_at DESC)`
- `CREATE INDEX idx_conversations_user_updated ON conversations(user_id, updated_at DESC)`

**Key Gotchas**:
- LIMIT 50 with DESC order, then reverse in-memory for chronological presentation
- Conversation.updated_at must be updated on each new message (for recent conversations list)
- Consider message pagination API for viewing full history (future enhancement)

---

## 5. Security: JWT + User Isolation

### Decision
**Extract user_id from JWT** using FastAPI dependency injection, enforce user_id filtering in all database queries.

### Rationale
- FastAPI dependencies provide clean separation of auth logic
- user_id from token is trusted source of truth (signed by auth service)
- Enforcing user_id at query level prevents accidental data leakage
- Existing Phase II auth_service.py can be reused

### Alternatives Considered
- **Session-based auth**: Not stateless; violates cloud-native principles
- **user_id in request body**: Untrusted; trivial to spoof
- **Row-level security (Postgres)**: Adds complexity; not needed for single-tenant-per-request pattern

### Implementation Notes
```python
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

security = HTTPBearer()

async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
) -> str:
    """Extract and validate user_id from JWT token."""
    token = credentials.credentials
    try:
        payload = jwt.decode(token, settings.JWT_SECRET, algorithms=["HS256"])
        user_id = payload.get("sub")
        if not user_id:
            raise HTTPException(status_code=401, detail="Invalid token")
        return user_id
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")

@router.post("/chat")
async def chat_endpoint(
    request: ChatRequest,
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    # user_id is trusted, injected from JWT
    # All DB queries MUST filter by user_id
    conversation = await conversation_service.get_or_create(
        db, conversation_id=request.conversation_id, user_id=user_id
    )
    # ...
```

**Rate Limiting**:
```python
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address

limiter = Limiter(key_func=lambda: get_current_user())
app.state.limiter = limiter

@router.post("/chat")
@limiter.limit("60/minute")  # 60 requests per minute per user
async def chat_endpoint(...):
    pass
```

**Key Gotchas**:
- JWT_SECRET must match Phase II auth service (shared secret)
- Token expiration: Return 401 with clear message if token expired
- Conversation ownership: Validate conversation.user_id == JWT user_id before loading history
- Prevent conversation_id enumeration: Always filter by user_id, never return "conversation not found" vs. "unauthorized"

---

## Technology Stack Summary

| Component | Technology | Version | Purpose |
|-----------|------------|---------|---------|
| Backend Framework | FastAPI | 0.110+ | Async HTTP server |
| AI Agent | OpenAI Agents SDK | 1.0+ | Tool-calling agent runtime |
| Tool Protocol | MCP SDK (Python) | 0.1+ | Standardized tool definitions |
| ORM | SQLModel | 0.0.14+ | Database models + Pydantic validation |
| Database Driver | asyncpg | 0.29+ | Async PostgreSQL driver |
| Auth | Better Auth (Phase II) | N/A | JWT token validation |
| Frontend UI | ChatKit (React) | 1.0+ | Chat interface components |
| Frontend Framework | Next.js | 14+ | React SSR framework |
| Database | Neon PostgreSQL | 16+ | Cloud-native Postgres |
| Testing | pytest + httpx | Latest | API contract + integration tests |

---

## Open Questions Resolved

1. **Q: How to handle long-running agent executions (>30s)?**
   **A**: Implement 30s timeout on OpenAI API calls, return error to user with retry suggestion. Future: Add streaming support for progressive responses.

2. **Q: Should we cache assistant instances?**
   **A**: Yes. Create assistant once at app startup, reuse assistant_id for all conversations. Cache in global variable or app state.

3. **Q: How to handle MCP tool errors gracefully?**
   **A**: Tools return `{"success": False, "error": "message"}` instead of raising exceptions. Agent sees error in tool result and can inform user naturally.

4. **Q: Should conversation history include tool calls?**
   **A**: Store tool_calls in Message.tool_calls (JSON) for debugging, but exclude from agent prompt (include only user/assistant text).

5. **Q: How to prevent agent from hallucinating task data?**
   **A**: System prompt explicitly forbids fabricating data: "Always use MCP tools. Never make up task information." Test with prompts that might trigger hallucination.

---

## Next Phase

Research complete. Proceed to **Phase 1: Design & Contracts** with confidence in technology choices.

All "NEEDS CLARIFICATION" items from Technical Context resolved:
✅ OpenAI Agents SDK integration approach
✅ MCP SDK Python implementation patterns
✅ ChatKit frontend setup
✅ Stateless conversation management strategy
✅ JWT security and user isolation patterns
