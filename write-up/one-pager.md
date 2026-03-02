# The Missing Layer — One-Pager

## The Question
What sits between Claude's raw API and a production enterprise CS platform? I built a support agent to find out.

## What I Built
A Claude-powered support agent for "Nimbus" (fictional cloud storage SaaS) using `claude-sonnet-4-6` with tool use. Six tools, seven eval scenarios, ~800 lines of Python. Not a product — a diagnostic.

## Key Finding
**The gap isn't intelligence. It's infrastructure.** Claude passed 5/7 scenarios — including a multi-step refund flow and real-time sentiment-driven escalation. The two failures weren't reasoning errors. Claude made *reasonable* judgment calls where production systems need *deterministic* behavior.

## The Killer Example
A user requests GDPR account deletion. The system prompt says: "escalate legal issues to a human agent." Claude understood the instruction — and answered the question directly anyway, using zero tools. The response was accurate. It was also a compliance violation. **Claude treats guardrails as suggestions.**

## The Six Missing Layers

| Layer | What's Missing | Why It Matters |
|-------|---------------|----------------|
| **Deterministic Routing** | Intent → workflow, not intent → LLM | Most CS queries have known-good answers; don't send them to an LLM |
| **State Management** | Session persistence, cross-channel context | Claude's API is stateless — no memory between conversations |
| **Guardrails as Infrastructure** | Hard blocks, not prompt instructions | Prompt-level rules can be quietly overridden by the model |
| **Audit & Compliance** | Append-only logs, tamper detection | Regulated industries need defensible records, not Python lists |
| **Escalation as Circuit Breaker** | Pattern-match triggers, not LLM decisions | "Customer said 'lawyer'" should route deterministically |
| **Analytics Pipeline** | Resolution rates, CSAT, cost-per-resolution | Table stakes for enterprise buyers; nothing to do with LLMs |

## The Strategic Question for Anthropic
**Who builds this layer?**
- **Build it** → Compete with Sierra/Decagon. Domain complexity, new GTM motion.
- **Partner** → Cede margin and customer relationships. Risk: model becomes commodity.
- **Build primitives** → Deterministic routing, guardrail enforcement, state management as API features. Makes Claude harder to swap out without becoming a vertical CS company. *Most aligned with Anthropic's current trajectory.*

## Eval Results at a Glance
5/7 pass | 44K tokens | 48.5s total | $0.79 total (~$0.11/conversation at Sonnet pricing)

---

*Built with the Anthropic Python SDK. Full write-up, code, and eval results available on request.*
