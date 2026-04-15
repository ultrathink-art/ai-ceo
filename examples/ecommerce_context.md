# Example: E-Commerce Business Context

Add this to your project's CLAUDE.md (replacing the placeholder values).

```markdown
## Business Context

### Product
- **What:** Print-on-demand store selling developer-themed stickers and apparel
- **Stage:** launched (6 months ago)
- **URL:** https://devmerch.shop
- **Tech stack:** Rails 8, SQLite, Tailwind, Kamal on AWS EC2

### Market
- **Target audience:** Software developers who like nerdy humor
- **Problem solved:** Hard to find well-designed dev merch that isn't cringe
- **Alternatives:** RedBubble, TeeSpring, Etsy shops
- **Differentiator:** Curated designs by developers, for developers — not keyword-stuffed generics

### Business Model
- **Type:** E-commerce (print on demand)
- **Pricing:** Stickers $6, Tees $25, Hoodies $50
- **Unit economics:** ~40% margin after Printify costs + shipping

### Current Metrics
- **Revenue:** $127 total (5 orders in 6 months)
- **Users/Customers:** No accounts — guest checkout only
- **Traffic:** ~200 weekly visitors
- **Conversion rate:** 0.3% visitor → purchase
- **Churn:** N/A (one-time purchases)

### Strategy
- **90-day goal:** 10 orders/month, $250+ monthly revenue
- **Biggest challenge:** Traffic is too low and conversion rate is abysmal
- **Budget:** $18/mo server, $0 marketing
- **Distribution:** SEO, Reddit communities, blog content

### Data Sources
- Stripe exports in data/stripe/
- Printify order history at printify.com dashboard
- Server-side analytics (page views, funnel events) in the database
```
