"""
RSA Encryption Module
Handles RSA key generation, encryption, decryption, and key exchange
"""

from Crypto.PublicKey import RSA
from Crypto.Cipher import PKCS1_OAEP
from Crypto.Signature import pkcs1_15
from Crypto.Hash import SHA256
import base64
from typing import Tuple, Optional
from pathlib import Path


class RSAManager:
    """
    Manages RSA key pairs and cryptographic operations
    """
    
    def __init__(self, key_size: int = 2048):
        """
        Initialize RSA Manager
        
        Args:
            key_size: RSA key size in bits (default: 2048)
        """
        self.key_size = key_size
        self.private_key: Optional[RSA.RsaKey] = None
        self.public_key: Optional[RSA.RsaKey] = None
    
    def generate_key_pair(self) -> Tuple[bytes, bytes]:
        """
        Generate new RSA key pair
        
        Returns:
            Tuple of (private_key_pem, public_key_pem)
        """
        key = RSA.generate(self.key_size)
        
        self.private_key = key
        self.public_key = key.publickey()
        
        private_pem = key.export_key()
        public_pem = self.public_key.export_key()
        
        return private_pem, public_pem
    
    def load_private_key(self, key_path: str) -> None:
        """
        Load private key from file
        
        Args:
            key_path: Path to private key file
        """
        with open(key_path, 'rb') as f:
            self.private_key = RSA.import_key(f.read())
    
    def load_public_key(self, key_path: str) -> None:
        """
        Load public key from file
        
        Args:
            key_path: Path to public key file
        """
        with open(key_path, 'rb') as f:
            self.public_key = RSA.import_key(f.read())
    
    def save_key_pair(self, private_path: str, public_path: str) -> None:
        """
        Save key pair to files
        
        Args:
            private_path: Path to save private key
            public_path: Path to save public key
        """
        if not self.private_key or not self.public_key:
            raise ValueError("Key pair not generated")
        
        # Create directories if they don't exist
        Path(private_path).parent.mkdir(parents=True, exist_ok=True)
        Path(public_path).parent.mkdir(parents=True, exist_ok=True)
        
        # Save private key (encrypted)
        with open(private_path, 'wb') as f:
            f.write(self.private_key.export_key())
        
        # Save public key
        with open(public_path, 'wb') as f:
            f.write(self.public_key.export_key())
    
    def encrypt(self, plaintext: bytes, public_key: Optional[RSA.RsaKey] = None) -> str:
        """
        Encrypt data using RSA public key with SHA-256 hash
        
        Args:
            plaintext: Data to encrypt
            public_key: Public key to use (uses loaded key if None)
            
        Returns:
            Base64 encoded ciphertext
        """
        key = public_key if public_key else self.public_key
        
        if not key:
            raise ValueError("Public key not loaded")
        
        cipher = PKCS1_OAEP.new(key, hashAlgo=SHA256)
        ciphertext = cipher.encrypt(plaintext)
        
        return base64.b64encode(ciphertext).decode('utf-8')
    
    def decrypt(self, ciphertext: str) -> bytes:
        """
        Decrypt data using RSA private key with SHA-256 hash
        
        Args:
            ciphertext: Base64 encoded ciphertext
            
        Returns:
            Decrypted plaintext
        """
        if not self.private_key:
            raise ValueError("Private key not loaded")
        
        cipher = PKCS1_OAEP.new(self.private_key, hashAlgo=SHA256)
        ciphertext_bytes = base64.b64decode(ciphertext.encode('utf-8'))
        
        plaintext = cipher.decrypt(ciphertext_bytes)
        
        return plaintext
    
    def sign(self, message: bytes) -> str:
        """
        Sign message using RSA private key
        
        Args:
            message: Message to sign
            
        Returns:
            Base64 encoded signature
        """
        if not self.private_key:
            raise ValueError("Private key not loaded")
        
        hash_obj = SHA256.new(message)
        signature = pkcs1_15.new(self.private_key).sign(hash_obj)
        
        return base64.b64encode(signature).decode('utf-8')
    
    def verify(self, message: bytes, signature: str, public_key: Optional[RSA.RsaKey] = None) -> bool:
        """
        Verify signature using RSA public key
        
        Args:
            message: Original message
            signature: Base64 encoded signature
            public_key: Public key to use (uses loaded key if None)
            
        Returns:
            True if signature is valid
        """
        key = public_key if public_key else self.public_key
        
        if not key:
            raise ValueError("Public key not loaded")
        
        try:
            hash_obj = SHA256.new(message)
            signature_bytes = base64.b64decode(signature.encode('utf-8'))
            pkcs1_15.new(key).verify(hash_obj, signature_bytes)
            return True
        except (ValueError, TypeError):
            return False
    
    def export_public_key_string(self) -> str:
        """
        Export public key as PEM string
        
        Returns:
            PEM formatted public key string
        """
        if not self.public_key:
            raise ValueError("Public key not loaded")
        
        return self.public_key.export_key().decode('utf-8')
    
    def import_public_key_string(self, key_string: str) -> RSA.RsaKey:
        """
        Import public key from string
        
        Args:
            key_string: Base64 encoded public key or PEM format
            
        Returns:
            RSA public key object
        """
        # If it's PEM format, strip headers and decode
        if '-----BEGIN' in key_string:
            # Extract base64 content between PEM headers
            key_string = key_string.replace('-----BEGIN PUBLIC KEY-----', '')
            key_string = key_string.replace('-----END PUBLIC KEY-----', '')
            key_string = key_string.replace('\n', '').replace('\r', '').strip()
        
        key_bytes = base64.b64decode(key_string.encode('utf-8'))
        return RSA.import_key(key_bytes)


# Example usage
if __name__ == "__main__":
    # Generate key pair
    rsa = RSAManager(key_size=2048)
    private_pem, public_pem = rsa.generate_key_pair()
    
    print("Private Key (first 50 chars):", private_pem[:50])
    print("Public Key (first 50 chars):", public_pem[:50])
    
    # Encrypt and decrypt
    message = b"Hello, Secure LAN!"
    encrypted = rsa.encrypt(message)
    decrypted = rsa.decrypt(encrypted)
    
    print(f"\nOriginal: {message}")
    print(f"Encrypted: {encrypted[:50]}...")
    print(f"Decrypted: {decrypted}")
    
    # Sign and verify
    signature = rsa.sign(message)
    is_valid = rsa.verify(message, signature)
    
    print(f"\nSignature: {signature[:50]}...")
    print(f"Valid: {is_valid}")
