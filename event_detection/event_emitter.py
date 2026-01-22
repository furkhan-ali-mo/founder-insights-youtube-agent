"""
NewVideoEvent Emitter.

Creates structured event objects when new videos are detected.
These events are consumed by the ADK agent runtime.
"""

from dataclasses import dataclass, asdict
from datetime import datetime
from typing import Optional
import json
import logging

from .youtube_client import VideoInfo

logger = logging.getLogger(__name__)


@dataclass
class NewVideoEvent:
    """
    Structured event emitted when a new video is detected.
    
    This is the input format for the ADK agent runtime.
    Format matches the specification in the system requirements.
    """
    
    event_type: str
    video_id: str
    video_url: str
    title: str
    published_at: str
    channel_id: str
    channel_title: str
    description: str
    thumbnail_url: str
    detected_at: str
    
    def to_dict(self) -> dict:
        """Convert event to dictionary format."""
        return asdict(self)
    
    def to_json(self) -> str:
        """Convert event to JSON string."""
        return json.dumps(self.to_dict(), indent=2)
    
    def to_agent_input(self) -> dict:
        """
        Convert to the format expected by the parent agent.
        
        Returns:
            Dict matching the agent input specification
        """
        return {
            "event_type": self.event_type,
            "video": {
                "id": self.video_id,
                "title": self.title,
                "url": self.video_url,
                "published_at": self.published_at,
                "description": self.description,
                "channel": {
                    "id": self.channel_id,
                    "title": self.channel_title
                }
            }
        }


def emit_new_video_event(
    video_info: VideoInfo,
    detected_at: Optional[datetime] = None
) -> NewVideoEvent:
    """
    Create a NewVideoEvent from video metadata.
    
    Args:
        video_info: Video metadata from YouTube API
        detected_at: When the video was detected. Defaults to now.
        
    Returns:
        NewVideoEvent ready for agent processing
    """
    detected_at = detected_at or datetime.utcnow()
    
    event = NewVideoEvent(
        event_type="NEW_VIDEO_PUBLISHED",
        video_id=video_info.video_id,
        video_url=video_info.url,
        title=video_info.title,
        published_at=video_info.published_at.isoformat(),
        channel_id=video_info.channel_id,
        channel_title=video_info.channel_title,
        description=video_info.description,
        thumbnail_url=video_info.thumbnail_url,
        detected_at=detected_at.isoformat()
    )
    
    logger.info(f"Emitted NewVideoEvent for '{video_info.title}' ({video_info.video_id})")
    
    return event
