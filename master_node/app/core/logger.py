"""
Logging Configuration
Provides structured logging for system, audit, and security events
"""

import logging
import sys
from pathlib import Path
from logging.handlers import RotatingFileHandler
from pythonjsonlogger import jsonlogger
import colorlog


def setup_logger(name: str, log_level: str = "INFO") -> logging.Logger:
    """
    Setup structured logger with console and file output
    
    Args:
        name: Logger name (usually __name__)
        log_level: Logging level
        
    Returns:
        Configured logger instance
    """
    
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, log_level.upper()))
    
    # Prevent duplicate handlers
    if logger.handlers:
        return logger
    
    # Console Handler with colors and UTF-8 support
    import io
    utf8_stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    console_handler = colorlog.StreamHandler(utf8_stdout)
    console_handler.setLevel(logging.DEBUG)
    
    console_format = colorlog.ColoredFormatter(
        "%(log_color)s%(asctime)s [%(levelname)8s]%(reset)s %(name)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        log_colors={
            'DEBUG': 'cyan',
            'INFO': 'green',
            'WARNING': 'yellow',
            'ERROR': 'red',
            'CRITICAL': 'red,bg_white',
        }
    )
    console_handler.setFormatter(console_format)
    
    # File Handler (JSON format for log analysis)
    log_dir = Path("master_node/logs/system")
    log_dir.mkdir(parents=True, exist_ok=True)
    
    file_handler = RotatingFileHandler(
        log_dir / "app.log",
        maxBytes=10 * 1024 * 1024,  # 10MB
        backupCount=5,
        encoding='utf-8'
    )
    file_handler.setLevel(logging.INFO)
    
    json_format = jsonlogger.JsonFormatter(
        "%(asctime)s %(name)s %(levelname)s %(message)s"
    )
    file_handler.setFormatter(json_format)
    
    logger.addHandler(console_handler)
    logger.addHandler(file_handler)
    
    return logger


def setup_audit_logger() -> logging.Logger:
    """
    Setup audit logger for security-critical events
    
    Returns:
        Audit logger instance
    """
    
    logger = logging.getLogger("audit")
    logger.setLevel(logging.INFO)
    
    if logger.handlers:
        return logger
    
    log_dir = Path("master_node/logs/audit")
    log_dir.mkdir(parents=True, exist_ok=True)
    
    handler = RotatingFileHandler(
        log_dir / "audit.log",
        maxBytes=50 * 1024 * 1024,  # 50MB
        backupCount=10,
        encoding='utf-8'
    )
    
    json_format = jsonlogger.JsonFormatter(
        "%(asctime)s %(levelname)s %(message)s %(user)s %(action)s %(resource)s %(ip)s"
    )
    handler.setFormatter(json_format)
    
    logger.addHandler(handler)
    
    return logger


def setup_security_logger() -> logging.Logger:
    """
    Setup security logger for threats and intrusions
    
    Returns:
        Security logger instance
    """
    
    logger = logging.getLogger("security")
    logger.setLevel(logging.WARNING)
    
    if logger.handlers:
        return logger
    
    log_dir = Path("master_node/logs/security")
    log_dir.mkdir(parents=True, exist_ok=True)
    
    handler = RotatingFileHandler(
        log_dir / "security.log",
        maxBytes=50 * 1024 * 1024,  # 50MB
        backupCount=10,
        encoding='utf-8'
    )
    
    json_format = jsonlogger.JsonFormatter(
        "%(asctime)s %(levelname)s %(message)s %(threat_type)s %(source_ip)s %(details)s"
    )
    handler.setFormatter(json_format)
    
    logger.addHandler(handler)
    
    return logger
