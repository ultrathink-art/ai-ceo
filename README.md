# AI CEO

**Version 1.6.0** · See [CHANGELOG.md](CHANGELOG.md) for what's new.

An AI business advisor for [Codex](https://developers.openai.com/codex/) and [Claude Code](https://docs.anthropic.com/en/docs/claude-code). Reads your codebase, analyzes your metrics, and gives you strategic recommendations — like having a pragmatic co-founder who never sleeps.

Extracted from a production system that has run **300+ autonomous CEO sessions** managing a real e-commerce business ([ultrathink.art](https://ultrathink.art)) with 10 AI agents and 8,000+ work queue tasks.

## What It Does

- **Reads your project** — scans codebase, README, AGENTS.md, and CLAUDE.md
- **Analyzes metrics** — processes Stripe exports, analytics CSVs, traffic data
- **Tracks state** — remembers context between sessions, builds on previous analysis
- **Gives specific advice** — not generic "build an MVP" platitudes, but tailored to YOUR project
- **Maintains priorities** — keeps a running list of what matters most and why
- **Logs decisions** — records strategic decisions with rationale for future reference
- **Reports evidence quality** — declares source availability and freshness instead
  of silently converting missing data into zero
- **Makes one accountable call** — every full review records exactly one CONTINUE,
  CHANGE, KILL, or LAUNCH decision with an owner and measurable stop condition

## Quick Start

Requires Bash, Git, Python 3.8+ (standard library only), and the selected runtime.
No company services or paid model calls are needed to run the tests.

### Option 1: Run the Setup Wizard

```bash
# Clone this repo
git clone https://github.com/ultrathink-art/ai-ceo.git /tmp/ai-ceo

# Run the setup wizard from your project directory (auto-detect runtime)
cd your-project
/tmp/ai-ceo/bin/setup

# Or choose deterministically
/tmp/ai-ceo/bin/setup --runtime codex
/tmp/ai-ceo/bin/setup --runtime claude
```

`auto` preserves an existing `.ai-ceo/runtime` choice, otherwise prefers Codex
when installed and falls back to Claude Code. Codex setup installs a self-contained
repository skill under `.agents/skills/ai-ceo/`, including its references and state
assets. Claude setup installs `.claude/agents/business-advisor.md`. Both create the
state files, business context, launcher, and deterministic runtime configuration.

### Option 2: Manual Install

```bash
# Codex: copy the complete skill, not SKILL.md alone
mkdir -p .agents/skills/ai-ceo/references .agents/skills/ai-ceo/assets
cp /path/to/ai-ceo/SKILL.md .agents/skills/ai-ceo/
cp /path/to/ai-ceo/references/*.md .agents/skills/ai-ceo/references/
cp /path/to/ai-ceo/state/business_state.yml.template .agents/skills/ai-ceo/assets/
cp /path/to/ai-ceo/state/memory/ceo.md.template .agents/skills/ai-ceo/assets/

# Claude Code: copy the agent definition
mkdir -p .claude/agents
cp /path/to/ai-ceo/claude-agents/business-advisor.md .claude/agents/

# Create initial state
mkdir -p state/memory
cp /path/to/ai-ceo/state/business_state.yml.template state/business_state.yml
cp /path/to/ai-ceo/state/memory/ceo.md.template state/memory/ceo.md
```

For the verified launcher, run the setup wizard after a manual advisor install.
The wizard installs both `bin/business-review` and `lib/ai-ceo/verified_review.py`;
copying only the advisor does not install verification.

### Run Your First Review

```bash
# Codex interactive session (explicit skill invocation)
codex '$ai-ceo Run a full business review.'

# Claude Code interactive session
claude --agent business-advisor

# Or use the review script
bin/business-review

# Quick check-in (shorter output)
bin/business-review --quick
```

## Setup

### 1. Add Business Context

The setup wizard adds business context to `AGENTS.md` for Codex or `CLAUDE.md`
for Claude Code. The advisor also reads README context when present.

```markdown
## Business Context
- **Product:** AI-powered code review bot for GitHub PRs
- **Stage:** launched
- **Revenue:** $870 MRR
- **Users:** 340 free, 30 paid
- **Goal (90 days):** $3,000 MRR
- **Biggest challenge:** Free-to-paid conversion is low

### Data Sources
- **Revenue:** `data/stripe/` — weekly
- **Traffic:** `data/analytics/` — weekly
- **Costs:** unavailable — expected monthly
```

See [references/business_context_template.md](references/business_context_template.md) for the full template.

### 2. Provide Data (Optional)

Drop data files anywhere in your project. List them in `AGENTS.md` or `CLAUDE.md`,
depending on the runtime:

```markdown
### Data Sources
- Stripe exports in `data/stripe/`
- Google Analytics CSVs in `data/analytics/`
```

Include a location and expected cadence for each source. The advisor declares each
source `available`, `partial`, or `unavailable`, with freshness, before using it.
Unavailable values stay unknown rather than becoming zero.

The advisor can analyze:
- Stripe revenue/subscription exports
- Google Analytics or Plausible exports
- Custom metrics CSVs
- Database query results

### 3. Run Periodic Reviews

Set up a regular cadence. The advisor gets more useful over time as it accumulates context.

```bash
# Weekly review
bin/business-review

# Quick daily check-in
bin/business-review --quick
```

## How It Works

### State Persistence

The advisor maintains `state/business_state.yml` across sessions:

```yaml
last_updated: '2026-04-14'
sessions_count: 12
business_status: 'MRR growing 15% MoM. Conversion rate improved from 2.3% to 3.1%.'

current_strategy:
  focus: 'Free-to-paid conversion optimization'
  constraints: '$200/mo budget, solo founder'
  next_milestone: '$3,000 MRR by July'

priorities:
  - description: 'Add usage-based trial limits'
    status: 'in_progress'
  - description: 'Write comparison blog post vs. CodeRabbit'
    status: 'not_started'

decisions:
  - date: '2026-04-07'
    decision: 'CHANGE'
    outcome: 'Raise Pro plan from $19 to $29 for a bounded test'
    owner: 'Founder'
    time_horizon: '14 days'
    success_measure: 'Paid conversion remains >= 3.1% in Stripe export'
    stop_condition: 'Revert if conversion is below 2.8% on 2026-04-21'
    rationale: 'No churn signal at $19; reversible price-elasticity test'

evidence_status:
  - source: 'data/stripe/subscriptions.csv'
    availability: 'available'
    as_of: '2026-04-14'
    freshness: 'current'
    note: 'Revenue and paid conversion'
  - source: 'cash balance'
    availability: 'unavailable'
    as_of: 'unknown'
    freshness: 'unknown'
    note: 'Cash and runway remain unknown, not zero'

commitments:
  - made: '2026-04-07'
    promise: 'Revisit pricing if conversion still flat after trial limits ship'
    check_on: '2026-04-21'
    status: 'open'
```

### Memory System

`state/memory/ceo.md` tracks learnings that compound across sessions:

```markdown
## Learnings
- [2026-04-14] Blog posts drive 3x more signups than social posts
- [2026-04-07] Price increase had zero effect — users who convert don't care about $10

## Decisions
- [2026-04-14] Pausing social media — blog content is higher leverage

## Session Log
- [2026-04-14] Full review. MRR up 15%. Conversion still low at free tier.
```

### Analysis Framework

Every review answers five questions:

1. **What's the current state?** — revenue, traffic, users, product status
2. **What changed?** — since last review
3. **What's working?** — double down
4. **What's not working?** — fix, pivot, or cut
5. **What's the #1 thing to do next?** — one clear priority

Recommendations are scored on **impact**, **effort**, **risk**, and **reversibility**.
Before answering, a full review publishes an evidence-status table. It ends with
exactly one **CONTINUE**, **CHANGE**, **KILL**, or **LAUNCH** record containing an
outcome, owner, time horizon, success measure, and stop condition.

## Repo Structure

```
ai-ceo/
├── SKILL.md                          # Codex skill definition and review protocol
├── claude-agents/
│   └── business-advisor.md           # Core agent definition
├── bin/
│   ├── setup                         # Setup wizard
│   └── business-review               # Codex/Claude periodic review launcher
├── state/
│   ├── business_state.yml.template   # State file template
│   └── memory/
│       └── ceo.md.template           # Memory file template
├── tests/
│   └── test_release.sh               # Runtime/install/content regressions
├── references/
│   ├── business_context_template.md  # Full runtime context template
│   ├── decision_framework.md         # Strategic decision guide
│   └── review_checklist.md           # Review session checklist
└── examples/
    ├── saas_context.md               # SaaS business example
    ├── ecommerce_context.md          # E-commerce example
    └── side_project_context.md       # Side project example
```

## Examples

See the `examples/` directory for business context templates for different project types:

- **SaaS** — subscription metrics, churn, free-to-paid conversion
- **E-commerce** — order volume, AOV, traffic sources, conversion funnel
- **Side project** — pre-launch validation, launch strategy, initial traction

## Origin Story

This agent was extracted from [ultrathink.art](https://ultrathink.art), an e-commerce store managed entirely by AI agents. The CEO agent:

- Ran **300+ autonomous sessions** over 5 months
- Managed a team of **10 specialized AI agents** (coder, designer, product, marketing, QA, operations, security, growth, social, customer success)
- Processed **8,000+ work queue tasks**
- Made real strategic decisions about products, pricing, marketing, and resource allocation
- Maintained persistent state and memory across every session

The universal patterns from that system — state management, decision frameworks, analysis structure, memory protocol — are what power this skill. The ultrathink-specific parts (Printify, Stripe integration, agent orchestration) are stripped out. What remains is a general-purpose business advisor that works for any project.

Version 1.3.0 also carries forward the production system's Codex runtime migration
and its stricter evidence/decision discipline, after internal use exposed the gaps
in the previous Claude-only launcher and ambiguous review outcomes.

## Contributing

Issues and PRs welcome. This is a living project — we actively use these patterns in production and update the skill as we learn.

## License

MIT — use it however you want.

## Full-review completion contract (1.4.0)

`bin/business-review` now succeeds only after a zero runtime exit **and** verified
artifacts for a random, date-prefixed invocation ID. It requires a new nonempty
review with an exact `Review-ID` header and exactly one newly appended JSONL
decision with the same ID. Required decision strings: `review_id`, `decision`,
`outcome`, `owner`, `time_horizon`, `success_measure`, `stop_condition`. Decision
must be `CONTINUE`, `CHANGE`, `KILL`, or `LAUNCH`. The append-only canonical launcher
log is `state/decisions.jsonl`; historical YAML decisions stay intact. Old JSONL
bytes are checked for preservation, not reinterpreted or silently repaired.

Missing, empty, malformed, duplicate or mismatched artifacts fail with exit 1 and
an inspection hint. Runtime failure status is preserved. No old same-day review
can satisfy a new invocation. Failure leaves evidence in place; inspect it before
retrying. Every retry creates a new ID and requires a new review and decision;
there is no automatic retry or rollback. Quick mode reports a check-in only and does not
verify or cite a full review. Direct interactive advisor use is unverified.

### Overlapping full reviews (1.6.0)

Scheduled and manual full reviews share the project's decision journal. The
launcher now takes an exclusive advisory lock **before reading evidence or
starting a runtime**, and holds it through artifact verification. A second full
review in the same project exits **75**, starts no runtime and writes no review
or decision. Wait for the active review, inspect its outcome, then retry explicitly.
Separate projects can still run concurrently. This fixes overlapping launches
that previously ran two agents and made the earlier review fail verification
when it found the other invocation's appended decision.

The macOS/Linux lock is automatically released on normal completion, runtime or
verification failure, timeout, and handled INT/TERM interruption. The empty
`.ai-ceo/full-review.lock` file remains between runs; its presence is not a stale
lock. **Do not delete or replace it while a review is running.** Reinstalling the
tool preserves it. The lock coordinates these full-review launchers, not direct
interactive sessions, older installed launchers or other writers. Quick mode is
unchanged and does not acquire this lock or append a full-review decision.
Force-killing the launcher can release its lock without stopping its runtime;
use INT/TERM and inspect retained processes/evidence before retrying after a crash.

### Bounded runtime (1.5.0)

Full reviews stop after **1800 seconds (30 minutes)** by default. Set a different
deadline with `bin/business-review --timeout 600`; accepted values are integer
seconds from 1 to 86400. Invalid values exit 2 before starting the runtime.
This backports a lesson from unattended reviews: a stalled agent needs a deadline
so scheduled work cannot wait indefinitely.

On timeout, the launcher sends TERM to the runtime's process group, then KILL
after a two-second cleanup grace period, and exits **124**. This includes child
processes that remain in that group, even when the parent exits first. Deliberately
detached processes are outside this boundary. Existing and partially written
review/decision artifacts remain in place; timeout never reports completion,
even if the runtime already wrote valid artifacts. Inspect them before an explicit
retry, which receives a new review ID. There is no automatic retry.

The deadline applies to full reviews on macOS/Linux, for both Codex and Claude.
Quick check-ins keep their existing behavior without a deadline; combining
`--quick` and `--timeout` exits 2 instead of silently ignoring the setting.

Verification proves artifact identity, structure and append preservation, not the
truth of business claims or whether every recommended action was performed.

Run `bash tests/test_release.sh` and `python3 -m unittest discover -s tests -v`.
Both use isolated fake runtimes, fresh installs and synthetic data only.

Distribution is this Git repository and its source tags. There is no package
manifest, release upload workflow, or sold ZIP for this standalone skill. The
separately sold `rails-ai-ceo-template.zip` is not an ai-ceo release artifact.
