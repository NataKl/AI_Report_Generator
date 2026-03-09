"""
Logging configuration module
Centralized logging setup for the application
"""

import os
import logging
from datetime import datetime
from logging.handlers import RotatingFileHandler
from pathlib import Path


def setup_logger(name: str = "ai_report", log_dir: str = "logs", level: int = logging.INFO):
    """
    Setup and configure logger with file and console handlers
    
    Args:
        name: Logger name
        log_dir: Directory to store log files
        level: Logging level (default: INFO)
        
    Returns:
        Configured logger instance
    """
    # Create logs directory if it doesn't exist
    log_path = Path(log_dir)
    log_path.mkdir(parents=True, exist_ok=True)
    
    # Create logger
    logger = logging.getLogger(name)
    logger.setLevel(level)
    
    # Prevent duplicate handlers
    if logger.handlers:
        return logger
    
    # Create formatters
    detailed_formatter = logging.Formatter(
        '%(asctime)s | %(levelname)-8s | %(name)s:%(funcName)s:%(lineno)d | %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    console_formatter = logging.Formatter(
        '%(asctime)s | %(levelname)-8s | %(message)s',
        datefmt='%H:%M:%S'
    )
    
    # File handler - detailed logs with rotation
    log_filename = log_path / f"ai_report_{datetime.now().strftime('%Y-%m-%d')}.log"
    file_handler = RotatingFileHandler(
        log_filename,
        maxBytes=10 * 1024 * 1024,  # 10 MB
        backupCount=5,
        encoding='utf-8'
    )
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(detailed_formatter)
    
    # Console handler - less detailed
    # Disable console handler to avoid conflicts with custom stdout encoding
    # All logs will be written to files only
    # console_handler = logging.StreamHandler()
    # console_handler.setLevel(logging.INFO)
    # console_handler.setFormatter(console_formatter)
    
    # Error file handler - only errors
    error_filename = log_path / f"ai_report_errors_{datetime.now().strftime('%Y-%m-%d')}.log"
    error_handler = RotatingFileHandler(
        error_filename,
        maxBytes=5 * 1024 * 1024,  # 5 MB
        backupCount=3,
        encoding='utf-8'
    )
    error_handler.setLevel(logging.ERROR)
    error_handler.setFormatter(detailed_formatter)
    
    # Add handlers to logger
    logger.addHandler(file_handler)
    # logger.addHandler(console_handler)  # Disabled to avoid conflicts
    logger.addHandler(error_handler)
    
    logger.info(f"Logger initialized. Log file: {log_filename}")
    
    return logger


def mask_sensitive_data(text: str) -> str:
    """
    Mask sensitive data in text (API keys, passwords, etc.)
    
    Args:
        text: Text that may contain sensitive data
        
    Returns:
        Text with sensitive data masked
    """
    import re
    
    # Mask API keys (sk-... or similar patterns)
    text = re.sub(r'(sk-|api[_-]?key[=:]\s*)[\w-]{20,}', r'\1****', text, flags=re.IGNORECASE)
    
    # Mask passwords in URLs (user:password@host)
    text = re.sub(r'(://[^:]+:)[^@]+(@)', r'\1****\2', text)
    
    # Mask Bearer tokens
    text = re.sub(r'(Bearer\s+)[\w-]+', r'\1****', text, flags=re.IGNORECASE)
    
    return text


def log_function_call(logger):
    """
    Decorator to log function calls with arguments and results
    
    Usage:
        @log_function_call(logger)
        def my_function(arg1, arg2):
            return result
    """
    def decorator(func):
        def wrapper(*args, **kwargs):
            func_name = func.__name__
            
            # Log function call
            logger.debug(f"Calling {func_name}")
            
            try:
                result = func(*args, **kwargs)
                logger.debug(f"{func_name} completed successfully")
                return result
            except Exception as e:
                logger.error(f"{func_name} failed with error: {e}", exc_info=True)
                raise
        
        return wrapper
    return decorator


# Create default logger instance
default_logger = setup_logger()
