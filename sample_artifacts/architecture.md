# Architecture: TaskFlow API

## System Overview
FastAPI application with layered architecture: Router → Service → Repository → Database.

## Components
1. **Auth Module** (auth/): JWT token management, password hashing with bcrypt
2. **Task Module** (tasks/): CRUD operations, filtering, pagination
3. **Rate Limiter** (middleware/rate_limiter.py): Redis-backed sliding window
4. **Database** (db/): Async SQLAlchemy engine, session management
5. **Logging** (core/logging.py): Structured JSON logger

## API Design
- Base URL: /api/v1
- Auth endpoints: /auth/login, /auth/refresh
- Task endpoints: /tasks, /tasks/{id}
- All responses follow {data, meta, errors} envelope

## Data Flow
Request → Rate Limiter → Auth Middleware → Router → Service → Repository → PostgreSQL

## Security
- bcrypt password hashing
- JWT with RS256 signing
- Rate limiting per user
- Input validation via Pydantic
