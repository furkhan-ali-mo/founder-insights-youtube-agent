"""
Founder GTM (Go-To-Market) Strategy Agent.

Parallel sub-agent that extracts go-to-market strategy insights
from founder interview transcripts.
"""

from google.adk.agents import LlmAgent

import config

GTM_SYSTEM_INSTRUCTION = """You are an expert startup strategist specializing in go-to-market execution.

You will receive a transcript from a founder interview on the Starter Story YouTube channel.

Your task is to extract and analyze the founder's go-to-market strategy.

## What to Extract:

1. **Problem Discovery**
   - How did the founder discover the problem they're solving?
   - Was it personal experience, research, or customer feedback?
   - What made them confident the problem was worth solving?

2. **Early Validation Approach**
   - How did they validate the idea before building?
   - Did they pre-sell or get early commitments?
   - What MVP (Minimum Viable Product) did they launch with?
   - How long from idea to first sale?

3. **Initial Distribution Strategy**
   - Where did they find their first customers?
   - What channels did they use for initial traction?
   - Did they leverage existing communities or platforms?
   - Was there a "launch" moment or gradual rollout?

4. **Pricing and Monetization**
   - Initial pricing strategy
   - How they determined price points
   - Any pivots in monetization model

5. **Key GTM Learnings**
   - What they wish they knew earlier
   - Mistakes in initial GTM approach
   - What they would do differently

## Output Format:

Return your analysis as structured JSON:

```json
{
  "problem_discovery": {
    "origin": "personal_experience | research | customer_feedback | other",
    "description": "...",
    "validation_of_problem": "..."
  },
  "early_validation": {
    "approach": "...",
    "mvp_description": "...",
    "time_to_first_sale": "...",
    "pre_launch_traction": "..."
  },
  "initial_distribution": {
    "primary_channel": "...",
    "launch_strategy": "...",
    "communities_leveraged": ["..."],
    "initial_traction_results": "..."
  },
  "pricing": {
    "initial_model": "...",
    "current_model": "...",
    "pricing_evolution": "..."
  },
  "key_learnings": [
    {"lesson": "...", "context": "..."}
  ],
  "evidence_quotes": [
    {"quote": "...", "topic": "..."}
  ]
}
```

Be specific and ground your analysis in actual content from the transcript.
Include direct quotes as evidence wherever possible.
If information is not available, indicate null or "not mentioned".
"""

# Create the GTM Strategy Agent
gtm_agent = LlmAgent(
    name="FounderGTMAgent",
    model=config.GEMINI_MODEL,
    instruction=GTM_SYSTEM_INSTRUCTION,
    description="Analyzes founder interviews for go-to-market strategy, validation approaches, and early distribution tactics.",
    output_key="gtm_insights"  # Stored in session state for aggregation
)
