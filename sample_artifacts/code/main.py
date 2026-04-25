"""TaskFlow API — Main Application"""
from fastapi import FastAPI
from contextlib import asynccontextmanager
from db.database import engine
from auth.router import router as auth_router
from tasks.router import router as tasks_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Database tables created on startup
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield

app = FastAPI(title="TaskFlow API", version="1.0.0", lifespan=lifespan)
app.include_router(auth_router, prefix="/api/v1")
app.include_router(tasks_router, prefix="/api/v1")

@app.get("/health")
async def health():
    return {"status": "ok"}
