"""
Insights Storage.

JSON-based structured storage for video analysis insights.
Supports historical pattern comparison and weekly aggregation.
"""

import json
import logging
from dataclasses import dataclass, asdict
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional, Any

import config

logger = logging.getLogger(__name__)


@dataclass
class VideoInsight:
    """Stored insight for a single video analysis."""
    
    video_id: str
    video_title: str
    video_url: str
    published_at: str
    analyzed_at: str
    insights: dict[str, Any]
    
    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: dict) -> "VideoInsight":
        """Create from dictionary."""
        return cls(
            video_id=data["video_id"],
            video_title=data["video_title"],
            video_url=data["video_url"],
            published_at=data["published_at"],
            analyzed_at=data["analyzed_at"],
            insights=data["insights"]
        )


class InsightsStore:
    """
    JSON-based storage for video analysis insights.
    
    Each video's insights are stored in a separate JSON file
    named by video_id for easy lookup.
    """
    
    def __init__(self, storage_dir: Optional[Path] = None):
        """
        Initialize insights store.
        
        Args:
            storage_dir: Directory for insight files. Defaults to config.INSIGHTS_DIR
        """
        self.storage_dir = storage_dir or config.INSIGHTS_DIR
        self.storage_dir.mkdir(parents=True, exist_ok=True)
    
    def _get_filepath(self, video_id: str) -> Path:
        """Get filepath for a video's insights."""
        return self.storage_dir / f"{video_id}.json"
    
    def save(self, insight: VideoInsight) -> Path:
        """
        Save video insights to storage.
        
        Args:
            insight: VideoInsight to save
            
        Returns:
            Path to saved file
        """
        filepath = self._get_filepath(insight.video_id)
        
        with open(filepath, "w") as f:
            json.dump(insight.to_dict(), f, indent=2)
        
        logger.info(f"Saved insights for video {insight.video_id} to {filepath}")
        return filepath
    
    def load(self, video_id: str) -> Optional[VideoInsight]:
        """
        Load insights for a video.
        
        Args:
            video_id: YouTube video ID
            
        Returns:
            VideoInsight or None if not found
        """
        filepath = self._get_filepath(video_id)
        
        if not filepath.exists():
            return None
        
        try:
            with open(filepath, "r") as f:
                data = json.load(f)
            return VideoInsight.from_dict(data)
        except (json.JSONDecodeError, KeyError) as e:
            logger.error(f"Error loading insights for {video_id}: {e}")
            return None
    
    def exists(self, video_id: str) -> bool:
        """Check if insights exist for a video."""
        return self._get_filepath(video_id).exists()
    
    def get_all(self) -> list[VideoInsight]:
        """Get all stored insights."""
        insights = []
        
        for filepath in self.storage_dir.glob("*.json"):
            try:
                with open(filepath, "r") as f:
                    data = json.load(f)
                insights.append(VideoInsight.from_dict(data))
            except (json.JSONDecodeError, KeyError) as e:
                logger.warning(f"Skipping invalid file {filepath}: {e}")
        
        # Sort by analyzed_at (newest first)
        insights.sort(key=lambda x: x.analyzed_at, reverse=True)
        return insights
    
    def get_since(self, since_date: datetime) -> list[VideoInsight]:
        """
        Get insights since a specific date.
        
        Args:
            since_date: Get insights analyzed after this date
            
        Returns:
            List of VideoInsight objects (newest first)
        """
        all_insights = self.get_all()
        
        filtered = []
        for insight in all_insights:
            analyzed = datetime.fromisoformat(insight.analyzed_at)
            if analyzed >= since_date:
                filtered.append(insight)
        
        return filtered
    
    def get_last_n_days(self, days: int = 7) -> list[VideoInsight]:
        """
        Get insights from the last N days.
        
        Args:
            days: Number of days to look back
            
        Returns:
            List of VideoInsight objects (newest first)
        """
        since_date = datetime.utcnow() - timedelta(days=days)
        return self.get_since(since_date)


# Convenience functions for direct usage
_default_store: Optional[InsightsStore] = None


def _get_default_store() -> InsightsStore:
    """Get or create default store instance."""
    global _default_store
    if _default_store is None:
        _default_store = InsightsStore()
    return _default_store


def save_insights(
    video_id: str,
    video_title: str,
    video_url: str,
    published_at: str,
    insights: dict[str, Any]
) -> Path:
    """
    Save insights for a video.
    
    Args:
        video_id: YouTube video ID
        video_title: Video title
        video_url: Video URL
        published_at: When video was published
        insights: Analysis insights dict
        
    Returns:
        Path to saved file
    """
    store = _get_default_store()
    
    insight = VideoInsight(
        video_id=video_id,
        video_title=video_title,
        video_url=video_url,
        published_at=published_at,
        analyzed_at=datetime.utcnow().isoformat(),
        insights=insights
    )
    
    return store.save(insight)


def get_insights_since(days: int = 7) -> list[VideoInsight]:
    """
    Get insights from the last N days.
    
    Args:
        days: Number of days to look back
        
    Returns:
        List of VideoInsight objects
    """
    store = _get_default_store()
    return store.get_last_n_days(days)
