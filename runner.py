"""
ADK Runner for the Video Analysis Pipeline.

Handles session management and agent invocation.
"""

import json
import logging
from typing import Optional, Any

from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

import config
from agents import root_agent
from event_detection import NewVideoEvent
from storage import save_insights

logger = logging.getLogger(__name__)


class VideoAnalysisRunner:
    """
    Runner for the video analysis agent pipeline.
    
    Manages session state and orchestrates agent execution.
    """
    
    def __init__(self):
        """Initialize the runner with session service and ADK runner."""
        self.session_service = InMemorySessionService()
        self.runner = Runner(
            agent=root_agent,
            app_name="video_analysis",
            session_service=self.session_service
        )
    
    async def process_video_event(
        self, 
        event: NewVideoEvent,
        session_id: Optional[str] = None
    ) -> dict[str, Any]:
        """
        Process a new video event through the agent pipeline.
        
        Args:
            event: NewVideoEvent to process
            session_id: Optional session ID. Creates new if not provided.
            
        Returns:
            Analysis results from the agent
        """
        # Create or get session
        session_id = session_id or f"video_{event.video_id}"
        user_id = "video_analyzer"
        
        session = await self.session_service.create_session(
            app_name="video_analysis",
            user_id=user_id,
            session_id=session_id
        )
        
        logger.info(f"Processing video: {event.title} ({event.video_id})")
        logger.info(f"Session ID: {session.id}")
        
        # Prepare input message with event data
        input_message = types.Content(
            role="user",
            parts=[types.Part(text=json.dumps(event.to_agent_input()))]
        )
        
        # Run the agent
        final_response = None
        
        async for response in self.runner.run_async(
            user_id=user_id,
            session_id=session.id,
            new_message=input_message
        ):
            # Capture the final response
            if response.is_final_response():
                final_response = response
        
        if final_response is None:
            logger.error("No final response received from agent")
            return {}
        
        # Extract insights from session state
        session_state = await self.session_service.get_session(
            app_name="video_analysis",
            user_id=user_id, 
            session_id=session.id
        )
        
        insights = {}
        if session_state and session_state.state:
            insights = {
                "transcript": session_state.state.get("transcript", ""),
                "marketing_insights": session_state.state.get("marketing_insights", {}),
                "gtm_insights": session_state.state.get("gtm_insights", {}),
                "pattern_insights": session_state.state.get("pattern_insights", {}),
                "final_insights": session_state.state.get("final_insights", {})
            }
        
        # Save insights to storage
        save_insights(
            video_id=event.video_id,
            video_title=event.title,
            video_url=event.video_url,
            published_at=event.published_at,
            insights=insights
        )
        
        logger.info(f"Successfully processed video: {event.video_id}")
        return insights


async def process_video_event(event: NewVideoEvent) -> dict[str, Any]:
    """
    Convenience function to process a video event.
    
    Args:
        event: NewVideoEvent to process
        
    Returns:
        Analysis results
    """
    runner = VideoAnalysisRunner()
    return await runner.process_video_event(event)


async def process_video_url(video_url: str) -> dict[str, Any]:
    """
    Process a video directly from URL (for testing/manual use).
    
    Args:
        video_url: YouTube video URL
        
    Returns:
        Analysis results
    """
    from event_detection import YouTubeClient, emit_new_video_event
    
    # Extract video ID from URL
    if "v=" in video_url:
        video_id = video_url.split("v=")[1].split("&")[0]
    elif "youtu.be/" in video_url:
        video_id = video_url.split("youtu.be/")[1].split("?")[0]
    else:
        raise ValueError(f"Cannot extract video ID from URL: {video_url}")
    
    # Get video details from YouTube
    client = YouTubeClient()
    video_info = client.get_video_details(video_id)
    
    if video_info is None:
        raise ValueError(f"Video not found: {video_id}")
    
    # Create event and process
    event = emit_new_video_event(video_info)
    return await process_video_event(event)
