# Data Model: Todo AI Chatbot

**Phase**: 1 (Design)
**Date**: 2026-02-05
**Feature**: Todo AI Chatbot
**Purpose**: Define database schema for conversation persistence

---

## Overview

This feature introduces two new entities (Conversation and Message) to support AI chat functionality. The existing Task entity from Phase II is reused via MCP tools.

---

## Entity: Conversation

### Purpose
Represents a chat session between a user and the AI assistant. Conversations persist across sessions, enabling users to resume previous interactions.

### Schema

```sql
CREATE TABLE conversations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id VARCHAR(255) NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_conversations_user_updated
    ON conversations(user_id, updated_at DESC);
```

### Fields

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| `id` | UUID | PRIMARY KEY, NOT NULL, DEFAULT gen_random_uuid() | Unique conversation identifier |
| `user_id` | VARCHAR(255) | NOT NULL, INDEXED | Owner of conversation (from JWT token) |
| `created_at` | TIMESTAMP WITH TIME ZONE | NOT NULL, DEFAULT NOW() | When conversation started |
| `updated_at` | TIMESTAMP WITH TIME ZONE | NOT NULL, DEFAULT NOW() | Last message timestamp |

### Relationships
- **One-to-Many with Message**: A conversation contains zero or more messages
- **Conceptual Many-to-One with User**: user_id references user (User entity not modeled in Phase III)

### Validation Rules
1. `user_id` MUST match JWT claim on all read/write operations
2. `user_id` MUST NOT be empty or null
3. `updated_at` MUST be greater than or equal to `created_at`
4. `updated_at` MUST be updated whenever a new message is added

### State Transitions
```
CREATE (no messages) → ACTIVE (has messages) → ARCHIVED (future: soft delete)
```

Currently: All conversations are ACTIVE (no archiving in Phase III)

### Business Rules
- New conversation created when client sends message without conversation_id
- Conversation ownership validated on every request (user_id from JWT must match)
- Empty conversations (zero messages) are invalid after creation (ephemeral state)

### SQLModel Definition

```python
from sqlmodel import Field, SQLModel, Relationship
from datetime import datetime
from uuid import UUID, uuid4
from typing import List, Optional

class Conversation(SQLModel, table=True):
    __tablename__ = "conversations"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    user_id: str = Field(index=True, max_length=255, nullable=False)
    created_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)
    updated_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)

    # Relationship
    messages: List["Message"] = Relationship(back_populates="conversation")

    def touch(self) -> None:
        """Update updated_at timestamp."""
        self.updated_at = datetime.utcnow()
```

---

## Entity: Message

### Purpose
Represents a single turn in a conversation, sent by either the user or the AI assistant. Messages are immutable once created.

### Schema

```sql
CREATE TABLE messages (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    conversation_id UUID NOT NULL REFERENCES conversations(id) ON DELETE CASCADE,
    user_id VARCHAR(255) NOT NULL,
    role VARCHAR(20) NOT NULL CHECK (role IN ('user', 'assistant')),
    content TEXT NOT NULL CHECK (LENGTH(content) > 0),
    tool_calls JSONB NULL,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_messages_conversation_created
    ON messages(conversation_id, created_at ASC);

CREATE INDEX idx_messages_user_created
    ON messages(user_id, created_at DESC);
```

### Fields

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| `id` | UUID | PRIMARY KEY, NOT NULL, DEFAULT gen_random_uuid() | Unique message identifier |
| `conversation_id` | UUID | FOREIGN KEY (conversations.id), NOT NULL, INDEXED, ON DELETE CASCADE | Parent conversation |
| `user_id` | VARCHAR(255) | NOT NULL, INDEXED | Owner (for query filtering, denormalized from conversation) |
| `role` | VARCHAR(20) | NOT NULL, CHECK (role IN ('user', 'assistant')) | Message sender |
| `content` | TEXT | NOT NULL, CHECK (LENGTH(content) > 0) | Message text content |
| `tool_calls` | JSONB | NULL | Array of tool calls made by assistant (debugging) |
| `created_at` | TIMESTAMP WITH TIME ZONE | NOT NULL, DEFAULT NOW() | When message was created |

### Relationships
- **Many-to-One with Conversation**: A message belongs to exactly one conversation

