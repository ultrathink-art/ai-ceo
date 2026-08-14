# Business Review Checklist

Structured template for periodic business reviews. Run weekly or biweekly.

## Pre-Review (2 min)

- [ ] Read `state/business_state.yml` — what was the plan last time?
- [ ] Check `commitments` — any overdue? Report each: fulfilled / still
      open (new date) / dropped (with reason). Never silently drop.
- [ ] Check `state/memory/ceo.md` — any unresolved items?
- [ ] Note time since last review
- [ ] List every expected evidence source from business context and prior state

## Evidence Status (3 min)

- [ ] For each expected source, record availability: `available`, `partial`,
      or `unavailable`
- [ ] For each expected source, record its `as_of` date when known and freshness:
      `current`, `stale`, or `unknown`
- [ ] State what each source supports and any coverage limitation
- [ ] Keep unavailable values as `Unavailable` in the review and `null` in state
- [ ] Use zero only when a named source reports zero for a defined period
- [ ] Do not compare periods that are unavailable or not comparable

## Metrics Check (5 min)

### Revenue
- [ ] Current MRR/revenue vs. last review, with source and `as_of`
- [ ] Revenue trend (up/down/flat)
- [ ] If a source reports $0 — is this expected? When is first revenue target?
- [ ] If the revenue source is unavailable — report unknown, never $0

### Users/Traffic
- [ ] Active users or traffic vs. last review
- [ ] New signups/visitors this period
- [ ] Where are they coming from? (source breakdown)

### Product
- [ ] Key feature usage (if trackable)
- [ ] Support requests or complaints
- [ ] Bugs or outages this period

### Costs
- [ ] Infrastructure costs this month, with source
- [ ] Tool/service costs, fees, and COGS, with sources
- [ ] Burn rate vs. runway; if inputs are missing, report unavailable

## Strategy Review (5 min)

### Progress
- [ ] Review priorities from last session
- [ ] What got done? What didn't?
- [ ] Why did blocked items get blocked?

### Market
- [ ] Any competitor moves? Search the decision log first — a repeat
      signal with no new directional information gets cited, not re-analyzed
- [ ] Any market shifts?
- [ ] New opportunities spotted?

### Funnel
- [ ] Where are users dropping off?
- [ ] What's the biggest leak?
- [ ] One action to improve conversion

## Action Planning (5 min)

### Priorities (max 3)
1. **[Priority]** — why: [rationale] — effort: [estimate]
2. **[Priority]** — why: [rationale] — effort: [estimate]
3. **[Priority]** — why: [rationale] — effort: [estimate]

### Decisions Needed
- [ ] Resolve the review into exactly one decision: CONTINUE, CHANGE, KILL,
      or LAUNCH
- [ ] Record the concrete outcome and one accountable owner
- [ ] Record a date or bounded time horizon
- [ ] Record a sourced, testable success measure
- [ ] Record a stop condition with a date or trigger
- [ ] Ensure priorities and recommendations support this one decision

### Stop Doing
- [ ] What should we stop spending time on?
- [ ] What experiments failed and should be cut?
- [ ] Any experiments past their kill date? Kill metric unmet → close and
      log now, not "one more week"

## Post-Review (2 min)

- [ ] Update `state/business_state.yml`
- [ ] Update `state/memory/ceo.md`
- [ ] Append exactly one complete decision record to state (not zero, not two)
- [ ] Verify unavailable evidence did not become an explicit zero
- [ ] Set reminder for next review
