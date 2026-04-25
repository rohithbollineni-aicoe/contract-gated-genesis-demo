# Requirements: TaskFlow API

## REQ-AUTH: JWT Authentication
- REQ-AUTH-01: Users authenticate via POST /auth/login with email/password
- REQ-AUTH-02: JWT token issued with 24-hour expiry
- REQ-AUTH-03: Protected routes require Bearer token in Authorization header
- REQ-AUTH-04: Token refresh via POST /auth/refresh

## REQ-TASK: Task Management
- REQ-TASK-01: POST /tasks — create a new task
- REQ-TASK-02: GET /tasks — list user's tasks (with filtering)
- REQ-TASK-03: GET /tasks/{id} — get single task
- REQ-TASK-04: PUT /tasks/{id} — update task
- REQ-TASK-05: DELETE /tasks/{id} — delete task
- REQ-TASK-06: Task fields: title, description, status, priority, due_date

## REQ-RATE: Rate Limiting
- REQ-RATE-01: 100 requests per minute per user
- REQ-RATE-02: Return 429 Too Many Requests when exceeded
- REQ-RATE-03: Include X-RateLimit-Remaining header

## REQ-DB: Database
- REQ-DB-01: PostgreSQL with async SQLAlchemy
- REQ-DB-02: Alembic migrations
- REQ-DB-03: User-task foreign key relationship

## REQ-LOG: Logging
- REQ-LOG-01: Structured JSON logging
- REQ-LOG-02: Log all API operations with user_id, action, timestamp
