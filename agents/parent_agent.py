"""
Parent Orchestration Agent.

Root agent that orchestrates the entire video analysis pipeline
using SequentialAgent and ParallelAgent patterns.

Agent Hierarchy:
    SequentialAgent (root_agent)
    ├── LlmAgent: TranscriptExtractor (uses transcript_tool)
    ├── ParallelAgent: ParallelAnalysis
    │   ├── LlmAgent: MarketingInsightsAgent
    │   ├── LlmAgent: FounderGTMAgent  
    │   └── LlmAgent: PatternComparisonAgent
    ├── LlmAgent: ResultAggregator
    └── LlmAgent: EmailNotifier (uses send_insights_email tool)
"""

from google.adk.agents import LlmAgent, SequentialAgent, ParallelAgent

import config
from tools.transcript_tool import extract_transcript
from tools.email_tool import send_insights_email
from .marketing_agent import marketing_agent
from .gtm_agent import gtm_agent
from .pattern_agent import pattern_agent

# =============================================================================
# Stage 1: Transcript Extraction Agent
# =============================================================================

TRANSCRIPT_INSTRUCTION = """You are a transcript extraction specialist.

You will receive information about a new YouTube video that needs to be analyzed.

Your ONLY task is to:
1. Extract the video URL from the input
2. Use the extract_transcript tool to get the full transcript
3. Output the raw transcript text

Input format you will receive:
```json
{
  "event_type": "NEW_VIDEO_PUBLISHED",
  "video": {
    "id": "...",
    "title": "...",
    "url": "https://www.youtube.com/watch?v=...",
    "published_at": "...",
    "description": "..."
  }
}
```

Extract the URL from video.url and call the transcript tool.
Output ONLY the transcript text, nothing else.
"""

transcript_agent = LlmAgent(
    name="TranscriptExtractor",
    model=config.GEMINI_MODEL,
    instruction=TRANSCRIPT_INSTRUCTION,
    description="Extracts video URL and retrieves transcript using Supadata API.",
    tools=[extract_transcript],
    output_key="transcript"  # Stored in session state for sub-agents
)

# =============================================================================
# Stage 2: Parallel Analysis (3 independent sub-agents)
# =============================================================================

parallel_analysis = ParallelAgent(
    name="ParallelAnalysis",
    sub_agents=[marketing_agent, gtm_agent, pattern_agent],
    description="Runs marketing, GTM, and pattern analysis agents in parallel."
)

# =============================================================================
# Stage 3: Result Aggregation Agent
# =============================================================================

AGGREGATION_INSTRUCTION = """You are a results aggregation specialist.

You have access to the analysis results from three parallel agents in state:
- {marketing_insights} - Marketing and customer acquisition analysis
- {gtm_insights} - Go-to-market strategy analysis  
- {pattern_insights} - Pattern comparison and anomaly detection

Your task is to:
1. Combine all three analyses into a single structured report
2. Extract the most important insights across all analyses
3. Generate a brief executive summary

Output Format (JSON):

```json
{
  "video_analysis_report": {
    "executive_summary": "2-3 sentence overview of the most important findings",
    
    "marketing_highlights": {
      "top_acquisition_channels": ["..."],
      "key_insight": "...",
      "notable_quote": "..."
    },
    
    "gtm_highlights": {
      "problem_origin": "...",
      "validation_approach": "...",
      "key_insight": "...",
      "notable_quote": "..."
    },
    
    "pattern_highlights": {
      "patterns_identified": ["..."],
      "main_anomaly": "...",
      "risk_level": "...",
      "key_insight": "..."
    },
    
    "top_5_takeaways": [
      "1. ...",
      "2. ...",
      "3. ...",
      "4. ...",
      "5. ..."
    ],
    
    "full_analyses": {
      "marketing": "<full marketing_insights>",
      "gtm": "<full gtm_insights>",
      "patterns": "<full pattern_insights>"
    }
  }
}
```

Be concise in the highlights but preserve the full analyses for reference.
"""

aggregation_agent = LlmAgent(
    name="ResultAggregator",
    model=config.GEMINI_MODEL,
    instruction=AGGREGATION_INSTRUCTION,
    description="Combines insights from parallel agents into a structured report.",
    output_key="final_insights"
)

# =============================================================================
# Stage 4: Email Notification Agent
# =============================================================================

EMAIL_INSTRUCTION = """You are an email notification specialist.

After video analysis is complete, you must send the insights via email.

You have access to these values from session state:
- The original video information from the user's input message
- {marketing_insights} - Marketing analysis results
- {gtm_insights} - GTM strategy analysis results
- {pattern_insights} - Pattern comparison results
- {final_insights} - Aggregated final report

Your task:
1. Extract the video title, URL, and published_at from the original input message
2. Compile all insights into a single dictionary
3. Call the send_insights_email tool with:
   - video_title: the video's title
   - video_url: the YouTube URL
   - published_at: when it was published
   - insights_json: a dict containing marketing_insights, gtm_insights, pattern_insights, final_insights

Output the result of the email send operation.
"""

email_agent = LlmAgent(
    name="EmailNotifier",
    model=config.GEMINI_MODEL,
    instruction=EMAIL_INSTRUCTION,
    description="Sends formatted email with video insights.",
    tools=[send_insights_email],
    output_key="email_status"
)

# =============================================================================
# Root Agent: Sequential Pipeline
# =============================================================================

root_agent = SequentialAgent(
    name="VideoAnalysisPipeline",
    sub_agents=[
        transcript_agent,    # Step 1: Extract transcript
        parallel_analysis,   # Step 2: Run 3 agents in parallel
        aggregation_agent,   # Step 3: Aggregate results
        email_agent          # Step 4: Send email notification
    ],
    description="Full video analysis pipeline: transcript → parallel analysis → aggregation → email."
)

