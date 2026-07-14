# AI CEO

**Version 1.2.0** · See [CHANGELOG.md](CHANGELOG.md) for what's new.

An AI business advisor for [Claude Code](https://docs.anthropic.com/en/docs/claude-code). Reads your codebase, analyzes your metrics, and gives you strategic recommendations — like having a pragmatic co-founder who never sleeps.

Extracted from a production system that has run **300+ autonomous CEO sessions** managing a real e-commerce business ([ultrathink.art](https://ultrathink.art)) with 10 AI agents and 8,000+ work queue tasks.

## What It Does

- **Reads your project** — scans codebase, README, CLAUDE.md for business context
- **Analyzes metrics** — processes Stripe exports, analytics CSVs, traffic data
- **Tracks state** — remembers context between sessions, builds on previous analysis
- **Gives specific advice** — not generic "build an MVP" platitudes, but tailored to YOUR project
- **Maintains priorities** — keeps a running list of what matters most and why
- **Logs decisions** — records strategic decisions with rationale for future reference

## Quick Start

### Option 1: Copy the Agent

```bash
# Clone this repo
git clone https://github.com/ultrathink-art/ai-ceo.git /tmp/ai-ceo

# Run the setup wizard from your project directory
cd your-project
/tmp/ai-ceo/bin/setup
```

This copies the agent definition and creates the state directory.

### Option 2: Manual Install

```bash
# Copy the agent definition
mkdir -p .claude/agents
cp /path/to/ai-ceo/claude-agents/business-advisor.md .claude/agents/

# Create state directory
mkdir -p state/memory
```

### Run Your First Review

```bash
# Interactive session
claude --agent business-advisor

# Or use the review script
bin/business-review

# Quick check-in (shorter output)
bin/business-review --quick
```

## Setup

### 1. Add Business Context to CLAUDE.md

The advisor reads your CLAUDE.md at every session. Add a business context section:

```markdown
## Business Context
- **Product:** AI-powered code review bot for GitHub PRs
- **Stage:** launched
- **Revenue:** $870 MRR
- **Users:** 340 free, 30 paid
- **Goal (90 days):** $3,000 MRR
- **Biggest challenge:** Free-to-paid conversion is low
```

See [references/business_context_template.md](references/business_context_template.md) for the full template.

### 2. Provide Data (Optional)

Drop data files anywhere in your project. Tell the advisor where to find them in CLAUDE.md:

```markdown
### Data Sources
- Stripe exports in `data/stripe/`
- Google Analytics CSVs in `data/analytics/`
```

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
    decision: 'Raised Pro plan from $19 to $29'
    rationale: 'No churn signal at $19, testing price elasticity'
    outcome: 'No change in conversion rate — price was not the barrier'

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

## Repo Structure

```
ai-ceo/
├── SKILL.md                          # Skill metadata
├── claude-agents/
│   └── business-advisor.md           # Core agent definition
├── bin/
│   ├── setup                         # Setup wizard
│   └── business-review               # Run periodic reviews
├── state/
│   ├── business_state.yml.template   # State file template
│   └── memory/
│       └── ceo.md.template           # Memory file template
├── references/
│   ├── business_context_template.md  # Full CLAUDE.md template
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

## Contributing

Issues and PRs welcome. This is a living project — we actively use these patterns in production and update the skill as we learn.

## License

MIT — use it however you want.
