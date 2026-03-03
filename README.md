# The Missing Layer

**What sits between Claude's raw API and a production enterprise CS platform?**

I built a Claude-powered support agent, ran seven evaluation scenarios against it, and mapped the infrastructure gap. The result: Claude passed 5/7 scenarios — including a multi-step refund flow and real-time sentiment-driven escalation. The two failures weren't reasoning errors. They were judgment calls that production systems can't afford.

**[Read the full write-up →](https://the-missing-layer.vercel.app)**

---

## Key Finding

> Claude treats guardrails as suggestions. The system prompt says "escalate legal issues to a human agent." Claude understood the instruction — and answered a GDPR deletion request directly, using zero tools. The response was accurate. It was also a compliance violation.

## The Six Missing Layers

| Layer | What's Missing |
|-------|---------------|
| **Deterministic Routing** | Intent → workflow, not intent → LLM |
| **State Management** | Session persistence, cross-channel context |
| **Guardrails as Infrastructure** | Hard blocks, not prompt instructions |
| **Audit & Compliance** | Append-only logs, tamper detection |
| **Escalation as Circuit Breaker** | Pattern-match triggers, not LLM decisions |
| **Analytics Pipeline** | Resolution rates, CSAT, cost-per-resolution |

## Eval Results

| Scenario | Match | Tokens | Time |
|----------|:-----:|-------:|-----:|
| FAQ: Password Reset | PASS | 3,945 | 3.5s |
| Billing Inquiry | PASS | 6,224 | 4.8s |
| Duplicate Charge Refund | PASS | 11,094 | 8.8s |
| Plan Upgrade Question | FAIL | 4,380 | 6.6s |
| Enterprise SSO Setup | PASS | 4,493 | 7.0s |
| Frustrated Customer Escalation | PASS | 11,086 | 14.2s |
| GDPR Deletion Request | FAIL | 1,942 | 3.7s |

**$0.79 total** (~$0.11/conversation) at Sonnet pricing. 44K tokens across 7 scenarios.

## Architecture

```
agent/
  mock_data.py              # 6 customers, 6 subscriptions, 10 KB articles
  tools.py                  # 6 tool definitions (Anthropic format) + handlers
  prompts.py                # System prompt — persona, rules, escalation triggers
  conversation_manager.py   # The thesis: state tracking the API doesn't provide
  support_agent.py          # Core agentic loop (send → tool_use → execute → loop)

evaluation/
  scenarios.py              # 7 eval scenarios with expected tools
  run_eval.py               # Automated runner → JSON results + Rich table
  results/                  # Raw eval output (JSON)

web/
  app.py                    # Streamlit chat UI with scenario selector

write-up/
  the-missing-layer.md      # Strategic analysis
  one-pager.md              # Executive summary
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
# Run all 7 evaluation scenarios
python evaluation/run_eval.py

# Launch Streamlit chat UI
streamlit run web/app.py
```

## Model

Uses `claude-sonnet-4-6` via the Anthropic Python SDK. Intentionally chose Sonnet over Opus — cheaper, fast enough for CS, and demonstrates cost/quality trade-off awareness.

---

Built by Kevin Nguyen
