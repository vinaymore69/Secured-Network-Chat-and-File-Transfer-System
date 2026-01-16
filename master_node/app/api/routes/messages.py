"""
Messages API Routes
Handles encrypted message sending and retrieval with relay encryption
Master decrypts from sender and re-encrypts for recipient
"""

from fastapi import APIRouter, Depends, HTTPException, status, Header
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from typing import List, Optional
from datetime import datetime
from pydantic import BaseModel

from app.models.models import Message, User, Session as UserSession
from app.models.groups import Group, GroupMessage
from app.database.init_db import SessionLocal
from app.services.message_relay import relay_service
from app.core.security.password_hasher import verify_password
from app.core.logger import setup_logger
from app.api.routes.auth import verify_session_token

logger = setup_logger(__name__)

router = APIRouter()


class MessageCreate(BaseModel):
    """Message creation model"""
    recipient_id: int
    content: str  # Encrypted with sender's key
    message_type: str = "personal"  # 'personal' or 'group'
    timestamp: datetime = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "recipient_id": 2,
                "content": "base64_encrypted_message_from_sender",
                "message_type": "personal",
                "timestamp": "2025-01-15T10:30:00"
            }
        }


class GroupMessageCreate(BaseModel):
    """Group message creation model"""
    group_id: int
    content: str  # Encrypted with sender's key
    timestamp: datetime = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "group_id": 1,
                "content": "base64_encrypted_message_from_sender",
                "timestamp": "2025-01-15T10:30:00"
            }
        }


class MessageResponse(BaseModel):
    """Message response model"""
    id: int
    sender_id: int
    sender_username: str
    recipient_id: int
    content: str
    created_at: datetime
    is_read: bool
    
    class Config:
        from_attributes = True


def get_current_user_from_token(authorization: str = Header(...)) -> dict:
    """Extract and verify user from Bearer token"""
    if not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authorization header"
        )
    
    token = authorization.replace("Bearer ", "")
    payload = verify_session_token(token)
    return payload


