---
id: 002
title: Todo AI Chatbot Implementation Plan
stage: plan
date: 2026-02-05
surface: agent
model: claude-sonnet-4-5-20250929
feature: 001-todo-ai-chatbot
branch: 001-todo-ai-chatbot
user: Zumeer006j
command: /sp.plan
labels: ["plan", "architecture", "mcp", "openai-agents", "stateless"]
links:
  spec: specs/001-todo-ai-chatbot/spec.md
  ticket: null
  adr: null
  pr: null
files:
  - specs/001-todo-ai-chatbot/plan.md
  - specs/001-todo-ai-chatbot/research.md
  - specs/001-todo-ai-chatbot/data-model.md
  - specs/001-todo-ai-chatbot/contracts/chat-api.yaml
  - specs/001-todo-ai-chatbot/quickstart.md
tests:
  - Constitution Check validation (all 6 principles passed)
---

## Prompt

```text
Phase III – Todo AI Chatbot

Goal
Stateless AI chat using FastAPI + OpenAI Agents + MCP + PostgreSQL.

Architecture

ChatKit
→ POST /api/{user_id}/chat
→ OpenAI Agent
→ MCP Tools
→ Neon DB

Frontend
- Send user prompt
- Render reply

Backend
- Verify JWT
- Load history
- Build agent prompt
- Run agent
- Attach MCP tools
- Store messages
- Return response

Server keeps NO state.

Agent
System:
"You are a Todo assistant. Use MCP tools for all actions."

Agent selects tools and replies.

MCP

add_task
list_tasks
update_task
complete_task
delete_task

Tools are stateless. Tools write DB.

Database

tasks
conversations
messages

Flow

1. User prompt
2. Load history
3. Run agent
4. Tool calls
5. Persist DB
6. Return response

Security

JWT required. Filter by user_id.

Done when

✓ Chat CRUD works
✓ MCP tools work
✓ Backend stateless
✓ Conversations persist
```

## Response snapshot

Created comprehensive implementation plan with full system architecture, data model, API contracts, research findings, and quickstart guide.

**Plan Structure**:
- **Summary**: Stateless AI chatbot using OpenAI Agents SDK + MCP tools
- **Technical Context**: Python 3.11+, FastAPI, OpenAI SDK, MCP SDK, SQLModel, Neon PostgreSQL, ChatKit React
- **Constitution Check**: ✅ ALL 6 PRINCIPLES PASSED
  - Spec Before Code ✅
  - Deterministic Development ✅
  - AI-Native First ✅ (MCP tools exclusive)
  - Progressive Architecture ✅ (Phase III builds on I & II)
  - Cloud-Native Design ✅ (stateless, externalized state)
  - Test-First Discipline ✅ (documented for tasks phase)
- **Project Structure**: Web app (frontend + backend), extends Phase II
- **Phase 0 Research**: 5 research areas completed
  - OpenAI Agents SDK integration patterns
  - MCP SDK Python implementation
  - ChatKit frontend setup
  - Stateless conversation management (load last 50 messages)
  - JWT security and user isolation
- **Phase 1 Design**: Complete data model, API contracts, architecture
  - **Data Model**: Conversation and Message entities with full schema, indexes, migrations
  - **API Contract**: POST /api/v1/chat with full OpenAPI spec, error handling, rate limiting
  - **System Architecture**: Request flow diagram, component responsibilities, agent prompt design
  - **Quickstart Guide**: Full setup instructions with troubleshooting

**Key Architectural Decisions**:
1. **Stateless Backend**: Load history from DB on each request, no in-memory state
2. **MCP Tool Isolation**: Agent NEVER touches DB directly, only via tools
3. **Conversation History**: Last 50 messages loaded for performance/context balance
4. **Rate Limiting**: 60 requests per minute per user
5. **JWT User Isolation**: All queries filtered by user_id from token
6. **Tool Results Storage**: tool_calls stored in messages for debugging
7. **Agent System Prompt**: Explicit rules to use tools only, never fabricate data

**Artifacts Created**:
1. `plan.md` - 553 lines, complete implementation plan
2. `research.md` - Technology research with decisions, rationales, alternatives
3. `data-model.md` - Full database schema, SQLModel definitions, migration script
4. `contracts/chat-api.yaml` - OpenAPI 3.0 specification for chat endpoint
5. `quickstart.md` - Setup guide with prerequisites, steps, troubleshooting

**Request Flow Architecture**:
```
ChatKit → POST /api/v1/chat
  ↓
JWT Validation (auth_service)
  ↓
Conversation Service (load history, store messages)
  ↓
Chat Service (build prompt, run agent)
  ↓
OpenAI Agent (select tools)
  ↓
MCP Tools (add/list/update/complete/delete tasks)
  ↓
Task Service (Phase II CRUD operations)
  ↓
Neon PostgreSQL (tasks, conversations, messages)
```

**Database Schema**:
- **conversations**: id, user_id, created_at, updated_at
- **messages**: id, conversation_id, user_id, role, content, tool_calls, created_at
- **tasks**: (existing from Phase II, accessed via MCP tools)
- **Indexes**: Optimized for user_id filtering and chronological queries

**Constitutional Compliance**:
- No violations
- Design enforces all 6 core principles
- Complexity tracking table empty (no exceptions needed)

## Outcome

- ✅ Impact: Complete architectural design for stateless AI chatbot with MCP tool isolation, ready for task breakdown
- 🧪 Tests: Test requirements documented for tasks phase (contract, integration, unit tests)
- 📁 Files:
  - specs/001-todo-ai-chatbot/plan.md (complete implementation plan)
  - specs/001-todo-ai-chatbot/research.md (technology research)
  - specs/001-todo-ai-chatbot/data-model.md (database schema design)
  - specs/001-todo-ai-chatbot/contracts/chat-api.yaml (OpenAPI specification)
  - specs/001-todo-ai-chatbot/quickstart.md (setup and run guide)
- 🔁 Next prompts:
  - Run `/sp.tasks` to generate implementation tasks based on this plan
  - Tasks will cover: Setup, Foundational (models/tools), User Stories 1-6 (P1-P6), Polish
  - Each phase includes tests written BEFORE implementation (TDD)
  - Agent context will be updated automatically after tasks generation
- 🧠 Reflection: Architecture successfully enforces constitutional principles - stateless design, MCP tool isolation, and progressive architecture maintained. Plan provides clear implementation roadmap with no ambiguity.

## Evaluation notes (flywheel)

- Failure modes observed: None (plan complete and validated)
- Graders run and results (PASS/FAIL): Constitution Check PASS - all 6 principles satisfied, no violations
- Prompt variant (if applicable): Standard /sp.plan workflow with Phase 0 research + Phase 1 design
- Next experiment (smallest change to try): Monitor `/sp.tasks` execution to validate plan provides sufficient detail for task generation without requiring additional clarifications
