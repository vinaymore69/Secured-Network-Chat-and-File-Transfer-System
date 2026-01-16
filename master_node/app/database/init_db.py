"""
Database initialization and connection
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, scoped_session
from sqlalchemy.pool import StaticPool
from pathlib import Path

from app.core.config import settings
from app.models.models import Base
from app.core.logger import setup_logger

logger = setup_logger(__name__)


# Create database engine
def create_db_engine():
    """Create SQLAlchemy engine"""
    
    # Ensure database directory exists
    db_path = Path(settings.DATABASE_URL.replace('sqlite+aiosqlite:///', '').replace('sqlite:///', ''))
    db_path.parent.mkdir(parents=True, exist_ok=True)
    
    # For SQLite, we need synchronous engine for initialization
    sync_db_url = settings.DATABASE_URL.replace('sqlite+aiosqlite', 'sqlite')
    
    engine = create_engine(
        sync_db_url,
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
        echo=settings.DEBUG
    )
    
    return engine


# Create session factory
engine = create_db_engine()
SessionLocal = scoped_session(
    sessionmaker(autocommit=False, autoflush=False, bind=engine)
)


def init_database():
    """Initialize database tables"""
    try:
        logger.info("[DATABASE] Creating tables...")
        Base.metadata.create_all(bind=engine)
        logger.info("[DATABASE] [OK] Database initialized successfully")
        
        # Create default master user if not exists
        create_default_master()
        
    except Exception as e:
        logger.error(f"[DATABASE] ✗ Failed to initialize database: {e}")
        raise


def create_default_master():
    """Create default master user if not exists"""
    from app.models.models import User
    from app.core.security.password_hasher import hash_password
    
    db = SessionLocal()
    try:
        # Check if master exists
        master = db.query(User).filter_by(role='master').first()
        
        if not master:
            logger.info("[DATABASE] Creating default master user...")
            
            # Generate RSA keys for master
            from shared.crypto.rsa.rsa_manager import RSAManager
            rsa = RSAManager()
            private_pem, public_pem = rsa.generate_key_pair()
            
            # Save master's private key
            key_path = Path(settings.KEY_PATH)
            key_path.mkdir(parents=True, exist_ok=True)
            
            with open(key_path / 'master_private.pem', 'wb') as f:
                f.write(private_pem)
            
            # Create master user
            master_user = User(
                username='admin',
                password_hash=hash_password('admin123'),  # Change this!
                role='master',
                device_id='master-node-001',
                public_key=public_pem.decode('utf-8')
            )
            
            db.add(master_user)
            db.commit()
            
            logger.info("[DATABASE] [OK] Default master user created")
            logger.warning("[SECURITY] ⚠ Default password is 'admin123' - CHANGE IT!")
        
    except Exception as e:
        logger.error(f"[DATABASE] Failed to create master user: {e}")
        db.rollback()
    finally:
        db.close()


def get_db():
    """Get database session (dependency injection)"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


if __name__ == "__main__":
    print("Initializing database...")
    init_database()
    print("Database initialized successfully!")
