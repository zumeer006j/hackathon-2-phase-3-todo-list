# Tasks: Todo AI Chatbot

**Input**: Design documents from `/specs/001-todo-ai-chatbot/`
**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md, contracts/

**Tests**: Per Test-First Discipline (Constitution Principle VI), tests MUST be written before implementation. All test tasks are marked with ⚠️ to indicate RED-GREEN-REFACTOR requirement.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Web app**: `backend/src/`, `frontend/src/`
- Tasks reference Phase II structure (existing task models/services)

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and environment configuration

- [x] T001 Create `.env.example` files for backend and frontend with required environment variables
- [x] T002 [P] Install Python dependencies: FastAPI, OpenAI SDK, MCP SDK, SQLModel, asyncpg, pyjwt, slowapi in backend/requirements.txt
- [x] T003 [P] Install frontend dependencies: ChatKit React, axios in frontend/package.json
- [x] T004 Configure environment variables in backend/.env: DATABASE_URL, OPENAI_API_KEY, JWT_SECRET
- [x] T005 [P] Configure CORS middleware in backend/src/main.py to allow frontend origin

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [x] T006 Create Alembic migration script for conversations table in backend/alembic/versions/002_add_chat_tables.py
- [x] T007 Create Alembic migration script for messages table in backend/alembic/versions/002_add_chat_tables.py (same migration file)
- [ ] T008 Run database migration: `alembic upgrade head` to create conversations and messages tables
- [x] T009 [P] Create Conversation model with SQLModel in backend/src/models/conversation.py
- [x] T010 [P] Create Message model with SQLModel in backend/src/models/message.py
- [x] T011 [P] Create MCP tool schema for add_task in backend/src/mcp/tools.py
- [x] T012 [P] Create MCP tool schema for list_tasks in backend/src/mcp/tools.py
- [x] T013 [P] Create MCP tool schema for update_task in backend/src/mcp/tools.py
- [x] T014 [P] Create MCP tool schema for complete_task in backend/src/mcp/tools.py
- [x] T015 [P] Create MCP tool schema for delete_task in backend/src/mcp/tools.py
- [x] T016 Initialize MCP server and register all 5 tools in backend/src/mcp/tools.py
- [x] T017 [P] Create ConversationService for CRUD operations in backend/src/services/conversation_service.py
- [x] T018 [P] Implement conversation creation (create_conversation) in backend/src/services/conversation_service.py
- [x] T019 [P] Implement conversation retrieval with user_id validation (get_conversation) in backend/src/services/conversation_service.py
- [x] T020 [P] Implement conversation history loading (last 50 messages) in backend/src/services/conversation_service.py
- [x] T021 [P] Implement message storage (store_message) in backend/src/services/conversation_service.py
- [x] T022 Create JWT authentication dependency (get_current_user) in backend/src/api/dependencies.py
- [x] T023 [P] Create ChatService for agent orchestration in backend/src/services/chat_service.py
- [x] T024 [P] Implement agent prompt builder with system prompt and history formatting in backend/src/services/chat_service.py
- [x] T025 [P] Implement OpenAI agent runner with MCP tools attachment in backend/src/services/chat_service.py
- [x] T026 [P] Implement tool result extraction and formatting in backend/src/services/chat_service.py
- [x] T027 Create chat endpoint POST /api/v1/chat in backend/src/api/chat.py with JWT dependency
- [x] T028 Implement request validation (ChatRequest schema) in backend/src/api/chat.py
- [x] T029 Implement response formatting (ChatResponse schema) in backend/src/api/chat.py
- [x] T030 [P] Add rate limiting decorator (60/minute per user) to chat endpoint in backend/src/api/chat.py
- [x] T031 [P] Add error handling for 400, 401, 404, 429, 500 responses in backend/src/api/chat.py

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Create Todo via Chat (Priority: P1) 🎯 MVP

**Goal**: Enable users to add tasks through natural language

**Independent Test**: Send "Add a task to buy groceries" and verify task created in database with correct user_id

### Tests for User Story 1 ⚠️

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [x] T032 [P] [US1] Contract test for POST /api/v1/chat with add_task intent in tests/contract/test_chat_api.py
- [x] T033 [P] [US1] Integration test for "Add task" user journey in tests/integration/test_chat_flows.py
- [x] T034 [P] [US1] Unit test for add_task MCP tool in tests/unit/test_mcp_tools.py

