"""
AES Encryption Module
Handles AES-256-GCM encryption and decryption for message content
"""

from Crypto.Cipher import AES
from Crypto.Random import get_random_bytes
import base64
import json
from typing import Tuple, Dict, Any


class AESManager:
    """
    Manages AES-256-GCM encryption and decryption
    """
    
    def __init__(self, key_size: int = 32):
        """
        Initialize AES Manager
        
        Args:
            key_size: Key size in bytes (32 = 256 bits)
        """
        self.key_size = key_size
    
    def generate_key(self) -> bytes:
        """
        Generate random AES key
        
        Returns:
            Random key bytes
        """
        return get_random_bytes(self.key_size)
    
    def encrypt(self, plaintext: bytes, key: bytes) -> Dict[str, str]:
        """
        Encrypt data using AES-256-GCM
        
        Args:
            plaintext: Data to encrypt
            key: AES key (32 bytes for AES-256)
            
        Returns:
            Dictionary containing ciphertext, nonce, and tag (all base64 encoded)
        """
        # Create cipher object
        cipher = AES.new(key, AES.MODE_GCM)
        
        # Encrypt and get authentication tag
        ciphertext, tag = cipher.encrypt_and_digest(plaintext)
        
        # Return as base64 encoded dictionary
        return {
            'ciphertext': base64.b64encode(ciphertext).decode('utf-8'),
            'nonce': base64.b64encode(cipher.nonce).decode('utf-8'),
            'tag': base64.b64encode(tag).decode('utf-8')
        }
    
    def decrypt(self, encrypted_data: Dict[str, str], key: bytes) -> bytes:
        """
        Decrypt data using AES-256-GCM
        
        Args:
            encrypted_data: Dictionary with ciphertext, nonce, and tag
            key: AES key (32 bytes for AES-256)
            
        Returns:
            Decrypted plaintext
            
        Raises:
            ValueError: If authentication fails
        """
        # Decode base64
        ciphertext = base64.b64decode(encrypted_data['ciphertext'])
        nonce = base64.b64decode(encrypted_data['nonce'])
        tag = base64.b64decode(encrypted_data['tag'])
        
        # Create cipher object with same nonce
        cipher = AES.new(key, AES.MODE_GCM, nonce=nonce)
        
        # Decrypt and verify authentication tag
        plaintext = cipher.decrypt_and_verify(ciphertext, tag)
        
        return plaintext
    
    def encrypt_json(self, data: Dict[Any, Any], key: bytes) -> str:
        """
        Encrypt JSON data
        
        Args:
            data: Dictionary to encrypt
            key: AES key
            
        Returns:
            Base64 encoded encrypted JSON package
        """
        # Convert to JSON string
        json_str = json.dumps(data)
        plaintext = json_str.encode('utf-8')
        
        # Encrypt
        encrypted = self.encrypt(plaintext, key)
        
        # Return as base64 encoded JSON
        return base64.b64encode(json.dumps(encrypted).encode('utf-8')).decode('utf-8')
    
    def decrypt_json(self, encrypted_package: str, key: bytes) -> Dict[Any, Any]:
        """
        Decrypt JSON data
        
        Args:
            encrypted_package: Base64 encoded encrypted JSON package
            key: AES key
            
        Returns:
            Decrypted dictionary
        """
        # Decode package
        package_json = base64.b64decode(encrypted_package.encode('utf-8')).decode('utf-8')
        encrypted_data = json.loads(package_json)
        
        # Decrypt
        plaintext = self.decrypt(encrypted_data, key)
        
        # Parse JSON
        return json.loads(plaintext.decode('utf-8'))
    
    def encrypt_file(self, file_path: str, key: bytes, output_path: str) -> Dict[str, str]:
        """
        Encrypt file using AES-256-GCM
        
        Args:
            file_path: Path to file to encrypt
            key: AES key
            output_path: Path to save encrypted file
            
        Returns:
            Dictionary with encryption metadata
        """
        # Read file
        with open(file_path, 'rb') as f:
            plaintext = f.read()
        
        # Encrypt
        encrypted = self.encrypt(plaintext, key)
        
        # Save encrypted file
        with open(output_path, 'w') as f:
            json.dump(encrypted, f)
        
        return {
            'original_path': file_path,
            'encrypted_path': output_path,
            'size': len(plaintext)
        }
    
    def decrypt_file(self, encrypted_path: str, key: bytes, output_path: str) -> int:
        """
        Decrypt file using AES-256-GCM
        
        Args:
            encrypted_path: Path to encrypted file
            key: AES key
            output_path: Path to save decrypted file
            
        Returns:
            Size of decrypted file
        """
        # Read encrypted file
        with open(encrypted_path, 'r') as f:
            encrypted_data = json.load(f)
        
        # Decrypt
        plaintext = self.decrypt(encrypted_data, key)
        
        # Save decrypted file
        with open(output_path, 'wb') as f:
            f.write(plaintext)
        
        return len(plaintext)
    
    @staticmethod
    def key_to_base64(key: bytes) -> str:
        """
        Convert key to base64 string
        
        Args:
            key: Key bytes
            
        Returns:
            Base64 encoded key
        """
        return base64.b64encode(key).decode('utf-8')
    
    @staticmethod
    def key_from_base64(key_str: str) -> bytes:
        """
        Convert base64 string to key
        
        Args:
            key_str: Base64 encoded key
            
        Returns:
            Key bytes
        """
        return base64.b64decode(key_str.encode('utf-8'))


# Example usage
if __name__ == "__main__":
    aes = AESManager()
    
    # Generate key
    key = aes.generate_key()
    print(f"Generated Key (base64): {aes.key_to_base64(key)}")
    
    # Encrypt message
    message = b"Secret message for secure LAN"
    encrypted = aes.encrypt(message, key)
    print(f"\nEncrypted: {encrypted}")
    
    # Decrypt message
    decrypted = aes.decrypt(encrypted, key)
    print(f"Decrypted: {decrypted.decode('utf-8')}")
    
    # Encrypt JSON
    data = {"user": "alice", "message": "Hello Bob"}
    encrypted_json = aes.encrypt_json(data, key)
    print(f"\nEncrypted JSON: {encrypted_json[:50]}...")
    
    # Decrypt JSON
    decrypted_data = aes.decrypt_json(encrypted_json, key)
    print(f"Decrypted JSON: {decrypted_data}")