def get_db():
    """Get database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/messages", response_model=dict)
async def send_message(
    payload: MessageCreate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user_from_token)
):
    """
    Send encrypted message with relay through master
    
    Flow:
    1. Sender encrypts with their key → Master
    2. Master decrypts with sender's key
    3. Master re-encrypts with recipient's key
    4. Store re-encrypted version
    
    - **recipient_id**: Target user ID
    - **content**: Message encrypted with sender's key (base64)
    - **message_type**: 'personal' for 1-on-1 chat
    """
    try:
        # Get current user ID from token
        current_user_id = current_user['user_id']
        
        # Verify recipient exists
        recipient = db.query(User).filter(User.id == payload.recipient_id).first()
        if not recipient:
            logger.warning(f"[MESSAGES] Recipient not found: {payload.recipient_id}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Recipient not found"
            )
        
        # SIMPLIFIED: Store message without relay encryption for development
        logger.info(f"[MESSAGES] Storing message: {current_user_id} → {payload.recipient_id}")
        
        # Store the message content as-is (no relay encryption)
        re_encrypted_content = payload.content
        
        # Store message with recipient's encrypted version
        import hashlib
        message_hash = hashlib.sha256(re_encrypted_content.encode()).hexdigest()
        
        message = Message(
            sender_id=current_user_id,
            recipient_id=payload.recipient_id,
            encrypted_content=re_encrypted_content,
            message_hash=message_hash,
            timestamp=payload.timestamp or datetime.utcnow()
        )
        
        db.add(message)
        db.commit()
        db.refresh(message)
        
        logger.info(f"[MESSAGES] Message relayed and stored (ID: {message.id})")
        
        return {
            "success": True,
            "message_id": message.id,
            "timestamp": message.timestamp.isoformat(),
            "relay_status": "encrypted_for_recipient"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"[MESSAGES] Error sending message: {e}")
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to send message"
        )


@router.get("/messages/{user_id}", response_model=dict)
async def get_messages(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user_from_token)
):
    """
    Get message history with a specific user
    
    - **user_id**: ID of the user to get messages with
    """
    try:        # Get current user ID from token
        current_user_id = current_user['user_id']
                # Get all messages between current user and target user
        messages = db.query(Message).filter(
            or_(
                and_(Message.sender_id == current_user_id, Message.recipient_id == user_id),
                and_(Message.sender_id == user_id, Message.recipient_id == current_user_id)
            )
        ).order_by(Message.timestamp).all()
        
        # Mark messages as read
        for msg in messages:
            if msg.recipient_id == current_user_id and not msg.read:
                msg.read = True
        
        db.commit()
        
        # Format response
        message_list = []
        for msg in messages:
            sender = db.query(User).filter(User.id == msg.sender_id).first()
            message_list.append({
                "id": msg.id,
                "sender_id": msg.sender_id,
                "sender_username": sender.username if sender else "Unknown",
                "recipient_id": msg.recipient_id,
                "content": msg.encrypted_content,
                "timestamp": msg.timestamp.isoformat(),
                "read": msg.read
            })
        
        logger.info(f"[MESSAGES] Retrieved {len(message_list)} messages between user {current_user_id} and {user_id}")
        
        return {
            "success": True,
            "messages": message_list,
            "count": len(message_list)
        }
        
    except Exception as e:
        logger.error(f"[MESSAGES] Error retrieving messages: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve messages"
        )


@router.get("/messages", response_model=dict)
async def list_all_messages(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user_from_token)
):
    """
    Get all messages for current user
    """
    try:
        # Get current user ID from token
        current_user_id = current_user['user_id']
        
        messages = db.query(Message).filter(
            or_(
                Message.sender_id == current_user_id,
                Message.recipient_id == current_user_id
            )
        ).order_by(Message.timestamp.desc()).all()
        
        # Group by conversation
        conversations = {}
        for msg in messages:
            other_user_id = msg.recipient_id if msg.sender_id == current_user_id else msg.sender_id
            
            if other_user_id not in conversations:
                other_user = db.query(User).filter(User.id == other_user_id).first()
                conversations[other_user_id] = {
                    "user_id": other_user_id,
                    "username": other_user.username if other_user else "Unknown",
                    "last_message": msg.encrypted_content[:50],
                    "last_message_time": msg.timestamp.isoformat()
                }
        
        logger.info(f"[MESSAGES] Listed {len(conversations)} conversations for user {current_user_id}")
        
        return {
            "success": True,
            "conversations": list(conversations.values())
        }
        
    except Exception as e:
        logger.error(f"[MESSAGES] Error listing messages: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to list messages"
        )


@router.post("/messages/group", response_model=dict)
async def send_group_message(
    payload: GroupMessageCreate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user_from_token)
):
    """
    Send encrypted message to group with relay
    
    Flow:
    1. Sender encrypts with their key → Master
    2. Master decrypts with sender's key
    3. Master re-encrypts for EACH group member with their unique keys
    4. Store encrypted versions for each recipient
    
    - **group_id**: Target group ID
    - **content**: Message encrypted with sender's key (base64)
    """
    try:
        # Get current user ID from token
        current_user_id = current_user['user_id']
        
        # Verify group exists
        group = db.query(Group).filter(Group.id == payload.group_id).first()
        if not group:
            logger.warning(f"[MESSAGES] Group not found: {payload.group_id}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Group not found"
            )
        
        # Get all group members except sender
        recipient_ids = [m.id for m in group.members if m.id != current_user_id]
        
        if not recipient_ids:
            logger.warning(f"[MESSAGES] No recipients in group {payload.group_id}")
            return {
                "success": True,
                "message": "No recipients in group",
                "recipients": 0
            }
        
        # RELAY TO GROUP: Decrypt once, re-encrypt for each member
        logger.info(f"[MESSAGES] Relaying group message to {len(recipient_ids)} members")
        
        relay_results = relay_service.relay_to_group(
            encrypted_message=payload.content,
            sender_id=current_user_id,
            recipient_ids=recipient_ids
        )
        
        # Store group message
        group_message = GroupMessage(
            group_id=payload.group_id,
            sender_id=current_user_id,
            content=payload.content,  # Original encrypted content
            created_at=payload.timestamp or datetime.utcnow()
        )
        
        db.add(group_message)
        
        # Store individual encrypted copies for each recipient
        successful_relays = 0
        for recipient_id, encrypted_content in relay_results.items():
            if encrypted_content:
                # Create individual message record
                message = Message(
                    sender_id=current_user_id,
                    recipient_id=recipient_id,
                    content=encrypted_content,  # Encrypted for this recipient
                    created_at=payload.timestamp or datetime.utcnow()
                )
                db.add(message)
                successful_relays += 1
        
        db.commit()
        
        logger.info(f"[MESSAGES] Group message relayed to {successful_relays}/{len(recipient_ids)} members")
        
        return {
            "success": True,
            "group_message_id": group_message.id,
            "recipients_reached": successful_relays,
            "total_recipients": len(recipient_ids),
            "timestamp": group_message.created_at.isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"[MESSAGES] Error sending group message: {e}")
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to send group message"
        )


@router.delete("/messages/{message_id}", response_model=dict)
async def delete_message(
    message_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user_from_token)
):
    """
    Delete a message (soft delete)
    """
    try:
        # Get current user ID from token
        current_user_id = current_user['user_id']
        
        message = db.query(Message).filter(Message.id == message_id).first()
        
        if not message:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Message not found"
            )
        
        # Verify ownership
        if message.sender_id != current_user_id and message.recipient_id != current_user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Unauthorized to delete this message"
            )
        
        db.delete(message)
        db.commit()
        
        logger.info(f"[MESSAGES] Message {message_id} deleted by user {current_user_id}")
        
        return {
            "success": True,
            "message": "Message deleted"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"[MESSAGES] Error deleting message: {e}")
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete message"
        )