### Implementation for User Story 1

- [x] T035 [US1] Implement add_task MCP tool function calling task_service.create_task in backend/src/mcp/tools.py
- [x] T036 [US1] Add agent intent recognition for task creation phrases in backend/src/services/chat_service.py
- [x] T037 [US1] Implement natural language title extraction from user message in backend/src/services/chat_service.py
- [x] T038 [US1] Add confirmation response template for task creation in backend/src/services/chat_service.py
- [x] T039 [US1] Handle missing user_id or task title errors gracefully in backend/src/mcp/tools.py
- [x] T040 [US1] Add logging for task creation tool calls in backend/src/services/chat_service.py

**Checkpoint**: At this point, User Story 1 should be fully functional and testable independently

---

## Phase 4: User Story 2 - List and View Todos (Priority: P2)

**Goal**: Enable users to view their tasks through natural language queries

**Independent Test**: Create 3 tasks, then ask "What are my tasks?" and verify response lists all 3

### Tests for User Story 2 ⚠️

- [x] T041 [P] [US2] Contract test for POST /api/v1/chat with list_tasks intent in tests/contract/test_chat_api.py
- [x] T042 [P] [US2] Integration test for "List tasks" user journey in tests/integration/test_chat_flows.py
- [x] T043 [P] [US2] Unit test for list_tasks MCP tool in tests/unit/test_mcp_tools.py

### Implementation for User Story 2

- [x] T044 [US2] Implement list_tasks MCP tool function calling task_service.get_tasks in backend/src/mcp/tools.py
- [x] T045 [US2] Add agent intent recognition for task listing phrases in backend/src/services/chat_service.py
- [x] T046 [US2] Implement status filter extraction (completed/incomplete) from user message in backend/src/services/chat_service.py
- [x] T047 [US2] Add task list formatting (bullet points, status indicators) in backend/src/services/chat_service.py
- [x] T048 [US2] Handle empty task list response gracefully in backend/src/services/chat_service.py
- [x] T049 [US2] Add logging for task listing tool calls in backend/src/services/chat_service.py

**Checkpoint**: At this point, User Stories 1 AND 2 should both work independently

---

## Phase 5: User Story 3 - Complete Todo (Priority: P3)

**Goal**: Enable users to mark tasks as complete through natural language

**Independent Test**: Create task "buy groceries", say "Mark buy groceries as done", verify completed=true in database

### Tests for User Story 3 ⚠️

- [x] T050 [P] [US3] Contract test for POST /api/v1/chat with complete_task intent in tests/contract/test_chat_api.py
- [x] T051 [P] [US3] Integration test for "Complete task" user journey in tests/integration/test_chat_flows.py
- [x] T052 [P] [US3] Unit test for complete_task MCP tool in tests/unit/test_mcp_tools.py

### Implementation for User Story 3

- [x] T053 [US3] Implement complete_task MCP tool function calling task_service.complete_task in backend/src/mcp/tools.py
- [x] T054 [US3] Add agent intent recognition for task completion phrases in backend/src/services/chat_service.py
- [x] T055 [US3] Implement task identifier extraction (by title or ID) from user message in backend/src/services/chat_service.py
- [x] T056 [US3] Add confirmation response template for task completion in backend/src/services/chat_service.py
- [x] T057 [US3] Handle task not found error gracefully with helpful message in backend/src/mcp/tools.py
- [x] T058 [US3] Add logging for task completion tool calls in backend/src/services/chat_service.py

**Checkpoint**: User Stories 1, 2, AND 3 should all work independently

---

## Phase 6: User Story 4 - Update Todo (Priority: P4)

**Goal**: Enable users to modify task title or description through conversation

**Independent Test**: Create task "Buy milk", say "Change 'Buy milk' to 'Buy organic milk'", verify title updated in database

### Tests for User Story 4 ⚠️

- [x] T059 [P] [US4] Contract test for POST /api/v1/chat with update_task intent in tests/contract/test_chat_api.py
- [x] T060 [P] [US4] Integration test for "Update task" user journey in tests/integration/test_chat_flows.py
- [x] T061 [P] [US4] Unit test for update_task MCP tool in tests/unit/test_mcp_tools.py

