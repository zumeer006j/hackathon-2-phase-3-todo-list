# Implementation Plan: Todo AI Chatbot

**Branch**: `001-todo-ai-chatbot` | **Date**: 2026-02-05 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/001-todo-ai-chatbot/spec.md`

## Summary

Build a stateless AI-powered chatbot that enables users to manage todos through natural language conversations. The system uses OpenAI Agents SDK with MCP tools for all task operations, ensuring AI agents never directly access the database. All conversation state is persisted in PostgreSQL, enabling the backend to remain completely stateless. Users interact via ChatKit frontend, which communicates with FastAPI backend. JWT authentication ensures data isolation by user_id.

## Technical Context

**Language/Version**: Python 3.11+
**Primary Dependencies**: FastAPI, OpenAI Agents SDK, MCP SDK (Python), SQLModel, asyncpg, Better Auth client, ChatKit (React)
**Storage**: Neon PostgreSQL (cloud-native Postgres with connection pooling)
**Testing**: pytest (contract, integration, unit tests)
**Target Platform**: Linux server (development), containerized deployment (Phase IV)
**Project Type**: Web application (frontend + backend)
**Performance Goals**: <2s response time p95 for simple operations, <5s for complex multi-turn, 100 concurrent users minimum
**Constraints**: Backend must be stateless (no in-memory state), all AI operations via MCP tools only, JWT required for all endpoints, user_id filtering mandatory
**Scale/Scope**: Single-tenant per request, conversation history limited to last 50 messages for performance, 5 MCP tools, 1 chat endpoint

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

### Principle I: Spec Before Code ✅
- Spec created: `specs/001-todo-ai-chatbot/spec.md`
- Plan being created: `specs/001-todo-ai-chatbot/plan.md`
- Tasks will be created: `specs/001-todo-ai-chatbot/tasks.md` (via `/sp.tasks`)
- **STATUS**: PASS

### Principle II: Deterministic Development ✅
- All code will trace to task IDs in tasks.md
- All requirements documented in spec.md
- Implementation approach documented in this plan.md
- **STATUS**: PASS

### Principle III: AI-Native First ✅
- MCP tools exclusive interface for AI agent (FR-003, FR-012)
- Agent never touches database directly
- Backend orchestrates agent + MCP tool calls
- **STATUS**: PASS - Design enforces MCP-only agent operations

### Principle IV: Progressive Architecture ✅
- Phase III (AI) builds on Phase I (CLI) and Phase II (Web)
- Assumes existing task CRUD APIs from Phase II
- Assumes Better Auth JWT from Phase II
- Does NOT implement Phase IV (K8s) or Phase V (Kafka) - explicitly out of scope
- **STATUS**: PASS

### Principle V: Cloud-Native Design ✅
- Backend stateless: loads conversation history from DB on each request
- State externalized: PostgreSQL for all persistence
- Configuration via environment variables: DATABASE_URL, OPENAI_API_KEY, JWT_SECRET
- Horizontal scaling ready: no shared state between instances
- **STATUS**: PASS

### Principle VI: Test-First Discipline ⚠️
- Spec includes acceptance criteria for all user stories
- Plan will generate contract tests for chat endpoint
- Plan will generate integration tests for user journeys
- **NOTE**: Actual test writing deferred to tasks.md (per constitution, tests written before implementation)
- **STATUS**: PASS (test requirements documented, execution in tasks phase)

**CONSTITUTION CHECK RESULT**: ✅ ALL GATES PASSED

No complexity violations. Design fully compliant with constitutional principles.

## Project Structure

### Documentation (this feature)

```text
specs/001-todo-ai-chatbot/
├── plan.md              # This file
├── spec.md              # Feature specification
├── research.md          # Phase 0: Technology research
├── data-model.md        # Phase 1: Database schema design
├── quickstart.md        # Phase 1: Setup and run instructions
├── contracts/           # Phase 1: API contracts
│   └── chat-api.yaml    # OpenAPI spec for chat endpoint
├── checklists/          # Quality validation
│   └── requirements.md  # Spec validation checklist
└── tasks.md             # Phase 2: Implementation tasks (via /sp.tasks)
```

### Source Code (repository root)

```text
backend/
├── src/
│   ├── models/
│   │   ├── task.py              # Existing from Phase II
│   │   ├── conversation.py      # New: Conversation model
│   │   └── message.py           # New: Message model
│   ├── services/
│   │   ├── auth_service.py      # Existing from Phase II (JWT validation)
│   │   ├── task_service.py      # Existing from Phase II (CRUD operations)
│   │   └── chat_service.py      # New: Orchestrates agent + MCP
│   ├── mcp/
│   │   ├── tools.py             # New: MCP tool definitions
│   │   └── server.py            # New: MCP server setup
│   ├── api/
│   │   ├── tasks.py             # Existing from Phase II
│   │   └── chat.py              # New: Chat endpoint
│   ├── config.py                # Environment configuration
│   └── main.py                  # FastAPI app entry point
└── tests/
    ├── contract/
    │   └── test_chat_api.py     # New: Chat endpoint contract tests
    ├── integration/
    │   └── test_chat_flows.py   # New: End-to-end chat tests
    └── unit/
        └── test_mcp_tools.py    # New: MCP tool unit tests

