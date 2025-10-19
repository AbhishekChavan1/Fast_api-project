from fastapi import APIRouter, HTTPException, Depends, status
from backend.model.task import Task
from backend.service.task_service import (
    create_task_service,
    get_task_service,
    get_all_tasks_service,
    get_tasks_by_owner_service,
    update_task_service,
    delete_task_service
)
from backend.auth.oauth2 import get_current_user
from backend.data.user_data import get_user_by_email
from backend.model.user import User

router = APIRouter(prefix="/tasks", tags=["Tasks"])

def get_user_from_token(current_user_data: dict = Depends(get_current_user)) -> User:
    """Get full user object from token data"""
    from backend.data.user_data import get_user_by_email, get_all_users
    username = current_user_data.get("username")
    
    # Try to find user by username (check all users)
    all_users = get_all_users()
    for user in all_users:
        if user.username == username:
            return user
    
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="User not found"
    )

@router.post("/", response_model=Task)
def create_task(task: Task, current_user: dict = Depends(get_current_user)):
    """Create a new task (requires authentication)"""
    try:
        user = get_user_from_token(current_user)
        # Ensure the task is assigned to the current user
        task.owner_id = user.id
        return create_task_service(task)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/{task_id}", response_model=Task)
def get_task(task_id: int, current_user: dict = Depends(get_current_user)):
    """Get a task by ID (requires authentication, only owner can view)"""
    try:
        user = get_user_from_token(current_user)
        task = get_task_service(task_id)
        # Verify the task belongs to the current user
        if task.owner_id != user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not authorized to view this task"
            )
        return task
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=404, detail=str(e))

@router.get("/", response_model=list[Task])
def get_all_tasks(current_user: dict = Depends(get_current_user)):
    """Get all tasks for the current user (requires authentication)"""
    user = get_user_from_token(current_user)
    # Only return tasks owned by the current user
    return get_tasks_by_owner_service(user.id)

@router.put("/{task_id}", response_model=Task)
def update_task(task_id: int, task: Task, current_user: dict = Depends(get_current_user)):
    """Update a task (requires authentication, only owner can update)"""
    try:
        user = get_user_from_token(current_user)
        existing_task = get_task_service(task_id)
        # Verify the task belongs to the current user
        if existing_task.owner_id != user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not authorized to update this task"
            )
        # Ensure owner_id doesn't change
        task.owner_id = user.id
        return update_task_service(task_id, task)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.delete("/{task_id}")
def delete_task(task_id: int, current_user: dict = Depends(get_current_user)):
    """Delete a task (requires authentication, only owner can delete)"""
    try:
        user = get_user_from_token(current_user)
        task = get_task_service(task_id)
        # Verify the task belongs to the current user
        if task.owner_id != user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not authorized to delete this task"
            )
        delete_task_service(task_id)
        return {"message": "Task deleted successfully"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=404, detail=str(e))