### Implementation for User Story 4

- [x] T062 [US4] Implement update_task MCP tool function calling task_service.update_task in backend/src/mcp/tools.py
- [x] T063 [US4] Add agent intent recognition for task update phrases in backend/src/services/chat_service.py
- [x] T064 [US4] Implement task identifier and new values extraction from user message in backend/src/services/chat_service.py
- [x] T065 [US4] Add confirmation response template for task updates in backend/src/services/chat_service.py
- [x] T066 [US4] Handle task not found error gracefully in backend/src/mcp/tools.py
- [x] T067 [US4] Add logging for task update tool calls in backend/src/services/chat_service.py

**Checkpoint**: User Stories 1-4 should all work independently

---

## Phase 7: User Story 5 - Delete Todo (Priority: P5)

**Goal**: Enable users to permanently remove tasks through conversation

**Independent Test**: Create task "Old task", say "Delete 'Old task'", verify task no longer in database

### Tests for User Story 5 ⚠️

- [x] T068 [P] [US5] Contract test for POST /api/v1/chat with delete_task intent in tests/contract/test_chat_api.py
- [x] T069 [P] [US5] Integration test for "Delete task" user journey in tests/integration/test_chat_flows.py
- [x] T070 [P] [US5] Unit test for delete_task MCP tool in tests/unit/test_mcp_tools.py

### Implementation for User Story 5

- [x] T071 [US5] Implement delete_task MCP tool function calling task_service.delete_task in backend/src/mcp/tools.py
- [x] T072 [US5] Add agent intent recognition for task deletion phrases in backend/src/services/chat_service.py
- [x] T073 [US5] Implement task identifier extraction for deletion from user message in backend/src/services/chat_service.py
- [x] T074 [US5] Add confirmation response template for task deletion in backend/src/services/chat_service.py
- [x] T075 [US5] Handle task not found error gracefully in backend/src/mcp/tools.py
- [x] T076 [US5] Add logging for task deletion tool calls in backend/src/services/chat_service.py

**Checkpoint**: All CRUD operations (US1-5) should work independently

---

## Phase 8: User Story 6 - Resume Conversation (Priority: P6)

**Goal**: Enable conversation persistence across sessions

**Independent Test**: Start conversation, add task, restart app with same conversation_id, verify history loaded

### Tests for User Story 6 ⚠️

- [x] T077 [P] [US6] Contract test for conversation resumption with existing conversation_id in tests/contract/test_chat_api.py
- [x] T078 [P] [US6] Integration test for "Resume conversation" user journey in tests/integration/test_chat_flows.py
- [x] T079 [P] [US6] Unit test for conversation history loading (last 50 messages) in tests/unit/test_mcp_tools.py

### Implementation for User Story 6

- [x] T080 [US6] Implement conversation_id validation and ownership check in backend/src/services/conversation_service.py
- [x] T081 [US6] Ensure conversation.updated_at timestamp updates on new message in backend/src/services/conversation_service.py
- [x] T082 [US6] Verify stateless behavior: No in-memory conversation state in backend/src/services/chat_service.py
- [x] T083 [US6] Add conversation_id in response for client to persist in backend/src/api/chat.py
- [x] T084 [US6] Handle invalid or expired conversation_id with 404 response in backend/src/api/chat.py
- [x] T085 [US6] Add logging for conversation resumption in backend/src/services/conversation_service.py

**Checkpoint**: All user stories (US1-6) should work independently; stateless architecture validated

---

## Phase 9: Frontend Integration

**Purpose**: Build ChatKit-based UI for chat interface

- [x] T086 [P] Create ChatInterface component with ChatKit in frontend/src/components/ChatInterface.tsx
- [x] T087 [P] Implement custom API adapter for FastAPI backend in frontend/src/services/chatApi.ts
- [x] T088 [P] Add JWT token extraction and Authorization header in frontend/src/services/chatApi.ts
- [x] T089 [P] Create chat page route at /chat in frontend/src/pages/chat.tsx
- [x] T090 [P] Implement message rendering with user/assistant roles in frontend/src/components/ChatInterface.tsx
- [x] T091 [P] Add tool call display (optional, for debugging) in frontend/src/components/ChatInterface.tsx
- [x] T092 [P] Implement error state handling (401, 404, 429, 500) in frontend/src/components/ChatInterface.tsx
- [x] T093 [P] Add loading/typing indicator while waiting for response in frontend/src/components/ChatInterface.tsx
- [x] T094 [P] Implement conversation_id persistence in browser localStorage in frontend/src/services/chatApi.ts
- [ ] T095 Test chat UI with all user stories (US1-6) end-to-end in browser

