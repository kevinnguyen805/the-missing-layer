# The Missing Layer

A portfolio project demonstrating the gap between Claude's raw API capabilities and what enterprise CS platforms (Sierra, Decagon) build on top.

## What This Is

1. **A working Claude-powered support agent** for "Nimbus" (fictional cloud storage SaaS) — using the Anthropic API with tool use
2. **A strategic analysis** of the infrastructure layer that sits between LLM APIs and production customer support

## Architecture

```
agent/
  mock_data.py          # Customer, subscription, and KB data for Nimbus
  tools.py              # 6 tool definitions + mock handlers
  prompts.py            # System prompt / agent persona
  conversation_manager.py  # The thesis: state tracking layer
  support_agent.py      # Core agentic loop (Anthropic SDK)

evaluation/
  scenarios.py          # 7 test scenarios
  run_eval.py           # Automated evaluation runner

web/
  app.py                # Streamlit chat UI

write-up/
  the-missing-layer.md  # Strategic analysis
```

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Add your ANTHROPIC_API_KEY to .env
```

## Usage

```bash
# Run evaluation scenarios
python evaluation/run_eval.py

# Launch Streamlit UI
streamlit run web/app.py
```

## Model

Uses `claude-sonnet-4-6` via the Anthropic Python SDK.
