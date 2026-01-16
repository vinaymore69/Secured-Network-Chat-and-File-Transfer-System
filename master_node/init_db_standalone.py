"""
Standalone database initialization script
Run from master_node directory: python init_db_standalone.py
"""

import sys
import os
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.models.models import Base, User
from app.models.groups import Group, GroupMessage  # Import groups models
from app.core.security.password_hasher import hash_password

# Database setup
DB_PATH = Path(__file__).parent.parent / "database" / "master" / "secure_lan.db"
DB_PATH.parent.mkdir(parents=True, exist_ok=True)

DATABASE_URL = f"sqlite:///{DB_PATH}"

print(f"[*] Initializing database at: {DB_PATH}")

# Create engine
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},
    echo=False
)

# Create all tables
print("[*] Creating database tables...")
Base.metadata.create_all(bind=engine)
print("[✓] Tables created successfully")

# Create session
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
db = SessionLocal()

try:
    # Check if master user exists
    master_user = db.query(User).filter(User.username == "master").first()
    
    if not master_user:
        print("[*] Creating default master user...")
        
        # Hash password
        hashed_password = hash_password("master123")
        
        # Create master user
        master_user = User(
            username="master",
            password_hash=hashed_password,
            role="master",
            device_id="MASTER_NODE_000",
            public_key="MASTER_PUBLIC_KEY_PLACEHOLDER",  # Will be replaced on first login
            is_active=True
        )
        
        db.add(master_user)
        db.commit()
        
        print("[✓] Master user created successfully")
        print("    Username: master")
        print("    Password: master123")
        print("    ⚠️  CHANGE THIS PASSWORD IMMEDIATELY IN PRODUCTION!")
    else:
        print("[!] Master user already exists")
        
finally:
    db.close()

print("\n[✓] Database initialization complete!")
print(f"[*] Database location: {DB_PATH.absolute()}")
