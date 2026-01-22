"""
Weekly Summary Generator.

Aggregates insights from the past week and generates
a concise summary report.
"""

import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Optional

import config
from .insights_store import InsightsStore, VideoInsight

logger = logging.getLogger(__name__)


def generate_weekly_summary(
    output_path: Optional[Path] = None,
    days: int = 7
) -> str:
    """
    Generate a weekly summary of analyzed videos.
    
    Args:
        output_path: Where to save the summary. Defaults to summaries dir.
        days: Number of days to include in summary
        
    Returns:
        Summary text content
    """
    store = InsightsStore()
    insights = store.get_last_n_days(days)
    
    if not insights:
        summary = _generate_empty_summary(days)
    else:
        summary = _generate_summary_content(insights, days)
    
    # Save to file
    if output_path is None:
        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        output_path = config.SUMMARIES_DIR / f"weekly_summary_{timestamp}.txt"
    
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_path, "w") as f:
        f.write(summary)
    
    logger.info(f"Saved weekly summary to {output_path}")
    return summary


def _generate_empty_summary(days: int) -> str:
    """Generate summary when no insights exist."""
    return f"""
================================================================================
                        WEEKLY STARTUP INSIGHTS SUMMARY
================================================================================

Report Generated: {datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC")}
Period: Last {days} days

NO VIDEOS ANALYZED
------------------
No new Starter Story videos were analyzed during this period.

================================================================================
"""


def _generate_summary_content(insights: list[VideoInsight], days: int) -> str:
    """Generate summary from insights."""
    
    # Collect all patterns, channels, and insights across videos
    all_gtm_patterns = []
    all_marketing_channels = []
    all_anomalies = []
    video_summaries = []
    
    for insight in insights:
        video_data = insight.insights
        
        # Extract from full analysis if available
        if "video_analysis_report" in video_data:
            report = video_data["video_analysis_report"]
            
            # Marketing channels
            if "marketing_highlights" in report:
                mkt = report["marketing_highlights"]
                if "top_acquisition_channels" in mkt:
                    all_marketing_channels.extend(mkt["top_acquisition_channels"])
            
            # GTM patterns
            if "gtm_highlights" in report:
                gtm = report["gtm_highlights"]
                if "validation_approach" in gtm:
                    all_gtm_patterns.append(gtm["validation_approach"])
            
            # Anomalies/patterns
            if "pattern_highlights" in report:
                pat = report["pattern_highlights"]
                if "main_anomaly" in pat and pat["main_anomaly"]:
                    all_anomalies.append(pat["main_anomaly"])
            
            # Executive summary
            video_summaries.append({
                "title": insight.video_title,
                "url": insight.video_url,
                "summary": report.get("executive_summary", "No summary available")
            })
    
    # Count channel frequencies
    channel_counts = {}
    for channel in all_marketing_channels:
        channel_counts[channel] = channel_counts.get(channel, 0) + 1
    
    top_channels = sorted(channel_counts.items(), key=lambda x: x[1], reverse=True)[:5]
    
    # Build summary text
    summary = f"""
================================================================================
                        WEEKLY STARTUP INSIGHTS SUMMARY
================================================================================

Report Generated: {datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC")}
Period: Last {days} days
Videos Analyzed: {len(insights)}

================================================================================
                              EXECUTIVE OVERVIEW
================================================================================

This week we analyzed {len(insights)} founder interview(s) from Starter Story.
Below are the aggregated insights and patterns discovered.

================================================================================
                            TOP MARKETING CHANNELS
================================================================================

Based on this week's analyzed founders, the most common acquisition channels:

"""
    
    if top_channels:
        for i, (channel, count) in enumerate(top_channels, 1):
            summary += f"  {i}. {channel} (mentioned {count}x)\n"
    else:
        summary += "  No specific channels identified this week.\n"
    
    summary += f"""
================================================================================
                            GTM PATTERNS OBSERVED
================================================================================

Common go-to-market validation approaches:

"""
    
    if all_gtm_patterns:
        for i, pattern in enumerate(all_gtm_patterns[:5], 1):
            summary += f"  {i}. {pattern}\n"
    else:
        summary += "  No specific GTM patterns identified.\n"
    
    summary += f"""
================================================================================
                           NOTABLE ANOMALIES/OUTLIERS
================================================================================

Unusual or contrarian strategies that stood out:

"""
    
    if all_anomalies:
        for i, anomaly in enumerate(all_anomalies[:5], 1):
            summary += f"  {i}. {anomaly}\n"
    else:
        summary += "  No significant anomalies detected.\n"
    
    summary += f"""
================================================================================
                            INDIVIDUAL VIDEO SUMMARIES
================================================================================

"""
    
    for i, video in enumerate(video_summaries, 1):
        summary += f"""
--- Video {i}: {video['title']} ---
URL: {video['url']}
Summary: {video['summary']}

"""
    
    summary += """
================================================================================
                                END OF REPORT
================================================================================
"""
    
    return summary


if __name__ == "__main__":
    # Test generation
    logging.basicConfig(level=logging.INFO)
    summary = generate_weekly_summary()
    print(summary)