frontend/
├── src/
│   ├── components/
│   │   ├── TaskList.tsx         # Existing from Phase II
│   │   └── ChatInterface.tsx    # New: ChatKit integration
│   ├── pages/
│   │   ├── tasks.tsx            # Existing from Phase II
│   │   └── chat.tsx             # New: Chat page
│   ├── services/
│   │   ├── api.ts               # Existing API client
│   │   └── chatApi.ts           # New: Chat API client
│   └── lib/
│       └── auth.ts              # Existing from Phase II (Better Auth)
└── tests/
    └── chat.test.tsx            # New: Chat component tests
```

**Structure Decision**: Web application structure selected (frontend + backend). This feature extends existing Phase II web app by adding AI chat capability. Backend adds MCP layer and chat service; frontend adds ChatKit-based UI. Existing task models and services reused via MCP tools.

## Complexity Tracking

No constitutional violations. All principles satisfied:
- Stateless architecture enforced
- MCP tool isolation enforced
- Progressive architecture maintained (Phase III builds on I & II)
- Test-first discipline documented in tasks phase

---

## Phase 0: Research

### Research Tasks

1. **OpenAI Agents SDK Integration**
   - Research: Best practices for running OpenAI agents in FastAPI
   - Research: Agent prompt engineering for tool-use scenarios
   - Research: Error handling and retry strategies for agent failures
   - Research: Rate limiting and cost management for OpenAI API calls

2. **MCP SDK Python Implementation**
   - Research: MCP SDK Python package installation and setup
   - Research: Tool definition patterns for CRUD operations
   - Research: MCP server lifecycle in FastAPI application context
   - Research: Tool parameter validation and error handling

3. **ChatKit Frontend Integration**
   - Research: ChatKit React component setup and configuration
   - Research: Conversation state management in React
   - Research: Message rendering and streaming support
   - Research: Error state handling and retry UX

4. **Stateless Conversation Management**
   - Research: Efficient conversation history loading patterns
   - Research: Message pagination strategies (last N messages)
   - Research: Conversation resumption patterns across sessions
   - Research: Database indexing for conversation queries

5. **Security: JWT + User Isolation**
   - Research: JWT extraction in FastAPI (existing from Phase II)
   - Research: User_id filtering patterns in SQLModel
   - Research: Preventing conversation_id enumeration attacks
   - Research: Rate limiting per user for chat endpoint

### Research Findings

Will be documented in `research.md` with format:
- **Decision**: [Technology/pattern chosen]
- **Rationale**: [Why this approach]
- **Alternatives Considered**: [What else was evaluated]
- **Implementation Notes**: [Key gotchas or considerations]

---

## Phase 1: Design & Contracts

### Data Model (data-model.md)

#### Entity: Conversation

**Purpose**: Represents a chat session between user and AI assistant.

**Fields**:
- `id` (UUID, primary key): Unique conversation identifier
- `user_id` (String, indexed, not null): Owner of conversation (from JWT)
- `created_at` (DateTime, not null): When conversation started
- `updated_at` (DateTime, not null): Last message timestamp

**Relationships**:
- One-to-many with Message (conversation has multiple messages)
- Many-to-one with User (conceptual, user not modeled in Phase III)

**Validation Rules**:
- user_id must match JWT claim on all operations
- Conversation cannot be empty (must have at least one message)
- updated_at must be >= created_at

**Indexes**:
- Primary: `id`
- Lookup: `user_id, updated_at DESC` (for user's recent conversations)

---

#### Entity: Message

**Purpose**: Represents a single turn in conversation (user or assistant).

**Fields**:
- `id` (UUID, primary key): Unique message identifier
- `conversation_id` (UUID, foreign key, indexed, not null): Parent conversation
- `user_id` (String, indexed, not null): Owner (for query filtering)
- `role` (Enum: "user" | "assistant", not null): Message sender
- `content` (Text, not null): Message text
- `tool_calls` (JSON, nullable): Array of tool calls made by assistant (for debugging)
- `created_at` (DateTime, not null): When message was created

**Relationships**:
- Many-to-one with Conversation (message belongs to conversation)

**Validation Rules**:
- user_id must match conversation.user_id (referential integrity)
- role must be valid enum value
- content cannot be empty string
- tool_calls only populated when role = "assistant"

**Indexes**:
- Primary: `id`
- Conversation messages: `conversation_id, created_at ASC` (for chronological order)
- User messages: `user_id, created_at DESC` (for user's message history)

---

#### Entity: Task (Existing from Phase II)

**Note**: Task entity already exists. MCP tools will use existing task_service.py operations.

**MCP Tool Mapping**:
- `add_task` → `task_service.create_task(user_id, title, description)`
- `list_tasks` → `task_service.get_tasks(user_id, status)`
- `update_task` → `task_service.update_task(user_id, task_id, updates)`
- `complete_task` → `task_service.complete_task(user_id, task_id)`
- `delete_task` → `task_service.delete_task(user_id, task_id)`

---

### API Contracts (contracts/chat-api.yaml)

#### POST /api/v1/chat

**Purpose**: Send user message and receive AI assistant response

**Authentication**: Required (JWT Bearer token)

**Request**:
```yaml
POST /api/v1/chat
Headers:
  Authorization: Bearer <jwt_token>
  Content-Type: application/json

