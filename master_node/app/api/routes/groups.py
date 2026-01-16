"""
Groups API Routes
Handles group creation, membership management, and group messaging
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime
from pydantic import BaseModel

from app.models.models import User
from app.models.groups import Group, GroupMessage
from app.database.init_db import SessionLocal
from app.core.logger import setup_logger

logger = setup_logger(__name__)

router = APIRouter()


class GroupCreate(BaseModel):
    """Group creation model"""
    name: str
    description: str = ""
    member_ids: List[int] = []
    
    class Config:
        json_schema_extra = {
            "example": {
                "name": "Project Team",
                "description": "Team collaboration chat",
                "member_ids": [2, 3, 4]
            }
        }


class GroupUpdate(BaseModel):
    """Group update model"""
    name: str = None
    description: str = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "name": "Updated Project Team",
                "description": "New description"
            }
        }


class MemberAdd(BaseModel):
    """Add member model"""
    user_ids: List[int]
    
    class Config:
        json_schema_extra = {
            "example": {
                "user_ids": [5, 6]
            }
        }


def get_db():
    """Get database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/groups", response_model=dict)
async def create_group(
    payload: GroupCreate,
    db: Session = Depends(get_db),
    current_user_id: int = 1  # TODO: Get from token
):
    """
    Create a new group chat
    
    - **name**: Group name
    - **description**: Optional description
    - **member_ids**: List of user IDs to add (creator is auto-added)
    """
    try:
        # Create group
        group = Group(
            name=payload.name,
            description=payload.description,
            created_by=current_user_id,
            created_at=datetime.utcnow()
        )
        
        # Add creator as member
        creator = db.query(User).filter(User.id == current_user_id).first()
        if creator:
            group.members.append(creator)
        
        # Add other members
        for user_id in payload.member_ids:
            if user_id != current_user_id:  # Avoid duplicate
                user = db.query(User).filter(User.id == user_id).first()
                if user:
                    group.members.append(user)
                    logger.info(f"[GROUPS] Added user {user_id} to group")
        
        db.add(group)
        db.commit()
        db.refresh(group)
        
        logger.info(f"[GROUPS] Created group '{payload.name}' (ID: {group.id}) with {len(group.members)} members")
        
        return {
            "success": True,
            "group_id": group.id,
            "group_name": group.name,
            "member_count": len(group.members),
            "created_at": group.created_at.isoformat()
        }
        
    except Exception as e:
        logger.error(f"[GROUPS] Error creating group: {e}")
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create group"
        )


@router.get("/groups", response_model=dict)
async def list_groups(
    db: Session = Depends(get_db),
    current_user_id: int = 1  # TODO: Get from token
):
    """
    List all groups the current user belongs to
    """
    try:
        # Get user's groups
        user = db.query(User).filter(User.id == current_user_id).first()
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        groups_list = []
        for group in user.groups:
            if group.is_active:
                groups_list.append({
                    "id": group.id,
                    "name": group.name,
                    "description": group.description,
                    "member_count": len(group.members),
                    "created_at": group.created_at.isoformat()
                })
        
        logger.info(f"[GROUPS] Listed {len(groups_list)} groups for user {current_user_id}")
        
        return {
            "success": True,
            "groups": groups_list,
            "count": len(groups_list)
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"[GROUPS] Error listing groups: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to list groups"
        )


@router.get("/groups/{group_id}", response_model=dict)
async def get_group(
    group_id: int,
    db: Session = Depends(get_db),
    current_user_id: int = 1  # TODO: Get from token
):
    """
    Get group details
    
    - **group_id**: Group ID
    """
    try:
        group = db.query(Group).filter(Group.id == group_id).first()
        
        if not group:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Group not found"
            )
        
        # Verify user is member
        user_is_member = any(m.id == current_user_id for m in group.members)
        if not user_is_member:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You are not a member of this group"
            )
        
        # Get members info
        members = []
        for member in group.members:
            members.append({
                "id": member.id,
                "username": member.username,
                "is_active": member.is_active
            })
        
        return {
            "success": True,
            "group": {
                "id": group.id,
                "name": group.name,
                "description": group.description,
                "created_by": group.created_by,
                "created_at": group.created_at.isoformat(),
                "member_count": len(group.members),
                "members": members
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"[GROUPS] Error getting group: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get group"
        )


@router.post("/groups/{group_id}/members", response_model=dict)
async def add_members(
    group_id: int,
    payload: MemberAdd,
    db: Session = Depends(get_db),
    current_user_id: int = 1  # TODO: Get from token
):
    """
    Add members to group
    
    - **group_id**: Group ID
    - **user_ids**: List of user IDs to add
    """
    try:
        group = db.query(Group).filter(Group.id == group_id).first()
        
        if not group:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Group not found"
            )
        
        # Verify user is group creator or admin
        if group.created_by != current_user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only group creator can add members"
            )
        
        added_count = 0
        for user_id in payload.user_ids:
            # Check if already member
            is_member = any(m.id == user_id for m in group.members)
            if not is_member:
                user = db.query(User).filter(User.id == user_id).first()
                if user:
                    group.members.append(user)
                    added_count += 1
                    logger.info(f"[GROUPS] Added user {user_id} to group {group_id}")
        
        db.commit()
        
        logger.info(f"[GROUPS] Added {added_count} members to group {group_id}")
        
        return {
            "success": True,
            "added_count": added_count,
            "total_members": len(group.members)
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"[GROUPS] Error adding members: {e}")
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to add members"
        )


