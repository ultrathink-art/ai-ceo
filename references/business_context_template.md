# Business Context Template for CLAUDE.md

Add this section to your project's CLAUDE.md. The business advisor reads it at every session to understand your business.

## Minimal Version

```markdown
## Business Context
- **Product:** [What you're building — 1 sentence]
- **Stage:** [idea | building | launched | growing]
- **Revenue:** [$0 | $X MRR | $X ARR]
- **Users:** [count or "pre-launch"]
- **Goal (90 days):** [What success looks like]
```

## Full Version

```markdown
## Business Context

### Product
- **What:** [1-sentence description]
- **Stage:** [idea | building | launched | growing | scaling]
- **URL:** [live URL if launched]
- **Tech stack:** [languages, frameworks, hosting]

### Market
- **Target audience:** [Who buys this — be specific]
- **Problem solved:** [What pain point you address]
- **Alternatives:** [What people use today instead]
- **Differentiator:** [Why someone picks you over alternatives]

### Business Model
- **Type:** [SaaS | e-commerce | marketplace | freemium | ads | consulting | other]
- **Pricing:** [Free | $X/mo | $X one-time | tiered]
- **Unit economics:** [CAC, LTV, margin if known]

### Current Metrics
- **Revenue:** [$X MRR | $0]
- **Users/Customers:** [count]
- **Traffic:** [weekly visitors]
- **Conversion rate:** [visitor → signup → paid, if known]
- **Churn:** [monthly %, if applicable]

### Strategy
- **90-day goal:** [What success looks like]
- **Biggest challenge:** [The #1 thing blocking progress]
- **Budget:** [Monthly spend on infra/tools/marketing]
- **Distribution channels:** [How users find you — SEO, social, ads, word of mouth]

### Data Sources
<!-- List any data files the advisor can analyze -->
- Stripe dashboard exports in `data/stripe/`
- Google Analytics exports in `data/analytics/`
- Custom metrics in `data/metrics.csv`
```

## Tips

- **Be honest about numbers.** The advisor can only help if it knows reality.
- **Update regularly.** Stale context = stale advice. Update after major changes.
- **Include constraints.** Budget limits, time constraints, and team size shape strategy.
- **Mention what you've tried.** Helps avoid recommending things that already failed.