Body:
{
  "message": string (required, 1-5000 chars),
  "conversation_id": string | null (optional, UUID format)
}
```

**Response 200 OK**:
```yaml
{
  "conversation_id": string (UUID),
  "response": string (assistant reply),
  "tool_calls": array<{
    "tool": string (tool name),
    "parameters": object (tool params),
    "result": object (tool result)
  }> (for debugging, optional),
  "created_at": string (ISO 8601 timestamp)
}
```

**Response 400 Bad Request**:
```yaml
{
  "error": "validation_error",
  "message": string (human-readable error),
  "details": object (field-specific errors)
}
```

**Response 401 Unauthorized**:
```yaml
{
  "error": "unauthorized",
  "message": "Invalid or missing JWT token"
}
```

**Response 404 Not Found**:
```yaml
{
  "error": "conversation_not_found",
  "message": "Conversation ID does not exist or does not belong to user"
}
```

**Response 429 Too Many Requests**:
```yaml
{
  "error": "rate_limit_exceeded",
  "message": "Too many requests. Try again in X seconds.",
  "retry_after": integer (seconds)
}
```

**Response 500 Internal Server Error**:
```yaml
{
  "error": "internal_error",
  "message": "An unexpected error occurred. Please try again."
}
```

**Business Rules**:
- If `conversation_id` is null/omitted, create new conversation
- If `conversation_id` provided, validate it belongs to authenticated user
- Load last 50 messages from conversation history
- user_id extracted from JWT and passed to all MCP tools
- Rate limit: 60 requests per minute per user
- Message stored before agent execution (user message)
- Response stored after agent execution (assistant message)

---

### System Architecture

#### Request Flow

```
┌─────────────┐
│   ChatKit   │
│  (Frontend) │
└──────┬──────┘
       │ POST /api/v1/chat
       │ { message, conversation_id? }
       ▼
┌────────────────────────────────────────────┐
│         FastAPI Backend                    │
│                                            │
│  ┌──────────────────────────────────────┐ │
│  │  1. JWT Validation (auth_service)    │ │
│  │     Extract user_id from token       │ │
│  └──────────────┬───────────────────────┘ │
│                 ▼                          │
│  ┌──────────────────────────────────────┐ │
│  │  2. Conversation Service             │ │
│  │     • Create/validate conversation   │ │
│  │     • Load last 50 messages          │ │
│  │     • Store user message             │ │
│  └──────────────┬───────────────────────┘ │
│                 ▼                          │
│  ┌──────────────────────────────────────┐ │
│  │  3. Chat Service                     │ │
│  │     • Build agent prompt w/ history  │ │
│  │     • Attach MCP tools               │ │
│  │     • Run OpenAI agent               │ │
│  └──────────────┬───────────────────────┘ │
│                 ▼                          │
│  ┌──────────────────────────────────────┐ │
│  │  4. OpenAI Agents SDK                │ │
│  │     • Parse user intent              │ │
│  │     • Select appropriate tool(s)     │ │
│  │     • Execute tool calls             │ │
│  └──────────────┬───────────────────────┘ │
│                 ▼                          │
│  ┌──────────────────────────────────────┐ │
│  │  5. MCP Tools                        │ │
│  │     • add_task(user_id, ...)         │ │
│  │     • list_tasks(user_id, ...)       │ │
│  │     • update_task(user_id, ...)      │ │
│  │     • complete_task(user_id, ...)    │ │
│  │     • delete_task(user_id, ...)      │ │
│  └──────────────┬───────────────────────┘ │
│                 ▼                          │
│  ┌──────────────────────────────────────┐ │
│  │  6. Task Service (Phase II)          │ │
│  │     • CRUD operations on tasks       │ │
│  │     • Filtered by user_id            │ │
│  └──────────────┬───────────────────────┘ │
└─────────────────┼────────────────────────┘
                  ▼
         ┌─────────────────┐
         │  Neon PostgreSQL │
         │                 │
         │  • tasks        │
         │  • conversations│
         │  • messages     │
         └─────────────────┘
