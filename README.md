# Event-Driven Autonomous Agentic System

A portfolio-grade, event-driven autonomous agent system built with **Google Agent Development Kit (ADK)**. This system monitors a YouTube channel (Starter Story by Pat Walls), detects new videos, and autonomously extracts structured insights using parallel agents.

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                        EVENT-DRIVEN AGENT SYSTEM                            │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  Layer 1: Event Detection (Non-Agentic)                                     │
│  ┌───────────┐    ┌──────────────┐    ┌────────────────┐    ┌───────────┐  │
│  │ Scheduler │───▶│ YouTube API  │───▶│ Video State    │───▶│ Event     │  │
│  │           │    │ Poller       │    │ Comparison     │    │ Emitter   │  │
│  └───────────┘    └──────────────┘    └────────────────┘    └───────────┘  │
│                                                                   │         │
│  Layer 2: Agent Runtime (Google ADK)                              ▼         │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │  SequentialAgent: VideoAnalysisPipeline                             │   │
│  │  ┌───────────────────────────────────────────────────────────────┐  │   │
│  │  │ Step 1: TranscriptExtractor (LlmAgent + Supadata Tool)        │  │   │
│  │  └───────────────────────────────────────────────────────────────┘  │   │
│  │                              │                                       │   │
│  │                              ▼                                       │   │
│  │  ┌───────────────────────────────────────────────────────────────┐  │   │
│  │  │ Step 2: ParallelAgent                                          │  │   │
│  │  │ ┌─────────────────┐ ┌─────────────────┐ ┌─────────────────┐   │  │   │
│  │  │ │ Marketing Agent │ │ GTM Agent       │ │ Pattern Agent   │   │  │   │
│  │  │ │ (LlmAgent)      │ │ (LlmAgent)      │ │ (LlmAgent)      │   │  │   │
│  │  │ └─────────────────┘ └─────────────────┘ └─────────────────┘   │  │   │
│  │  └───────────────────────────────────────────────────────────────┘  │   │
│  │                              │                                       │   │
│  │                              ▼                                       │   │
│  │  ┌───────────────────────────────────────────────────────────────┐  │   │
│  │  │ Step 3: ResultAggregator (LlmAgent)                            │  │   │
│  │  └───────────────────────────────────────────────────────────────┘  │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                                                             │
│  Layer 5: Output Layer                                                      │
│  ┌───────────────────────┐    ┌─────────────────────────────────────────┐  │
│  │ data/insights/*.json  │───▶│ Weekly Summary Generator                │  │
│  └───────────────────────┘    └─────────────────────────────────────────┘  │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

## ✨ Key Features

- **Event-Driven**: Polls YouTube for new videos and triggers agent pipeline
- **ReACT Tool Usage**: Agent uses Supadata API tool for transcript extraction
- **Parallel Agents**: 3 independent sub-agents analyze transcripts simultaneously
- **Autonomous Decision Making**: No human intervention required after trigger
- **No UI**: Pure backend system (no Streamlit, Gradio, etc.)

## 🔧 Setup

### 1. Create Virtual Environment

```bash
cd event_driven_total_autonomous_agents
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure API Keys

```bash
cp .env.example .env
# Edit .env and add your API keys
```

Required API keys:
- `GOOGLE_API_KEY` - [Google AI Studio](https://aistudio.google.com/)
- `SUPADATA_API_KEY` - [Supadata Dashboard](https://dash.supadata.ai)
- `YOUTUBE_API_KEY` - [Google Cloud Console](https://console.cloud.google.com/apis/credentials)

### 3. Verify Configuration

```bash
python main.py --check-config
```

## 🚀 Usage

### Process a Single Video

```bash
python main.py --process-video "https://www.youtube.com/watch?v=VIDEO_ID"
```

### Poll for New Videos (Single Check)

```bash
python main.py --poll --once
```

### Start Continuous Polling

```bash
python main.py --poll
```

### Generate Weekly Summary

```bash
python main.py --generate-summary
```

## 📁 Project Structure

```
event_driven_total_autonomous_agents/
├── main.py                     # CLI entry point
├── runner.py                   # ADK Runner & session management
├── config.py                   # Configuration management
├── requirements.txt            # Dependencies
├── .env.example                # API key template
│
├── event_detection/            # Layer 1: Non-agentic polling
│   ├── youtube_client.py       # YouTube Data API v3 client
│   ├── video_state.py          # Processed video tracking
│   ├── event_emitter.py        # NewVideoEvent generation
│   └── poller.py               # Polling orchestration
│
├── tools/                      # Layer 2: ReACT tools
│   └── transcript_tool.py      # Supadata transcript extraction
│
├── agents/                     # Layers 3 & 4: ADK agents
│   ├── marketing_agent.py      # Marketing insights extraction
│   ├── gtm_agent.py            # Go-to-market strategy extraction
│   ├── pattern_agent.py        # Pattern comparison analysis
│   └── parent_agent.py         # SequentialAgent orchestration
│
├── storage/                    # Layer 5: Persistence
│   ├── insights_store.py       # JSON-based insights storage
│   └── weekly_summary.py       # Summary report generation
│
└── data/                       # Runtime data
    ├── video_state.json        # Last processed video tracking
    ├── insights/               # Video analysis results
    └── summaries/              # Weekly summary reports
```

## 🤖 Agent Roles

### TranscriptExtractor (LlmAgent)
- Receives NewVideoEvent with video URL
- Uses `extract_transcript` tool to get video transcript via Supadata API

### MarketingInsightsAgent (LlmAgent)
- Extracts customer acquisition strategies
- Identifies marketing channels used
- Captures first customer stories with evidence quotes

### FounderGTMAgent (LlmAgent)
- Analyzes problem discovery approach
- Extracts early validation methods
- Documents initial distribution strategy

### PatternComparisonAgent (LlmAgent)
- Compares against common startup patterns
- Identifies anomalies and rare strategies
- Calculates risk profile

### ResultAggregator (LlmAgent)
- Combines insights from all parallel agents
- Generates executive summary
- Produces top 5 takeaways

## 🔄 Autonomy Boundaries

| Layer | Autonomy | LLM-Powered |
|-------|----------|-------------|
| YouTube Polling | None (deterministic) | ❌ |
| Video State Management | None (file I/O) | ❌ |
| Transcript Extraction | Tool-based ReACT | ✅ (agent decides when) |
| Marketing Analysis | Full analysis autonomy | ✅ |
| GTM Analysis | Full analysis autonomy | ✅ |
| Pattern Analysis | Full analysis autonomy | ✅ |
| Result Aggregation | Synthesis autonomy | ✅ |
| Storage | None (automatic) | ❌ |

## 🛠️ Why Google ADK?

1. **ParallelAgent**: Native support for concurrent sub-agent execution
2. **SequentialAgent**: Clean pipeline orchestration
3. **output_key**: Session state passing between agents
4. **Function Tools**: Easy ReACT-style tool integration
5. **InMemorySessionService**: Lightweight session management

## 📊 Output Examples

### Insights JSON Structure

```json
{
  "video_id": "abc123",
  "video_title": "How I Built a $1M SaaS",
  "analyzed_at": "2024-01-20T15:30:00Z",
  "insights": {
    "marketing_insights": {...},
    "gtm_insights": {...},
    "pattern_insights": {...},
    "final_insights": {
      "executive_summary": "...",
      "top_5_takeaways": [...]
    }
  }
}
```

## 📜 License

MIT
