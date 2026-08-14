# Decision Framework

A structured approach to evaluating business decisions. The business advisor uses this framework internally, but you can also use it directly.

## Quick Decision Matrix

For any decision, score each option 1-5 on four dimensions:

| Dimension | Question | Weight |
|-----------|----------|--------|
| **Impact** | How much does this move the needle? | High |
| **Effort** | How long/expensive to implement? | Medium |
| **Risk** | What could go wrong? | Medium |
| **Reversibility** | How easily can we undo this? | Low |

**Score = (Impact × 2) - Effort - Risk + Reversibility**

Higher score = stronger option. Ties go to the more reversible choice.

## Decision Types

### Type 1: One-Way Doors
Decisions that are hard to reverse. Spend more time on these.
- Pricing model changes (free → paid)
- Platform/stack migrations
- Hiring / partnerships
- Major feature rewrites

**Process:** Write a 1-page brief. Sleep on it. Get external input.

### Type 2: Two-Way Doors
Decisions that are easy to reverse. Move fast on these.
- Feature experiments
- Marketing channel tests
- UI/UX changes
- Content strategy shifts

**Process:** Decide in 5 minutes. Run for 2 weeks. Measure. Keep or revert.

## Full-Review Decision Rule

Every full business review ends with exactly one decision label:

| Label | Use when |
|-------|----------|
| **CONTINUE** | Keep the current course for a bounded horizon |
| **CHANGE** | Alter an existing course based on evidence or an evidence gap |
| **KILL** | Stop an initiative whose stop condition fired or premise failed |
| **LAUNCH** | Begin a new initiative with an owner and measurement plan |

The decision is incomplete unless it records all six fields:

1. **Decision** — CONTINUE, CHANGE, KILL, or LAUNCH
2. **Outcome** — the concrete result or action selected
3. **Owner** — one accountable person or role
4. **Time horizon** — a date or bounded duration
5. **Success measure** — a sourced, testable threshold
6. **Stop condition** — the condition and date/trigger that ends or revisits it

Thin or stale evidence is not permission to make multiple hedge decisions. Choose
one bounded decision that either preserves the course or improves measurement.
Recommendations and priorities support that decision; they are not extra decisions.

## Kill Criteria

An experiment isn't an experiment without pre-registered kill criteria: a
metric threshold and a date, written down when the experiment starts — not
negotiated after it stalls.

- **Format:** "Kill if [metric] hasn't reached [threshold] by [date]."
- **At the kill date:** metric unmet → close it and log the outcome in the
  same review. No "one more week" without genuinely NEW information.
- **Why pre-register:** retry limits (like a three-strikes rule) only fire
  after a failure is acknowledged — kill criteria force the acknowledgment.
  Without them, experiments drift into zombie commitments that consume
  attention forever.

## Common Traps

### Analysis Paralysis
**Signal:** Researching the same decision for more than 2 sessions.
**Fix:** Set a deadline. Make the decision with available information. You can adjust later.

### Sunk Cost Fallacy
**Signal:** "We already spent X on this, so we should keep going."
**Fix:** Ask: "If I were starting fresh today, would I choose this?" If no, cut it.

### Premature Optimization
**Signal:** Optimizing conversion rate with 10 users. Tweaking pricing with 0 customers.
**Fix:** Get to 100 users/customers first. Optimize after you have signal.

### Feature Creep
**Signal:** Building feature #15 when feature #1 doesn't have product-market fit.
**Fix:** List the 3 things that matter most. Cut everything else until those work.

### Shiny Object Syndrome
**Signal:** Pivoting strategy every week based on the latest trend.
**Fix:** Commit to a strategy for 30 days minimum. Review monthly, not daily.

## Strategic Decision Checklist

Before making a major decision:

- [ ] What problem does this solve?
- [ ] What evidence do I have that this problem matters?
- [ ] What's the simplest version I could test?
- [ ] What would failure look like? Can I afford that?
- [ ] What am I saying "no" to by saying "yes" to this?
- [ ] Would I still do this if it took 3x longer than expected?
- [ ] Which named source supports the premise, and how fresh is it?
- [ ] Is any unavailable value being mistaken for zero?
- [ ] Does the record have exactly one label and all six required fields?
