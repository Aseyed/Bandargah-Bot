import os
from typing import Optional
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # Telegram Bot Configuration
    TELEGRAM_BOT_TOKEN: str
    TELEGRAM_WEBHOOK_URL: Optional[str] = None
    TELEGRAM_WEBHOOK_PORT: int = 8443
    
    # Database Configuration
    DATABASE_URL: str = "sqlite:///./download_bot.db"
    
    # Download Configuration
    DOWNLOAD_PATH: str = "./downloads"
    MAX_FILE_SIZE: int = 100 * 1024 * 1024  # 100MB
    SUPPORTED_FORMATS: list = ["mp4", "mp3", "webm", "m4a"]
    
    # Platform API Keys
    SPOTIFY_CLIENT_ID: Optional[str] = None
    SPOTIFY_CLIENT_SECRET: Optional[str] = None
    
    # Rate Limiting
    MAX_DOWNLOADS_PER_USER: int = 10
    RATE_LIMIT_WINDOW: int = 3600  # 1 hour
    
    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "bot.log"
    
    # Payment System
    TRIAL_DOWNLOADS: int = 3
    PAID_DOWNLOADS: int = 20
    PAYMENT_AMOUNT: int = 500  # Amount in cents ($5.00)
    CARD_NUMBER: str = "1234-5678-9012-3456"
    
    # Admin Settings
    ADMIN_TELEGRAM_ID: Optional[int] = None
    
    class Config:
        env_file = ".env"
        case_sensitive = True


# Global settings instance
settings = Settings()
