from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
import logging
import os
from datetime import datetime

logger = logging.getLogger(__name__)


class BaseDownloader(ABC):
    """Base class for all downloaders"""
    
    def __init__(self, download_path: str = "./downloads"):
        self.download_path = download_path
        self.ensure_download_dir()
    
    def ensure_download_dir(self):
        """Ensure download directory exists"""
        os.makedirs(self.download_path, exist_ok=True)
    
    @abstractmethod
    async def download(self, url: str, content_type: str = "video") -> Dict[str, Any]:
        """
        Download content from URL
        
        Args:
            url: URL to download from
            content_type: Type of content (video, audio)
            
        Returns:
            Dict containing download information
        """
        pass
    
    @abstractmethod
    def can_handle(self, url: str) -> bool:
        """
        Check if this downloader can handle the given URL
        
        Args:
            url: URL to check
            
        Returns:
            True if this downloader can handle the URL
        """
        pass
    
    def get_file_info(self, file_path: str) -> Dict[str, Any]:
        """Get file information"""
        if not os.path.exists(file_path):
            return {}
        
        stat = os.stat(file_path)
        return {
            "file_path": file_path,
            "file_size": stat.st_size,
            "created_at": datetime.fromtimestamp(stat.st_ctime),
            "modified_at": datetime.fromtimestamp(stat.st_mtime)
        }
    
    def cleanup_old_files(self, max_age_hours: int = 24):
        """Clean up old downloaded files"""
        try:
            current_time = datetime.now()
            for filename in os.listdir(self.download_path):
                file_path = os.path.join(self.download_path, filename)
                if os.path.isfile(file_path):
                    file_age = current_time - datetime.fromtimestamp(os.path.getctime(file_path))
                    if file_age.total_seconds() > max_age_hours * 3600:
                        os.remove(file_path)
                        logger.info(f"Cleaned up old file: {filename}")
        except Exception as e:
            logger.error(f"Error cleaning up old files: {e}")
