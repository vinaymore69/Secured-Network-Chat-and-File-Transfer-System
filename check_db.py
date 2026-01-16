import sqlite3
conn = sqlite3.connect('c:/Projects/my_app_v9/database/master/secure_lan.db')
cursor = conn.cursor()

# Get master user details
cursor.execute('SELECT id, username, device_id, password_hash, is_active FROM users WHERE username="master"')
user = cursor.fetchone()
if user:
    print(f"Master user found:")
    print(f"  ID: {user[0]}")
    print(f"  Username: {user[1]}")
    print(f"  Device ID: {user[2]}")
    print(f"  Password Hash: {user[3][:50]}...")
    print(f"  Is Active: {user[4]}")
else:
    print("Master user NOT found!")

conn.close()
