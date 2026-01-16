import sys
import json
sys.path.insert(0, 'c:/Projects/my_app_v9')
from shared.crypto.rsa.rsa_manager import RSAManager

# Generate test RSA key pair
rsa = RSAManager()
rsa.generate_key_pair()
public_key = rsa.export_public_key_string()

# Create test login request
login_data = {
    "username": "master",
    "password_hash": "master123",  # Plain password
    "device_id": "test-device-123",
    "public_key": public_key,
    "certificate": None,
    "timestamp": 1234567890
}

print(json.dumps(login_data, indent=2))
