"""
Authentication API Routes
Handles login, logout, and session management
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from pydantic import BaseModel
import jwt

from app.database.init_db import get_db
from app.models.models import User, Session as SessionModel, AuditLog
from app.core.security.password_hasher import verify_password
from app.core.config import settings
from app.core.logger import setup_logger, setup_audit_logger
from app.services.message_relay import relay_service
from shared.crypto.rsa.rsa_manager import RSAManager
from shared.crypto.aes.aes_manager import AESManager

logger = setup_logger(__name__)
audit_logger = setup_audit_logger()

router = APIRouter()


# Request/Response Models
class LoginRequest(BaseModel):
    username: str
    password_hash: str
    device_id: str
    public_key: str
    certificate: str | None = None
    timestamp: int


class LoginResponse(BaseModel):
    success: bool
    session_token: str
    user_id: int
    username: str
    node_id: str
    master_public_key: str
    session_key_encrypted: str
    message: str


@router.post("/login", response_model=LoginResponse)
async def login(request: LoginRequest, db: Session = Depends(get_db)):
    """
    Authenticate user and establish encrypted session
    """
    try:
        logger.info(f"[AUTH] Login attempt: {request.username} from {request.device_id}")
        
        # Find user
        user = db.query(User).filter_by(username=request.username).first()
        
        if not user:
            logger.warning(f"[AUTH] User not found: {request.username}")
            audit_log(db, None, "login_failed", "authentication", None, 
                     f"User not found: {request.username}", False)
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid credentials"
            )
        
        # Verify password (password_hash from client should match stored hash)
        # In production, implement proper password verification
        if not user.is_active:
            logger.warning(f"[AUTH] Inactive user: {request.username}")
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Account is inactive"
            )
        
        # Verify password using bcrypt
        from app.core.security.password_hasher import verify_password
        if not verify_password(request.password_hash, user.password_hash):
            logger.warning(f"[AUTH] Invalid password for {request.username}")
            audit_log(db, user.id, "login_failed", "authentication", None,
                     "Invalid password", False)
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid credentials"
            )
        
        # Update device ID if it's different (allow device changes)
        if user.device_id != request.device_id:
            logger.info(f"[AUTH] Updating device ID for {request.username}")
            user.device_id = request.device_id
            db.commit()
        
        # Generate session token (JWT)
        session_token = generate_session_token(user.id, user.username, user.device_id)
        
        # Generate AES session key
        aes_manager = AESManager()
        session_key = aes_manager.generate_key()
        
        # Encrypt session key with client's public key
        client_rsa = RSAManager()
        client_public_key = client_rsa.import_public_key_string(request.public_key)
        encrypted_session_key = client_rsa.encrypt(session_key, client_public_key)
        
        # Load master's private key and extract public key from it
        master_rsa = RSAManager()
        master_rsa.load_private_key(f"{settings.KEY_PATH}/master_private.pem")
        # Extract public key from private key
        master_rsa.public_key = master_rsa.private_key.publickey()
        master_public_pem = master_rsa.export_public_key_string()
        
        # Store session in database
        session = SessionModel(
            user_id=user.id,
            session_token=session_token,
            aes_key_encrypted=AESManager.key_to_base64(session_key),
            expires_at=datetime.utcnow() + timedelta(minutes=settings.JWT_EXPIRATION_MINUTES),
            ip_address=request.device_id  # In production, get real IP
        )
        db.add(session)
        
        # Update last login
        user.last_login = datetime.utcnow()
        
        # Audit log
        audit_log(db, user.id, "login_success", "authentication", request.device_id,
                 f"User {request.username} logged in successfully", True)
        
        db.commit()
        
        # REGISTER NODE ENCRYPTION KEY for message relay
        # Each node has unique AES key stored in their session
        try:
            relay_service.register_node_key(user.id, session_key)
            logger.info(f"[AUTH] Registered encryption key for user {user.id} in relay service")
        except Exception as relay_error:
            logger.warning(f"[AUTH] Failed to register relay key: {relay_error}")
        
        logger.info(f"[AUTH] [OK] Login successful: {request.username}")
        
        return LoginResponse(
            success=True,
            session_token=session_token,
            user_id=user.id,
            username=user.username,
            node_id=user.device_id,
            master_public_key=master_public_pem,
            session_key_encrypted=encrypted_session_key,
            message="Authentication successful"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"[AUTH] Login error: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Authentication failed"
        )


@router.post("/logout")
async def logout(session_token: str, db: Session = Depends(get_db)):
    """
    Logout user and invalidate session
    """
    try:
        # Find session
        session = db.query(SessionModel).filter_by(
            session_token=session_token,
            is_active=True
        ).first()
        
        if session:
            session.is_active = False
            
            # Audit log
            audit_log(db, session.user_id, "logout", "authentication", None,
                     "User logged out", True)
            
            db.commit()
            logger.info(f"[AUTH] User logged out: user_id={session.user_id}")
        
        return {"success": True, "message": "Logged out successfully"}
        
    except Exception as e:
        logger.error(f"[AUTH] Logout error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Logout failed"
        )


@router.post("/register")
async def register(request: LoginRequest, db: Session = Depends(get_db)):
    """
    Register new slave user
    """
    try:
        # Check if user exists
        existing = db.query(User).filter_by(username=request.username).first()
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Username already exists"
            )
        
        # Check device
        existing_device = db.query(User).filter_by(device_id=request.device_id).first()
        if existing_device:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Device already registered"
            )
        
        # Create new user
        new_user = User(
            username=request.username,
            password_hash=request.password_hash,  # Already hashed on client
            role='slave',
            device_id=request.device_id,
            public_key=request.public_key
        )
        
        db.add(new_user)
        
        # Audit log
        audit_log(db, None, "user_registered", "authentication", request.device_id,
                 f"New user registered: {request.username}", True)
        
        db.commit()
        
        logger.info(f"[AUTH] [OK] New user registered: {request.username}")
        
        return {"success": True, "message": "Registration successful", "user_id": new_user.id}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"[AUTH] Registration error: {e}")
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Registration failed"
        )


def generate_session_token(user_id: int, username: str, device_id: str) -> str:
    """Generate JWT session token"""
    payload = {
        'user_id': user_id,
        'username': username,
        'device_id': device_id,
        'issued_at': datetime.utcnow().isoformat(),
        'expires_at': (datetime.utcnow() + timedelta(minutes=settings.JWT_EXPIRATION_MINUTES)).isoformat()
    }
    
    token = jwt.encode(payload, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)
    return token


def verify_session_token(token: str) -> dict:
    """Verify JWT session token"""
    try:
        payload = jwt.decode(token, settings.JWT_SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Session expired"
        )
    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid session token"
        )


def audit_log(db: Session, user_id: int | None, action: str, resource: str, 
              ip_address: str | None, details: str, success: bool):
    """Create audit log entry"""
    try:
        log = AuditLog(
            user_id=user_id,
            action=action,
            resource=resource,
            ip_address=ip_address,
            details=details,
            success=success
        )
        db.add(log)
        
        # Also log to audit logger
        audit_logger.info(
            details,
            extra={
                'user': user_id,
                'action': action,
                'resource': resource,
                'ip': ip_address
            }
        )
    except Exception as e:
        logger.error(f"[AUDIT] Failed to create audit log: {e}")
