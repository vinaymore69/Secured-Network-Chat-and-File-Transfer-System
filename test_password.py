import sys
sys.path.insert(0, 'c:/Projects/my_app_v9/master_node')

from app.core.security.password_hasher import verify_password

# Get the stored hash from database
import sqlite3
conn = sqlite3.connect('c:/Projects/my_app_v9/database/master/secure_lan.db')
cursor = conn.cursor()
cursor.execute('SELECT password_hash FROM users WHERE username="master"')
stored_hash = cursor.fetchone()[0]
conn.close()

print(f"Stored hash: {stored_hash}")
print(f"Testing with password: master123")

# Test verification
result = verify_password("master123", stored_hash)
print(f"Verification result: {result}")

if result:
    print("✓ Password verification WORKS!")
else:
    print("✗ Password verification FAILED!")
