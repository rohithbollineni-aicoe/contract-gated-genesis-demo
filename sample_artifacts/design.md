# Design: TaskFlow API

## Module Structure
```
taskflow/
├── main.py                 ← FastAPI app setup
├── config.py               ← Settings (env vars)
├── db/
│   ├── database.py         ← Async engine + session
│   └── models.py           ← SQLAlchemy models
├── auth/
│   ├── router.py           ← POST /auth/login, POST /auth/refresh
│   ├── service.py          ← JWT creation, password verify
│   ├── schemas.py          ← LoginRequest, TokenResponse
│   └── dependencies.py     ← get_current_user dependency
├── tasks/
│   ├── router.py           ← CRUD endpoints
│   ├── service.py          ← Business logic
│   ├── schemas.py          ← TaskCreate, TaskUpdate, TaskResponse
│   └── repository.py       ← Database queries
├── middleware/
│   └── rate_limiter.py     ← Sliding window rate limiter
└── core/
    └── logging.py          ← Structured JSON logger
```

## Data Models

### User (db/models.py)
- id: UUID (PK)
- email: String (unique, indexed)
- hashed_password: String
- created_at: DateTime

### Task (db/models.py)
- id: UUID (PK)
- user_id: UUID (FK → users.id)
- title: String (required)
- description: Text (nullable)
- status: Enum(todo, in_progress, done) — default: todo
- priority: Enum(low, medium, high) — default: medium
- due_date: DateTime (nullable)
- created_at: DateTime
- updated_at: DateTime

## API Contracts

### POST /auth/login
Request: {"email": str, "password": str}
Response: {"access_token": str, "token_type": "bearer", "expires_in": 86400}

### GET /tasks
Query params: status, priority, date_from, date_to, page, per_page
Response: {"data": [TaskResponse], "meta": {"total": int, "page": int}}

### POST /tasks
Request: {"title": str, "description": str?, "priority": str?, "due_date": datetime?}
Response: {"data": TaskResponse}

### Rate Limiting
- Header: X-RateLimit-Limit: 100
- Header: X-RateLimit-Remaining: 99
- On exceed: 429 with {"error": "Rate limit exceeded", "retry_after": 60}
