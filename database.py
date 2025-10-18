from sqlalchemy import create_engine, Column, Integer, String, DateTime, Boolean, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import logging

from config import settings

logger = logging.getLogger(__name__)

# Database setup
engine = create_engine(settings.DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class User(Base):
    """
    User model for storing user information and download quotas.
    
    Tracks user preferences, language settings, and download usage
    for both trial and paid downloads.
    """
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    telegram_id = Column(Integer, unique=True, index=True, nullable=False)
    username = Column(String(255), nullable=True)
    first_name = Column(String(255), nullable=True)
    last_name = Column(String(255), nullable=True)
    language = Column(String(10), default='en')  # User's preferred language
    trial_downloads_used = Column(Integer, default=0)  # Number of trial downloads used
    paid_downloads_remaining = Column(Integer, default=0)  # Remaining paid downloads
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    last_activity = Column(DateTime, default=datetime.utcnow)


class DownloadRequest(Base):
    __tablename__ = "download_requests"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=False)
    telegram_id = Column(Integer, nullable=False)
    url = Column(Text, nullable=False)
    platform = Column(String(50), nullable=False)
    content_type = Column(String(20), nullable=False)  # video, audio
    status = Column(String(20), default="pending")  # pending, processing, completed, failed
    file_path = Column(Text, nullable=True)
    file_size = Column(Integer, nullable=True)
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)


class UserRateLimit(Base):
    __tablename__ = "user_rate_limits"
    
    id = Column(Integer, primary_key=True, index=True)
    telegram_id = Column(Integer, nullable=False, index=True)
    download_count = Column(Integer, default=0)
    window_start = Column(DateTime, default=datetime.utcnow)
    last_reset = Column(DateTime, default=datetime.utcnow)


class Payment(Base):
    """
    Payment model for tracking user payments and receipts.
    
    Stores payment information, receipt photos, and admin approval status.
    Used for the premium download system.
    """
    __tablename__ = "payments"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=False, index=True)
    telegram_id = Column(Integer, nullable=False, index=True)
    amount = Column(Integer, nullable=False)  # Amount in cents
    status = Column(String(20), default="pending")  # pending, approved, rejected
    receipt_photo_id = Column(String(255), nullable=True)  # Telegram photo file ID
    receipt_photo_path = Column(String(500), nullable=True)  # Local file path
    admin_notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    processed_at = Column(DateTime, nullable=True)
    processed_by = Column(Integer, nullable=True)  # Admin user ID who processed


class Admin(Base):
    __tablename__ = "admins"
    
    id = Column(Integer, primary_key=True, index=True)
    telegram_id = Column(Integer, unique=True, index=True, nullable=False)
    username = Column(String(255), nullable=True)
    first_name = Column(String(255), nullable=True)
    last_name = Column(String(255), nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)


def create_tables():
    """Create all database tables"""
    try:
        Base.metadata.create_all(bind=engine)
        logger.info("Database tables created successfully")
    except Exception as e:
        logger.error(f"Error creating database tables: {e}")
        raise


def get_db():
    """Get database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_db_session():
    """Get database session for direct use"""
    return SessionLocal()
