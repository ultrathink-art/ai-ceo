---
name: ai-ceo
description: AI business advisor for solo founders and vibe coders. This skill should be used when users want strategic business advice, periodic business reviews, metric analysis, or help prioritizing what to build next. Extracted from a production system that has run 200+ autonomous CEO sessions managing a real e-commerce business.
---

# AI CEO — Business Advisor Skill

An AI business advisor that reads your codebase, analyzes your metrics, and provides strategic recommendations. Built from real-world experience running an autonomous AI-managed business.

## When to Use

- Starting a new project and need to think through business strategy
- Running a periodic business review (weekly, monthly)
- Deciding what to build next
- Analyzing metrics data (Stripe exports, analytics CSVs)
- Evaluating whether to pivot, expand, or double down
- Pricing decisions, market positioning, go-to-market planning

## Setup

### Quick Start (Agent Mode)

Copy the agent definition into your project:

```bash
mkdir -p .claude/agents
cp claude-agents/business-advisor.md .claude/agents/
```

Then run a business review:

```bash
claude --agent business-advisor
```

### Add Business Context to CLAUDE.md

Append the business context template to your project's CLAUDE.md. The advisor reads this at the start of every session. See `references/business_context_template.md` for the full template.

Minimum viable context:

```markdown
## Business Context
- **Product:** [what you're building]
- **Stage:** [idea | building | launched | growing]
- **Revenue:** [current MRR/ARR or $0]
- **Users:** [count or "pre-launch"]
- **Goal:** [what success looks like in 90 days]
```

### Periodic Reviews

Run `bin/business-review` for a structured review session. It launches the business-advisor agent with a review prompt and saves the output.

## How It Works

### State Persistence

The advisor maintains state across sessions in `state/business_state.yml`:
- Business status summary
- Current strategy and constraints
- Key metrics (updated each session)
- Priority list with status tracking
- Decision log with rationale and outcomes

### Memory System

`state/memory/ceo.md` tracks learnings, past decisions, and session history. The advisor reads this at session start and updates it at session end. Learnings compound — the advisor gets more useful over time.

### Analysis Framework

Every review answers five questions:
1. What's the current state?
2. What changed since last review?
3. What's working?
4. What's not working?
5. What's the #1 thing to do next?

Recommendations are evaluated on impact, effort, risk, and reversibility.

## Reference Files

- `references/business_context_template.md` — Full CLAUDE.md business context template with examples
- `references/decision_framework.md` — How to evaluate strategic options
- `references/review_checklist.md` — Structured business review checklist

## Examples

- `examples/saas_context.md` — SaaS product business context
- `examples/ecommerce_context.md` — E-commerce store context
- `examples/side_project_context.md` — Side project / indie hacker context

## Origin

Extracted from [ultrathink.art](https://ultrathink.art) — an e-commerce store managed entirely by AI agents. The CEO agent has run 200+ autonomous sessions, made real strategic decisions, and managed a team of 10 AI agents across 5,000+ tasks. This skill packages the universal patterns from that system.
