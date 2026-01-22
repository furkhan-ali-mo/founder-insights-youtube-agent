"""
Event-Driven Autonomous Agent System - Main Entry Point.

Usage:
    # Poll for new videos (single check)
    python main.py --poll --once
    
    # Start continuous polling
    python main.py --poll
    
    # Process a specific video URL
    python main.py --process-video "https://www.youtube.com/watch?v=VIDEO_ID"
    
    # Generate weekly summary
    python main.py --generate-summary
"""

import argparse
import asyncio
import logging
import sys

import config
from event_detection import poll_for_new_videos, run_polling_loop, NewVideoEvent
from runner import process_video_event, process_video_url
from storage import generate_weekly_summary

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)


async def handle_new_video(event: NewVideoEvent) -> None:
    """
    Handle a new video event by processing it through the agent pipeline.
    
    Args:
        event: NewVideoEvent to process
    """
    logger.info(f"New video detected: {event.title}")
    logger.info(f"URL: {event.video_url}")
    
    try:
        insights = await process_video_event(event)
        logger.info(f"Successfully analyzed video: {event.video_id}")
        logger.info(f"Insights saved to: data/insights/{event.video_id}.json")
    except Exception as e:
        logger.error(f"Failed to process video {event.video_id}: {e}")
        raise


def run_single_poll() -> None:
    """Run a single poll for new videos and process them."""
    logger.info("Running single poll for new videos...")
    
    events = poll_for_new_videos()
    
    if not events:
        logger.info("No new videos found.")
        return
    
    logger.info(f"Found {len(events)} new video(s)")
    
    # Process each event
    for event in events:
        asyncio.run(handle_new_video(event))


def run_continuous_polling() -> None:
    """Run continuous polling loop."""
    logger.info("Starting continuous polling loop...")
    logger.info(f"Channel: {config.YOUTUBE_CHANNEL_ID}")
    logger.info(f"Interval: {config.POLLING_INTERVAL_MINUTES} minutes")
    
    def on_new_video(event: NewVideoEvent):
        asyncio.run(handle_new_video(event))
    
    run_polling_loop(on_new_video=on_new_video)


def process_single_video(video_url: str) -> None:
    """Process a single video by URL."""
    logger.info(f"Processing video: {video_url}")
    
    insights = asyncio.run(process_video_url(video_url))
    
    logger.info("Analysis complete!")
    logger.info(f"Results saved to data/insights/")


def generate_summary() -> None:
    """Generate weekly summary report."""
    logger.info("Generating weekly summary...")
    
    summary = generate_weekly_summary()
    
    print("\n" + "=" * 80)
    print(summary)
    print("=" * 80 + "\n")
    
    logger.info("Summary saved to data/summaries/")


def validate_configuration() -> bool:
    """Validate that required configuration is present."""
    missing = config.validate_config()
    
    if missing:
        logger.error("Missing required configuration:")
        for key in missing:
            logger.error(f"  - {key}")
        logger.error("\nPlease copy .env.example to .env and fill in your API keys.")
        return False
    
    return True


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Event-Driven Autonomous Agent System",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__
    )
    
    parser.add_argument(
        "--poll",
        action="store_true",
        help="Poll YouTube channel for new videos"
    )
    parser.add_argument(
        "--once",
        action="store_true",
        help="Run polling only once (use with --poll)"
    )
    parser.add_argument(
        "--process-video",
        type=str,
        metavar="URL",
        help="Process a specific YouTube video URL"
    )
    parser.add_argument(
        "--generate-summary",
        action="store_true",
        help="Generate weekly insights summary"
    )
    parser.add_argument(
        "--check-config",
        action="store_true",
        help="Validate configuration and exit"
    )
    
    args = parser.parse_args()
    
    # Print banner
    print("""
╔═══════════════════════════════════════════════════════════════════════════════╗
║           EVENT-DRIVEN AUTONOMOUS AGENT SYSTEM                                ║
║           Powered by Google ADK                                               ║
╚═══════════════════════════════════════════════════════════════════════════════╝
    """)
    
    # Validate configuration
    if args.check_config:
        if validate_configuration():
            logger.info("Configuration is valid!")
        sys.exit(0 if validate_configuration() else 1)
    
    # Handle commands
    if args.process_video:
        if not validate_configuration():
            sys.exit(1)
        process_single_video(args.process_video)
        
    elif args.generate_summary:
        generate_summary()
        
    elif args.poll:
        if not validate_configuration():
            sys.exit(1)
        
        if args.once:
            run_single_poll()
        else:
            run_continuous_polling()
    
    else:
        parser.print_help()
        print("\nExamples:")
        print("  python main.py --poll --once")
        print("  python main.py --process-video 'https://www.youtube.com/watch?v=VIDEO_ID'")
        print("  python main.py --generate-summary")


if __name__ == "__main__":
    main()
