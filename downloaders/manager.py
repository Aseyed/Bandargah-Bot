import logging
from typing import Dict, Any, Optional
from .base import BaseDownloader
from .youtube import YouTubeDownloader
from .spotify import SpotifyDownloader
from .tiktok import TikTokDownloader
from .instagram import InstagramDownloader

logger = logging.getLogger(__name__)


class DownloadManager:
    """Manages different downloaders and routes requests"""
    
    def __init__(self, download_path: str = "./downloads", spotify_client_id: str = None, spotify_client_secret: str = None):
        self.download_path = download_path
        self.downloaders = [
            YouTubeDownloader(download_path),
            TikTokDownloader(download_path),
            InstagramDownloader(download_path),
        ]
        
        # Add Spotify downloader if credentials are provided
        if spotify_client_id and spotify_client_secret:
            self.downloaders.append(
                SpotifyDownloader(download_path, spotify_client_id, spotify_client_secret)
            )
    
    def get_downloader(self, url: str) -> Optional[BaseDownloader]:
        """Get the appropriate downloader for the URL"""
        for downloader in self.downloaders:
            if downloader.can_handle(url):
                return downloader
        return None
    
    async def download(self, url: str, content_type: str = "video") -> Dict[str, Any]:
        """Download content from URL using appropriate downloader"""
        downloader = self.get_downloader(url)
        
        if not downloader:
            return {
                'success': False,
                'error': 'Unsupported platform',
                'url': url
            }
        
        try:
            logger.info(f"Starting download from {downloader.__class__.__name__}")
            result = await downloader.download(url, content_type)
            logger.info(f"Download completed: {result.get('success', False)}")
            return result
        except Exception as e:
            logger.error(f"Download error: {e}")
            return {
                'success': False,
                'error': str(e),
                'url': url
            }
    
    def get_supported_platforms(self) -> list:
        """Get list of supported platforms"""
        platforms = []
        for downloader in self.downloaders:
            if hasattr(downloader, '__class__'):
                platform_name = downloader.__class__.__name__.replace('Downloader', '').lower()
                platforms.append(platform_name)
        return platforms
