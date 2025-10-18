import yt_dlp
import os
import logging
from typing import Dict, Any
from .base import BaseDownloader

logger = logging.getLogger(__name__)


class InstagramDownloader(BaseDownloader):
    """Instagram downloader using yt-dlp"""
    
    def can_handle(self, url: str) -> bool:
        """Check if URL is from Instagram"""
        instagram_domains = [
            'instagram.com', 'www.instagram.com', 'm.instagram.com'
        ]
        return any(domain in url.lower() for domain in instagram_domains)
    
    async def download(self, url: str, content_type: str = "video") -> Dict[str, Any]:
        """Download from Instagram"""
        try:
            # Configure yt-dlp options for Instagram
            ydl_opts = {
                'format': 'best',
                'outtmpl': os.path.join(self.download_path, '%(title)s.%(ext)s'),
                'noplaylist': True,
                'no_warnings': True,
            }
            
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                # Get video info first
                info = ydl.extract_info(url, download=False)
                title = info.get('title', 'Unknown')
                duration = info.get('duration', 0)
                
                # Check duration limit
                if duration > 600:  # 10 minutes
                    return {
                        'success': False,
                        'error': 'Video too long (max 10 minutes)',
                        'title': title
                    }
                
                # Download the video
                ydl.download([url])
                
                # Find the downloaded file
                downloaded_file = self._find_downloaded_file(title)
                
                if downloaded_file:
                    file_info = self.get_file_info(downloaded_file)
                    return {
                        'success': True,
                        'title': title,
                        'duration': duration,
                        'file_path': downloaded_file,
                        'file_size': file_info.get('file_size', 0),
                        'platform': 'instagram'
                    }
                else:
                    return {
                        'success': False,
                        'error': 'File not found after download',
                        'title': title
                    }
                    
        except Exception as e:
            logger.error(f"Instagram download error: {e}")
            return {
                'success': False,
                'error': str(e),
                'platform': 'instagram'
            }
    
    def _find_downloaded_file(self, title: str) -> str:
        """Find the downloaded file by title"""
        try:
            for filename in os.listdir(self.download_path):
                if title.lower().replace(' ', '') in filename.lower().replace(' ', ''):
                    return os.path.join(self.download_path, filename)
        except Exception as e:
            logger.error(f"Error finding downloaded file: {e}")
        return None
