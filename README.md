# 🏢 War Room AI — Multi-Agent Launch Decision System

A **LangGraph-based multi-agent system** that simulates a cross-functional "war room" during a product launch. It analyses mock dashboard metrics and user feedback, then produces a structured launch decision: **Proceed / Pause / Roll Back**, along with a concise action plan.

## 🏗️ Architecture

```
Inputs (metrics.json + feedback.json + release_notes.md)
                    ↓
          ┌─── Orchestrator (LangGraph) ───┐
          │                                │
          │   Shared State (WarRoomState)   │
          │                                │
          ├────────┬────────┬────────┬─────┤
          ↓        ↓        ↓        ↓
      PM Agent  Data Agent  Mktg Agent  Risk Agent
      (DeepSeek) (Groq)    (Gemini)    (DeepSeek)
          │        │        │        │
          │  Tools: │  Tools: │  Tools: │
          │ aggregate│ aggregate│ analyze │ compare
          │ _metrics │ _metrics │ _sentiment│ _baseline
          │         │ detect  │ top_issues│
          │         │ _anomalies│        │
          ↓        ↓        ↓        ↓
          └────────┴────────┴────────┴─────┘
                         ↓
                  Decision Node (Gemini)
                         ↓
              output.json + trace.log
```

### Agents & LLM Providers

| Agent | Provider | Model | Role |
|-------|----------|-------|------|
| PM Agent | DeepSeek (fallback: Gemini) | `deepseek-chat` | Success criteria, go/no-go framing |
| Data Agent | Groq | `llama-3.3-70b-versatile` | Quantitative metrics & anomaly analysis |
| Marketing Agent | Gemini | `gemini-2.5-flash` | Sentiment, customer perception, comms |
| Risk Agent | DeepSeek (fallback: Gemini) | `deepseek-chat` | Challenge assumptions, highlight risks |
| Decision Node | Gemini | `gemini-2.5-flash` | Final synthesis into structured JSON |

### Tools Called by Agents

| Tool | Called By | Purpose |
|------|-----------|---------|
| `aggregate_metrics()` | PM Agent, Data Agent | Calculates averages, trends, % changes vs baseline |
| `detect_anomalies()` | Data Agent | Detects metric spikes (>50%) or drops (>50%) |
| `analyze_sentiment()` | Marketing Agent | Counts positive/negative/neutral feedback |
| `top_issues()` | Marketing Agent | Extracts top 5 negative feedback entries |
| `compare_baseline()` | Risk Agent | Pre-launch vs post-launch risk comparison |

## 📁 Project Structure

```
warroom-ai/
├── main.py                  # Entry point
├── .env                     # API keys (not committed)
├── .env.example             # Template for keys
├── .gitignore
├── requirements.txt
├── README.md
├── data/
│   ├── metrics.json         # 11-day mock time series
│   ├── feedback.json        # 35 user feedback entries
│   └── release_notes.md     # Feature description + known risks
├── agents/
│   ├── __init__.py
│   ├── llm_factory.py       # Multi-provider LLM routing
│   ├── pm_agent.py          # Product Manager agent
│   ├── data_agent.py        # Data Analyst agent
│   ├── marketing_agent.py   # Marketing/Comms agent
│   ├── risk_agent.py        # Risk/Critic agent
│   └── decision_node.py     # Final orchestrator
├── tools/
│   ├── __init__.py
│   ├── metric_tools.py      # aggregate_metrics(), detect_anomalies()
│   ├── feedback_tools.py    # analyze_sentiment(), top_issues()
│   └── comparison_tools.py  # compare_baseline()
├── graph/
│   ├── __init__.py
│   └── warroom_graph.py     # LangGraph state + graph definition
├── tests/
│   ├── __init__.py
│   └── test_tools.py        # 14 unit tests for all tools
└── output/
    ├── output.json          # Final decision (auto-generated)
    └── trace.log            # Agent step logs (auto-generated)
```

## 🚀 Setup Instructions

### 1. Clone the repository
```bash
git clone https://github.com/yourname/warroom-ai.git
cd warroom-ai
```

### 2. Create virtual environment
```bash
python -m venv venv

# On Windows:
.\venv\Scripts\Activate.ps1

# On Mac/Linux:
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure API keys
```bash
cp .env.example .env
```
Edit `.env` and fill in your keys:

| Variable | Where to Get | Required |
|----------|-------------|----------|
| `GROQ_API_KEY` | [console.groq.com](https://console.groq.com) | Yes |
| `GEMINI_API_KEY` | [aistudio.google.com](https://aistudio.google.com) | Yes |
| `DEEPSEEK_API_KEY` | [platform.deepseek.com](https://platform.deepseek.com) | Optional (falls back to Gemini) |

## ▶️ Running the Application

```bash
python main.py
```

### Expected Terminal Output
```
============================================================
  🏢 PurpleMerit War Room — Multi-Agent Decision System
============================================================
[Orchestrator] Starting War Room...

[PM Agent] Analyzing user impact & success criteria...
[Data Agent] Anomalies detected in metrics!
[Marketing Agent] Sentiment: 55.0% negative, 25% positive
[Risk Agent] ⚠ 4 HIGH RISK areas identified from baseline comparison!
[Decision Node] Synthesizing all agent inputs...

[Orchestrator] Graph completed in 35.2s

============================================================
  [DECISION] → Roll Back
  [CONFIDENCE] → 0.95
============================================================
  ✅ Saved output to output/output.json
  ✅ Saved trace to output/trace.log
============================================================
```

## 🧪 Running Tests

```bash
# Windows
.\run_tests.ps1

# Or directly:
$env:PYTHONPATH="."; pytest tests/ -v
```

### Expected Output
```
tests/test_tools.py::test_aggregate_metrics_happy_path PASSED
tests/test_tools.py::test_aggregate_metrics_empty PASSED
tests/test_tools.py::test_detect_anomalies_no_spikes PASSED
tests/test_tools.py::test_detect_anomalies_with_spikes PASSED
tests/test_tools.py::test_detect_anomalies_empty PASSED
tests/test_tools.py::test_analyze_sentiment_mixed PASSED
tests/test_tools.py::test_analyze_sentiment_empty PASSED
tests/test_tools.py::test_analyze_sentiment_all_negative PASSED
tests/test_tools.py::test_top_issues_filters_negative PASSED
tests/test_tools.py::test_top_issues_empty PASSED
tests/test_tools.py::test_compare_baseline_no_risks PASSED
tests/test_tools.py::test_compare_baseline_with_risks PASSED
tests/test_tools.py::test_compare_baseline_empty PASSED

14 passed ✅
```

## 📦 Outputs

### `output/output.json` — Structured Decision
Contains all required fields: `decision`, `rationale`, `risk_register`, `action_plan`, `communication_plan`, `confidence_score`.

### `output/trace.log` — Agent Traceability
Shows timestamped logs of every agent start/stop, tool invocation with input/output details, and LLM API calls.
