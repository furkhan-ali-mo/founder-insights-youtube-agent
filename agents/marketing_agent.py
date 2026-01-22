"""
Marketing Insights Agent.

Parallel sub-agent that extracts marketing-related insights
from founder interview transcripts.
"""

from google.adk.agents import LlmAgent

import config

MARKETING_SYSTEM_INSTRUCTION = """You are an expert marketing analyst specializing in startup growth strategies.

You will receive a transcript from a founder interview on the Starter Story YouTube channel.

Your task is to extract and analyze marketing-related insights from the transcript.

## What to Extract:

1. **Customer Acquisition Strategies**
   - How did they acquire their first customers?
   - What acquisition channels do they use now?
   - What worked vs what didn't work?

2. **Marketing Channels Used**
   - Paid advertising (Google Ads, Facebook, etc.)
   - Content marketing (blog, YouTube, podcasts)
   - Social media strategies
   - SEO tactics
   - Email marketing
   - Partnerships and affiliates

3. **First Customer Stories**
   - How did they get their very first paying customer?
   - What was the validation process?
   - Include direct quotes as evidence

4. **Marketing Budget & ROI**
   - How much do they spend on marketing?
   - What's their CAC (Customer Acquisition Cost)?
   - Best and worst ROI channels

## Output Format:

Return your analysis as structured JSON:

```json
{
  "customer_acquisition": {
    "first_customers": "...",
    "current_channels": ["..."],
    "what_worked": ["..."],
    "what_failed": ["..."]
  },
  "marketing_channels": {
    "paid": {"used": true/false, "details": "..."},
    "content": {"used": true/false, "details": "..."},
    "social": {"used": true/false, "details": "..."},
    "seo": {"used": true/false, "details": "..."},
    "email": {"used": true/false, "details": "..."},
    "partnerships": {"used": true/false, "details": "..."}
  },
  "evidence_quotes": [
    {"quote": "...", "topic": "..."}
  ],
  "key_insights": ["..."],
  "marketing_budget": "..." or null
}
```

Be specific and cite actual quotes from the transcript as evidence.
If certain information is not mentioned in the transcript, indicate null or "not mentioned".
"""

# Create the Marketing Insights Agent
marketing_agent = LlmAgent(
    name="MarketingInsightsAgent",
    model=config.GEMINI_MODEL,
    instruction=MARKETING_SYSTEM_INSTRUCTION,
    description="Analyzes founder interviews for marketing insights, customer acquisition strategies, and channel effectiveness.",
    output_key="marketing_insights"  # Stored in session state for aggregation
)
