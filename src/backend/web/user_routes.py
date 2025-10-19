from fastapi import APIRouter, HTTPException, Depends, status
from backend.model.user import User
from backend.service.user_service import (
    create_user_service,
    get_user_service,
    get_all_users_service,
    update_user_service,
    delete_user_service
)
from backend.auth.oauth2 import get_current_user

router = APIRouter(prefix="/users", tags=["Users"])

@router.get("/{user_id}", response_model=User)
def get_user(user_id: int, current_user: User = Depends(get_current_user)):
    """Get a user by ID (requires authentication)"""
    try:
        return get_user_service(user_id)
    except Exception as e:
        raise HTTPException(status_code=404, detail=str(e))

@router.get("/", response_model=list[User])
def get_all_users(current_user: User = Depends(get_current_user)):
    """Get all users (requires authentication)"""
    return get_all_users_service()

@router.put("/{user_id}", response_model=User)
def update_user(user_id: int, user: User, current_user: User = Depends(get_current_user)):
    """Update a user (requires authentication)"""
    try:
        return update_user_service(user_id, user)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.delete("/{user_id}")
def delete_user(user_id: int, current_user: User = Depends(get_current_user)):
    """Delete a user (requires authentication)"""
    try:
        delete_user_service(user_id)
        return {"message": "User deleted successfully"}
    except Exception as e:
        raise HTTPException(status_code=404, detail=str(e))