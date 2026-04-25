# Problem Statement: TaskFlow API

Build a REST API for a task management system with the following requirements:

## Functional Requirements
- **JWT Authentication**: Users must authenticate via JWT tokens. Tokens must expire after 24 hours.
- **Task CRUD**: Create, read, update, and delete tasks. Each task has: title, description, status (todo/in_progress/done), priority (low/medium/high), due_date.
- **User Isolation**: Users can only see and manage their own tasks.
- **Search**: Filter tasks by status, priority, and date range.

## Non-Functional Requirements
- **Rate Limiting**: 100 requests per minute per user.
- **Database**: PostgreSQL with proper migrations.
- **API Documentation**: OpenAPI/Swagger spec auto-generated.
- **Logging**: Structured JSON logging for all operations.

## Technical Constraints
- Python 3.11+, FastAPI framework
- SQLAlchemy ORM with async support
- Pydantic models for request/response validation
- pytest for testing
