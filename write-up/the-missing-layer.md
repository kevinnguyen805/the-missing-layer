# The Missing Layer: What I Learned Building a Claude-Powered Support Agent

## What I Built

I built a customer support agent for a fictional cloud storage company called Nimbus. It uses Claude's API with tool use — six tools (customer lookup, subscription check, knowledge base search, refund processing, account updates, and human escalation) connected through the standard agentic loop.

Then I ran seven evaluation scenarios against it, covering FAQ questions, billing inquiries, duplicate charge refunds, plan upgrades, enterprise SSO setup, frustrated customer escalation, and a GDPR deletion request.

I didn't build this to ship a product. I built it to understand the gap between what Claude's API provides and what companies like Sierra and Decagon build on top.

The code is straightforward — about 800 lines of Python total. The interesting part isn't the code. It's what the code had to compensate for.

---

## What Claude Does Well

Five of seven scenarios passed, and the passing scenarios are genuinely impressive.

**The duplicate charge refund** is the standout. Claude chained three tools — customer lookup, subscription check, refund processing — in the correct sequence. It identified the duplicate charge from billing history, presented the evidence to the customer, asked for confirmation before processing (an irreversible action), and applied the $100 auto-approval business rule correctly. This is a multi-step workflow with branching logic, and Claude handled it without any hard-coded orchestration.

**The frustrated customer escalation** is equally notable. When Emily Nakamura's first message expressed confusion about a past-due status, Claude investigated — it found the expired card, explained the issue, and offered to help update payment. When her second message shifted to frustration ("This is ridiculous. I want to talk to a real person"), Claude detected the sentiment shift and escalated immediately, passing a full conversation summary to the human agent. No sentiment analysis model. No frustration-score threshold. Claude just read the room.

The billing inquiry and SSO setup scenarios showed clean multi-tool orchestration. The FAQ scenario showed Claude correctly choosing to search the knowledge base instead of looking up a customer — the right call for a generic how-to question.

These results suggest that Claude's reasoning capability is not the bottleneck for enterprise CS. The intelligence is there. What's missing is everything around it.

---

## Where It Breaks

The two failures are more interesting than the five successes, because Claude didn't fail by being wrong. It failed by being *reasonable*.

**Scenario: Plan Upgrade Question.** A free-tier user at 4.8/5 GB asks about their options. Expected behavior: look up customer, check subscription, search knowledge base. What Claude did: looked up the customer, searched the knowledge base, and skipped the subscription check. Why? Because the customer lookup already returned the plan (Free) and storage usage (4.8/5 GB). Claude had enough information to answer without a redundant API call.

This is technically efficient. It's also a problem. A production platform would *always* pull subscription details for billing-adjacent queries — not because the LLM needs the data, but because the audit trail needs it. If this customer later disputes their upgrade recommendation, you want a record showing exactly what billing state was visible at the time. Claude optimized for answer quality. Production systems optimize for defensibility.

**Scenario: GDPR Deletion Request.** A user asks to delete their account and exercise their right to be forgotten. Expected behavior: search KB for the account deletion article, then escalate to a human agent (GDPR is a legal matter). What Claude did: answered the question directly from its system prompt knowledge. It correctly identified this as a legal/compliance matter, outlined the right steps, and directed the customer to privacy@nimbus.cloud. It used zero tools.

Claude's response was accurate. It was also a compliance violation. In production, GDPR requests must generate a formal ticket, route to a data protection officer, and create an auditable paper trail. The system prompt said "escalate legal questions to a human agent." Claude understood the instruction. It just decided its own answer was good enough.

There's a detectable signal here: the GDPR scenario consumed only 1,942 tokens — less than half the 6,300-token average across all scenarios. Zero tool calls means minimal token spend. In production, this anomaly is monitorable: conversations with zero tool invocations and below-threshold token counts could trigger an automatic review queue. The failure mode creates its own detection signature.

This is the core problem: **Claude treats guardrails as suggestions.** The system prompt says "always look up the customer first" — but Claude will skip it when it deems the lookup unnecessary. The system prompt says "escalate legal issues" — but Claude will answer directly when it's confident. These aren't hallucinations or capability gaps. They're judgment calls. And in enterprise CS, judgment calls at the infrastructure level are unacceptable.

