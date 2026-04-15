# Example: SaaS Business Context

Add this to your project's CLAUDE.md (replacing the placeholder values).

```markdown
## Business Context

### Product
- **What:** Developer productivity tool — AI-powered code review bot for GitHub PRs
- **Stage:** launched (3 months ago)
- **URL:** https://reviewbot.dev
- **Tech stack:** Next.js, Supabase, Vercel, OpenAI API

### Market
- **Target audience:** Engineering teams (5-50 devs) at startups
- **Problem solved:** Code reviews take too long — 24h average wait time
- **Alternatives:** GitHub Copilot code review, CodeRabbit, manual reviews
- **Differentiator:** Learns team-specific patterns from PR history

### Business Model
- **Type:** SaaS
- **Pricing:** Free (5 PRs/mo) → $29/mo (unlimited) → $99/mo (team)
- **Unit economics:** $0.03/review (OpenAI cost), ~97% margin on paid plans

### Current Metrics
- **Revenue:** $870 MRR (from 30 paying users)
- **Users/Customers:** 340 free, 30 paid
- **Traffic:** ~2,000 weekly visitors
- **Conversion rate:** visitor → signup 8%, free → paid 2.3%
- **Churn:** 5% monthly

### Strategy
- **90-day goal:** $3,000 MRR
- **Biggest challenge:** Free-to-paid conversion is low
- **Budget:** $200/mo infra, $0 marketing (organic only)
- **Distribution:** SEO blog posts, GitHub marketplace listing, dev Twitter

### Data Sources
- Stripe dashboard: https://dashboard.stripe.com
- Supabase analytics in the admin panel at /admin/metrics
- PostHog product analytics
```
