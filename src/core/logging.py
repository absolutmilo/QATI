"""
QATI Logging Configuration
Provides structured logging with file rotation and categorization
"""
import logging
import logging.handlers
import os
from datetime import datetime
from pathlib import Path

# Create logs directory
LOGS_DIR = Path(__file__).parent.parent.parent / "logs"
LOGS_DIR.mkdir(exist_ok=True)

# Log file paths
AGENT_LOG = LOGS_DIR / "agent.log"
API_LOG = LOGS_DIR / "api.log"
DATABASE_LOG = LOGS_DIR / "database.log"
ERROR_LOG = LOGS_DIR / "errors.log"

# Custom formatter with colors for console
class ColoredFormatter(logging.Formatter):
    """Colored log formatter for console output"""
    
    COLORS = {
        'DEBUG': '\033[36m',     # Cyan
        'INFO': '\033[32m',      # Green
        'WARNING': '\033[33m',   # Yellow
        'ERROR': '\033[31m',     # Red
        'CRITICAL': '\033[35m',  # Magenta
    }
    RESET = '\033[0m'
    
    def format(self, record):
        log_color = self.COLORS.get(record.levelname, self.RESET)
        record.levelname = f"{log_color}{record.levelname}{self.RESET}"
        return super().format(record)

def setup_logger(name: str, log_file: Path, level=logging.INFO, console=True):
    """
    Set up a logger with file and optional console handlers
    
    Args:
        name: Logger name (e.g., 'qati.agent')
        log_file: Path to log file
        level: Logging level
        console: Whether to also log to console
    """
    logger = logging.getLogger(name)
    logger.setLevel(level)
    logger.propagate = False
    
    # Avoid duplicate handlers
    if logger.handlers:
        return logger
    
    # File handler with rotation (10MB max, keep 5 backups)
    file_handler = logging.handlers.RotatingFileHandler(
        log_file,
        maxBytes=10 * 1024 * 1024,  # 10MB
        backupCount=5,
        encoding='utf-8'
    )
    file_handler.setLevel(level)
    file_formatter = logging.Formatter(
        '%(asctime)s | %(name)s | %(levelname)s | %(funcName)s:%(lineno)d | %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    file_handler.setFormatter(file_formatter)
    logger.addHandler(file_handler)
    
    # Console handler (optional)
    if console:
        console_handler = logging.StreamHandler()
        console_handler.setLevel(level)
        console_formatter = ColoredFormatter(
            '%(levelname)s | %(name)s | %(message)s'
        )
        console_handler.setFormatter(console_formatter)
        logger.addHandler(console_handler)
    
    return logger

# Create loggers for different components
agent_logger = setup_logger('qati.agent', AGENT_LOG, level=logging.DEBUG)
api_logger = setup_logger('qati.api', API_LOG, level=logging.INFO)
db_logger = setup_logger('qati.database', DATABASE_LOG, level=logging.INFO)
error_logger = setup_logger('qati.errors', ERROR_LOG, level=logging.ERROR, console=True)

# Convenience function
def get_logger(component: str) -> logging.Logger:
    """
    Get logger for a specific component
    
    Args:
        component: 'agent', 'api', 'database', or 'errors'
    """
    loggers = {
        'agent': agent_logger,
        'api': api_logger,
        'database': db_logger,
        'errors': error_logger
    }
    return loggers.get(component, logging.getLogger(f'qati.{component}'))
