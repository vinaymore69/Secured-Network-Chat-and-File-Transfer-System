"""
Add new user to the database
Usage: python add_user.py
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.database.init_db import SessionLocal
from app.models.models import User
from app.core.security.password_hasher import hash_password
import uuid

def add_user():
    """Add a new user to the database"""
    
    print("\n=== Add New User ===\n")
    
    # Get user input
    username = input("Enter username: ").strip()
    password = input("Enter password: ").strip()
    role = input("Enter role (master/slave) [slave]: ").strip() or "slave"
    
    if not username or not password:
        print("Error: Username and password are required!")
        return
    
    # Create database session
    db = SessionLocal()
    
    try:
        # Check if user exists
        existing = db.query(User).filter_by(username=username).first()
        if existing:
            print(f"Error: User '{username}' already exists!")
            return
        
        # Generate device ID
        device_id = f"device-{uuid.uuid4().hex[:8]}"
        
        # Hash password
        password_hash = hash_password(password)
        
        # Create user
        new_user = User(
            username=username,
            password_hash=password_hash,
            role=role,
            device_id=device_id,
            public_key=None  # Will be set on first login
        )
        
        db.add(new_user)
        db.commit()
        
        print(f"\n[OK] User created successfully!")
        print(f"  Username: {username}")
        print(f"  Role: {role}")
        print(f"  Device ID: {device_id}")
        print(f"\nUser can now login at: http://localhost:3000/pages/login.html\n")
        
    except Exception as e:
        print(f"\nError: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    add_user()
