import sys
sys.path.insert(0, 'c:/Projects/my_app_v9/master_node')
from app.core.security.password_hasher import verify_password
import sqlite3

conn = sqlite3.connect('c:/Projects/my_app_v9/master_node/database/master/secure_lan.db')
cursor = conn.cursor()
hash_value = cursor.execute('SELECT password_hash FROM users WHERE username=?', ('master',)).fetchone()[0]
conn.close()

print(f'Hash: {hash_value}')
print(f'Testing password verification...')
print(f'verify_password("master123", hash): {verify_password("master123", hash_value)}')
print(f'verify_password("wrong", hash): {verify_password("wrong", hash_value)}')
