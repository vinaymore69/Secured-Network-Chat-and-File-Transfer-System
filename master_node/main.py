"""
Secure LAN Master-Slave Encrypted Communication System
Master Node - Main Entry Point

This is the central authority server that:
- Authenticates all slave nodes
- Manages encryption keys
- Routes encrypted messages
- Stores encrypted files
- Provides audit logging
- Detects intrusions
"""

import asyncio
import uvicorn
from pathlib import Path
import sys

# Add project root to path
sys.path.append(str(Path(__file__).parent.parent))

from app.core.config import settings
from app.core.logger import setup_logger
from app.app_factory import create_app

logger = setup_logger(__name__)


async def startup_checks():
    """
    Perform startup validation checks
    """
    logger.info("=" * 60)
    logger.info("MASTER NODE - SECURE LAN COMMUNICATION SYSTEM")
    logger.info("=" * 60)
    
    # Check directories
    required_dirs = [
        settings.ENCRYPTED_STORAGE_PATH,
        settings.CERTIFICATE_PATH,
        settings.LOG_DIR,
        settings.DATABASE_DIR
    ]
    
    for dir_path in required_dirs:
        Path(dir_path).mkdir(parents=True, exist_ok=True)
        logger.info(f"[OK] Directory verified: {dir_path}")
    
    # Check certificates
    if settings.TLS_ENABLED:
        cert_file = Path(settings.TLS_CERT_PATH)
        key_file = Path(settings.TLS_KEY_PATH)
        
        if not cert_file.exists() or not key_file.exists():
            logger.warning("⚠️  TLS certificates not found!")
            logger.warning("Run: python scripts/certificate_generation/generate_ca.py")
        else:
            logger.info("[OK] TLS certificates found")
    
    logger.info(f"[OK] Node Type: {settings.NODE_TYPE.upper()}")
    logger.info(f"[OK] Node ID: {settings.NODE_ID}")
    logger.info(f"[OK] Listening on: {settings.HOST}:{settings.PORT}")
    logger.info(f"[OK] Subnet: {settings.SUBNET}")
    logger.info(f"[OK] Database: {settings.DATABASE_URL}")
    logger.info(f"[OK] Encryption: {settings.ENCRYPTION_ALGORITHM}")
    logger.info(f"[OK] IDS Enabled: {settings.IDS_ENABLED}")
    logger.info("=" * 60)


def main():
    """
    Main entry point for Master Node
    """
    # Run startup checks
    asyncio.run(startup_checks())
    
    # Create FastAPI application
    app = create_app()
    
    # Configure SSL if enabled
    ssl_config = None
    if settings.TLS_ENABLED:
        ssl_config = {
            "ssl_keyfile": settings.TLS_KEY_PATH,
            "ssl_certfile": settings.TLS_CERT_PATH,
            "ssl_ca_certs": settings.TLS_CA_PATH if Path(settings.TLS_CA_PATH).exists() else None
        }
    
    # Run server
    try:
        logger.info("[STARTUP] Starting Master Node Server...")
        uvicorn.run(
            app,
            host=settings.HOST,
            port=settings.PORT,
            log_level=settings.LOG_LEVEL.lower(),
            reload=settings.RELOAD,
            **ssl_config if ssl_config else {}
        )
    except KeyboardInterrupt:
        logger.info("⏹️  Master Node shutting down...")
    except Exception as e:
        logger.error(f"❌ Fatal error: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
