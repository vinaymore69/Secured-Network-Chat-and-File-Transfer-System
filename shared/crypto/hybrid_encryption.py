"""
Hybrid Encryption Manager
Combines RSA (for key exchange) and AES (for message encryption)
Implements the Master-Slave multi-layer encryption protocol
"""

from typing import Dict, Any, Tuple
import json
import base64
from datetime import datetime

from shared.crypto.rsa.rsa_manager import RSAManager
from shared.crypto.aes.aes_manager import AESManager


class HybridEncryptionManager:
    """
    Manages hybrid RSA + AES encryption for secure message routing
    
    Protocol:
    1. Each node has RSA key pair
    2. Session keys (AES) are exchanged using RSA
    3. Messages are encrypted with AES
    4. Master decrypts with sender's key, re-encrypts with receiver's key
    """
    
    def __init__(self, node_id: str, rsa_manager: RSAManager):
        """
        Initialize Hybrid Encryption Manager
        
        Args:
            node_id: Unique node identifier
            rsa_manager: RSA manager for this node
        """
        self.node_id = node_id
        self.rsa = rsa_manager
        self.aes = AESManager()
        
        # Session key storage: {peer_node_id: aes_key}
        self.session_keys: Dict[str, bytes] = {}
    
    def generate_session_key(self, peer_node_id: str) -> bytes:
        """
        Generate new AES session key for peer
        
        Args:
            peer_node_id: Peer node identifier
            
        Returns:
            Generated AES key
        """
        session_key = self.aes.generate_key()
        self.session_keys[peer_node_id] = session_key
        return session_key
    
    def exchange_key(self, peer_node_id: str, peer_public_key_str: str) -> str:
        """
        Exchange session key with peer using RSA
        
        Args:
            peer_node_id: Peer node identifier
            peer_public_key_str: Peer's public key (base64 encoded)
            
        Returns:
            Encrypted session key (base64 encoded)
        """
        # Generate session key
        session_key = self.generate_session_key(peer_node_id)
        
        # Import peer's public key
        peer_public_key = self.rsa.import_public_key_string(peer_public_key_str)
        
        # Encrypt session key with peer's public key
        encrypted_key = self.rsa.encrypt(session_key, peer_public_key)
        
        return encrypted_key
    
    def receive_session_key(self, peer_node_id: str, encrypted_key: str) -> bytes:
        """
        Receive and decrypt session key from peer
        
        Args:
            peer_node_id: Peer node identifier
            encrypted_key: Encrypted session key (base64 encoded)
            
        Returns:
            Decrypted session key
        """
        # Decrypt session key with our private key
        session_key = self.rsa.decrypt(encrypted_key)
        
        # Store session key
        self.session_keys[peer_node_id] = session_key
        
        return session_key
    
    def encrypt_message(self, message: Dict[Any, Any], recipient_node_id: str) -> Dict[str, Any]:
        """
        Encrypt message for recipient
        
        Args:
            message: Message dictionary
            recipient_node_id: Recipient node identifier
            
        Returns:
            Encrypted message package
        """
        # Get session key for recipient
        if recipient_node_id not in self.session_keys:
            raise ValueError(f"No session key for {recipient_node_id}")
        
        session_key = self.session_keys[recipient_node_id]
        
        # Add metadata
        message_with_meta = {
            'sender': self.node_id,
            'recipient': recipient_node_id,
            'timestamp': datetime.utcnow().isoformat(),
            'content': message
        }
        
        # Encrypt with AES
        encrypted = self.aes.encrypt_json(message_with_meta, session_key)
        
        # Create message package
        package = {
            'sender': self.node_id,
            'recipient': recipient_node_id,
            'encrypted_data': encrypted,
            'timestamp': datetime.utcnow().isoformat()
        }
        
        return package
    
    def decrypt_message(self, package: Dict[str, Any]) -> Dict[Any, Any]:
        """
        Decrypt message from sender
        
        Args:
            package: Encrypted message package
            
        Returns:
            Decrypted message
        """
        sender_id = package['sender']
        
        # Get session key for sender
        if sender_id not in self.session_keys:
            raise ValueError(f"No session key for {sender_id}")
        
        session_key = self.session_keys[sender_id]
        
        # Decrypt with AES
        decrypted = self.aes.decrypt_json(package['encrypted_data'], session_key)
        
        # Verify sender
        if decrypted['sender'] != sender_id:
            raise ValueError("Sender mismatch - possible attack!")
        
        return decrypted['content']
    
    def relay_message(self, package: Dict[str, Any], sender_key: bytes, recipient_key: bytes) -> Dict[str, Any]:
        """
        Master node function: Decrypt message from sender, re-encrypt for recipient
        
        Args:
            package: Encrypted message package from sender
            sender_key: Sender's session key
            recipient_key: Recipient's session key
            
        Returns:
            Re-encrypted message package for recipient
        """
        # Decrypt with sender's key
        decrypted_data = self.aes.decrypt_json(package['encrypted_data'], sender_key)
        
        # Extract content
        content = decrypted_data['content']
        
        # Create new message for recipient
        new_message = {
            'sender': package['sender'],
            'recipient': package['recipient'],
            'timestamp': datetime.utcnow().isoformat(),
            'content': content,
            'relayed_by': self.node_id
        }
        
        # Encrypt with recipient's key
        encrypted = self.aes.encrypt_json(new_message, recipient_key)
        
        # Create new package
        new_package = {
            'sender': package['sender'],
            'recipient': package['recipient'],
            'encrypted_data': encrypted,
            'timestamp': datetime.utcnow().isoformat(),
            'relayed': True
        }
        
        return new_package
    
    def sign_message(self, message: Dict[Any, Any]) -> str:
        """
        Sign message with RSA private key
        
        Args:
            message: Message to sign
            
        Returns:
            Signature (base64 encoded)
        """
        message_bytes = json.dumps(message, sort_keys=True).encode('utf-8')
        return self.rsa.sign(message_bytes)
    
    def verify_message(self, message: Dict[Any, Any], signature: str, sender_public_key_str: str) -> bool:
        """
        Verify message signature
        
        Args:
            message: Message to verify
            signature: Signature (base64 encoded)
            sender_public_key_str: Sender's public key (base64 encoded)
            
        Returns:
            True if signature is valid
        """
        message_bytes = json.dumps(message, sort_keys=True).encode('utf-8')
        sender_public_key = self.rsa.import_public_key_string(sender_public_key_str)
        return self.rsa.verify(message_bytes, signature, sender_public_key)