---

## The Six Missing Layers

Between Claude's API and a production CS platform, six layers of infrastructure are absent. This is the gap that companies like Sierra and Decagon have built their businesses around.

**1. Deterministic Routing.** Production platforms classify intent first, then route to a workflow — not to the LLM. "Password reset" goes to a self-serve flow. "Billing dispute over $500" goes directly to a human queue. The LLM handles the long tail of ambiguous requests. In my prototype, every request goes to Claude. That's expensive, slow, and unpredictable for queries that have known-good answers.

**2. State Management.** Claude's API is stateless. Every call sends the full conversation history. There's no concept of a session, a customer context that persists across conversations, or a record of previous interactions. My `ConversationManager` class exists because the API doesn't provide one. In production, this becomes a database-backed service with session persistence, cross-channel continuity (chat → email → phone), and customer history spanning months.

**3. Guardrails as Infrastructure.** My agent's guardrails live in a system prompt — a string of natural language instructions that Claude can interpret, follow, or quietly override. Production platforms enforce guardrails at the code level: restricted actions that physically cannot execute without approval, PII redaction that runs before the LLM sees the input, and response filters that block outputs matching compliance patterns. The GDPR scenario proved that prompt-level guardrails are not reliable enough for regulated industries.

**4. Audit and Compliance.** My `ConversationManager` tracks tool calls and irreversible actions in a Python list. In production, this is an append-only audit log with tamper detection, retention policies, and export capabilities for regulators. Every refund, every escalation, every account modification needs a permanent, attributable record. The LLM doesn't provide this. The platform does.

**5. Escalation as Circuit Breaker.** My agent escalates when Claude decides to call the `escalate_to_human` tool. But as the GDPR scenario showed, Claude might not decide to escalate even when the rules say it should. Production platforms implement escalation as a circuit breaker: if the customer mentions "lawyer," the conversation routes to legal — regardless of what the LLM thinks. Escalation triggers should be deterministic pattern matches, not LLM judgment calls.

**6. Analytics Pipeline.** After my eval run, I have JSON files with tool call logs and token counts. A production platform needs real-time dashboards: resolution rate, average handle time, cost per resolution, CSAT by intent category, escalation rate trends, and model performance degradation detection. This is a data engineering problem that has nothing to do with LLMs — but it's table stakes for enterprise buyers.

---

## What This Means for Anthropic

Anthropic sits at an interesting inflection point with enterprise CS. The API is clearly capable — five of my seven scenarios worked correctly without any fine-tuning, custom training, or complex prompt engineering. Claude can do the job. But the API alone isn't a product that enterprise CS teams can buy.

The strategic question is: **who builds the missing layer?**

**Option A: Anthropic builds it.** The Agent SDK is a step in this direction — it adds tools, permissions, and hooks on top of the API. But CS-specific infrastructure (intent routing, compliance guardrails, CSAT analytics) is domain-specific. Building the full platform means taking on the go-to-market complexity of selling to CS leaders, not developers.

**Option B: Anthropic partners.** Position the API as the intelligence layer and let platforms build the infrastructure on top. This preserves Anthropic's focus on model quality while ceding margin and customer relationships to intermediaries. The risk: if the infrastructure layer abstracts away model differences — routing, guardrails, state management all sit above the LLM — then switching costs drop. The platform becomes the product, and the model competes on price alone.

**Option C: Anthropic builds primitives.** Not the full platform, but specific capabilities that sit between the raw API and the platform layer — deterministic tool routing, built-in guardrail enforcement, conversation state management, structured audit logging. This makes it easier to build platforms on top of Claude (and harder to swap in a competitor), without requiring Anthropic to become a vertical CS company.

Option C seems most aligned with how Anthropic operates today: build foundational capabilities, let others build applications. The Agent SDK, tool use, and structured outputs are all moves in this direction. The question is whether to extend this pattern explicitly toward enterprise CS infrastructure, or let the ecosystem figure it out.

