"""
Email Tool - Send insights via Gmail SMTP.

ADK FunctionTool for sending formatted email notifications
when new video insights are generated.
"""

import logging
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Any

import config

logger = logging.getLogger(__name__)


def _format_insights_html(
    video_title: str,
    video_url: str,
    published_at: str,
    insights_json: dict[str, Any]
) -> str:
    """Format insights into a clean HTML email body."""
    
    # Extract key sections from insights
    marketing = insights_json.get("marketing_insights", {})
    gtm = insights_json.get("gtm_insights", {})
    pattern = insights_json.get("pattern_insights", {})
    final = insights_json.get("final_insights", {})
    
    # Try to get executive summary
    exec_summary = ""
    if isinstance(final, dict):
        report = final.get("video_analysis_report", {})
        if isinstance(report, dict):
            exec_summary = report.get("executive_summary", "")
    
    # Format marketing section
    marketing_html = "<p>No marketing insights available.</p>"
    if marketing:
        if isinstance(marketing, dict):
            channels = marketing.get("customer_acquisition", {}).get("current_channels", [])
            key_insights = marketing.get("key_insights", [])
            marketing_html = f"""
            <p><strong>Acquisition Channels:</strong> {', '.join(channels) if channels else 'Not specified'}</p>
            <p><strong>Key Insights:</strong></p>
            <ul>
                {''.join(f'<li>{i}</li>' for i in key_insights[:3]) if key_insights else '<li>See full analysis</li>'}
            </ul>
            """
        else:
            marketing_html = f"<p>{str(marketing)[:500]}...</p>"
    
    # Format GTM section
    gtm_html = "<p>No GTM insights available.</p>"
    if gtm:
        if isinstance(gtm, dict):
            problem = gtm.get("problem_discovery", {})
            validation = gtm.get("early_validation", {})
            gtm_html = f"""
            <p><strong>Problem Origin:</strong> {problem.get('origin', 'N/A') if isinstance(problem, dict) else 'N/A'}</p>
            <p><strong>Validation Approach:</strong> {validation.get('approach', 'N/A') if isinstance(validation, dict) else 'N/A'}</p>
            """
        else:
            gtm_html = f"<p>{str(gtm)[:500]}...</p>"
    
    # Format pattern section  
    pattern_html = "<p>No pattern analysis available.</p>"
    if pattern:
        if isinstance(pattern, dict):
            patterns = pattern.get("patterns_identified", [])
            anomalies = pattern.get("anomalies", [])
            pattern_html = f"""
            <p><strong>Patterns Identified:</strong></p>
            <ul>
                {''.join(f'<li>{p.get("pattern_name", p) if isinstance(p, dict) else p}</li>' for p in patterns[:3]) if patterns else '<li>None</li>'}
            </ul>
            <p><strong>Notable Anomalies:</strong> {len(anomalies)} found</p>
            """
        else:
            pattern_html = f"<p>{str(pattern)[:500]}...</p>"
    
    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; max-width: 800px; margin: 0 auto; padding: 20px; }}
            h1 {{ color: #2c3e50; border-bottom: 2px solid #3498db; padding-bottom: 10px; }}
            h2 {{ color: #3498db; margin-top: 30px; }}
            .video-info {{ background: #f8f9fa; padding: 15px; border-radius: 8px; margin-bottom: 20px; }}
            .video-info a {{ color: #e74c3c; }}
            .summary {{ background: #e8f4f8; padding: 15px; border-left: 4px solid #3498db; margin: 20px 0; }}
            .section {{ margin: 20px 0; padding: 15px; background: #fff; border: 1px solid #ddd; border-radius: 8px; }}
            .section h2 {{ margin-top: 0; }}
            ul {{ margin: 10px 0; padding-left: 20px; }}
            li {{ margin: 5px 0; }}
            .footer {{ margin-top: 40px; padding-top: 20px; border-top: 1px solid #ddd; color: #666; font-size: 0.9em; }}
        </style>
    </head>
    <body>
        <h1>🎬 New Video Insights</h1>
        
        <div class="video-info">
            <p><strong>Title:</strong> {video_title}</p>
            <p><strong>URL:</strong> <a href="{video_url}">{video_url}</a></p>
            <p><strong>Published:</strong> {published_at}</p>
        </div>
        
        {f'<div class="summary"><strong>Executive Summary:</strong> {exec_summary}</div>' if exec_summary else ''}
        
        <div class="section">
            <h2>📊 Marketing Insights</h2>
            {marketing_html}
        </div>
        
        <div class="section">
            <h2>🚀 Go-To-Market Strategy</h2>
            {gtm_html}
        </div>
        
        <div class="section">
            <h2>🔍 Pattern Analysis</h2>
            {pattern_html}
        </div>
        
        <div class="footer">
            <p>Generated by Event-Driven Autonomous Agent System</p>
            <p>Powered by Google ADK</p>
        </div>
    </body>
    </html>
    """
    
    return html


def send_insights_email(
    video_title: str,
    video_url: str,
    published_at: str,
    insights_json: dict[str, Any]
) -> str:
    """
    Send formatted insights email via Gmail SMTP.
    
    This tool is called by the EmailNotifier agent after
    insights are aggregated.
    
    Args:
        video_title: Title of the analyzed video
        video_url: YouTube URL of the video
        published_at: When the video was published
        insights_json: Structured insights dict containing
                      marketing_insights, gtm_insights, pattern_insights
    
    Returns:
        Status message indicating success or failure
    """
    # Validate config
    if not config.SMTP_EMAIL:
        return "ERROR: SMTP_EMAIL not configured"
    if not config.SMTP_PASSWORD:
        return "ERROR: SMTP_PASSWORD not configured"
    if not config.EMAIL_RECIPIENT:
        return "ERROR: EMAIL_RECIPIENT not configured"
    
    logger.info(f"Sending insights email for: {video_title}")
    
    try:
        # Create message
        msg = MIMEMultipart("alternative")
        msg["Subject"] = f"🎬 New Video Insights: {video_title[:50]}"
        msg["From"] = config.SMTP_EMAIL
        msg["To"] = config.EMAIL_RECIPIENT
        
        # Format HTML body
        html_body = _format_insights_html(
            video_title=video_title,
            video_url=video_url,
            published_at=published_at,
            insights_json=insights_json
        )
        
        # Attach HTML part
        html_part = MIMEText(html_body, "html")
        msg.attach(html_part)
        
        # Send via Gmail SMTP
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(config.SMTP_EMAIL, config.SMTP_PASSWORD)
            server.sendmail(
                config.SMTP_EMAIL,
                config.EMAIL_RECIPIENT,
                msg.as_string()
            )
        
        logger.info(f"Successfully sent email to {config.EMAIL_RECIPIENT}")
        return f"SUCCESS: Email sent to {config.EMAIL_RECIPIENT}"
        
    except smtplib.SMTPAuthenticationError as e:
        logger.error(f"SMTP authentication failed: {e}")
        return f"ERROR: SMTP authentication failed - check credentials"
    except Exception as e:
        logger.error(f"Failed to send email: {e}")
        return f"ERROR: {str(e)}"
