import logging
from datetime import datetime, timedelta
from typing import Dict, Any
from database import get_db_session, UserRateLimit

logger = logging.getLogger(__name__)


class RateLimiter:
    """Rate limiter for user downloads"""
    
    def __init__(self, max_downloads: int = 10, window_hours: int = 1):
        self.max_downloads = max_downloads
        self.window_hours = window_hours
    
    async def check_rate_limit(self, telegram_id: int) -> bool:
        """Check if user is within rate limits"""
        try:
            db = get_db_session()
            
            # Get or create rate limit record
            rate_limit = db.query(UserRateLimit).filter(
                UserRateLimit.telegram_id == telegram_id
            ).first()
            
            current_time = datetime.utcnow()
            
            if not rate_limit:
                # Create new rate limit record
                rate_limit = UserRateLimit(
                    telegram_id=telegram_id,
                    download_count=0,
                    window_start=current_time
                )
                db.add(rate_limit)
                db.commit()
                return True
            
            # Check if window has expired
            window_duration = timedelta(hours=self.window_hours)
            if current_time - rate_limit.window_start > window_duration:
                # Reset window
                rate_limit.download_count = 0
                rate_limit.window_start = current_time
                rate_limit.last_reset = current_time
                db.commit()
                return True
            
            # Check if user has exceeded limit
            if rate_limit.download_count >= self.max_downloads:
                logger.warning(f"Rate limit exceeded for user {telegram_id}")
                return False
            
            # Increment download count
            rate_limit.download_count += 1
            db.commit()
            
            return True
            
        except Exception as e:
            logger.error(f"Error checking rate limit: {e}")
            # Allow download on error to avoid blocking users
            return True
        finally:
            db.close()
    
    async def get_remaining_downloads(self, telegram_id: int) -> int:
        """Get remaining downloads for user"""
        try:
            db = get_db_session()
            rate_limit = db.query(UserRateLimit).filter(
                UserRateLimit.telegram_id == telegram_id
            ).first()
            
            if not rate_limit:
                return self.max_downloads
            
            current_time = datetime.utcnow()
            window_duration = timedelta(hours=self.window_hours)
            
            # Check if window has expired
            if current_time - rate_limit.window_start > window_duration:
                return self.max_downloads
            
            return max(0, self.max_downloads - rate_limit.download_count)
            
        except Exception as e:
            logger.error(f"Error getting remaining downloads: {e}")
            return self.max_downloads
        finally:
            db.close()
