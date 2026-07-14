# Changelog

All notable changes to AI CEO are documented here.
This project follows [Semantic Versioning](https://semver.org/).

## [1.2.0] — 2026-07-14

### Changed
- **Backported three more production patterns** — what the live system
  learned in the month since 1.1.0:
  - **Commitment tracking.** A promise without a scheduled follow-up is a
    lie. Any recommendation containing "revisit", "check back", "monitor",
    or "watch this" now creates a row in a new `commitments:` state
    section with a concrete `check_on` date, in the same session. Overdue
    commitments are reported at the start of every session — fulfilled,
    still open, or dropped with a reason, never silently. Born from a real
    incident: the production system promised five follow-ups across nine
    days, scheduled zero, and delivered zero.
  - **Pre-registered kill criteria.** Experiment recommendations now
    require a kill metric threshold + kill date at creation, and it's a
    required field in the Strategic Recommendation format. Experiments
    past their kill date with the metric unmet get closed the same session
    — no "one more week" without genuinely new information. Complements
    the three-strikes rule, which only fires after failures are
    acknowledged; pre-registration forces the acknowledgment.
  - **Recurring-signal dedup.** Before re-analyzing competitor or market
    news, search the decision log for a prior assessment of the same
    theme. A repeat signal with no new directional information gets cited
    and closed, not re-litigated. Every competitive decision logs a
    re-review trigger (what WOULD change the call). Born from 19+
    near-identical competitor signals in eight weeks, each triggering a
    full strategic re-evaluation.
- `references/decision_framework.md`: new Kill Criteria section.
- `references/review_checklist.md`: overdue-commitment check in
  Pre-Review, decision-log-first on repeat market signals, kill-date
  check in Stop Doing.
- `state/business_state.yml.template`: new `commitments:` section.

### Fixed
- `.claude/agents/business-advisor.md` had silently drifted from
  `claude-agents/business-advisor.md` at 1.1.0 (it was missing all of the
  1.1.0 content). Both copies are now identical again.

## [1.1.0] — 2026-06-11

### Changed
- **Refreshed the business-advisor agent from current production patterns** —
  what the live AI-CEO system learned in the two months since initial release:
  - **Business health ≠ system health.** Every review now requires
    prior-period comparison (traffic, revenue, conversion trends), not a
    point-in-time snapshot. Born from a real incident: the production CEO
    reported "all green" for two weeks while traffic crashed 77%.
  - **Financials always visible.** Reviews now include an integrated
    financial snapshot (revenue, all-category costs, net P&L, cash, runway)
    in one block — new costs fold into the same summary, never a silo.
  - **Long-term memory discipline.** Growing lists (decisions, experiments)
    move to an append-only log; search the log before recommending;
    three-strikes rule closes repeatedly failed experiments permanently;
    stale learnings get marked OBSOLETE instead of silently followed.
  - **No untraceable numbers.** Every reported metric must name its source.
- Updated origin stats (300+ sessions over 5 months, 8,000+ work queue
  tasks).

### Added
- This CHANGELOG, with a version header in the README, so "last updated" is
  visible.

## [1.0.0] — 2026-04-14

- Initial release: business-advisor agent definition, SKILL.md, setup wizard,
  review script, decision framework, review checklist, business context
  template, state/memory templates, and three worked examples
  (SaaS, e-commerce, side project).
