"""
Video State Persistence.

Tracks which videos have been processed to avoid duplicate processing.
Uses a simple JSON file for state storage.
"""

import json
import logging
from dataclasses import dataclass, asdict
from datetime import datetime
from pathlib import Path
from typing import Optional

import config

logger = logging.getLogger(__name__)


@dataclass
class VideoState:
    """
    Persistent state tracking for video processing.
    
    Keeps track of the last processed video to detect new uploads.
    """
    
    last_processed_video_id: Optional[str] = None
    last_processed_at: Optional[str] = None
    total_videos_processed: int = 0
    
    @classmethod
    def load(cls, filepath: Optional[Path] = None) -> "VideoState":
        """
        Load state from JSON file.
        
        Args:
            filepath: Path to state file. Defaults to config.VIDEO_STATE_FILE
            
        Returns:
            VideoState object (empty state if file doesn't exist)
        """
        filepath = filepath or config.VIDEO_STATE_FILE
        
        if not filepath.exists():
            logger.info(f"No existing state file at {filepath}, starting fresh")
            return cls()
        
        try:
            with open(filepath, "r") as f:
                data = json.load(f)
            
            logger.info(f"Loaded state from {filepath}")
            return cls(
                last_processed_video_id=data.get("last_processed_video_id"),
                last_processed_at=data.get("last_processed_at"),
                total_videos_processed=data.get("total_videos_processed", 0)
            )
            
        except (json.JSONDecodeError, IOError) as e:
            logger.warning(f"Error loading state file, starting fresh: {e}")
            return cls()
    
    def save(self, filepath: Optional[Path] = None) -> None:
        """
        Save state to JSON file.
        
        Args:
            filepath: Path to state file. Defaults to config.VIDEO_STATE_FILE
        """
        filepath = filepath or config.VIDEO_STATE_FILE
        
        # Ensure parent directory exists
        filepath.parent.mkdir(parents=True, exist_ok=True)
        
        with open(filepath, "w") as f:
            json.dump(asdict(self), f, indent=2)
        
        logger.info(f"Saved state to {filepath}")
    
    def is_new_video(self, video_id: str) -> bool:
        """
        Check if a video is new (not yet processed).
        
        Args:
            video_id: YouTube video ID to check
            
        Returns:
            True if video is new, False if already processed
        """
        # If no videos processed yet, everything is new
        if self.last_processed_video_id is None:
            return True
        
        # Video is new if it's different from last processed
        return video_id != self.last_processed_video_id
    
    def mark_processed(self, video_id: str) -> None:
        """
        Mark a video as processed.
        
        Args:
            video_id: YouTube video ID that was processed
        """
        self.last_processed_video_id = video_id
        self.last_processed_at = datetime.utcnow().isoformat()
        self.total_videos_processed += 1
        
        logger.info(f"Marked video {video_id} as processed (total: {self.total_videos_processed})")
