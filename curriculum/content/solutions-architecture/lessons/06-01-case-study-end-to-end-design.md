---
title: "Case study: end-to-end design"
module: 6
position: 1
minutes: 45
objectives:
  - Apply the full design process to a realistic case
  - Balance competing quality attributes
  - Present a recommended solution
skills: [solution-requirements-design, solution-quality-tradeoffs, solution-communication-governance]
sources:
  - title: "AWS Well-Architected Framework"
    url: https://aws.amazon.com/architecture/well-architected/
  - title: "Microsoft Azure Architecture Center: reference architectures"
    url: https://learn.microsoft.com/en-us/azure/architecture/browse/
  - title: "The C4 model"
    url: https://c4model.com/
---

## The brief

**FreshBox**, a grocery chain with 150 stores in six Russian regions, wants **online ordering with click-and-collect and home delivery** within 9 months. Today it has an ERP (stock, purchasing, invoicing; nightly batch exports, a limited SOAP API), a loyalty system (SaaS), a POS system in stores, and a small in-house team of 8 developers. Marketing expects 15,000 orders a day within a year, with peaks before holidays (New Year, 8 March) of three times normal. Customer data must stay in Russia. The CFO wants the first-year cost under 60 million roubles.

Work through it the way this course taught, then compare with the outline below.

## 1. Requirements

- **Key flows**: browse catalogue with prices and availability by store; basket and checkout with online payment; choose pick-up slot or delivery window; store staff pick and pack; courier delivery; notifications; refunds and substitutions.
- **Quality scenarios** (lesson 1.2): checkout p95 < 1 s at 3× peak (~45,000 orders/day equivalent rate); availability 99.9% for ordering, 07:00–23:00 critical; stock shown accurate within 15 minutes; personal data stored in Russia; card data never on FreshBox systems; new delivery partner integrated in < 4 weeks.
- **Constraints**: 9 months, 60 million first-year budget, 8 developers, ERP stays.
- **Assumptions to validate**: ERP can provide stock deltas more often than nightly; stores have reliable connectivity and tablets; delivery partners offer APIs.

## 2. Options and decisions

| Decision | Options | Choice (ADR) | Why |
|---|---|---|---|
| Storefront | Build / commerce platform SaaS or licensed platform / marketplace only | Licensed or SaaS commerce platform hosted in Russia, customised front end | Commodity capability, 9-month deadline, small team (lesson 3.1) |
| Order and fulfilment | Inside the platform / own service | Own "fulfilment" service | Differentiating (slots, substitutions, store picking); integrates stores, couriers |
| Integration | Point-to-point / broker with events | Event broker (Kafka or managed equivalent) + adapters | Decouples ERP batch world from real-time ordering (lesson 2.2) |
| Stock | Query ERP live / replicate | Replicate stock deltas every 5–15 minutes into a read model | ERP API can't take live load; acceptable freshness |
| Payments | Own processing / provider's hosted page | Payment provider with hosted page and tokens | PCI scope minimal (security course) |
| Hosting | On-premises / Russian cloud | Russian cloud provider, two availability zones | Residency, elasticity for peaks, no data centre team |
| Style | Microservices / modular | Platform + one modular fulfilment service + adapters | Team size (lesson 2.1) |

## 3. Sanity-check the numbers

```python
orders_per_day, peak_factor, holiday_factor = 15_000, 3, 3
busy_hours = 14
api_calls_per_order = 60            # browsing, basket, checkout, tracking
normal_peak_rps = orders_per_day * api_calls_per_order / (busy_hours * 3600) * peak_factor
holiday_rps = normal_peak_rps * holiday_factor
print(f"normal peak ~{normal_peak_rps:.0f} req/s, holiday peak ~{holiday_rps:.0f} req/s")

availability = {"CDN": 0.9999, "commerce platform (2 zones)": 0.9995, "fulfilment service (2 zones)": 0.9995,
                "database (HA)": 0.9995, "payment provider": 0.9995}
total = 1.0
for a in availability.values(): total *= a
print(f"ordering path availability ≈ {total:.3%} (target 99.9%), even with ERP and loyalty off the synchronous path")
fallback = total / availability["payment provider"] * (1 - (1 - 0.9995) * (1 - 0.9995))
print(f"with a second payment provider as fallback ≈ {fallback:.3%}")

first_year = {"commerce platform licence + hosting": 14, "implementation partner": 18, "cloud infrastructure": 6,
              "payment, SMS, maps services": 3, "internal team (8 devs, 40% of year)": 13, "store tablets and training": 4}
print(f"first-year cost ≈ {sum(first_year.values())} million RUB (budget 60)")
```

```text
normal peak ~54 req/s, holiday peak ~161 req/s
ordering path availability ≈ 99.790% (target 99.9%), even with ERP and loyalty off the synchronous path
with a second payment provider as fallback ≈ 99.840%
first-year cost ≈ 58 million RUB (budget 60)
```

Load is moderate. Availability is the surprise: five good components in series give only about 99.8%, short of the 99.9% target, and that's already with the ERP and loyalty system kept off the synchronous path (with them in it, it would be worse still). A second payment provider helps a little but not enough on its own; closing the gap needs higher-availability tiers for the platform, service and database too, or an honest conversation about a 99.8% SLO. Cost fits the budget with modest headroom, so the 9-month scope must be controlled.

## 4. The design (container view, in words)

Customers use the **web shop and mobile app** (served via CDN) built on the **commerce platform** (catalogue, prices, basket, checkout UI), which calls the **payment provider's** hosted page. Confirmed orders are published as **events** to the **broker**. The **fulfilment service** (own PostgreSQL database) assigns orders to stores and slots, drives the **store picking app** on tablets, and hands deliveries to **courier partner adapters**. **ERP adapters** publish stock deltas every 10 minutes into the **availability read model** used by the platform, and consume completed orders for invoicing. A **notification worker** sends SMS/push. Identity: customer accounts in the platform (with optional sign-in via a national ID provider), staff via corporate SSO. Observability, logging and backups on the cloud provider's managed services; everything in Russian regions.

## 5. Risks and mitigations

- ERP can't deliver stock deltas often enough → spike in month 1; fallback: store-level manual availability flags.
- Holiday peak exceeds capacity → load test at 2× holiday estimate; waiting room for promotions.
- Substitution logic complexity → launch with simple rules, iterate.
- Vendor lock-in to the commerce platform → contract with data export and exit terms; own fulfilment service keeps the differentiating logic portable.
- Team capacity → implementation partner for the platform; in-house team focuses on fulfilment and integration.

## 6. Present it

One page for the board: goal, recommended option with cost (≈58 million first year) and timeline (pilot in 2 regions at month 6, all regions by month 9), main risks and the decisions needed (platform vendor selection, budget approval, store process changes).

## Common mistakes in cases like this

- **Building the commodity storefront** with a small team and a tight deadline.
- **Live ERP calls** in the checkout path.
- **Ignoring store operations** (picking, substitutions), which decide customer satisfaction.
- **Underestimating holiday peaks.**
- **No pilot phase.**

## Summary

- Start from flows, measurable quality scenarios, constraints and assumptions.
- Make each major decision explicit with options and reasons, buying commodities and building differentiators.
- Check load, availability and cost with quick calculations, design the container view, list risks with mitigations, and present a concise recommendation with decisions needed.