@router.delete("/groups/{group_id}/members/{user_id}", response_model=dict)
async def remove_member(
    group_id: int,
    user_id: int,
    db: Session = Depends(get_db),
    current_user_id: int = 1  # TODO: Get from token
):
    """
    Remove member from group
    
    - **group_id**: Group ID
    - **user_id**: User ID to remove
    """
    try:
        group = db.query(Group).filter(Group.id == group_id).first()
        
        if not group:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Group not found"
            )
        
        # Verify user is group creator or removing themselves
        if group.created_by != current_user_id and user_id != current_user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only group creator can remove members"
            )
        
        # Find and remove member
        user = db.query(User).filter(User.id == user_id).first()
        if user and user in group.members:
            group.members.remove(user)
            db.commit()
            logger.info(f"[GROUPS] Removed user {user_id} from group {group_id}")
            
            return {
                "success": True,
                "message": "Member removed",
                "remaining_members": len(group.members)
            }
        else:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User is not a member of this group"
            )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"[GROUPS] Error removing member: {e}")
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to remove member"
        )


@router.get("/groups/{group_id}/messages", response_model=dict)
async def get_group_messages(
    group_id: int,
    db: Session = Depends(get_db),
    current_user_id: int = 1,  # TODO: Get from token
    limit: int = 100
):
    """
    Get messages for a group
    
    - **group_id**: Group ID
    - **limit**: Maximum number of messages to return
    """
    try:
        group = db.query(Group).filter(Group.id == group_id).first()
        
        if not group:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Group not found"
            )
        
        # Verify user is member
        user_is_member = any(m.id == current_user_id for m in group.members)
        if not user_is_member:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You are not a member of this group"
            )
        
        # Get group messages
        messages = db.query(GroupMessage).filter(
            GroupMessage.group_id == group_id
        ).order_by(GroupMessage.created_at.desc()).limit(limit).all()
        
        messages_list = []
        for msg in messages:
            sender = db.query(User).filter(User.id == msg.sender_id).first()
            messages_list.append({
                "id": msg.id,
                "sender_id": msg.sender_id,
                "sender_username": sender.username if sender else "Unknown",
                "content": msg.content,
                "created_at": msg.created_at.isoformat()
            })
        
        # Reverse to get chronological order
        messages_list.reverse()
        
        logger.info(f"[GROUPS] Retrieved {len(messages_list)} messages for group {group_id}")
        
        return {
            "success": True,
            "group_id": group_id,
            "messages": messages_list,
            "count": len(messages_list)
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"[GROUPS] Error getting group messages: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get group messages"
        )


@router.delete("/groups/{group_id}", response_model=dict)
async def delete_group(
    group_id: int,
    db: Session = Depends(get_db),
    current_user_id: int = 1  # TODO: Get from token
):
    """
    Delete group (only creator can delete)
    
    - **group_id**: Group ID
    """
    try:
        group = db.query(Group).filter(Group.id == group_id).first()
        
        if not group:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Group not found"
            )
        
        # Verify user is creator
        if group.created_by != current_user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only group creator can delete the group"
            )
        
        # Soft delete
        group.is_active = 0
        db.commit()
        
        logger.info(f"[GROUPS] Deleted group {group_id}")
        
        return {
            "success": True,
            "message": "Group deleted"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"[GROUPS] Error deleting group: {e}")
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete group"
        )
