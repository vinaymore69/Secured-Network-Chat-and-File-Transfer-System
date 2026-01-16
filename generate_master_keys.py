"""
Generate Master Node RSA Key Pair
"""
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from shared.crypto.rsa.rsa_manager import RSAManager

# Generate key pair for master node
rsa = RSAManager(key_size=2048)
private_pem, public_pem = rsa.generate_key_pair()

# Save keys
key_path = Path(__file__).parent / "master_node" / "storage" / "keys"
key_path.mkdir(parents=True, exist_ok=True)

with open(key_path / "master_private.pem", 'wb') as f:
    f.write(private_pem if isinstance(private_pem, bytes) else private_pem.encode('utf-8'))

with open(key_path / "master_public.pem", 'wb') as f:
    f.write(public_pem if isinstance(public_pem, bytes) else public_pem.encode('utf-8'))

print(f"[✓] Master node keys generated successfully at: {key_path}")
print(f"    - master_private.pem")
print(f"    - master_public.pem")