**Checkpoint**: Full chat interface operational with all features

---

## Phase 10: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [x] T096 [P] Add structured logging with user_id, conversation_id, tool_calls in backend/src/utils/logger.py
- [x] T097 [P] Implement request/response timing metrics in backend/src/api/chat.py
- [x] T098 [P] Add health check endpoint GET /api/v1/health in backend/src/api/health.py
- [x] T099 [P] Create README.md with setup instructions (or update existing)
- [x] T100 [P] Add .env.example files with all required variables and comments
- [x] T101 [P] Implement graceful OpenAI API error handling (rate limits, timeouts) in backend/src/services/chat_service.py
- [x] T102 [P] Add conversation_id enumeration prevention (always filter by user_id) in backend/src/services/conversation_service.py
- [x] T103 [P] Implement tool call timeout (30s) with user-friendly error in backend/src/services/chat_service.py
- [x] T104 [P] Add database connection pooling configuration in backend/src/api/dependencies.py
- [ ] T105 Run quickstart.md validation: Verify all setup steps work for new developer

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phases 3-8)**: All depend on Foundational phase completion
  - User stories can then proceed in parallel (if staffed)
  - Or sequentially in priority order (P1 → P2 → P3 → P4 → P5 → P6)
- **Frontend Integration (Phase 9)**: Depends on at least US1 (P1) backend completion
- **Polish (Phase 10)**: Depends on all desired user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 2 (P2)**: Can start after Foundational (Phase 2) - Independent of US1 (can implement in parallel)
- **User Story 3 (P3)**: Can start after Foundational (Phase 2) - Independent of US1/US2
- **User Story 4 (P4)**: Can start after Foundational (Phase 2) - Independent of US1/US2/US3
- **User Story 5 (P5)**: Can start after Foundational (Phase 2) - Independent of US1/US2/US3/US4
- **User Story 6 (P6)**: Can start after Foundational (Phase 2) - Independent of all other stories (tests conversation persistence)

### Within Each User Story

- **RED phase**: Tests MUST be written and FAIL before implementation (T032-T034, T041-T043, etc.)
- **GREEN phase**: Implementation tasks to make tests pass (T035-T040, T044-T049, etc.)
- **REFACTOR phase**: Optional cleanup after tests pass (included in implementation tasks)
- All tasks marked [P] within a story can run in parallel (different files)
- Tasks without [P] have dependencies (e.g., T037 depends on T036)

### Parallel Opportunities

- **Setup (Phase 1)**: T002, T003, T005 can run in parallel
- **Foundational (Phase 2)**: Many tasks marked [P] can run in parallel
  - T009, T010 (models)
  - T011-T015 (MCP schemas)
  - T017-T021 (conversation service methods)
  - T023-T026 (chat service methods)
  - T030, T031 (error handling, rate limiting)
- **Within Each User Story**: All test tasks marked [P] can run in parallel
- **Different User Stories**: US1-US6 can be worked on in parallel by different team members after Foundational completes
- **Frontend Integration (Phase 9)**: All tasks marked [P] can run in parallel
- **Polish (Phase 10)**: All tasks marked [P] can run in parallel

---

## Parallel Example: User Story 1 (P1)

