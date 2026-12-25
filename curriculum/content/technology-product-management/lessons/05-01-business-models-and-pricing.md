---
title: Business models and pricing
module: 5
position: 1
minutes: 35
objectives:
  - Explain common business models
  - Set and test prices
  - Understand unit economics
skills: [product-strategy-roadmapping, product-metrics-experimentation]
sources:
  - title: "Madhavan Ramanujam: Monetizing Innovation"
    url: https://www.simon-kucher.com/en/insights/monetizing-innovation
  - title: "Patrick Campbell / Paddle (ProfitWell): SaaS pricing resources"
    url: https://www.paddle.com/resources
  - title: "a16z: 16 startup metrics"
    url: https://a16z.com/16-metrics/
---

## Why this matters

A product that customers love but that loses money on every customer isn't a business. Product managers own **viability**, so they need to understand how the product makes money, what each customer is worth, what it costs to acquire and serve them, and how pricing shapes who buys and how they use the product. Pricing is often decided late and casually, though it's one of the strongest levers on revenue.

## Common business models

| Model | How it earns | Examples |
|---|---|---|
| Subscription (SaaS) | Recurring fee per user, account or tier | Office software, CRM, streaming |
| Usage-based | Pay per unit used | Cloud computing, SMS APIs, payment processing (per transaction) |
| Transactional / marketplace | Commission on transactions between parties | Delivery apps, ride-hailing, online marketplaces |
| Freemium | Free core, paid upgrades | Note-taking apps, design tools |
| Advertising | Users free, advertisers pay | Search, social media, free news |
| One-time licence / purchase | Pay once (plus maintenance) | Games, on-premises software |
| Hardware + services | Device plus subscription | Fitness trackers, smart home |

## Unit economics

For a subscription product, the core numbers:

```python
price_per_month = 1490            # roubles
gross_margin = 0.78               # after hosting, payments, support per customer
monthly_churn = 0.035             # share of customers cancelling each month
cac = 9000                        # average cost to acquire a customer (marketing + sales / new customers)

lifetime_months = 1 / monthly_churn
ltv = price_per_month * gross_margin * lifetime_months
payback = cac / (price_per_month * gross_margin)
print(f"average lifetime ≈ {lifetime_months:.0f} months, LTV ≈ {ltv:,.0f} RUB, LTV/CAC = {ltv / cac:.1f}, CAC payback ≈ {payback:.1f} months")

for churn in [0.02, 0.035, 0.06, 0.10]:
    l = price_per_month * gross_margin / churn
    print(f"  churn {churn:.1%}/month -> LTV {l:9,.0f} RUB, LTV/CAC {l / cac:4.1f}")
```

```text
average lifetime ≈ 29 months, LTV ≈ 33,206 RUB, LTV/CAC = 3.7, CAC payback ≈ 7.7 months
  churn 2.0%/month -> LTV    58,110 RUB, LTV/CAC  6.5
  churn 3.5%/month -> LTV    33,206 RUB, LTV/CAC  3.7
  churn 6.0%/month -> LTV    19,370 RUB, LTV/CAC  2.2
  churn 10.0%/month -> LTV    11,622 RUB, LTV/CAC  1.3
```

A common rule of thumb for subscription businesses is LTV/CAC of at least 3 and payback within about 12 months; churn has a huge effect, which is why retention work (lesson 5.3) is often worth more than acquisition. Treat simple LTV formulas with care for young products (churn estimates are noisy) and use cohort data as it accumulates.

## Setting prices

- **Value-based**: price relative to the value customers get (time saved, revenue gained, risk reduced), not cost-plus.
- **Willingness to pay**: ask in interviews about current spending and alternatives; use structured methods (Van Westendorp price sensitivity questions, conjoint analysis) for larger decisions.
- **Packaging**: tiers (good–better–best) aligned with customer segments; a value metric that grows with the customer's value (per active shop, per order, per seat).
- **Test**: pricing pages with different prices for new visitors, pre-orders, or sales conversations; be careful with fairness and transparency when testing prices publicly.
- **Local context**: purchasing power, taxes (VAT), payment methods and currency differ across markets.

## Common mistakes

- **Pricing decided at the last minute** or copied from a competitor without understanding value.
- **Ignoring churn** in LTV calculations.
- **Too many tiers** confusing customers.
- **A value metric that punishes usage** customers want to grow.
- **Price increases without communication**, damaging trust.

## Try it

A team plans a freemium model for a shop builder: free up to 10 products, paid 1,490 roubles/month beyond. What would you check?

Possible answer: whether the free limit lets shops experience real value (do 10 products make a first sale likely?) while successful shops naturally outgrow it; conversion from free to paid (benchmarks for freemium are often a few percent, so the free tier's serving cost must be low); the value metric (products count vs. orders or revenue, which grow with value); unit economics (CAC is lower with freemium but serving free users costs money); competitors' and alternatives' prices; and run a test with a cohort of new sign-ups before rolling out.

## Summary

- Know the business model (subscription, usage, transactional, freemium, advertising, licence, hardware plus services) and how value turns into revenue.
- Track unit economics: LTV, CAC, LTV/CAC and payback; churn has a large effect on viability.
- Price on value with good packaging and a value metric that grows with the customer; test prices carefully and transparently.

## Key terms

- **Business model:** How a product creates and captures value.
- **Unit economics:** Revenue and costs per customer or transaction.
- **LTV:** Lifetime value of a customer (gross margin over their lifetime).
- **CAC:** Customer acquisition cost.
- **Churn:** The share of customers who leave per period.
- **Value metric:** The unit on which a price is based.
