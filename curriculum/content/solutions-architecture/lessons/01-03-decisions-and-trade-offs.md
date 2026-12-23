---
title: Decisions and trade-offs
module: 1
position: 3
minutes: 35
objectives:
  - Compare options with weighted criteria
  - Record decisions as ADRs
  - Recognise one-way and two-way doors
skills: [solution-quality-tradeoffs, solution-communication-governance]
sources:
  - title: "Michael Nygard: Documenting architecture decisions"
    url: https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions
  - title: "ADR GitHub organisation: templates and tools"
    url: https://adr.github.io/
  - title: "SEI: Architecture Tradeoff Analysis Method (ATAM)"
    url: https://www.sei.cmu.edu/library/atam-method-for-architecture-evaluation/
---

## Why this matters

Architecture is the set of decisions that are expensive to change. Teams forget why they were made, newcomers re-argue them, and when conditions change nobody knows which decisions to revisit. Making decisions **systematically** (clear options, criteria and trade-offs) and **recording** them is one of the most valuable habits an architect can have, and it's cheap.

## Comparing options

For a significant decision, describe at least two or three real options (including "extend what we have"), the criteria that matter (from the quality attributes and constraints), and score them. A weighted decision matrix for choosing how to deliver a new customer portal:

```python
criteria = {"time to market": 0.25, "fit to requirements": 0.25, "3-year cost": 0.20, "integration with ERP": 0.15, "vendor/lock-in risk": 0.15}
options = {  # scores 1 (poor) to 5 (excellent)
    "Build custom (in-house team)": {"time to market": 2, "fit to requirements": 5, "3-year cost": 2, "integration with ERP": 4, "vendor/lock-in risk": 5},
    "Buy portal SaaS and configure": {"time to market": 5, "fit to requirements": 3, "3-year cost": 4, "integration with ERP": 3, "vendor/lock-in risk": 2},
    "Extend existing ERP web module": {"time to market": 3, "fit to requirements": 2, "3-year cost": 5, "integration with ERP": 5, "vendor/lock-in risk": 3},
}
assert abs(sum(criteria.values()) - 1) < 1e-9
totals = {o: sum(criteria[c] * s for c, s in sc.items()) for o, sc in options.items()}
for o, t in sorted(totals.items(), key=lambda x: -x[1]):
    print(f"{t:4.2f}  {o}")

# sensitivity: does the winner change if stakeholders weight 'fit to requirements' more heavily?
alt = dict(criteria, **{"fit to requirements": 0.40, "time to market": 0.15, "3-year cost": 0.15})
alt_totals = {o: sum(alt[c] * s for c, s in sc.items()) for o, sc in options.items()}
print("\nwith fit weighted 40%:")
for o, t in sorted(alt_totals.items(), key=lambda x: -x[1]):
    print(f"{t:4.2f}  {o}")
```

```text
3.55  Buy portal SaaS and configure
3.50  Build custom (in-house team)
3.45  Extend existing ERP web module

with fit weighted 40%:
3.95  Build custom (in-house team)
3.30  Buy portal SaaS and configure
3.20  Extend existing ERP web module
```

The three options are within 0.1 of each other, and the SaaS wins only narrowly. The matrix doesn't make the decision; it structures the conversation. When a small change of weights flips the result, the options are close and the real question is what the business values most, which is exactly what to ask the sponsor. Document the scores' reasoning, not just numbers.

## Architecture decision records

An **ADR** is a short document (one page) per significant decision, stored with the design or code:

```text
ADR-007: Use a portal SaaS for the customer portal
Status: accepted (2026-12-10)
Context: Customers need self-service order tracking and invoices by Q2. The in-house team is
  fully booked with the ERP upgrade. Requirements are mostly standard; the ERP exposes an order API.
Decision: Buy and configure PortalCo SaaS; integrate with the ERP through the integration platform.
Alternatives: Custom build (better fit, but 9+ months); extending the ERP web module (poor UX, no mobile).
Consequences: + launch in ~3 months, + vendor handles hosting; - limited customisation,
  - vendor dependency (mitigated by exit clause and data export), - per-user licence costs grow with customers.
Revisit when: customers exceed 50,000 or requirements diverge significantly from the product.
```

Keep ADRs immutable once accepted; when a decision changes, write a new ADR that **supersedes** the old one. Over time they form the system's decision history.

## One-way and two-way doors

Amazon popularised the distinction: **two-way doors** are easily reversible (a library choice inside a service, a feature flag) and should be decided quickly by the team; **one-way doors** are hard to reverse (core data model, primary cloud platform, a five-year vendor contract, public API contracts) and deserve careful analysis. Much over-engineering comes from treating two-way doors as one-way, and many disasters from the opposite. A good architect also looks for ways to turn one-way doors into two-way ones (abstraction layers where they're cheap, exit clauses, standard formats).

## Trade-off analysis

For important designs, run a lightweight **ATAM-style** review: walk through the top quality scenarios against the design and identify **sensitivity points** (where a quality depends on one decision), **trade-off points** (decisions affecting several qualities in opposite directions, like synchronous calls between services improving consistency but hurting availability) and **risks**.

## Common mistakes

- **One option presented** as if there were no alternatives.
- **Decisions made in meetings** and never written down.
- **Spending weeks on two-way doors.**
- **Weights chosen after scoring** to favour a preferred option.
- **No "revisit when" trigger**, so outdated decisions live forever.

## Try it

Write an ADR for choosing PostgreSQL over MongoDB for an order management system.

Possible answer: Context: orders have strongly related data (customers, lines, payments, shipments), need transactions across them, reporting with joins, and the team knows SQL; volume is moderate (thousands of orders per hour). Decision: PostgreSQL (managed service), with JSONB columns for flexible product attributes. Alternatives: MongoDB (flexible schema, but multi-document transactions and reporting are less natural for this domain; team less experienced); a NewSQL database (scales further, more complexity and cost than needed). Consequences: strong consistency and mature tooling; schema migrations needed; vertical scaling and read replicas suffice for the foreseeable load. Revisit when sustained write load exceeds what a single primary handles, or if product data becomes the dominant workload.

## Summary

- Compare real options against weighted criteria from quality attributes and constraints, check sensitivity, and use the result to focus the conversation.
- Record significant decisions as short, immutable ADRs with context, alternatives, consequences and revisit triggers.
- Decide two-way doors quickly and one-way doors carefully; analyse sensitivity and trade-off points for important designs.

## Key terms

- **Decision matrix:** A table scoring options against weighted criteria.
- **ADR:** Architecture decision record.
- **One-way / two-way door:** Hard-to-reverse / easily reversible decision.
- **Sensitivity point:** A decision a quality attribute depends on strongly.
- **Trade-off point:** A decision affecting several qualities in opposite directions.
- **ATAM:** Architecture Tradeoff Analysis Method.
