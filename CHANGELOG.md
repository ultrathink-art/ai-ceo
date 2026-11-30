# Changelog

All notable changes to AI CEO are documented here.
This project follows [Semantic Versioning](https://semver.org/).

## [1.6.0] — 2026-11-30

- Prevent overlapping scheduled/manual full reviews in one project from starting
  two runtimes and invalidating each other's journal verification. Acquire a
  project-scoped advisory lock before the evidence snapshot and retain it through
  verification; a contender exits 75 without starting a runtime or writing evidence.
- Release the lock after success, failure, timeout and handled interruption. Keep
  its inode between runs so retries do not need manual stale-lock deletion.
  Independent projects remain concurrent; quick check-ins keep their behavior.
- Add fresh-install concurrency, retry, lifecycle, independent-project and lock
  symlink regression coverage. Document cooperating-writer and force-kill limits.
- Reap an exited runtime before the final cleanup signal. This avoids macOS
  zombie-only process-group EPERM failures on childless timeouts/interruption,
  while still killing TERM-resistant descendants in the runtime group.

## [1.5.0] — 2026-10-26

- Bound full-review runtime execution to 30 minutes by default, with an explicit
  `--timeout SECONDS` override (1..86400) for both Codex and Claude. This brings
  the process-deadline discipline from unattended internal reviews into the tool.
- On deadline expiry, terminate the runtime process group, including children
  that ignore TERM, and exit 124 without reporting completion or retrying.
  Retain review and decision artifacts for inspection, even if already valid.
- Reject invalid deadlines and quick-mode deadline options before invoking an
  agent. Add installed-copy regression coverage for timeout, descendant cleanup,
  artifact preservation, explicit retries, and invalid arguments in both runtimes.

## [1.4.0] — 2026-09-21

- Verify full reviews against a unique invocation ID, fresh review and exactly one
  valid appended decision; runtime exit zero alone can no longer report success.
- Install the Python-standard-library verifier for both Codex and Claude; preserve
  historical decisions and retain failed artifacts for explicit inspection/retry.
- Distinguish quick check-ins from verified full reviews, and document dependencies,
  artifact schema, retry behavior and the source-only distribution contract.
- Add dual-runtime installed-copy regression fixtures without model calls.

## [1.3.0] — 2026-08-14

### Added
- **First-class Codex runtime support from internal dogfooding.** Ultrathink's
  production agents moved to Codex on 2026-08-07, exposing that the reusable
  package still installed and launched only Claude Code. `bin/setup` now accepts
  `--runtime auto|codex|claude`, persists the selection in `.ai-ceo/runtime`,
  and keeps the existing Claude agent path compatible.
- Codex installs are self-contained under `.agents/skills/ai-ceo/`: `SKILL.md`,
  all review references, and the state/memory assets it needs are copied together.
  `bin/business-review` invokes the skill explicitly with `$ai-ceo` through
  noninteractive `codex exec --sandbox workspace-write`.
- Shell regression coverage for runtime selection, invalid arguments, launcher
  branching, exact Codex/Claude invocation, self-contained install contents,
  content invariants, and drift between the two shipped Claude agent copies.
- Clean-install verification in temporary git repositories for both Codex and
  Claude Code paths.

### Changed
- **Evidence is now a declared input, not an implicit assumption.** Every full
  review records availability and freshness by expected source. Unavailable data
  remains `Unavailable`/`null`; zero is allowed only when a named source reports
  zero for a defined period.
- **Every full review now makes exactly one accountable decision.** The advisor
  must record one `CONTINUE`, `CHANGE`, `KILL`, or `LAUNCH` outcome with one owner,
  a bounded time horizon, sourced success measure, and stop condition.
- Updated the Codex skill, both Claude agent copies, decision framework, review
  checklist, business-context template, state/memory templates, output format,
  setup guide, and README together so installed runtimes follow the same policy.
- Synced the skill's origin figures to the repository's previously verified
  300+ autonomous sessions and 8,000+ work-queue tasks; no new count was invented.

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
