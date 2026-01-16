"""
Message Relay Service
Handles encryption/decryption relay between nodes with different keys
"""

from typing import Dict, Optional
from datetime import datetime
from Crypto.Cipher import AES
from Crypto.Random import get_random_bytes
from Crypto.Util.Padding import pad, unpad
import base64
import json

from app.core.logger import setup_logger

logger = setup_logger(__name__)


class MessageRelayService:
    """
    Relay service that decrypts messages from sender and re-encrypts for recipient
    Each node has unique AES keys managed by the master
    """
    
    def __init__(self):
        self.node_keys: Dict[int, bytes] = {}  # user_id -> AES key
        
    def register_node_key(self, user_id: int, aes_key: bytes):
        """
        Register a node's AES encryption key
        
        Args:
            user_id: User/node identifier
            aes_key: 32-byte AES-256 key
        """
        if len(aes_key) != 32:
            raise ValueError("AES key must be 32 bytes for AES-256")
        
        self.node_keys[user_id] = aes_key
        logger.info(f"[RELAY] Registered encryption key for user {user_id}")
    
    def get_node_key(self, user_id: int) -> Optional[bytes]:
        """Get a node's encryption key"""
        return self.node_keys.get(user_id)
    
    def decrypt_from_sender(self, encrypted_message: str, sender_id: int) -> Optional[Dict]:
        """
        Decrypt message from sender using sender's key
        
        Args:
            encrypted_message: Base64 encoded encrypted message
            sender_id: Sender's user ID
            
        Returns:
            Decrypted message dict or None if failed
        """
        try:
            # Get sender's key
            sender_key = self.get_node_key(sender_id)
            if not sender_key:
                logger.error(f"[RELAY] No encryption key found for sender {sender_id}")
                return None
            
            # Decode base64
            encrypted_data = base64.b64decode(encrypted_message)
            
            # Extract IV (first 16 bytes)
            iv = encrypted_data[:16]
            ciphertext = encrypted_data[16:]
            
            # Decrypt
            cipher = AES.new(sender_key, AES.MODE_CBC, iv)
            plaintext = unpad(cipher.decrypt(ciphertext), AES.block_size)
            
            # Parse JSON
            message_dict = json.loads(plaintext.decode('utf-8'))
            
            logger.info(f"[RELAY] Decrypted message from sender {sender_id}")
            return message_dict
            
        except Exception as e:
            logger.error(f"[RELAY] Failed to decrypt from sender {sender_id}: {e}")
            return None
    
    def encrypt_for_recipient(self, message_dict: Dict, recipient_id: int) -> Optional[str]:
        """
        Encrypt message for recipient using recipient's key
        
        Args:
            message_dict: Message data dictionary
            recipient_id: Recipient's user ID
            
        Returns:
            Base64 encoded encrypted message or None if failed
        """
        try:
            # Get recipient's key
            recipient_key = self.get_node_key(recipient_id)
            if not recipient_key:
                logger.error(f"[RELAY] No encryption key found for recipient {recipient_id}")
                return None
            
            # Convert dict to JSON
            plaintext = json.dumps(message_dict).encode('utf-8')
            
            # Generate IV
            iv = get_random_bytes(16)
            
            # Encrypt
            cipher = AES.new(recipient_key, AES.MODE_CBC, iv)
            ciphertext = cipher.encrypt(pad(plaintext, AES.block_size))
            
            # Combine IV + ciphertext and encode
            encrypted_data = iv + ciphertext
            encrypted_message = base64.b64encode(encrypted_data).decode('utf-8')
            
            logger.info(f"[RELAY] Encrypted message for recipient {recipient_id}")
            return encrypted_message
            
        except Exception as e:
            logger.error(f"[RELAY] Failed to encrypt for recipient {recipient_id}: {e}")
            return None
    
    def relay_message(
        self,
        encrypted_message: str,
        sender_id: int,
        recipient_id: int,
        message_type: str = "personal"
    ) -> Optional[str]:
        """
        Complete relay: Decrypt from sender, re-encrypt for recipient
        
        Args:
            encrypted_message: Encrypted message from sender
            sender_id: Sender's user ID
            recipient_id: Recipient's user ID
            message_type: 'personal' or 'group'
            
        Returns:
            Re-encrypted message for recipient or None if failed
        """
        logger.info(f"[RELAY] Relaying {message_type} message: {sender_id} → {recipient_id}")
        
        # Step 1: Decrypt from sender
        message_dict = self.decrypt_from_sender(encrypted_message, sender_id)
        if not message_dict:
            return None
        
        # Add metadata
        message_dict['relayed_at'] = datetime.utcnow().isoformat()
        message_dict['message_type'] = message_type
        
        # Step 2: Re-encrypt for recipient
        re_encrypted = self.encrypt_for_recipient(message_dict, recipient_id)
        
        if re_encrypted:
            logger.info(f"[RELAY] Successfully relayed message to {recipient_id}")
        
        return re_encrypted
    
    def relay_to_group(
        self,
        encrypted_message: str,
        sender_id: int,
        recipient_ids: list
    ) -> Dict[int, Optional[str]]:
        """
        Relay message to multiple recipients (group chat)
        
        Args:
            encrypted_message: Encrypted message from sender
            sender_id: Sender's user ID
            recipient_ids: List of recipient user IDs
            
        Returns:
            Dict mapping recipient_id to encrypted message
        """
        logger.info(f"[RELAY] Relaying group message: {sender_id} → {len(recipient_ids)} recipients")
        
        # Decrypt once from sender
        message_dict = self.decrypt_from_sender(encrypted_message, sender_id)
        if not message_dict:
            return {}
        
        # Add group metadata
        message_dict['relayed_at'] = datetime.utcnow().isoformat()
        message_dict['message_type'] = 'group'
        message_dict['group_size'] = len(recipient_ids)
        
        # Encrypt for each recipient
        result = {}
        for recipient_id in recipient_ids:
            re_encrypted = self.encrypt_for_recipient(message_dict, recipient_id)
            result[recipient_id] = re_encrypted
            
            if re_encrypted:
                logger.info(f"[RELAY] Encrypted for group member {recipient_id}")
        
        logger.info(f"[RELAY] Group relay complete: {len(result)}/{len(recipient_ids)} successful")
        return result
    
    def generate_node_key(self) -> bytes:
        """Generate a new random AES-256 key for a node"""
        key = get_random_bytes(32)
        logger.info("[RELAY] Generated new AES-256 key")
        return key


# Global relay service instance
relay_service = MessageRelayService()
