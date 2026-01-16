"""
Files API Routes
Handles encrypted file upload, download, and management
"""

from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.orm import Session
from typing import List
from pathlib import Path
from datetime import datetime
import os
import hashlib
from pydantic import BaseModel

from app.models.models import File as FileModel, User
from app.database.init_db import SessionLocal
from app.core.logger import setup_logger

logger = setup_logger(__name__)

router = APIRouter()

# Storage configuration
STORAGE_PATH = Path("master_node/storage/encrypted_files")
STORAGE_PATH.mkdir(parents=True, exist_ok=True)
MAX_FILE_SIZE = 100 * 1024 * 1024  # 100MB


class FileResponse(BaseModel):
    """File response model"""
    id: int
    filename: str
    size: int
    file_hash: str
    created_at: datetime
    uploader_username: str
    
    class Config:
        from_attributes = True


def get_db():
    """Get database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/files/upload", response_model=dict)
async def upload_files(
    files: List[UploadFile] = File(...),
    db: Session = Depends(get_db),
    current_user_id: int = 1  # TODO: Get from token
):
    """
    Upload encrypted files
    
    - **files**: List of files to upload
    """
    try:
        uploaded_files = []
        
        for file in files:
            # Validate file
            if not file.filename:
                logger.warning("[FILES] Attempted upload with empty filename")
                continue
            
            # Read file content
            content = await file.read()
            file_size = len(content)
            
            # Check file size
            if file_size > MAX_FILE_SIZE:
                logger.warning(f"[FILES] File too large: {file.filename} ({file_size} bytes)")
                continue
            
            # Calculate file hash
            file_hash = hashlib.sha256(content).hexdigest()
            
            # Check for duplicates
            existing = db.query(FileModel).filter(FileModel.file_hash == file_hash).first()
            if existing:
                logger.info(f"[FILES] Duplicate file detected: {file.filename}")
                uploaded_files.append({
                    "filename": file.filename,
                    "size": file_size,
                    "message": "Duplicate file (already uploaded)"
                })
                continue
            
            # Generate unique filename
            file_ext = Path(file.filename).suffix
            safe_filename = f"{file_hash[:16]}{file_ext}"
            file_path = STORAGE_PATH / safe_filename
            
            # Save file
            with open(file_path, 'wb') as f:
                f.write(content)
            
            # Create database entry
            import uuid
            db_file = FileModel(
                file_id=str(uuid.uuid4()),
                filename=file.filename,
                encrypted_path=safe_filename,
                file_size=file_size,
                file_hash=file_hash,
                encryption_key_hash=file_hash,  # Placeholder
                uploader_id=current_user_id,
                uploaded_at=datetime.utcnow()
            )
            
            db.add(db_file)
            db.commit()
            db.refresh(db_file)
            
            logger.info(f"[FILES] File uploaded: {file.filename} (ID: {db_file.id}, Size: {file_size}, Hash: {file_hash[:16]}...)")
            
            uploaded_files.append({
                "file_id": db_file.id,
                "filename": file.filename,
                "size": file_size,
                "hash": file_hash[:16]
            })
        
        return {
            "success": True,
            "files": uploaded_files,
            "count": len(uploaded_files)
        }
        
    except Exception as e:
        logger.error(f"[FILES] Error uploading files: {e}")
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to upload files"
        )


@router.get("/files", response_model=dict)
async def list_files(
    db: Session = Depends(get_db),
    current_user_id: int = 1  # TODO: Get from token
):
    """
    List all files available to the user
    """
    try:
        files = db.query(FileModel).order_by(FileModel.uploaded_at.desc()).all()
        
        file_list = []
        for file in files:
            uploader = db.query(User).filter(User.id == file.uploader_id).first()
            file_list.append({
                "id": file.id,
                "filename": file.filename,
                "size": file.file_size,
                "file_hash": file.file_hash[:16] + "...",
                "uploaded_at": file.uploaded_at.isoformat(),
                "uploader_username": uploader.username if uploader else "Unknown"
            })
        
        logger.info(f"[FILES] Listed {len(file_list)} files")
        
        return {
            "success": True,
            "files": file_list,
            "count": len(file_list)
        }
        
    except Exception as e:
        logger.error(f"[FILES] Error listing files: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to list files"
        )


@router.get("/files/{file_id}/download")
async def download_file(
    file_id: int,
    db: Session = Depends(get_db),
    current_user_id: int = 1  # TODO: Get from token
):
    """
    Download encrypted file
    
    - **file_id**: ID of file to download
    """
    try:
        file = db.query(FileModel).filter(FileModel.id == file_id).first()
        
        if not file:
            logger.warning(f"[FILES] Download attempt for non-existent file: {file_id}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="File not found"
            )
        
        file_path = STORAGE_PATH / file.file_path
        
        if not file_path.exists():
            logger.error(f"[FILES] File not found on disk: {file_path}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="File not found on storage"
            )
        
        logger.info(f"[FILES] File downloaded: {file.filename} (ID: {file_id})")
        
        # Return file as response
        from fastapi.responses import FileResponse
        return FileResponse(
            path=file_path,
            filename=file.filename,
            media_type="application/octet-stream"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"[FILES] Error downloading file: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to download file"
        )


@router.get("/files/{file_id}/info", response_model=dict)
async def get_file_info(
    file_id: int,
    db: Session = Depends(get_db)
):
    """
    Get file information
    
    - **file_id**: ID of file
    """
    try:
        file = db.query(FileModel).filter(FileModel.id == file_id).first()
        
        if not file:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="File not found"
            )
        
        uploader = db.query(User).filter(User.id == file.uploader_id).first()
        
        return {
            "success": True,
            "file": {
                "id": file.id,
                "filename": file.filename,
                "size": file.file_size,
                "file_hash": file.file_hash,
                "uploaded_at": file.uploaded_at.isoformat(),
                "uploader_username": uploader.username if uploader else "Unknown",
                "uploader_id": file.uploader_id
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"[FILES] Error getting file info: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get file info"
        )


@router.delete("/files/{file_id}", response_model=dict)
async def delete_file(
    file_id: int,
    db: Session = Depends(get_db),
    current_user_id: int = 1  # TODO: Get from token
):
    """
    Delete a file (only uploader can delete)
    
    - **file_id**: ID of file to delete
    """
    try:
        file = db.query(FileModel).filter(FileModel.id == file_id).first()
        
        if not file:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="File not found"
            )
        
        # Verify ownership
        if file.uploader_id != current_user_id:
            logger.warning(f"[FILES] Unauthorized delete attempt for file {file_id} by user {current_user_id}")
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Unauthorized to delete this file"
            )
        
        # Delete from storage
        file_path = STORAGE_PATH / file.file_path
        if file_path.exists():
            file_path.unlink()
        
        # Delete from database
        db.delete(file)
        db.commit()
        
        logger.info(f"[FILES] File deleted: {file.filename} (ID: {file_id})")
        
        return {
            "success": True,
            "message": "File deleted"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"[FILES] Error deleting file: {e}")
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete file"
        )
