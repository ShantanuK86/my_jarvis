"""
Logging configuration for JARVIS
"""
import logging
import logging.handlers
from config import LOG_LEVEL, LOG_FILE, LOG_FORMAT


def setup_logger(name=__name__):
    """
    Setup logger with both file and console handlers
    """
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, LOG_LEVEL))

    # Create formatters
    formatter = logging.Formatter(LOG_FORMAT)

    # File handler with rotation
    file_handler = logging.handlers.RotatingFileHandler(
        LOG_FILE,
        maxBytes=5*1024*1024,  # 5MB
        backupCount=5
    )
    file_handler.setLevel(getattr(logging, LOG_LEVEL))
    file_handler.setFormatter(formatter)

    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(getattr(logging, LOG_LEVEL))
    console_handler.setFormatter(formatter)

    # Add handlers if not already added
    if not logger.handlers:
        logger.addHandler(file_handler)
        logger.addHandler(console_handler)

    return logger


# Create module-level logger
logger = setup_logger(__name__)
