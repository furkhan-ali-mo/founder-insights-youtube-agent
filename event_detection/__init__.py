"""Event Detection Layer - YouTube channel monitoring and new video detection."""

from .youtube_client import YouTubeClient
from .video_state import VideoState
from .event_emitter import NewVideoEvent, emit_new_video_event
from .poller import poll_for_new_videos, run_polling_loop

__all__ = [
    "YouTubeClient",
    "VideoState", 
    "NewVideoEvent",
    "emit_new_video_event",
    "poll_for_new_videos",
    "run_polling_loop",
]
