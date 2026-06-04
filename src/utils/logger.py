"""
Utilities for logging and monitoring
"""
import logging
import os
from logging.handlers import RotatingFileHandler
from datetime import datetime


def setup_logger(
    name,
    log_file=None,
    level=logging.INFO,
    max_bytes=10485760,
    backup_count=5
):
    """
    Configure logger with file and console handlers
    
    Args:
        name: Logger name
        log_file: Path to log file
        level: Logging level
        max_bytes: Max size of log file before rotation
        backup_count: Number of backup files to keep
    
    Returns:
        Logger instance
    """
    logger = logging.getLogger(name)
    logger.setLevel(level)
    
    # Create logs directory if it doesn't exist
    if log_file:
        log_dir = os.path.dirname(log_file)
        if log_dir and not os.path.exists(log_dir):
            os.makedirs(log_dir)
    
    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(level)
    console_format = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    console_handler.setFormatter(console_format)
    logger.addHandler(console_handler)
    
    # File handler with rotation
    if log_file:
        file_handler = RotatingFileHandler(
            log_file,
            maxBytes=max_bytes,
            backupCount=backup_count
        )
        file_handler.setLevel(level)
        file_format = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        file_handler.setFormatter(file_format)
        logger.addHandler(file_handler)
    
    return logger


def log_query_execution(logger, query, execution_time, rows_affected=None, source=None):
    """
    Log query execution with details
    """
    msg = f"Query executed ({source}) in {execution_time:.2f}s"
    if rows_affected is not None:
        msg += f" | Rows: {rows_affected}"
    logger.info(msg)
    logger.debug(f"Query: {query[:200]}...")


def log_error_with_context(logger, error, context=None):
    """
    Log error with additional context
    """
    msg = f"Error: {str(error)}"
    if context:
        msg += f" | Context: {context}"
    logger.error(msg, exc_info=True)