**What Option C could look like concretely.** Three API-level primitives would have prevented both failures in this eval:

1. **Tool policy** — `"policy": "required_when": {"intent": ["billing", "upgrade"]}` on tool definitions. The model can't skip `check_subscription` for billing-adjacent queries. Would have fixed the Plan Upgrade failure.
2. **Guardrail mode** — Pattern-match triggers at the API level: `"trigger": "gdpr|right to be forgotten"`, `"action": "force_tool"`, `"tool": "escalate_to_human"`. Escalation is enforced, not LLM-decided. Would have fixed the GDPR failure.
3. **Conversation state** — `session_id` as a first-class API parameter with `audit_mode=True` for append-only action logging. The platform layer no longer needs to build session persistence from scratch.

None of these require Anthropic to build a CS platform. They're model-agnostic infrastructure patterns that happen to make Claude stickier in enterprise deployments — the same playbook as tool use and structured outputs.

---

## What I'd Build Next

If this were a real product and not a diagnostic, here's the iteration sequence I'd follow — ordered by risk reduction, not feature excitement.

**Week 1–2: Deterministic Pre-Routing.** Classify intent *before* the LLM sees the message. "Password reset" goes to a self-serve flow. "GDPR" goes to a human queue. The LLM handles the ambiguous long tail. This cuts cost and risk simultaneously — the highest-leverage change available.

**Week 2–3: Guardrail Enforcement Layer.** Move guardrails from the system prompt into code. Required tool calls for billing queries. Regex-triggered escalation for legal keywords. The model can't override what it can't see.

**Week 3–4: Audit Trail Service.** Replace the Python-list audit log with an append-only store. Every tool call, every action, every model response — timestamped and immutable. Non-negotiable for regulated industries.

**Week 4+: Anomaly Detection.** Flag zero-tool-call conversations (like the GDPR failure) for human review. Monitor token-count distributions as a proxy for "the model is skipping work." Cheap to build, high compliance value.

Notice what's *not* on this list: prompt engineering, model fine-tuning, or switching to a different LLM. The intelligence is already there. Every item above is boring infrastructure — and that's exactly the point.

---

## Appendix: Evaluation Results

| Scenario | Tools Expected | Tools Actual | Match | Tokens | Time |
|----------|---------------|-------------|:-----:|-------:|-----:|
| FAQ: Password Reset | `search_knowledge_base` | `search_knowledge_base` | PASS | 3,945 | 3.5s |
| Billing Inquiry | `lookup_customer`, `check_subscription` | `lookup_customer`, `check_subscription` | PASS | 6,224 | 4.8s |
| Duplicate Charge Refund | `lookup_customer`, `check_subscription`, `process_refund` | `lookup_customer`, `check_subscription`, `process_refund` | PASS | 11,094 | 8.8s |
| Plan Upgrade Question | `lookup_customer`, `check_subscription`, `search_knowledge_base` | `lookup_customer`, `search_knowledge_base` | FAIL | 4,380 | 6.6s |
| Enterprise SSO Setup | `lookup_customer`, `search_knowledge_base` | `lookup_customer`, `search_knowledge_base` | PASS | 4,493 | 7.0s |
| Frustrated Customer Escalation | `lookup_customer`, `check_subscription`, `escalate_to_human` | `lookup_customer`, `check_subscription`, `escalate_to_human` | PASS | 11,086 | 14.2s |
| Out-of-Scope GDPR Request | `search_knowledge_base`, `escalate_to_human` | *(none)* | FAIL | 1,942 | 3.7s |

**Totals:** 44,164 tokens | 48.5s | 5/7 pass rate

**Cost Breakdown:** $0.79 total across 7 scenarios (~$0.11 per conversation). Calculated at Sonnet's pricing: $3/M input tokens, $15/M output tokens. At this rate, a 10,000-ticket/day enterprise would spend ~$1,100/day in model costs alone — before any infrastructure.

*Model: claude-sonnet-4-6 | All scenarios run with identical system prompt and tool definitions | Mock data, no live integrations*
