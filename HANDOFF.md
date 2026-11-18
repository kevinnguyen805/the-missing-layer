As of 2026-11-17 · default branch main @ a7aec98 (2026-03-02)

# Hand-off: the-missing-layer

## What this is
A finished portfolio piece aimed at Anthropic's hiring team. It is a Claude-powered customer-support agent for "Nimbus", a fictional cloud storage SaaS, with 6 tools, 7 eval scenarios and a strategic write-up on what sits between Claude's API and a production enterprise CS platform. Stack: Python, Anthropic SDK (`claude-sonnet-4-6`), Rich, Streamlit; plus a static `index.html` article deployed at https://the-missing-layer.vercel.app (returned 200 on 2026-11-17). The repo is public.

## Run, test, deploy
| Task | Command (README) |
|---|---|
| Setup | `python -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt && cp .env.example .env` |
| Run evals | `python evaluation/run_eval.py` (writes JSON to `evaluation/results/`) |
| Chat UI | `streamlit run web/app.py` (local only, not deployed) |
| Deploy article | Vercel, static `index.html`. No `vercel.json`; `.vercel` is gitignored, so deploys likely ran from the Vercel CLI. Git auto-deploy: Unknown |
| Tests or CI | None. The eval harness is the only check |

- Env vars: `ANTHROPIC_API_KEY`.
- Dependencies: anthropic, python-dotenv, streamlit, rich (unpinned).

## Where it was left off
2 commits, both on 2026-03-02. The project is complete as a portfolio artifact. The last commit polished it: OG meta tags, README rewrite, intent and confidence fields wired into `ConversationManager` (heuristic), `MAX_TOOL_ROUNDS = 10` guard in the agent loop, a fix for double-counting multi-word keywords in KB search, mobile CSS, softer Sierra/Decagon framing, longer Option B explanation.

Committed eval results: 5 of 7 pass. Failures are `plan_upgrade_question` (Claude skipped `check_subscription`) and `out_of_scope_request` (GDPR deletion answered directly with zero tools, skipping mandatory escalation). These results were captured before a7aec98 changed the agent code; they were not re-run after (no results change in that commit).

Nothing is broken or half-done in the repo. No TODO or FIXME comments.

## History and decisions
| Date | Decision or milestone | Why | Source |
|---|---|---|---|
| 2026-03-02 | Polish pass: OG meta, README, `MAX_TOOL_ROUNDS = 10`, KB search fix, softened competitor framing | Ship-quality for public sharing; prevent runaway tool loops | a7aec98 |
| 2026-03-02 | Do not tune prompts to fix the 2 failing evals | The failures are the evidence for the thesis; 7/7 would weaken it | write-up/retrospective.md decision 4 |
| 2026-03-02 | `claude-sonnet-4-6`, not Opus | Cheaper, fast enough for CS, shows cost/quality judgment; Opus might have passed and weakened the thesis | retrospective decision 1, README "Model" |
| 2026-03-02 | Mock data in memory, no real APIs | Deterministic and reproducible evals; the point is architecture | retrospective decision 2 |
| 2026-03-02 | `ConversationManager` as an in-process class, not a service | Keep the prototype simple; statelessness is itself one of the gaps | retrospective decision 3 |
| 2026-03-02 | Write-up in "builder's analysis" tone, not a strategy memo | Technical audience at Anthropic sees through generic frameworks | retrospective decision 5 |
| 2026-03-02 | Recommendation: Option C, Anthropic builds primitives (deterministic routing, guardrail enforcement, state, audit logging) over A (build the platform) or B (partner) | Fits how Anthropic operates; keeps platforms on Claude without going vertical | write-up/the-missing-layer.md lines 71 to 79 |
| 2026-03-02 | Initial commit: agent, 6 tools, 7 scenarios, Streamlit UI, write-up, `index.html` | | 6a0b669 |

## In-flight work
None. Only `main` exists on the remote. No PRs (open or closed).

## Planned next steps
No plan, spec or TODO in the repo lists further work. The retrospective's milestone table says an "HTML article page" was deferred at first; it now exists as `index.html` and is live, so that is done. Any further work (re-running evals on current models, deploying the Streamlit UI) would be new scope. Ask Kevin before starting.

## Gotchas
- The repo is public. Secret scanning with push protection and Dependabot alerts and auto-fix PRs were enabled on 2026-11-17 (confirmed via the GitHub API). Never commit `.env`. A security review of all Kevin's repos on 2026-11-17 found no malware or compromise.
- Do not "fix" the 2 failing scenarios. That would undo the project's central argument.
- README calls the 7th scenario "GDPR Deletion Request"; the code and result file call it `out_of_scope_request`. Same scenario.
- Committed results and the README cost figure ($0.79 total, about $0.11 per conversation, 44K tokens) come from the original run. Re-running will change numbers and may change pass/fail.
- portfolio-project-generator reuses this repo's `SupportAgent` pattern and cites it as its reference example, at the old-laptop path `~/the-missing-layer/`.

## Sources
- Files on main: README.md, .env.example (names only), requirements.txt, .gitignore, write-up/retrospective.md, write-up/the-missing-layer.md (Options section), agent/support_agent.py (model, `MAX_TOOL_ROUNDS`), evaluation/results/all_results.json.
- Commits: 6a0b669, a7aec98.
- `gh pr list --state all`: none. `gh api repos/kevinnguyen805/the-missing-layer` (security_and_analysis). `curl` of https://the-missing-layer.vercel.app (200).
