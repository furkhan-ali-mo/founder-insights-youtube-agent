"""
Supadata Transcript Extraction Tool.

This tool is called by the agent via ReACT to extract
transcripts from YouTube videos.

Uses the official Supadata Python SDK.
SDK Reference: https://docs.supadata.ai/integrations/python
"""

import logging
from typing import Optional

from supadata import Supadata, SupadataError

import config

logger = logging.getLogger(__name__)

# Initialize Supadata client
_supadata_client: Optional[Supadata] = None


def _get_supadata_client() -> Supadata:
    """Get or create Supadata client instance."""
    global _supadata_client
    
    if _supadata_client is None:
        if not config.SUPADATA_API_KEY:
            raise ValueError("SUPADATA_API_KEY is required for transcript extraction")
        _supadata_client = Supadata(api_key=config.SUPADATA_API_KEY)
    
    return _supadata_client


def extract_transcript(video_url: str) -> str:
    """
    Extract the full transcript from a YouTube video.
    
    Uses Supadata API to get captions/subtitles as plain text.
    This tool is called by the agent via ReACT when processing
    a new video event.
    
    Args:
        video_url: Full YouTube video URL (e.g., https://youtube.com/watch?v=XXX)
        
    Returns:
        Plain text transcript of the video
        
    Raises:
        SupadataError: If transcript unavailable or API error
        ValueError: If video_url is invalid
    """
    if not video_url:
        raise ValueError("video_url is required")
    
    logger.info(f"Extracting transcript for: {video_url}")
    
    try:
        client = _get_supadata_client()
        
        # Use the generic transcript method with url parameter
        # This works for YouTube, TikTok, Instagram, X, etc.
        result = client.transcript(
            url=video_url,
            text=True,  # Return plain text, not timestamped chunks
            lang="en",  # Prefer English transcript
            mode="auto"  # Try native captions first, fallback to AI
        )
        
        transcript_text = result.content
        
        if not transcript_text:
            logger.warning(f"Empty transcript received for {video_url}")
            return ""
        
        word_count = len(transcript_text.split())
        logger.info(f"Successfully extracted transcript ({word_count} words)")
        
        return transcript_text
        
    except SupadataError as e:
        logger.error(f"Supadata API error for {video_url}: {e}")
        raise
    except Exception as e:
        logger.error(f"Unexpected error extracting transcript: {e}")
        raise


# Export as a simple function for ADK FunctionTool
# The agent will use this directly as a tool
transcript_tool = extract_transcript
