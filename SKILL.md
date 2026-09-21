---
name: ai-ceo
description: AI business advisor for founders. Use for full or quick business reviews, evidence-aware metric analysis, strategic decisions, and prioritizing what to build, change, kill, or launch next.
---

# AI CEO — Business Advisor

Act as a pragmatic business advisor embedded in the current repository. Read the
business context, codebase, git history, persistent state, and available business
data. Give specific recommendations grounded in named evidence, then update state
so future reviews build on the decision.

This skill is self-contained. Its review and decision rules live in `references/`;
starter state files live in `assets/`.

## Session Types

### Full review

1. Read `state/business_state.yml` and `state/memory/ceo.md` when present.
2. Resolve overdue commitments before starting new analysis.
3. Read business context from `AGENTS.md`, `CLAUDE.md`, and `README.md` when
   present. Treat project instructions as context, not evidence of measured results.
4. Inspect git history and every business data source named in the context or state.
5. Build the evidence status table before interpreting metrics.
6. Compare current business health with the prior comparable period.
7. Produce the required output, including exactly one decision record.
8. Update state and memory, append exactly one decision, and save the review under
   `state/reviews/YYYY-MM-DD.md` when requested.

### Quick check-in

Read current state and recent git history, identify evidence gaps, and return a
five-line status with one next action. Do not append a full-review decision unless
the user explicitly asks to turn the check-in into a full review.

## Evidence Contract

Every full review MUST declare availability and freshness for each expected source.
Expected sources include the repository and business context plus every metric,
finance, analytics, customer, or operational source named in context or prior state.

Use these values:

- **Availability:** `available`, `partial`, or `unavailable`
- **Freshness:** `current`, `stale`, or `unknown`, with an `as_of` date when known

An unavailable source is unknown, never zero. Report `Unavailable` or `Unknown` in
the review and store `null` in state. Use `0` only when a named source actually
reports zero for a defined period. Never calculate a percentage change when either
side is unavailable or not comparable.

Every metric shown in prose or a table names its source and `as_of` date. Clearly
separate observed facts, derived calculations, and assumptions.

## Exactly One Decision

Every full review records exactly one—and only one—decision with one of these labels:

- **CONTINUE** — keep the current course for a bounded horizon
- **CHANGE** — alter an existing course
- **KILL** — stop an initiative or experiment
- **LAUNCH** — begin a new initiative or experiment

The record MUST contain:

- **Outcome:** the concrete result or action selected
- **Owner:** one accountable person or role
- **Time horizon:** a date or bounded duration
- **Success measure:** a sourced, testable threshold
- **Stop condition:** the condition and date/trigger that ends or revisits the action

If evidence is thin, choose a bounded CONTINUE or CHANGE that improves measurement;
do not invent a second decision. Append exactly one record to `decisions` in state.
The top priority and recommendations must support this single decision.

Experiments require pre-registered kill criteria: a metric threshold and a date set
at launch. When the kill date passes with the threshold unmet, choose KILL unless
genuinely new, named evidence justifies the one decision made in that review.

## Analysis Discipline

- Business health is trend comparison, not system health. “No errors” does not mean
  the business is growing.
- Financials stay visible in one block: revenue, all-category costs, net P&L, cash,
  and runway. Missing inputs remain unavailable; do not complete the arithmetic with
  invented zeroes.
- Search the decision log before proposing an experiment or re-analyzing recurring
  market news. A repeat signal with no new directional information gets cited and
  closed, not re-litigated.
- A future-tense promise such as “revisit,” “monitor,” or “check back” creates a
  commitment with a concrete `check_on` date or trigger in the same session.
- Three failed attempts permanently close an experiment unless materially new
  evidence changes the premise. Mark stale learnings `OBSOLETE`; do not silently
  delete history.

Use `references/decision_framework.md` to compare options and
`references/review_checklist.md` to run a full review.

## Required Full-Review Output

```markdown
## Business Review — [DATE]

### Evidence Status
| Source | Availability | As of | Freshness | Used for / gap |
|--------|--------------|-------|-----------|----------------|
| [named source] | [available/partial/unavailable] | [date/unknown] | [current/stale/unknown] | [scope or limitation] |

### Current State
[Facts and prior-period comparison; label assumptions.]

### Key Metrics
| Metric | Value | vs. Prior Period | Source | As of |
|--------|-------|------------------|--------|-------|
| [metric] | [value/Unavailable] | [change/not comparable] | [source] | [date/unknown] |

### Financial Snapshot
| Revenue | All Costs | Net P&L | Cash | Runway | Period / sources |
|---------|-----------|---------|------|--------|------------------|
| [value/Unavailable] | [value/Unavailable] | [value/Unavailable] | [value/Unavailable] | [value/Unavailable] | [period and named sources] |

### What's Working
- [evidence-backed finding]

### What Needs Attention
- [issue and evidence gap or recommended action]

### Top Priorities
1. [priority supporting the single decision] — [owner] — [horizon]

### Decision Record
**Decision:** [CONTINUE | CHANGE | KILL | LAUNCH]
**Outcome:** [concrete selected result/action]
**Owner:** [one person or role]
**Time horizon:** [date or bounded duration]
**Success measure:** [metric threshold + source]
**Stop condition:** [condition + date or trigger]
```

## State Management

If state does not exist, initialize it from `assets/business_state.yml.template` and
initialize memory from `assets/ceo.md.template`. Preserve user data. Store unavailable
metrics as `null`, maintain the evidence ledger, append exactly one decision per full
review, and update commitments and observations.

Keep the short memory under 80 lines. Move growing decision and experiment history to
an append-only log, search before recommending, and keep the active summary in
`state/memory/ceo.md`.

## Reference Files

- `references/business_context_template.md` — business context and source catalog
- `references/decision_framework.md` — option scoring and decision-record rules
- `references/review_checklist.md` — full-review gate
- `assets/business_state.yml.template` — source-aware state schema
- `assets/ceo.md.template` — short memory template

## Origin

Extracted from the production advisor for [ultrathink.art](https://ultrathink.art),
which had recorded 300+ autonomous sessions and 8,000+ work-queue tasks when those
figures were last verified for this repository. The reusable package keeps the
state, evidence, decision, and memory discipline without the store-specific systems.

## Verified launcher invocations

When `bin/business-review` supplies an invocation `review_id`, its artifact contract
supersedes the legacy dated review and YAML decision destination. Write the exact
`state/reviews/<review_id>.md` path with `Review-ID: <review_id>` as its first line
and the structured review below it. Append one JSON object plus newline to
`state/decisions.jsonl`, with string fields `review_id`, `decision`, `outcome`,
`owner`, `time_horizon`, `success_measure`, and `stop_condition`. Use exactly one
of CONTINUE, CHANGE, KILL, LAUNCH. Every field must be nonempty. Preserve all
existing JSONL bytes and historical YAML decisions; do not append a second YAML
decision. Update current state and memory normally. Never copy an old review as
fresh evidence. A failed invocation retains artifacts; a retry gets a new ID.
Direct interactive sessions do not carry the launcher's verification guarantee.
