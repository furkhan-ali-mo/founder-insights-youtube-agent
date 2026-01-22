"""
YouTube Data API v3 Client for channel monitoring.

This module handles all YouTube API interactions for fetching
channel uploads and video metadata.
"""

from dataclasses import dataclass
from datetime import datetime
from typing import Optional
import logging

from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

import config

logger = logging.getLogger(__name__)


@dataclass
class VideoInfo:
    """Video metadata from YouTube API."""
    
    video_id: str
    title: str
    description: str
    published_at: datetime
    channel_id: str
    channel_title: str
    thumbnail_url: str
    
    @property
    def url(self) -> str:
        """Get the full YouTube watch URL."""
        return f"https://www.youtube.com/watch?v={self.video_id}"


class YouTubeClient:
    """
    Client for interacting with YouTube Data API v3.
    
    Handles channel uploads fetching and video metadata retrieval.
    """
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize YouTube client.
        
        Args:
            api_key: YouTube Data API key. If not provided, uses config.
        """
        self.api_key = api_key or config.YOUTUBE_API_KEY
        if not self.api_key:
            raise ValueError("YouTube API key is required")
        
        self._youtube = build("youtube", "v3", developerKey=self.api_key)
    
    def get_uploads_playlist_id(self, channel_id: str) -> str:
        """
        Get the uploads playlist ID for a channel.
        
        The uploads playlist contains all videos uploaded to the channel.
        
        Args:
            channel_id: YouTube channel ID
            
        Returns:
            Uploads playlist ID (format: UU...)
        """
        try:
            response = self._youtube.channels().list(
                part="contentDetails",
                id=channel_id
            ).execute()
            
            if not response.get("items"):
                raise ValueError(f"Channel not found: {channel_id}")
            
            return response["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]
            
        except HttpError as e:
            logger.error(f"YouTube API error fetching channel: {e}")
            raise
    
    def get_recent_uploads(
        self, 
        channel_id: str,
        max_results: int = 10
    ) -> list[VideoInfo]:
        """
        Get recent video uploads from a channel.
        
        Args:
            channel_id: YouTube channel ID
            max_results: Maximum number of videos to fetch
            
        Returns:
            List of VideoInfo objects, sorted by published date (newest first)
        """
        uploads_playlist_id = self.get_uploads_playlist_id(channel_id)
        
        try:
            response = self._youtube.playlistItems().list(
                part="snippet",
                playlistId=uploads_playlist_id,
                maxResults=max_results
            ).execute()
            
            videos = []
            for item in response.get("items", []):
                snippet = item["snippet"]
                
                # Parse published timestamp
                published_str = snippet["publishedAt"]
                published_at = datetime.fromisoformat(
                    published_str.replace("Z", "+00:00")
                )
                
                # Get best thumbnail
                thumbnails = snippet.get("thumbnails", {})
                thumbnail_url = (
                    thumbnails.get("high", {}).get("url") or
                    thumbnails.get("medium", {}).get("url") or
                    thumbnails.get("default", {}).get("url", "")
                )
                
                video = VideoInfo(
                    video_id=snippet["resourceId"]["videoId"],
                    title=snippet["title"],
                    description=snippet.get("description", ""),
                    published_at=published_at,
                    channel_id=snippet["channelId"],
                    channel_title=snippet["channelTitle"],
                    thumbnail_url=thumbnail_url
                )
                videos.append(video)
            
            logger.info(f"Fetched {len(videos)} recent videos from channel {channel_id}")
            return videos
            
        except HttpError as e:
            logger.error(f"YouTube API error fetching uploads: {e}")
            raise
    
    def get_video_details(self, video_id: str) -> Optional[VideoInfo]:
        """
        Get detailed metadata for a specific video.
        
        Args:
            video_id: YouTube video ID
            
        Returns:
            VideoInfo object or None if not found
        """
        try:
            response = self._youtube.videos().list(
                part="snippet",
                id=video_id
            ).execute()
            
            if not response.get("items"):
                return None
            
            snippet = response["items"][0]["snippet"]
            published_str = snippet["publishedAt"]
            published_at = datetime.fromisoformat(
                published_str.replace("Z", "+00:00")
            )
            
            thumbnails = snippet.get("thumbnails", {})
            thumbnail_url = (
                thumbnails.get("high", {}).get("url") or
                thumbnails.get("medium", {}).get("url") or
                thumbnails.get("default", {}).get("url", "")
            )
            
            return VideoInfo(
                video_id=video_id,
                title=snippet["title"],
                description=snippet.get("description", ""),
                published_at=published_at,
                channel_id=snippet["channelId"],
                channel_title=snippet["channelTitle"],
                thumbnail_url=thumbnail_url
            )
            
        except HttpError as e:
            logger.error(f"YouTube API error fetching video {video_id}: {e}")
            raise
