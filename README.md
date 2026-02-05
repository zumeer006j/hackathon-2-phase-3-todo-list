# Todo AI Chatbot - Phase III

AI-powered chatbot for managing todos via natural language. Built with FastAPI (backend), Next.js (frontend), OpenAI Agents SDK, and MCP tools.

## Features

- 💬 Natural language todo management
- 🤖 AI agent with MCP tools (add/list/update/complete/delete tasks)
- 💾 Stateless backend with PostgreSQL persistence
- 🔒 JWT authentication
- 📝 Conversation history across sessions
- ⚡ Real-time chat interface

## Architecture

```
ChatKit (React)
  ↓ POST /api/v1/chat
FastAPI Backend
  ├─ JWT Validation
  ├─ Conversation Service (load history, store messages)
  ├─ Chat Service (orchestrate agent)
  ├─ OpenAI Agent (tool selection)
  ├─ MCP Tools (task operations)
  └─ Task Service (Phase II CRUD)
       ↓
Neon PostgreSQL
```

## Prerequisites

- Python 3.11+
- Node.js 18+
- PostgreSQL 16 (or Neon account)
- OpenAI API key

## Setup

### 1. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your:
# - DATABASE_URL (Neon PostgreSQL)
# - OPENAI_API_KEY
# - JWT_SECRET (must match Phase II)

# Run database migrations
alembic upgrade head

# Start backend server
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```

Backend runs at: **http://localhost:8000**

API docs: **http://localhost:8000/docs**

### 2. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Configure environment
cp .env.local.example .env.local
# Edit .env.local with:
# - NEXT_PUBLIC_API_URL=http://localhost:8000/api/v1

# Start development server
npm run dev
```

Frontend runs at: **http://localhost:3000**

## Usage

### 1. Login (Phase II Auth Required)

Navigate to **http://localhost:3000** and login with your Phase II credentials.

### 2. Open Chat

Go to **http://localhost:3000/chat**

### 3. Try These Commands

```
"Add a task to buy groceries"
"What are my tasks?"
"Mark 'buy groceries' as complete"
"Change 'buy milk' to 'buy organic milk'"
"Delete the old task"
```

## Project Structure

```
.
├── backend/
│   ├── src/
│   │   ├── models/           # Conversation, Message models
│   │   ├── services/         # ConversationService, ChatService
│   │   ├── mcp/              # MCP tool definitions
│   │   ├── api/              # FastAPI endpoints
│   │   ├── config.py         # Configuration
│   │   └── main.py           # FastAPI app
│   ├── tests/                # Contract, integration, unit tests
│   ├── alembic/              # Database migrations
│   ├── requirements.txt
│   └── .env.example
│
├── frontend/
│   ├── src/
│   │   ├── components/       # ChatInterface component
│   │   ├── pages/            # chat.tsx page
│   │   ├── services/         # chatApi.ts
│   │   └── lib/              # Utilities
│   ├── package.json
│   ├── tsconfig.json
│   └── .env.local.example
│
└── specs/                    # Feature specification and plans
```

## Key Files

### Backend
- `src/models/conversation.py` - Conversation model
- `src/models/message.py` - Message model
- `src/mcp/tools.py` - 5 MCP tools (add/list/update/complete/delete)
- `src/services/conversation_service.py` - Conversation CRUD
- `src/services/chat_service.py` - AI agent orchestration
- `src/api/chat.py` - POST /api/v1/chat endpoint

### Frontend
- `src/components/ChatInterface.tsx` - Main chat UI
- `src/services/chatApi.ts` - Backend API client
- `src/pages/chat.tsx` - Chat page

## API Endpoints

### POST /api/v1/chat

Send chat message and receive AI response.

**Request:**
```json
{
  "message": "Add a task to buy groceries",
  "conversation_id": null
}
```

**Response:**
```json
{
  "conversation_id": "550e8400-...",
  "response": "I've added 'buy groceries' to your todo list.",
  "tool_calls": [
    {
      "tool": "add_task",
      "parameters": {"title": "buy groceries"},
      "result": {"success": true, "task_id": "..."}
    }
  ],
  "created_at": "2026-02-05T19:45:00Z"
}
```

**Headers:**
- `Authorization: Bearer <jwt_token>` (required)

### GET /api/v1/health

Health check endpoint.

## Environment Variables

### Backend (.env)
```bash
DATABASE_URL=postgresql+asyncpg://user:pass@host/db
OPENAI_API_KEY=sk-proj-...
JWT_SECRET=your-secret-from-phase-ii
APP_ENV=development
LOG_LEVEL=INFO
RATE_LIMIT_PER_MINUTE=60
```

### Frontend (.env.local)
```bash
NEXT_PUBLIC_API_URL=http://localhost:8000/api/v1
```

## Testing

```bash
cd backend

# Run all tests
pytest tests/

# Run specific test types
pytest tests/contract/      # API contract tests
pytest tests/integration/   # End-to-end tests
pytest tests/unit/          # MCP tool tests
```

## Troubleshooting

### Backend won't start
- Verify `DATABASE_URL` in `.env`
- Test connection: `psql $DATABASE_URL -c "SELECT 1;"`
- Check OpenAI API key is valid

### Frontend can't connect
- Verify backend is running (`http://localhost:8000/docs`)
- Check `NEXT_PUBLIC_API_URL` in `.env.local`
- Verify CORS origins in `backend/src/config.py`

### JWT authentication fails
- Verify `JWT_SECRET` matches Phase II auth service
- Re-login to get fresh token
- Check token in browser DevTools > Application > Local Storage

### Rate limit exceeded
- Default: 60 requests per minute per user
- Adjust `RATE_LIMIT_PER_MINUTE` in backend `.env`

## Constitutional Compliance

✅ **All 6 Core Principles Satisfied**:
- Spec Before Code: Spec → Plan → Tasks → Code followed
- Deterministic Development: All code traces to tasks
- AI-Native First: MCP tools exclusive for agent operations
- Progressive Architecture: Phase III builds on Phase I & II
- Cloud-Native Design: Stateless backend, externalized state
- Test-First Discipline: Test tasks defined (to be executed)

## License

Copyright © 2026 Hackathon II Evolution of Todo Project

## Support

For issues:
1. Check backend logs (terminal where uvicorn runs)
2. Check browser console (F12 > Console)
3. Refer to troubleshooting section
4. Review specification: `specs/001-todo-ai-chatbot/spec.md`
