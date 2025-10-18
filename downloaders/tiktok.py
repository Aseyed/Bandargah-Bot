import yt_dlp
import os
import logging
from typing import Dict, Any
from .base import BaseDownloader

logger = logging.getLogger(__name__)


class TikTokDownloader(BaseDownloader):
    """TikTok downloader using yt-dlp"""
    
    def can_handle(self, url: str) -> bool:
        """Check if URL is from TikTok"""
        tiktok_domains = [
            'tiktok.com', 'vm.tiktok.com', 'vt.tiktok.com',
            'www.tiktok.com', 'm.tiktok.com'
        ]
        return any(domain in url.lower() for domain in tiktok_domains)
    
    async def download(self, url: str, content_type: str = "video") -> Dict[str, Any]:
        """Download from TikTok"""
        try:
            # Configure yt-dlp options for TikTok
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
                
                # TikTok videos are usually short, but check anyway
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
                        'platform': 'tiktok'
                    }
                else:
                    return {
                        'success': False,
                        'error': 'File not found after download',
                        'title': title
                    }
                    
        except Exception as e:
            logger.error(f"TikTok download error: {e}")
            return {
                'success': False,
                'error': str(e),
                'platform': 'tiktok'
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
