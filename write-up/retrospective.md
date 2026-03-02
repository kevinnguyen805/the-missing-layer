# The Missing Layer — Project Retrospective

## Decisions & Trade-Offs

### 1. Model Choice: claude-sonnet-4-6 (not Opus)
- **Decision:** Use Sonnet for the support agent, not Opus
- **Reasoning:** This is a portfolio demo, not a production system. Sonnet is cheaper and fast enough for CS scenarios. Also demonstrates awareness that not every use case needs the most expensive model — a PM-relevant cost/quality trade-off.
- **Trade-off:** Slightly less reasoning depth. The two eval "failures" might have gone differently with Opus, but that would actually weaken the thesis (the failures *are* the point).

### 2. Mock Data Over Real API Integration
- **Decision:** All tools return mock data from in-memory dicts
- **Reasoning:** The prototype proves the *architecture* (tool-use loop, state tracking, escalation logic), not the data layer. Mock data is deterministic, which makes eval results reproducible.
- **Trade-off:** Can't demo real CRM integration. But that's fine — the write-up argues this layer is missing, not that we've built it.

### 3. ConversationManager as a Python Class (Not a Service)
- **Decision:** Single-process state tracker, not a database-backed service
- **Reasoning:** Keeps the prototype simple. The class *represents* what production platforms build, but implementing a full stateful service would over-engineer a portfolio piece.
- **Trade-off:** State doesn't persist across sessions. That's actually another "gap" to point out — Claude's API is stateless, and building statefulness is hard.

### 4. Eval "Failures" Are Features, Not Bugs
- **Decision:** Keep the two failing scenarios as-is, don't tune prompts to make them pass
- **Reasoning:** The failures are the strongest evidence for the thesis. If prompt engineering could solve everything, there'd be no missing layer. The GDPR scenario (Claude answered correctly but skipped mandatory escalation) is the killer example.
- **Trade-off:** A 5/7 pass rate looks worse than 7/7 at first glance. But for the Anthropic audience, the *analysis* of why they failed matters more than a perfect score.

### 5. Write-Up as Builder's Analysis (Not Strategic Memo)
- **Decision:** "I built this to understand the gap" tone, not consultant-speak
- **Reasoning:** Targeting Anthropic hiring team. They'll see through generic strategy frameworks. Grounding in real eval data with specific examples shows you can both build and think.
- **Trade-off:** Less polished than a formal memo. But authenticity > polish for this audience.

---

## Milestones

| Milestone | Notes |
|-----------|-------|
| Scaffolding complete | 7 files, clean structure. No over-engineering. |
| Mock data designed | 6 customers spanning Free/Pro/Enterprise. Key design: Jake Rivera's duplicate charge (cust_004) enables the refund flow test. Emily Nakamura's expired card (cust_005) enables the frustrated customer scenario. |
| Tools built | 6 tools with business rules baked into handlers (refund $100 limit, restricted fields). The dispatcher pattern maps cleanly to the SDK's tool-use loop. |
| ConversationManager designed | The thesis made tangible. Auto-extracts customer context from lookup results. Tracks irreversible actions separately from read-only tool calls. Rule-based escalation check runs independently of the LLM. |
| Agent loop working | Standard Anthropic tool-use pattern. Clean separation: API messages vs. conversation manager state. Token tracking for cost analysis. |
| First eval run: 5/7 pass | The two failures (plan_upgrade_question, out_of_scope_request) were immediately more interesting than the five passes. Plan upgrade: Claude skipped check_subscription because it had enough from lookup. Out of scope: Claude answered the GDPR question correctly without using any tools at all. |
| Write-up structure approved | Builder's analysis for Anthropic audience. 6 sections + appendix. ~1,800 words. Markdown only (HTML article page deferred). |
| Write-up complete | Full analysis (~1,900 words) + one-pager summary. Key rhetorical move: the two eval failures are reframed as *features* of the argument, not bugs in the prototype. The GDPR scenario became the "killer example" — Claude was accurate but non-compliant. |
| Decision: don't fix the failures | Resisted the urge to tune prompts for 7/7. A perfect score would undermine the thesis. The 5/7 result with analyzed failures is more honest and more persuasive for the Anthropic audience. |

---

## Learnings

### Technical
1. **Claude's tool-use loop is simple to implement but hard to control.** The loop itself is ~30 lines. Making it *reliably* call the right tools in the right order is a system prompt problem, not a code problem.
2. **The API is truly stateless.** Every call sends the full conversation history. There's no session concept. The ConversationManager exists because the API doesn't have one.
3. **Tool definitions are the real prompt engineering.** The descriptions in tool schemas matter as much as the system prompt. Claude decides which tool to use based on descriptions, not names.

### Product
4. **"Usually right" ≠ "production-ready."** Claude made reasonable decisions in both failures. That's exactly the problem. You can't ship "reasonable" for legal compliance or billing disputes. You need deterministic.
5. **The gap is infrastructure, not intelligence.** Claude is smart enough. What's missing is routing, state, guardrails, audit trails, and analytics. These are boring engineering problems, but they're what enterprises pay for.
6. **The 6 missing layers are also Anthropic's strategic question.** Should they build this themselves (like what they're doing with the Agent SDK)? Partner with Sierra/Decagon? Or keep the API pure? Each answer has different implications for the ecosystem.

### Writing
7. **The one-pager forces clarity.** Compressing 1,900 words to a single page revealed what actually mattered: the GDPR example, the six-layer table, and the three strategic options. Everything else is supporting evidence.
8. **"Builder's analysis" tone was the right call.** Grounding every claim in specific eval data ("Claude used zero tools") is more persuasive than abstract strategy frameworks for a technical audience like Anthropic.
9. **The retro log surfaced the meta-argument.** Writing down "we chose not to fix the failures" made explicit what could have been an unconscious choice. The retro itself is a product artifact — it shows how decisions compound.
