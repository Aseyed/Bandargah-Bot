import logging
import os
from datetime import datetime
from config import settings


def setup_logging():
    """Setup logging configuration"""
    
    # Create logs directory if it doesn't exist
    log_dir = "logs"
    os.makedirs(log_dir, exist_ok=True)
    
    # Configure logging
    log_level = getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO)
    
    # Create formatters
    detailed_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(filename)s:%(lineno)d - %(message)s'
    )
    simple_formatter = logging.Formatter(
        '%(asctime)s - %(levelname)s - %(message)s'
    )
    
    # Setup root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(log_level)
    
    # Clear existing handlers
    root_logger.handlers.clear()
    
    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(log_level)
    console_handler.setFormatter(simple_formatter)
    root_logger.addHandler(console_handler)
    
    # File handler for general logs
    file_handler = logging.FileHandler(
        os.path.join(log_dir, settings.LOG_FILE),
        encoding='utf-8'
    )
    file_handler.setLevel(log_level)
    file_handler.setFormatter(detailed_formatter)
    root_logger.addHandler(file_handler)
    
    # File handler for error logs
    error_handler = logging.FileHandler(
        os.path.join(log_dir, 'error.log'),
        encoding='utf-8'
    )
    error_handler.setLevel(logging.ERROR)
    error_handler.setFormatter(detailed_formatter)
    root_logger.addHandler(error_handler)
    
    # File handler for download logs
    download_handler = logging.FileHandler(
        os.path.join(log_dir, 'downloads.log'),
        encoding='utf-8'
    )
    download_handler.setLevel(logging.INFO)
    download_handler.setFormatter(detailed_formatter)
    
    # Create download logger
    download_logger = logging.getLogger('downloads')
    download_logger.addHandler(download_handler)
    download_logger.setLevel(logging.INFO)
    
    # Suppress some noisy loggers
    logging.getLogger('httpx').setLevel(logging.WARNING)
    logging.getLogger('httpcore').setLevel(logging.WARNING)
    logging.getLogger('telegram').setLevel(logging.WARNING)
    logging.getLogger('yt_dlp').setLevel(logging.WARNING)
    
    logging.info("Logging setup completed")


def log_download_attempt(user_id: int, url: str, platform: str):
    """Log download attempt"""
    download_logger = logging.getLogger('downloads')
    download_logger.info(f"Download attempt - User: {user_id}, Platform: {platform}, URL: {url}")


def log_download_success(user_id: int, url: str, platform: str, file_size: int):
    """Log successful download"""
    download_logger = logging.getLogger('downloads')
    download_logger.info(
        f"Download success - User: {user_id}, Platform: {platform}, "
        f"Size: {file_size} bytes, URL: {url}"
    )


def log_download_failure(user_id: int, url: str, platform: str, error: str):
    """Log failed download"""
    download_logger = logging.getLogger('downloads')
    download_logger.error(
        f"Download failure - User: {user_id}, Platform: {platform}, "
        f"Error: {error}, URL: {url}"
    )
