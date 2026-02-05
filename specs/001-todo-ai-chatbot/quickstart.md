# Quickstart Guide: Todo AI Chatbot

**Feature**: Todo AI Chatbot (Phase III)
**Last Updated**: 2026-02-05

This guide will help you set up and run the Todo AI Chatbot locally for development.

---

## Prerequisites

Before starting, ensure you have:

- **Python 3.11 or later** ([Download](https://www.python.org/downloads/))
- **Node.js 18 or later** ([Download](https://nodejs.org/))
- **PostgreSQL 16** (local install) OR **Neon account** ([Sign up](https://neon.tech/))
- **OpenAI API key** ([Get one](https://platform.openai.com/api-keys))
- **Phase II completed**: Existing task CRUD APIs and Better Auth JWT

---

## Step 1: Environment Setup

### 1.1 Clone Repository (if not already done)

```bash
git clone <repo-url>
cd <repo-directory>
git checkout 001-todo-ai-chatbot
```

### 1.2 Backend Environment Variables

Create `backend/.env` file:

```bash
cd backend
cp .env.example .env
```

Edit `backend/.env` with your configuration:

```env
# Database (Neon PostgreSQL recommended)
DATABASE_URL=postgresql+asyncpg://user:password@ep-cool-name-123456.us-east-2.aws.neon.tech/dbname?sslmode=require

# OpenAI API
OPENAI_API_KEY=sk-proj-...your-key-here

# Authentication (from Phase II Better Auth)
JWT_SECRET=your-jwt-secret-from-phase-ii

# Application
APP_ENV=development
LOG_LEVEL=INFO

# Rate Limiting
RATE_LIMIT_PER_MINUTE=60
```

**Important Notes**:
- `JWT_SECRET` MUST match the secret from Phase II's auth service
- `DATABASE_URL` should use `postgresql+asyncpg://` scheme for async support
- `OPENAI_API_KEY` requires billing enabled (chat.completions API)

### 1.3 Frontend Environment Variables

Create `frontend/.env.local` file:

```bash
cd frontend
cp .env.example .env.local
```

Edit `frontend/.env.local`:

```env
NEXT_PUBLIC_API_URL=http://localhost:8000/api/v1
NEXT_PUBLIC_CHATKIT_API_KEY=your-chatkit-key  # If required by ChatKit
```

---

## Step 2: Database Setup

### 2.1 Create Database (if using local PostgreSQL)

```bash
createdb todo_app
```

**OR** use your Neon database (already created when you signed up).

### 2.2 Run Migrations

Apply database migrations to create conversations and messages tables:

```bash
cd backend
alembic upgrade head
```

Expected output:
```
INFO  [alembic.runtime.migration] Running upgrade 001 -> 002, add_chat_tables
```

### 2.3 Verify Tables

Connect to your database and verify tables exist:

```bash
psql $DATABASE_URL -c "\dt"
```

You should see:
- `tasks` (from Phase II)
- `conversations` (new)
- `messages` (new)

---

## Step 3: Install Dependencies

### 3.1 Backend Dependencies

```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

**Key packages installed**:
- `fastapi[all]` - Web framework
- `sqlmodel` - ORM with Pydantic validation
- `asyncpg` - Async PostgreSQL driver
- `openai` - OpenAI Python SDK
- `mcp-sdk-python` - MCP tool definitions
- `pyjwt` - JWT token validation
- `slowapi` - Rate limiting
- `alembic` - Database migrations

### 3.2 Frontend Dependencies

```bash
cd frontend
npm install
```

**Key packages installed**:
- `next` - React framework
- `@openai/chatkit-react` - Chat UI components
- `better-auth-client` - Auth client (from Phase II)
- `axios` - HTTP client

---

## Step 4: Start Services

### 4.1 Start Backend Server

```bash
cd backend
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```

Expected output:
```
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
INFO:     Started reloader process [12345] using StatReload
INFO:     Started server process [12346]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
```

Backend now running at: **http://localhost:8000**

API documentation available at: **http://localhost:8000/docs** (Swagger UI)

### 4.2 Start Frontend Server

Open a **new terminal**:

```bash
cd frontend
npm run dev
```

Expected output:
```
ready - started server on 0.0.0.0:3000, url: http://localhost:3000
```

Frontend now running at: **http://localhost:3000**

---

## Step 5: Test the Chat

### 5.1 Login (Phase II Auth Required)

1. Navigate to **http://localhost:3000**
2. Login with your Phase II credentials
3. Verify JWT token is stored (check browser DevTools > Application > Local Storage)

### 5.2 Navigate to Chat Interface

Go to **http://localhost:3000/chat**

You should see:
- ChatKit interface with message history (empty on first visit)
- Input field at bottom: "Ask me to manage your todos..."
- Send button

### 5.3 Test Task Creation

Send message:
```
Add a task to buy groceries
```

Expected response:
```
I've added "buy groceries" to your todo list.
```

### 5.4 Test Task Listing

Send message:
```
What are my tasks?
```

Expected response:
```
You have 1 task:
• buy groceries (incomplete)
```

### 5.5 Verify Database

Check that conversation and messages were stored:

```bash
psql $DATABASE_URL -c "SELECT * FROM conversations LIMIT 1;"
psql $DATABASE_URL -c "SELECT id, role, content FROM messages ORDER BY created_at LIMIT 5;"
```

You should see:
- 1 conversation record with your user_id
- 4 message records (2 user messages + 2 assistant responses)

---

## Step 6: Test Conversation Persistence

### 6.1 Close Browser Tab

Close the chat tab (or restart browser entirely).

### 6.2 Reopen Chat

Navigate to **http://localhost:3000/chat** again.

### 6.3 Verify History

You should see previous messages loaded from database:
- "Add a task to buy groceries"
- "I've added 'buy groceries' to your todo list."
- "What are my tasks?"
- "You have 1 task: • buy groceries (incomplete)"

### 6.4 Continue Conversation

Send message:
```
Mark buy groceries as complete
```

Expected response:
```
I've marked "buy groceries" as completed.
```

**Stateless verified**: Backend loaded history from DB, not memory.

---

## Step 7: Test Error Handling

### 7.1 Test Invalid JWT

1. Open browser DevTools > Application > Local Storage
2. Modify the JWT token to invalid value
3. Try sending a message

Expected: **401 Unauthorized** error displayed in chat

### 7.2 Test Rate Limiting

Send 61 messages rapidly (or use script):

```bash
for i in {1..61}; do
  curl -X POST http://localhost:8000/api/v1/chat \
    -H "Authorization: Bearer $JWT_TOKEN" \
    -H "Content-Type: application/json" \
    -d "{\"message\": \"Test message $i\"}"
done
```

Expected: Last request returns **429 Too Many Requests**

### 7.3 Test Empty Message

Try sending empty message in chat UI.

Expected: Input validation prevents send, or backend returns **400 Bad Request**

---

## Troubleshooting

### Backend fails to start

**Error**: `ModuleNotFoundError: No module named 'fastapi'`

**Solution**: Ensure virtual environment activated and dependencies installed:
```bash
source venv/bin/activate
pip install -r requirements.txt
```

---

### Database connection fails

**Error**: `sqlalchemy.exc.OperationalError: could not connect to server`

**Solution**:
1. Verify `DATABASE_URL` in `.env` is correct
2. Test connection: `psql $DATABASE_URL -c "SELECT 1;"`
3. For Neon: Ensure IP allowlist includes your IP (or set to `0.0.0.0/0` for dev)

---

### OpenAI API errors

**Error**: `openai.error.AuthenticationError: Invalid API key`

**Solution**:
1. Verify `OPENAI_API_KEY` in `.env` starts with `sk-proj-` or `sk-`
2. Check key is active at https://platform.openai.com/api-keys
3. Ensure billing enabled on OpenAI account

**Error**: `openai.error.RateLimitError: Rate limit exceeded`

**Solution**: You've exceeded OpenAI's rate limits. Wait 60 seconds or upgrade plan.

---

### JWT token invalid

**Error**: `401 Unauthorized: Invalid token`

**Solution**:
1. Verify `JWT_SECRET` matches Phase II auth service
2. Re-login to get fresh token
3. Check token expiration (default: 24 hours)

---

### Chat UI not loading

**Error**: Blank page at http://localhost:3000/chat

**Solution**:
1. Check browser console for errors
2. Verify `NEXT_PUBLIC_API_URL` in `frontend/.env.local`
3. Ensure backend is running (http://localhost:8000/docs should load)

---

## Development Workflow

### Run tests

```bash
cd backend
pytest tests/

# Specific test types
pytest tests/contract/  # API contract tests
pytest tests/integration/  # End-to-end tests
pytest tests/unit/  # MCP tool unit tests
```

### Watch logs

Backend logs in terminal where uvicorn is running.

Enable debug logs:
```bash
# Edit backend/.env
LOG_LEVEL=DEBUG
```

### Database migrations

Create new migration:
```bash
cd backend
alembic revision --autogenerate -m "description"
```

Apply migrations:
```bash
alembic upgrade head
```

Rollback:
```bash
alembic downgrade -1
```

---

## Next Steps

- **Implement features**: Follow `tasks.md` (generated by `/sp.tasks` command)
- **Run tests**: Verify contract and integration tests pass
- **Add logging**: Instrument code with structured logging
- **Deploy**: Phase IV will containerize with Docker + Kubernetes

---

## Useful Commands Cheat Sheet

```bash
# Start backend with auto-reload
cd backend && uvicorn src.main:app --reload

# Start frontend dev server
cd frontend && npm run dev

# Run all backend tests
cd backend && pytest

# Apply database migrations
cd backend && alembic upgrade head

# Check API docs
open http://localhost:8000/docs

# Check conversation records
psql $DATABASE_URL -c "SELECT * FROM conversations;"

# Check message records
psql $DATABASE_URL -c "SELECT role, content FROM messages ORDER BY created_at;"
```

---

## Support

For issues or questions:
1. Check error logs (backend terminal output)
2. Review troubleshooting section above
3. Check OpenAPI docs at http://localhost:8000/docs
4. Refer to `plan.md` for architecture details

---

**Setup complete!** You now have a working AI chatbot for managing todos via natural language.
