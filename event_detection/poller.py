"""
YouTube Channel Poller.

Main orchestrator for detecting new video uploads.
This is a non-agentic, deterministic module.
"""

import logging
from datetime import datetime
from typing import Optional

import config
from .youtube_client import YouTubeClient, VideoInfo
from .video_state import VideoState
from .event_emitter import NewVideoEvent, emit_new_video_event

logger = logging.getLogger(__name__)


def poll_for_new_videos(
    channel_id: Optional[str] = None,
    max_results: int = 10,
    youtube_client: Optional[YouTubeClient] = None,
    state: Optional[VideoState] = None
) -> list[NewVideoEvent]:
    """
    Poll a YouTube channel for new video uploads.
    
    Polling Logic:
    1. Load last_processed_video_id from video_state.json
    2. Call YouTube API: playlistItems.list(playlistId=uploads_playlist)
    3. Get list of recent videos (default: last 10)
    4. For each video in reverse chronological order:
       - If video.id == last_processed_video_id: STOP (already seen)
       - Else: Add to new_videos list
    5. If new_videos not empty:
       - Update video_state.json with newest video ID
       - Emit NewVideoEvent for each new video
    6. Return list of NewVideoEvent objects (may be empty)
    
    Args:
        channel_id: YouTube channel ID. Defaults to config.YOUTUBE_CHANNEL_ID
        max_results: Maximum videos to fetch per poll
        youtube_client: Optional pre-initialized client
        state: Optional pre-loaded state
        
    Returns:
        List of NewVideoEvent objects for new videos (oldest first)
    """
    channel_id = channel_id or config.YOUTUBE_CHANNEL_ID
    
    # Initialize YouTube client if not provided
    if youtube_client is None:
        youtube_client = YouTubeClient()
    
    # Load state if not provided
    if state is None:
        state = VideoState.load()
    
    logger.info(f"Polling channel {channel_id} for new videos...")
    logger.info(f"Last processed video: {state.last_processed_video_id}")
    
    # Fetch recent uploads from YouTube
    try:
        recent_videos = youtube_client.get_recent_uploads(
            channel_id=channel_id,
            max_results=max_results
        )
    except Exception as e:
        logger.error(f"Failed to fetch videos from YouTube: {e}")
        return []
    
    if not recent_videos:
        logger.info("No videos found in channel")
        return []
    
    # Find videos newer than last processed
    new_videos: list[VideoInfo] = []
    
    for video in recent_videos:
        if video.video_id == state.last_processed_video_id:
            # Reached already-processed video, stop here
            logger.debug(f"Reached last processed video: {video.video_id}")
            break
        new_videos.append(video)
    
    if not new_videos:
        logger.info("No new videos found")
        return []
    
    logger.info(f"Found {len(new_videos)} new video(s)")
    
    # Emit events for new videos (oldest first for chronological processing)
    events: list[NewVideoEvent] = []
    detected_at = datetime.utcnow()
    
    for video in reversed(new_videos):
        event = emit_new_video_event(video, detected_at=detected_at)
        events.append(event)
    
    # Update state with the newest video (first in the original list)
    newest_video = new_videos[0]
    state.mark_processed(newest_video.video_id)
    state.save()
    
    logger.info(f"Updated state with newest video: {newest_video.video_id}")
    
    return events


def run_polling_loop(
    interval_minutes: Optional[int] = None,
    channel_id: Optional[str] = None,
    on_new_video: Optional[callable] = None
) -> None:
    """
    Run continuous polling loop for new videos.
    
    Args:
        interval_minutes: Polling interval. Defaults to config.POLLING_INTERVAL_MINUTES
        channel_id: YouTube channel ID. Defaults to config.YOUTUBE_CHANNEL_ID
        on_new_video: Callback function for each new video event
    """
    import schedule
    import time
    
    interval_minutes = interval_minutes or config.POLLING_INTERVAL_MINUTES
    channel_id = channel_id or config.YOUTUBE_CHANNEL_ID
    
    def poll_job():
        """Execute single poll and handle new videos."""
        logger.info("Running scheduled poll...")
        
        try:
            events = poll_for_new_videos(channel_id=channel_id)
            
            if events and on_new_video:
                for event in events:
                    on_new_video(event)
                    
        except Exception as e:
            logger.error(f"Error during poll: {e}")
    
    # Run immediately on start
    poll_job()
    
    # Schedule recurring polls
    schedule.every(interval_minutes).minutes.do(poll_job)
    
    logger.info(f"Started polling loop (every {interval_minutes} minutes)")
    logger.info("Press Ctrl+C to stop...")
    
    try:
        while True:
            schedule.run_pending()
            time.sleep(1)
    except KeyboardInterrupt:
        logger.info("Polling loop stopped by user")