```bash
# Launch all tests for User Story 1 together (RED phase):
Task: "Contract test for POST /api/v1/chat with add_task intent" (T032)
Task: "Integration test for Add task user journey" (T033)
Task: "Unit test for add_task MCP tool" (T034)

# After tests written and failing, implement in parallel where possible:
# (Some tasks have dependencies, so not all can be truly parallel)
Task: "Implement add_task MCP tool function" (T035)
Task: "Add logging for task creation tool calls" (T040)  # Independent
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup (T001-T005)
2. Complete Phase 2: Foundational (T006-T031) - CRITICAL - blocks all stories
3. Complete Phase 3: User Story 1 (T032-T040)
4. **STOP and VALIDATE**: Test User Story 1 independently
   - Send "Add a task to buy groceries"
   - Verify task in database
   - Verify response confirmation
5. Deploy/demo if ready

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add User Story 1 (T032-T040) → Test independently → Deploy/Demo (MVP!)
3. Add User Story 2 (T041-T049) → Test independently → Deploy/Demo
4. Add User Story 3 (T050-T058) → Test independently → Deploy/Demo
5. Add User Story 4 (T059-T067) → Test independently → Deploy/Demo
6. Add User Story 5 (T068-T076) → Test independently → Deploy/Demo
7. Add User Story 6 (T077-T085) → Test independently → Deploy/Demo
8. Add Frontend (T086-T095) → Test end-to-end → Deploy/Demo
9. Each story adds value without breaking previous stories

### Parallel Team Strategy

With multiple developers:

1. Team completes Setup + Foundational together (T001-T031)
2. Once Foundational is done:
   - Developer A: User Story 1 (T032-T040)
   - Developer B: User Story 2 (T041-T049)
   - Developer C: User Story 3 (T050-T058)
   - Developer D: User Story 4 (T059-T067)
   - Developer E: User Story 5 (T068-T076)
   - Developer F: User Story 6 (T077-T085)
3. Stories complete and integrate independently
4. Frontend developer(s) work on Phase 9 after US1 backend complete
5. All developers contribute to Polish (Phase 10) after their stories complete

---

## Notes

- **[P] tasks** = different files, no dependencies on incomplete tasks
- **[Story] label** maps task to specific user story for traceability
- **Each user story** should be independently completable and testable
- **⚠️ Test tasks** MUST be completed (RED) before implementation (GREEN)
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- Avoid: vague tasks, same file conflicts, cross-story dependencies that break independence

---

## Test-First Discipline (Constitution Principle VI)

All test tasks (marked ⚠️) MUST follow RED-GREEN-REFACTOR cycle:

1. **RED Phase**: Write test, run it, verify it FAILS
2. **GREEN Phase**: Implement feature to make test pass
3. **REFACTOR Phase**: Clean up code while keeping tests green

**Test Coverage**:
- **Contract Tests** (tests/contract/): Verify API endpoint contracts
- **Integration Tests** (tests/integration/): Verify end-to-end user journeys
- **Unit Tests** (tests/unit/): Verify MCP tool and service logic

**Test Execution**:
```bash
# Run all tests
pytest tests/

# Run specific test type
pytest tests/contract/
pytest tests/integration/
pytest tests/unit/

# Run tests for specific user story
pytest tests/ -k "test_chat" -k "US1"
```

---

## Task Count Summary

- **Total Tasks**: 105
- **Phase 1 (Setup)**: 5 tasks
- **Phase 2 (Foundational)**: 26 tasks
- **Phase 3 (US1)**: 9 tasks (3 tests + 6 implementation)
- **Phase 4 (US2)**: 9 tasks (3 tests + 6 implementation)
- **Phase 5 (US3)**: 9 tasks (3 tests + 6 implementation)
- **Phase 6 (US4)**: 9 tasks (3 tests + 6 implementation)
- **Phase 7 (US5)**: 9 tasks (3 tests + 6 implementation)
- **Phase 8 (US6)**: 9 tasks (3 tests + 6 implementation)
- **Phase 9 (Frontend)**: 10 tasks
- **Phase 10 (Polish)**: 10 tasks

**Parallel Opportunities**: 60+ tasks marked [P] can run in parallel with proper team coordination

**MVP Scope**: Phases 1-3 (40 tasks) = Core chat with task creation capability

---

## Ready for Implementation

All tasks defined with:
✅ Clear task IDs (T001-T105)
✅ Parallel markers ([P]) where applicable
✅ User story labels ([US1]-[US6]) for traceability
✅ Exact file paths for each task
✅ Test-first discipline enforced (⚠️ markers)
✅ Independent testability per user story
✅ Constitutional compliance (all 6 principles)

**Next Step**: Begin implementation following task order, starting with Phase 1 (Setup).