# Example usage
if __name__ == "__main__":
    # Simulate Master and two Slaves
    
    # Master Node
    master_rsa = RSAManager()
    master_rsa.generate_key_pair()
    master = HybridEncryptionManager("master-001", master_rsa)
    
    # Slave 1
    slave1_rsa = RSAManager()
    slave1_rsa.generate_key_pair()
    slave1 = HybridEncryptionManager("slave-001", slave1_rsa)
    
    # Slave 2
    slave2_rsa = RSAManager()
    slave2_rsa.generate_key_pair()
    slave2 = HybridEncryptionManager("slave-002", slave2_rsa)
    
    print("=" * 60)
    print("HYBRID ENCRYPTION DEMO - Master-Slave Architecture")
    print("=" * 60)
    
    # Step 1: Key Exchange (Slave1 <-> Master)
    print("\n[1] Slave1 <-> Master Key Exchange")
    encrypted_key_for_master = slave1.exchange_key("master-001", master_rsa.export_public_key_string())
    master.receive_session_key("slave-001", encrypted_key_for_master)
    
    encrypted_key_for_slave1 = master.exchange_key("slave-001", slave1_rsa.export_public_key_string())
    slave1.receive_session_key("master-001", encrypted_key_for_slave1)
    print("✓ Session keys exchanged")
    
    # Step 2: Key Exchange (Slave2 <-> Master)
    print("\n[2] Slave2 <-> Master Key Exchange")
    encrypted_key_for_master2 = slave2.exchange_key("master-001", master_rsa.export_public_key_string())
    master.receive_session_key("slave-002", encrypted_key_for_master2)
    
    encrypted_key_for_slave2 = master.exchange_key("slave-002", slave2_rsa.export_public_key_string())
    slave2.receive_session_key("master-001", encrypted_key_for_slave2)
    print("✓ Session keys exchanged")
    
    # Step 3: Slave1 sends message to Slave2 (via Master)
    print("\n[3] Slave1 -> Master -> Slave2 Message Flow")
    
    original_message = {"text": "Hello Slave2 from Slave1!", "type": "chat"}
    print(f"Original: {original_message}")
    
    # Slave1 encrypts for Master
    package_to_master = slave1.encrypt_message(original_message, "master-001")
    print(f"Encrypted by Slave1: {package_to_master['encrypted_data'][:50]}...")
    
    # Master decrypts and re-encrypts for Slave2
    package_to_slave2 = master.relay_message(
        package_to_master,
        master.session_keys["slave-001"],
        master.session_keys["slave-002"]
    )
    print(f"Re-encrypted by Master: {package_to_slave2['encrypted_data'][:50]}...")
    
    # Slave2 decrypts
    package_to_slave2['sender'] = 'slave-001'  # Fix sender for decryption
    decrypted_message = slave2.decrypt_message(package_to_slave2)
    print(f"Decrypted by Slave2: {decrypted_message}")
    
    print("\n" + "=" * 60)
    print("✅ Multi-layer encryption successful!")
    print("=" * 60)
