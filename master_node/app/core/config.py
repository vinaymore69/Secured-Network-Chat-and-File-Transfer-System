"""
Application Configuration
Loads environment variables and provides application settings
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env file
env_path = Path(__file__).parent.parent.parent / "master_node" / ".env"
if env_path.exists():
    load_dotenv(env_path)

try:
    from pydantic_settings import BaseSettings
except ImportError:
    from pydantic import BaseSettings
    
from typing import List


class Settings(BaseSettings):
    """
    Application settings loaded from environment variables
    """
    
    class Config:
        env_file = ".env"
        case_sensitive = False
    
    # Node Configuration
    NODE_TYPE: str = "master"
    NODE_ID: str = "master-node-001"
    NODE_NAME: str = "Master Server"
    
    # Network
    HOST: str = "0.0.0.0"
    PORT: int = 8443
    SUBNET: str = "192.168.1.0/24"
    ALLOWED_IPS: str = "192.168.1.0/24"
    
    # Master Server (for slave nodes)
    MASTER_HOST: str = "192.168.1.1"
    MASTER_PORT: int = 8443
    
    # Database
    DATABASE_URL: str = "sqlite+aiosqlite:///database/master/secure_lan.db"
    DATABASE_ENCRYPTION_KEY: str = "change-this-key"
    
    # Security
    SECRET_KEY: str = "your-super-secret-key"
    JWT_SECRET_KEY: str = "your-jwt-secret-key"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRATION_MINUTES: int = 60
    SESSION_TIMEOUT_MINUTES: int = 30
    
    # Encryption
    RSA_KEY_SIZE: int = 2048
    AES_KEY_SIZE: int = 256
    ENCRYPTION_ALGORITHM: str = "AES-256-GCM"
    KEY_ROTATION_INTERVAL_MINUTES: int = 10
    
    # TLS/SSL
    TLS_ENABLED: bool = False
    TLS_CERT_PATH: str = "storage/certificates/server.crt"
    TLS_KEY_PATH: str = "storage/certificates/server.key"
    TLS_CA_PATH: str = "storage/certificates/ca.crt"
    
    # Certificate Authority
    CA_ENABLED: bool = True
    CA_CERT_VALIDITY_DAYS: int = 365
    CA_ORGANIZATION: str = "SecureLAN"
    CA_COUNTRY: str = "US"
    
    # File Storage
    MAX_FILE_SIZE_MB: int = 100
    ALLOWED_FILE_TYPES: str = "pdf,doc,docx,txt,jpg,png,gif,mp4,mp3"
    ENCRYPTED_STORAGE_PATH: str = "master_node/storage/encrypted_files"
    
    # Paths
    CERTIFICATE_PATH: str = "master_node/storage/certificates"
    KEY_PATH: str = "storage/keys"  # Relative to master_node directory where server runs
    LOG_DIR: str = "master_node/logs"
    DATABASE_DIR: str = "database/master"
    
    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FILE_PATH: str = "logs/system/app.log"
    AUDIT_LOG_PATH: str = "logs/audit/audit.log"
    SECURITY_LOG_PATH: str = "logs/security/security.log"
    
    # Rate Limiting
    RATE_LIMIT_PER_MINUTE: int = 60
    MAX_CONNECTIONS_PER_CLIENT: int = 5
    
    # Intrusion Detection
    IDS_ENABLED: bool = True
    ARP_SPOOFING_DETECTION: bool = True
    MITM_DETECTION: bool = True
    REPLAY_ATTACK_WINDOW_SECONDS: int = 60
    
    # Monitoring
    MONITORING_ENABLED: bool = True
    PERFORMANCE_METRICS: bool = True
    TRAFFIC_ANALYSIS: bool = True
    
    # Chat
    MAX_MESSAGE_LENGTH: int = 4096
    MESSAGE_HISTORY_LIMIT: int = 1000
    TYPING_INDICATOR_TIMEOUT: int = 3
    
    # Watermark
    WATERMARK_ENABLED: bool = True
    WATERMARK_TEXT: str = "{device_id} - {timestamp}"
    
    # Development
    DEBUG: bool = False
    RELOAD: bool = False
    
    class Config:
        env_file = ".env.master"
        case_sensitive = True
    
    def get_allowed_file_types(self) -> List[str]:
        """Get list of allowed file extensions"""
        return [ext.strip() for ext in self.ALLOWED_FILE_TYPES.split(",")]


# Global settings instance
settings = Settings()
