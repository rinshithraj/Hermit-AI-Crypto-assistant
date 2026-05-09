"""
Logging Configuration for Hermit AI
Centralized logging setup for all modules
"""

import logging
import logging.handlers
import os
from pathlib import Path
from datetime import datetime

# Create logs directory
LOG_DIR = Path("./logs")
LOG_DIR.mkdir(exist_ok=True)

# Log file path
LOG_FILE = LOG_DIR / f"hermit_ai_{datetime.now().strftime('%Y%m%d')}.log"


def setup_logging(name: str = "hermit_ai", level: int = logging.INFO) -> logging.Logger:
    """
    Setup logging for Hermit AI application
    
    Args:
        name: Logger name
        level: Logging level (DEBUG, INFO, WARNING, ERROR)
        
    Returns:
        Configured logger instance
    """
    
    logger = logging.getLogger(name)
    logger.setLevel(level)
    
    # Remove existing handlers to avoid duplicates
    if logger.handlers:
        logger.handlers.clear()
    
    # Formatter
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # Console Handler (display to terminal)
    console_handler = logging.StreamHandler()
    console_handler.setLevel(level)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    # File Handler (save to file)
    try:
        file_handler = logging.handlers.RotatingFileHandler(
            LOG_FILE,
            maxBytes=10*1024*1024,  # 10MB
            backupCount=5
        )
        file_handler.setLevel(logging.DEBUG)  # Log everything to file
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    except Exception as e:
        print(f"Warning: Could not create file handler: {e}")
    
    return logger


# Initialize root logger
root_logger = setup_logging()
root_logger.info("=" * 60)
root_logger.info("HERMIT AI LOGGER INITIALIZED")
root_logger.info("=" * 60)


# Module-specific loggers
def get_logger(module_name: str) -> logging.Logger:
    """Get a logger for a specific module"""
    return logging.getLogger(f"hermit_ai.{module_name}")


if __name__ == "__main__":
    # Test logging
    test_logger = get_logger("test")
    
    test_logger.debug("This is a DEBUG message")
    test_logger.info("This is an INFO message")
    test_logger.warning("This is a WARNING message")
    test_logger.error("This is an ERROR message")
    
    print(f"\nLogs saved to: {LOG_FILE}")
