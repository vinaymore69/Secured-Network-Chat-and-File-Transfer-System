"""
Users API Routes
Handles user management and listing
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime
from pydantic import BaseModel

from app.models.models import User
from app.database.init_db import SessionLocal
from app.core.logger import setup_logger

logger = setup_logger(__name__)

router = APIRouter()


class UserResponse(BaseModel):
    """User response model"""
    id: int
    username: str
    device_id: str
    role: str
    is_active: bool
    last_login: datetime = None
    created_at: datetime
    
    class Config:
        from_attributes = True


def get_db():
    """Get database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.get("/users", response_model=dict)
async def list_users(
    db: Session = Depends(get_db),
    current_user_id: int = 1  # TODO: Get from token
):
    """
    List all active users
    """
    try:
        users = db.query(User).filter(User.is_active == True).all()
        
        user_list = []
        for user in users:
            user_list.append({
                "id": user.id,
                "username": user.username,
                "device_id": user.device_id,
                "role": user.role,
                "is_active": user.is_active,
                "last_login": user.last_login.isoformat() if user.last_login else None,
                "created_at": user.created_at.isoformat()
            })
        
        logger.info(f"[USERS] Listed {len(user_list)} users")
        
        return {
            "success": True,
            "users": user_list,
            "count": len(user_list)
        }
        
    except Exception as e:
        logger.error(f"[USERS] Error listing users: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to list users"
        )


@router.get("/users/{user_id}", response_model=dict)
async def get_user(
    user_id: int,
    db: Session = Depends(get_db)
):
    """
    Get user information by ID
    
    - **user_id**: User ID
    """
    try:
        user = db.query(User).filter(User.id == user_id).first()
        
        if not user:
            logger.warning(f"[USERS] User not found: {user_id}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        logger.info(f"[USERS] Retrieved user info: {user.username}")
        
        return {
            "success": True,
            "user": {
                "id": user.id,
                "username": user.username,
                "device_id": user.device_id,
                "role": user.role,
                "is_active": user.is_active,
                "last_login": user.last_login.isoformat() if user.last_login else None,
                "created_at": user.created_at.isoformat()
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"[USERS] Error getting user: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get user"
        )


@router.get("/users/by-device/{device_id}", response_model=dict)
async def get_user_by_device(
    device_id: str,
    db: Session = Depends(get_db)
):
    """
    Get user by device ID
    
    - **device_id**: Device ID
    """
    try:
        user = db.query(User).filter(User.device_id == device_id).first()
        
        if not user:
            logger.warning(f"[USERS] User with device ID not found: {device_id}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        return {
            "success": True,
            "user": {
                "id": user.id,
                "username": user.username,
                "device_id": user.device_id,
                "role": user.role,
                "is_active": user.is_active
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"[USERS] Error getting user by device: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get user"
        )


@router.get("/users/status/online", response_model=dict)
async def get_online_users(
    db: Session = Depends(get_db)
):
    """
    Get list of online users
    """
    try:
        # In a real implementation, this would check active sessions
        # For now, just return all active users
        users = db.query(User).filter(User.is_active == True).all()
        
        online_users = []
        for user in users:
            online_users.append({
                "id": user.id,
                "username": user.username,
                "device_id": user.device_id,
                "last_login": user.last_login.isoformat() if user.last_login else None
            })
        
        logger.info(f"[USERS] Retrieved {len(online_users)} online users")
        
        return {
            "success": True,
            "users": online_users,
            "count": len(online_users)
        }
        
    except Exception as e:
        logger.error(f"[USERS] Error getting online users: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get online users"
        )
