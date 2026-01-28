"""
Logging configuration for the Personal AI Employee (Digital FTE) project.

This module provides standardized logging configuration that can be used
across all components of the system.
"""

import logging
import logging.config
from pathlib import Path
import os
from datetime import datetime


def setup_logging(
    log_level: str = "INFO",
    log_file: str = None,
    console_output: bool = True
) -> None:
    """
    Set up logging configuration for the application.

    Args:
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_file: Optional file path to write logs to
        console_output: Whether to output logs to console
    """
    handlers = {}

    if console_output:
        handlers['console'] = {
            'class': 'logging.StreamHandler',
            'level': log_level,
            'formatter': 'standard',
            'stream': 'ext://sys.stdout'
        }

    if log_file:
        # Ensure log directory exists
        log_path = Path(log_file).parent
        log_path.mkdir(parents=True, exist_ok=True)

        handlers['file'] = {
            'class': 'logging.FileHandler',
            'level': log_level,
            'formatter': 'detailed',
            'filename': log_file,
            'mode': 'a'
        }

    config = {
        'version': 1,
        'disable_existing_loggers': False,
        'formatters': {
            'standard': {
                'format': '%(asctime)s [%(levelname)s] %(name)s: %(message)s',
                'datefmt': '%Y-%m-%d %H:%M:%S'
            },
            'detailed': {
                'format': '%(asctime)s [%(levelname)s] %(name)s:%(lineno)d: %(message)s',
                'datefmt': '%Y-%m-%d %H:%M:%S'
            }
        },
        'handlers': handlers,
        'root': {
            'level': log_level,
            'handlers': list(handlers.keys())
        }
    }

    logging.config.dictConfig(config)


def get_logger(name: str, log_level: str = "INFO"):
    """
    Get a logger with the specified name and level.

    Args:
        name: Name of the logger
        log_level: Logging level

    Returns:
        Configured logger instance
    """
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, log_level.upper()))
    return logger


def create_log_directory():
    """
    Create the logs directory if it doesn't exist.
    """
    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)
    return log_dir


# Default setup when module is imported
if __name__ != '__main__':
    # Create logs directory
    log_dir = create_log_directory()

    # Set up default logging
    log_file_path = log_dir / f"digitalfte_{datetime.now().strftime('%Y%m%d')}.log"
    setup_logging(
        log_level=os.getenv('LOG_LEVEL', 'INFO'),
        log_file=str(log_file_path),
        console_output=True
    )