### Validation Rules
1. `conversation_id` MUST reference existing conversation
2. `user_id` MUST match parent conversation.user_id (referential integrity)
3. `role` MUST be either "user" or "assistant"
4. `content` MUST NOT be empty string or whitespace-only
5. `tool_calls` MUST be NULL when role = "user"
6. `tool_calls` MAY be NULL when role = "assistant" (assistant didn't call tools)
7. `tool_calls` format (when present): `[{"tool": string, "parameters": object, "result": object}]`

### State Transitions
Messages are immutable after creation. No state transitions.

### Business Rules
- User messages stored BEFORE agent execution (preserves input even if agent fails)
- Assistant messages stored AFTER agent execution (includes tool call results)
- Message history loaded in chronological order (ORDER BY created_at ASC)
- Last 50 messages per conversation loaded for agent context (performance optimization)
- tool_calls stored for debugging/audit purposes but NOT included in agent prompt

### SQLModel Definition

```python
from sqlmodel import Field, SQLModel, Relationship, Column
from sqlalchemy.dialects.postgresql import JSONB
from datetime import datetime
from uuid import UUID, uuid4
from typing import Optional, Literal
from pydantic import validator

class Message(SQLModel, table=True):
    __tablename__ = "messages"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    conversation_id: UUID = Field(foreign_key="conversations.id", index=True, nullable=False)
    user_id: str = Field(index=True, max_length=255, nullable=False)
    role: Literal["user", "assistant"] = Field(nullable=False)
    content: str = Field(nullable=False)
    tool_calls: Optional[dict] = Field(default=None, sa_column=Column(JSONB))
    created_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)

    # Relationship
    conversation: Optional[Conversation] = Relationship(back_populates="messages")

    @validator("content")
    def content_not_empty(cls, v):
        if not v or not v.strip():
            raise ValueError("Message content cannot be empty")
        return v

    @validator("tool_calls")
    def tool_calls_only_for_assistant(cls, v, values):
        if v is not None and values.get("role") == "user":
            raise ValueError("User messages cannot have tool_calls")
        return v
```

---

## Entity: Task (Existing from Phase II)

### Purpose
Represents a todo item. Existing entity from Phase II; no schema changes needed.

### Schema (Reference)

```sql
CREATE TABLE tasks (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id VARCHAR(255) NOT NULL,
    title VARCHAR(500) NOT NULL,
    description TEXT NULL,
    completed BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_tasks_user_completed
    ON tasks(user_id, completed);
```

### MCP Tool Integration

The AI agent interacts with tasks exclusively through MCP tools, which wrap existing task_service operations:

| MCP Tool | Service Method | Description |
|----------|----------------|-------------|
| `add_task(user_id, title, description?)` | `task_service.create_task()` | Create new task |
| `list_tasks(user_id, status?)` | `task_service.get_tasks()` | List user's tasks (optionally filtered) |
| `update_task(user_id, task_id, title?, description?)` | `task_service.update_task()` | Update task fields |
| `complete_task(user_id, task_id)` | `task_service.complete_task()` | Mark task as completed |
| `delete_task(user_id, task_id)` | `task_service.delete_task()` | Permanently delete task |

**Important**: MCP tools receive user_id as injected parameter (from JWT), NOT from agent. This prevents privilege escalation.

---

## Entity Relationships Diagram

```
┌─────────────────┐
│      User       │ (not modeled in Phase III)
│                 │
│  • user_id      │
└────────┬────────┘
         │ 1
         │
         │ *
┌────────┴────────┐
│  Conversation   │
│                 │
│  • id (PK)      │
│  • user_id      │◄────────────────┐
│  • created_at   │                 │
│  • updated_at   │                 │
└────────┬────────┘                 │
         │ 1                        │
         │                          │
         │ *                        │
┌────────┴────────┐                 │
│    Message      │                 │
│                 │                 │
│  • id (PK)      │                 │
│  • conv_id (FK) │─────────────────┘
│  • user_id      │ (denormalized for query efficiency)
│  • role         │
│  • content      │
│  • tool_calls   │
│  • created_at   │
└─────────────────┘

┌─────────────────┐
│      Task       │ (existing from Phase II)
│                 │
│  • id (PK)      │
│  • user_id      │ (same user_id namespace)
│  • title        │
│  • description  │
│  • completed    │
│  • created_at   │
│  • updated_at   │
└─────────────────┘
```

**Note**: No foreign key between Message and Task. MCP tools bridge the gap at application layer.

---

## Database Migration

### Alembic Migration Script

```python
"""Add conversation and message tables for AI chat

Revision ID: 002_add_chat_tables
Revises: 001_add_tasks_table
Create Date: 2026-02-05

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers
revision = '002_add_chat_tables'
down_revision = '001_add_tasks_table'
branch_labels = None
depends_on = None

def upgrade() -> None:
    # Create conversations table
    op.create_table(
        'conversations',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text('gen_random_uuid()')),
        sa.Column('user_id', sa.String(255), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.text('NOW()')),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.text('NOW()'))
    )
    op.create_index('idx_conversations_user_updated', 'conversations', ['user_id', 'updated_at'], postgresql_using='btree')

    # Create messages table
    op.create_table(
        'messages',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text('gen_random_uuid()')),
        sa.Column('conversation_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('user_id', sa.String(255), nullable=False),
        sa.Column('role', sa.String(20), nullable=False),
        sa.Column('content', sa.Text(), nullable=False),
        sa.Column('tool_calls', postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.text('NOW()')),
        sa.ForeignKeyConstraint(['conversation_id'], ['conversations.id'], ondelete='CASCADE'),
        sa.CheckConstraint("role IN ('user', 'assistant')", name='messages_role_check'),
        sa.CheckConstraint("LENGTH(content) > 0", name='messages_content_not_empty')
    )
    op.create_index('idx_messages_conversation_created', 'messages', ['conversation_id', 'created_at'], postgresql_using='btree')
    op.create_index('idx_messages_user_created', 'messages', ['user_id', 'created_at'], postgresql_using='btree')

def downgrade() -> None:
    op.drop_index('idx_messages_user_created', table_name='messages')
    op.drop_index('idx_messages_conversation_created', table_name='messages')
    op.drop_table('messages')

    op.drop_index('idx_conversations_user_updated', table_name='conversations')
    op.drop_table('conversations')
```

---

## Query Patterns

### Load Recent Conversations for User

```sql
SELECT id, created_at, updated_at
FROM conversations
WHERE user_id = :user_id
ORDER BY updated_at DESC
LIMIT 20;
```

### Load Conversation History (Last 50 Messages)

```sql
SELECT id, role, content, tool_calls, created_at
FROM messages
WHERE conversation_id = :conversation_id
ORDER BY created_at DESC
LIMIT 50;
```

**Note**: Results reversed in application code for chronological order (oldest first).

### Create New Conversation

```sql
INSERT INTO conversations (user_id)
VALUES (:user_id)
RETURNING id, created_at, updated_at;
```

### Add Message to Conversation

```sql
INSERT INTO messages (conversation_id, user_id, role, content, tool_calls)
VALUES (:conversation_id, :user_id, :role, :content, :tool_calls)
RETURNING id, created_at;

-- Also update conversation.updated_at
UPDATE conversations
SET updated_at = NOW()
WHERE id = :conversation_id;
```

---

## Performance Considerations

### Indexes
- **conversations(user_id, updated_at DESC)**: Fast lookup of user's recent conversations
- **messages(conversation_id, created_at ASC)**: Fast chronological message loading
- **messages(user_id, created_at DESC)**: Fast user message history (future feature)

### Pagination
Current: Load last 50 messages per conversation (hard limit).
Future: Add offset/limit parameters for full history pagination.

### Cascading Deletes
`ON DELETE CASCADE` on messages.conversation_id ensures orphaned messages are automatically deleted if conversation is deleted.

---

## Security Considerations

### User Isolation
- All queries MUST filter by user_id from JWT token
- Conversation ownership validated before loading messages
- user_id denormalized in messages table for efficient filtering

### Data Retention
- No automatic deletion in Phase III
- Future: Add conversation archiving/deletion API
- Future: Add GDPR-compliant user data export/deletion

### Audit Trail
- tool_calls field captures all AI actions for debugging
- created_at timestamps immutable (no updates allowed)
- Message content immutable after creation (no edits)

---

## Future Enhancements (Out of Scope for Phase III)

1. **Conversation Titles**: Add `title` field to conversations (auto-generated from first message)
2. **Message Editing**: Allow users to edit their messages (store edit history)
3. **Message Reactions**: Add emoji reactions to messages
4. **Conversation Sharing**: Share read-only conversation links
5. **Full-Text Search**: Add GIN index on message.content for search
6. **Message Attachments**: Add file uploads (images, documents)

---

## Summary

Two new entities (Conversation and Message) enable stateless AI chat with full persistence. Existing Task entity reused via MCP tools. Schema optimized for:
- Fast conversation history loading
- Efficient user_id-based queries
- Immutable message records
- Tool call debugging

**Ready for contract definition (Phase 1 continued).**
