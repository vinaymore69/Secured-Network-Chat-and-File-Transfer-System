"""
FastAPI Application Factory
Creates and configures the FastAPI application with all routes and middleware
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from contextlib import asynccontextmanager

from app.core.config import settings
from app.core.logger import setup_logger

logger = setup_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan events
    """
    # Startup
    logger.info("[STARTUP] Master Node starting up...")
    logger.info(f"Node ID: {settings.NODE_ID}")
    logger.info(f"Listening on: {settings.HOST}:{settings.PORT}")
    
    # Initialize database
    # await init_database()
    
    # Start background tasks
    # asyncio.create_task(key_rotation_task())
    # asyncio.create_task(intrusion_detection_task())
    
    yield
    
    # Shutdown
    logger.info("⏹️  Master Node shutting down...")


def create_app() -> FastAPI:
    """
    Create and configure FastAPI application
    
    Returns:
        Configured FastAPI application
    """
    
    app = FastAPI(
        title="Secure LAN Master Node",
        description="Master Node for Secure LAN-Restricted Encrypted Communication System",
        version="1.0.0",
        docs_url="/api/docs" if settings.DEBUG else None,
        redoc_url="/api/redoc" if settings.DEBUG else None,
        lifespan=lifespan
    )
    
    # CORS Middleware (restricted to LAN)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[
            "http://localhost:3000",
            "http://127.0.0.1:3000",
            "http://localhost:8080",
            "http://127.0.0.1:8080",
            "http://localhost:8443",
            "http://127.0.0.1:8443",
            f"http://{settings.SUBNET}",
            f"https://{settings.SUBNET}"
        ],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    # Trusted Host Middleware
    app.add_middleware(
        TrustedHostMiddleware,
        allowed_hosts=[settings.SUBNET, "localhost", "127.0.0.1"]
    )
    
    # Register routes
    from app.api.routes import auth, messages, files, users, groups
    app.include_router(auth.router, prefix="/api/auth", tags=["Authentication"])
    app.include_router(messages.router, prefix="/api", tags=["Messages"])
    app.include_router(files.router, prefix="/api", tags=["Files"])
    app.include_router(users.router, prefix="/api", tags=["Users"])
    app.include_router(groups.router, prefix="/api", tags=["Groups"])
    
    # Health check endpoint
    @app.get("/health")
    async def health_check():
        return {
            "status": "healthy",
            "node_type": settings.NODE_TYPE,
            "node_id": settings.NODE_ID,
            "version": "1.0.0"
        }
    
    @app.get("/")
    async def root():
        return {
            "message": "Secure LAN Master Node",
            "node_id": settings.NODE_ID,
            "status": "active"
        }
    
    logger.info("[OK] FastAPI application created")
    
    return app
