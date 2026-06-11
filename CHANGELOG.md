# Changelog

All notable changes to AI CEO are documented here.
This project follows [Semantic Versioning](https://semver.org/).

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
