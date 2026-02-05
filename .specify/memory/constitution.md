<!--
SYNC IMPACT REPORT
==================
Version Change: [INITIAL] → 1.0.0
Rationale: Initial constitution ratification for Hackathon II Evolution of Todo project

Modified Principles: N/A (initial creation)
Added Sections:
  - Core Principles (6 principles)
  - Technology Constraints
  - Architectural Laws
  - Spec Standards
  - Implementation Rules
  - Test Standards
  - Governance

Removed Sections: N/A

Templates Status:
  ✅ plan-template.md - Constitution Check section aligns with principles
  ✅ spec-template.md - User stories and acceptance criteria align with Spec Standards
  ✅ tasks-template.md - Task structure aligns with Implementation Rules and testing discipline
  ⚠ Command files (.claude/commands/*.md) - Should reference this constitution for validation gates

Follow-up TODOs:
  - None (all placeholders resolved)
-->

# Hackathon II Evolution of Todo Constitution

## Core Principles

### I. Spec Before Code (Non-Negotiable)

No code may be written without completing the specification workflow:
- MUST run `speckit.specify` to create feature specification
- MUST run `speckit.plan` to create implementation plan
- MUST run `speckit.tasks` to create task breakdown

**Golden Rule**: NO TASK = NO CODE.

**Rationale**: Deterministic development ensures every line of code traces to documented requirements, preventing scope creep and undocumented decisions. This discipline is mandatory for AI-assisted development where agents must understand intent before execution.

### II. Deterministic Development

Every line of code MUST trace to:
- Task ID (from tasks.md)
- Specify section (from spec.md)
- Plan section (from plan.md)

No "vibe coding" or undocumented implementations are permitted.

**Rationale**: Traceability enables precise debugging, impact analysis, and knowledge transfer. When humans and AI agents collaborate, explicit linkage between requirements and implementation prevents drift and enables confident refactoring.

### III. AI-Native First

AI agents MUST act exclusively via MCP (Model Context Protocol) tools. Direct database access, file system manipulation, or API calls outside MCP are prohibited for AI agents.

**Division of Responsibility**:
- Humans: Architect systems, define requirements, make strategic decisions
- AI Agents: Execute tasks, implement specifications, maintain consistency

**Rationale**: MCP tools provide a controlled, auditable interface for AI operations. This constraint ensures AI actions are observable, reversible, and bound by defined contracts.

### IV. Progressive Architecture

Phase progression is mandatory and MUST follow this exact order:

1. **Phase I: CLI** - Command-line interface and core business logic
2. **Phase II: Web** - Web frontend and API layer
3. **Phase III: AI** - AI agent integration via MCP
4. **Phase IV: Kubernetes** - Container orchestration and deployment
5. **Phase V: Event-Driven Cloud** - Distributed event streaming with Kafka

**NO PHASE MAY BE SKIPPED.** Each phase builds upon the previous, with interfaces and contracts established before advancement.

**Rationale**: Progressive architecture prevents premature optimization and ensures each layer is stable before adding complexity. Skipping phases leads to fragile foundations that require expensive rework.

### V. Cloud-Native Design

All services MUST adhere to cloud-native principles:
- **Stateless Services**: No in-memory session state; use external stores (Redis, database)
- **Externalized State**: Configuration via environment variables; data in databases
- **Containers First**: All services packaged as Docker containers
- **Horizontal Scaling**: Design for multiple instances with load balancing

**Rationale**: Cloud-native design ensures portability, scalability, and resilience. Stateless services enable zero-downtime deployments and automatic scaling based on load.

### VI. Test-First Discipline

Tests MUST be written before implementation:
- Write test cases
- Run tests to ensure they FAIL (Red)
- Implement feature
- Run tests to ensure they PASS (Green)
- Refactor with passing tests as safety net

**Test Coverage Requirements**:
- All public APIs MUST have contract tests
- All user journeys MUST have integration tests
- Critical business logic MUST have unit tests

**Rationale**: Test-first development (TDD) ensures specifications are testable and implementation matches intent. Failing tests first proves tests are meaningful and not false positives.

## Technology Constraints

The following technology stack is MANDATORY. Deviations require constitutional amendment.

**Frontend**:
- Framework: Next.js (React framework)
- Language: TypeScript
- Styling: Tailwind CSS

**Backend**:
- Framework: FastAPI (Python)
- ORM: SQLModel
- Language: Python 3.11+

**Database**:
- Primary: Neon PostgreSQL (cloud-native Postgres)

**AI Integration**:
- SDK: OpenAI Agents SDK
- Protocol: MCP (Model Context Protocol)
- UI: ChatKit

**Infrastructure**:
- Containers: Docker
- Orchestration: Kubernetes
- Package Manager: Helm
- Event Streaming: Apache Kafka
- Service Mesh: Dapr

**Authentication**:
- Library: Better Auth
- Token Format: JWT (JSON Web Tokens)

**Specifications**:
- Framework: Spec-Kit Plus
- Tool: Claude Code

**Rationale**: Technology standardization ensures consistency, reduces cognitive load, and enables code reuse. These choices prioritize developer experience, community support, and cloud-native compatibility.

## Architectural Laws

The following architectural rules are inviolable and MUST be enforced at code review:

1. **Backend Statelessness**: Backend services MUST NOT maintain session state in memory. Use Redis or database for session data.

2. **AI Tool Isolation**: AI agents MUST use MCP tools exclusively. Direct database queries, file system access, or HTTP requests from AI code are prohibited.

3. **JWT Requirement**: All authenticated requests MUST include a valid JWT token. Anonymous endpoints MUST be explicitly documented.

4. **User Data Isolation**: All data queries MUST filter by `user_id` from the JWT token. Cross-user data access requires explicit authorization checks.

5. **Event Emission (Phase V)**: All task state changes (create, update, complete, delete) MUST emit events to Kafka via Dapr sidecar.

**Rationale**: These laws encode security, scalability, and consistency requirements that are expensive to retrofit. Enforcement at the architectural level prevents systematic violations.

## Spec Standards

All feature specifications (spec.md) MUST include:

1. **Purpose**: Clear statement of why this feature exists
2. **User Stories**: Prioritized (P1, P2, P3) independently testable journeys
3. **Acceptance Criteria**: Given/When/Then scenarios for each story
4. **Error Cases**: Boundary conditions and failure modes
5. **Functional Requirements**: Explicit MUST statements (FR-001, FR-002, etc.)

**Clarity Requirements**:
- Underspecified areas MUST be marked with `[NEEDS CLARIFICATION: specific question]`
- Ambiguous requirements MUST be resolved before plan.md creation
- Use `/sp.clarify` to systematically identify gaps

**Rationale**: High-quality specs prevent rework and misalignment. Structured formats enable automated validation and AI comprehension.

## Implementation Rules

All code implementations MUST:

1. **Reference Task ID**: Include task ID in commit messages (e.g., `feat: implement user login [T042]`)
2. **Follow Plan Exactly**: Deviations from plan.md require plan update and review
3. **Avoid Hardcoded Secrets**: Use `.env` files for configuration; NEVER commit secrets
4. **Smallest Viable Change**: No unrelated refactoring or "improvements" without explicit task
5. **Code References**: Cite existing code with `file:line` format in specs and reviews

**Security Requirements**:
- All environment variables for secrets MUST use `SECRET_` prefix
- Database credentials MUST use connection pooling with timeouts
- All user input MUST be validated and sanitized

**Rationale**: Implementation discipline prevents scope creep, security vulnerabilities, and technical debt accumulation. Traceability enables precise impact analysis.

## Test Standards

### Contract Tests (tests/contract/)
MUST verify:
- API endpoint existence
- Request/response schemas
- HTTP status codes
- Authentication requirements

### Integration Tests (tests/integration/)
MUST verify:
- End-to-end user journeys
- Multi-service interactions
- Database transactions
- Error handling paths

### Unit Tests (tests/unit/)
SHOULD verify:
- Business logic correctness
- Edge cases and boundaries
- Error conditions

**Test Execution**:
- Tests MUST be automated in CI/CD pipeline
- Failing tests MUST block merges to main branch
- Coverage reports MUST be generated but 100% coverage is NOT required

**Rationale**: Layered testing catches different bug classes. Contract tests prevent breaking changes; integration tests verify user value; unit tests enable confident refactoring.

## Governance

### Hierarchy of Truth

This constitution is the supreme authority. In case of conflict:

```
constitution.md > spec.md > plan.md > tasks.md > code
```

No layer may violate the layer above it.

### Amendment Process

Constitutional amendments require:
1. **Proposal**: Document proposed change with rationale
2. **Impact Analysis**: Identify affected projects, code, and processes
3. **Approval**: Review by project leads or majority vote
4. **Migration Plan**: Document how existing work will be updated
5. **Version Bump**: Update `CONSTITUTION_VERSION` following semantic versioning

### Compliance Review

All pull requests MUST verify:
- Task ID linkage to spec and plan
- Adherence to technology constraints
- Compliance with architectural laws
- Test coverage for new functionality

**Complexity Justification**: Any deviation from principles (e.g., adding a 4th project structure option, introducing a new framework) MUST be documented in plan.md Complexity Tracking table with explicit justification.

### Runtime Guidance

For day-to-day development instructions and agent-specific workflows, refer to:
- `CLAUDE.md` - Claude Code agent rules and workflows
- `.claude/commands/sp.*.md` - Command-specific execution instructions

**Version**: 1.0.0 | **Ratified**: 2026-02-05 | **Last Amended**: 2026-02-05
