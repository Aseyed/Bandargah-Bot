import spotipy
from spotipy.oauth2 import SpotifyClientCredentials
import requests
import os
import logging
from typing import Dict, Any
from .base import BaseDownloader

logger = logging.getLogger(__name__)


class SpotifyDownloader(BaseDownloader):
    """Spotify downloader using spotipy and yt-dlp for actual download"""
    
    def __init__(self, download_path: str = "./downloads", client_id: str = None, client_secret: str = None):
        super().__init__(download_path)
        self.client_id = client_id
        self.client_secret = client_secret
        self.sp = None
        
        if client_id and client_secret:
            try:
                client_credentials_manager = SpotifyClientCredentials(
                    client_id=client_id,
                    client_secret=client_secret
                )
                self.sp = spotipy.Spotify(client_credentials_manager=client_credentials_manager)
            except Exception as e:
                logger.error(f"Error initializing Spotify client: {e}")
    
    def can_handle(self, url: str) -> bool:
        """Check if URL is from Spotify"""
        return 'spotify.com' in url.lower() or 'open.spotify.com' in url.lower()
    
    async def download(self, url: str, content_type: str = "audio") -> Dict[str, Any]:
        """Download from Spotify by finding YouTube equivalent"""
        if not self.sp:
            return {
                'success': False,
                'error': 'Spotify API not configured',
                'platform': 'spotify'
            }
        
        try:
            # Extract track/playlist info from Spotify
            if 'track' in url:
                track_info = self._get_track_info(url)
                if not track_info:
                    return {
                        'success': False,
                        'error': 'Could not get track information',
                        'platform': 'spotify'
                    }
                
                # Search for the track on YouTube
                youtube_url = await self._find_youtube_url(track_info)
                if not youtube_url:
                    return {
                        'success': False,
                        'error': 'Could not find YouTube equivalent',
                        'title': track_info.get('name', 'Unknown'),
                        'platform': 'spotify'
                    }
                
                # Use YouTube downloader for actual download
                from .youtube import YouTubeDownloader
                youtube_downloader = YouTubeDownloader(self.download_path)
                result = await youtube_downloader.download(youtube_url, "audio")
                
                if result.get('success'):
                    result['original_platform'] = 'spotify'
                    result['spotify_url'] = url
                
                return result
                
            else:
                return {
                    'success': False,
                    'error': 'Only individual tracks are supported',
                    'platform': 'spotify'
                }
                
        except Exception as e:
            logger.error(f"Spotify download error: {e}")
            return {
                'success': False,
                'error': str(e),
                'platform': 'spotify'
            }
    
    def _get_track_info(self, url: str) -> Dict[str, Any]:
        """Get track information from Spotify"""
        try:
            track_id = url.split('/')[-1].split('?')[0]
            track = self.sp.track(track_id)
            
            return {
                'name': track['name'],
                'artist': ', '.join([artist['name'] for artist in track['artists']]),
                'album': track['album']['name'],
                'duration': track['duration_ms'] // 1000
            }
        except Exception as e:
            logger.error(f"Error getting track info: {e}")
            return None
    
    async def _find_youtube_url(self, track_info: Dict[str, Any]) -> str:
        """Find YouTube URL for the track"""
        try:
            # Search query for YouTube
            search_query = f"{track_info['name']} {track_info['artist']}"
            
            # Use yt-dlp to search YouTube
            import yt_dlp
            
            ydl_opts = {
                'quiet': True,
                'no_warnings': True,
                'extract_flat': True,
            }
            
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                # Search YouTube
                search_results = ydl.extract_info(
                    f"ytsearch1:{search_query}",
                    download=False
                )
                
                if search_results and 'entries' in search_results:
                    for entry in search_results['entries']:
                        if entry:
                            return entry.get('url', '')
            
            return None
            
        except Exception as e:
            logger.error(f"Error finding YouTube URL: {e}")
            return None
