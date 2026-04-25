"""Tasks Router — CRUD Endpoints"""
from fastapi import APIRouter, Depends, Query
from auth.dependencies import get_current_user
from tasks.schemas import TaskCreate, TaskUpdate, TaskResponse
from tasks.service import TaskService

router = APIRouter(prefix="/tasks", tags=["tasks"])

@router.post("/", response_model=TaskResponse)
async def create_task(data: TaskCreate, user=Depends(get_current_user)):
    return await TaskService.create(user.id, data)

@router.get("/", response_model=list[TaskResponse])
async def list_tasks(
    status: str = Query(None),
    priority: str = Query(None),
    user=Depends(get_current_user)
):
    return await TaskService.list(user.id, status=status, priority=priority)

@router.get("/{task_id}", response_model=TaskResponse)
async def get_task(task_id: str, user=Depends(get_current_user)):
    return await TaskService.get(task_id, user.id)

@router.put("/{task_id}", response_model=TaskResponse)
async def update_task(task_id: str, data: TaskUpdate, user=Depends(get_current_user)):
    return await TaskService.update(task_id, user.id, data)

@router.delete("/{task_id}")
async def delete_task(task_id: str, user=Depends(get_current_user)):
    return await TaskService.delete(task_id, user.id)