```

#### Component Responsibilities

**Frontend (ChatKit)**:
- Render chat UI (messages, input, send button)
- Manage local UI state (typing indicators, loading)
- Call POST /api/v1/chat with user message
- Display assistant responses
- Handle errors gracefully (network, rate limit, validation)

**Backend - Auth Service (Existing)**:
- Validate JWT token
- Extract user_id claim
- Return 401 if token invalid/expired

**Backend - Conversation Service (New)**:
- Create new conversations
- Validate conversation_id belongs to user
- Load conversation history (last 50 messages)
- Store user and assistant messages
- Update conversation.updated_at timestamp

**Backend - Chat Service (New)**:
- Orchestrate agent execution
- Build system prompt: "You are a Todo assistant. Use MCP tools for all actions."
- Append conversation history to prompt
- Attach MCP tools to agent
- Run agent with OpenAI SDK
- Return agent response + tool calls

**Backend - MCP Tools (New)**:
- Define 5 stateless tools: add_task, list_tasks, update_task, complete_task, delete_task
- Each tool receives user_id as first parameter
- Tools call existing task_service methods
- Tools return structured results (success/error + data)

**Backend - Task Service (Existing)**:
- CRUD operations on tasks table
- All queries filtered by user_id
- Returns task objects or error messages

**Database**:
- Persist tasks (existing)
- Persist conversations (new)
- Persist messages (new)
- Indexed for efficient user_id and conversation_id queries

---

### Agent Prompt Design

#### System Prompt

```
You are a Todo assistant helping users manage their tasks through natural language.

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
- List tasks clearly with formatting
```

#### Conversation History Format

Messages loaded from database and formatted as:

```
User: Add a task to buy groceries
Assistant: I've added "buy groceries" to your todo list.
User: What are my tasks?
Assistant: You have 1 task: • buy groceries (incomplete)
User: <current message>
```

Last 50 messages loaded to balance context vs. performance.

---

### Quickstart Guide (quickstart.md)

Will include:
1. **Prerequisites**: Python 3.11+, Node.js 18+, PostgreSQL (or Neon account), OpenAI API key
2. **Environment Setup**: Copy `.env.example`, fill DATABASE_URL, OPENAI_API_KEY, JWT_SECRET
3. **Database Migration**: Run `alembic upgrade head` to create conversation and message tables
4. **Backend Start**: `cd backend && uvicorn src.main:app --reload`
5. **Frontend Start**: `cd frontend && npm run dev`
6. **Test Chat**: Navigate to `http://localhost:3000/chat`, send message "Add task to test chat"
7. **Verify**: Check database for conversation and message records

---

## Phase 1 Completion

After Phase 0 research and Phase 1 design, the following artifacts will be created:

✅ `research.md` - Technology research findings and decisions
✅ `data-model.md` - Conversation and Message entity schemas
✅ `contracts/chat-api.yaml` - OpenAPI specification for chat endpoint
✅ `quickstart.md` - Setup and run instructions
✅ Agent context updated (via update-agent-context.ps1)

**Constitution Check (Post-Design)**: ✅ ALL GATES STILL PASS
- Stateless architecture maintained in design
- MCP tool isolation enforced in architecture
- Progressive architecture respected (builds on Phase II)
- Test requirements documented for tasks phase

---

## Next Steps

**Ready for `/sp.tasks`** command to generate implementation tasks based on this plan.

Tasks will cover:
1. **Phase: Setup** - Database migrations, environment config
2. **Phase: Foundational** - Conversation/Message models, MCP tool definitions
3. **Phase: User Story 1 (P1)** - Create todo via chat
4. **Phase: User Story 2 (P2)** - List todos via chat
5. **Phase: User Story 3 (P3)** - Complete todo via chat
6. **Phase: User Story 4 (P4)** - Update todo via chat
7. **Phase: User Story 5 (P5)** - Delete todo via chat
8. **Phase: User Story 6 (P6)** - Resume conversation
9. **Phase: Polish** - Error handling, rate limiting, observability

Each phase will include tests (contract/integration) written BEFORE implementation per Test-First Discipline (Constitution Principle VI).
