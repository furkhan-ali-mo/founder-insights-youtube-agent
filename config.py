"""
Configuration management for the Event-Driven Autonomous Agent System.

Loads settings from environment variables with sensible defaults.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# ===========================================
# Project Paths
# ===========================================

PROJECT_ROOT = Path(__file__).parent
DATA_DIR = PROJECT_ROOT / "data"
INSIGHTS_DIR = DATA_DIR / "insights"
SUMMARIES_DIR = DATA_DIR / "summaries"
VIDEO_STATE_FILE = DATA_DIR / "video_state.json"

# Ensure data directories exist
DATA_DIR.mkdir(exist_ok=True)
INSIGHTS_DIR.mkdir(exist_ok=True)
SUMMARIES_DIR.mkdir(exist_ok=True)

# ===========================================
# API Keys
# ===========================================

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "")
SUPADATA_API_KEY = os.getenv("SUPADATA_API_KEY", "")
YOUTUBE_API_KEY = os.getenv("YOUTUBE_API_KEY", "")

# ===========================================
# YouTube Configuration
# ===========================================

# Starter Story by Pat Walls
YOUTUBE_CHANNEL_ID = os.getenv("YOUTUBE_CHANNEL_ID", "UCl9adpLyh4TYPwjxZnm7fKQ")

# ===========================================
# Polling Configuration
# ===========================================

POLLING_INTERVAL_MINUTES = int(os.getenv("POLLING_INTERVAL_MINUTES", "30"))
MAX_VIDEOS_PER_POLL = int(os.getenv("MAX_VIDEOS_PER_POLL", "2"))

# ===========================================
# Email Configuration (Gmail SMTP)
# ===========================================

SMTP_EMAIL = os.getenv("SMTP_EMAIL", "")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", "")  # Gmail App Password
EMAIL_RECIPIENT = os.getenv("EMAIL_RECIPIENT", "")

# ===========================================
# Model Configuration
# ===========================================

GEMINI_MODEL = "gemini-2.0-flash"


def validate_config() -> list[str]:
    """
    Validate that required configuration is present.
    
    Returns:
        List of missing configuration keys (empty if all valid)
    """
    missing = []
    
    if not GOOGLE_API_KEY:
        missing.append("GOOGLE_API_KEY")
    if not SUPADATA_API_KEY:
        missing.append("SUPADATA_API_KEY")
    if not YOUTUBE_API_KEY:
        missing.append("YOUTUBE_API_KEY")
    
    return missing
