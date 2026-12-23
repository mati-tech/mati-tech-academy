---
title: Requirements and quality attributes
module: 1
position: 2
minutes: 35
objectives:
  - Elicit functional requirements
  - Specify measurable quality attributes
  - Handle constraints and assumptions
skills: [solution-requirements-design]
sources:
  - title: "ISO/IEC 25010:2023 Product quality model"
    url: https://www.iso.org/standard/78176.html
  - title: "SEI: Quality attribute workshops"
    url: https://www.sei.cmu.edu/library/quality-attribute-workshops-qaws-third-edition/
  - title: "Wikipedia: Non-functional requirement"
    url: https://en.wikipedia.org/wiki/Non-functional_requirement
---

## Why this matters

Architecture is driven far more by **quality attributes** (how fast, how available, how secure, how cheap, how easy to change) than by features. Two systems with identical features, one serving 50 office users and one serving 5 million customers with 99.95% availability, need completely different designs. Vague requirements like "fast and secure" can't drive decisions; measurable ones can.

## Functional requirements

Capture what the solution must do through **business processes** and **use cases or user stories**: who does what, with which information, under which rules. Focus on the ones that shape architecture: high-volume operations, integrations with other systems, data that must be shared, regulatory processes. Process diagrams (BPMN or simple swimlanes) and event storming workshops reveal flows and data ownership.

## Quality attributes

ISO/IEC 25010 lists product qualities such as performance efficiency, reliability, security, maintainability, compatibility, usability, portability and safety. For architecture, express each as a **scenario** with a measurable response:

| Attribute | Vague | Measurable scenario |
|---|---|---|
| Performance | "Fast" | At 500 orders/minute peak, 95% of checkout requests complete in under 800 ms |
| Availability | "Always on" | Checkout available 99.9% per month; planned maintenance outside 10:00–22:00 Moscow time |
| Scalability | "Scales" | Handles 5× normal traffic during sales without manual intervention |
| Recoverability | "Backed up" | RPO 5 minutes, RTO 1 hour for orders |
| Security | "Secure" | Customer accounts protected by MFA option; card data never stored (PCI scope minimal); personal data of Russian citizens stored in Russia |
| Modifiability | "Flexible" | A new payment method can be added by one team in under 2 weeks |
| Operability | "Easy to run" | All services emit metrics and logs to the central platform; on-call can diagnose common failures from dashboards |

## Prioritising

Qualities conflict (strong consistency vs availability, security vs usability, performance vs cost), so the business must rank them. A simple utility tree with stakeholder priorities:

```python
scenarios = [  # quality, scenario, business importance (H/M/L), architectural difficulty (H/M/L)
    ("availability", "Checkout available 99.9% monthly", "H", "M"),
    ("performance", "p95 checkout < 800 ms at 500 orders/min", "H", "M"),
    ("scalability", "5x traffic during sales automatically", "H", "H"),
    ("security", "No card data stored; MFA for staff", "H", "L"),
    ("data residency", "Russian customers' personal data stored in Russia", "H", "M"),
    ("modifiability", "New payment method in < 2 weeks", "M", "M"),
    ("usability", "Store staff trained in < 1 hour", "M", "L"),
    ("portability", "Could move cloud provider within 6 months", "L", "H"),
]
rank = {"H": 3, "M": 2, "L": 1}
print("architecturally significant (high importance and medium/high difficulty) first:\n")
for q, s, imp, diff in sorted(scenarios, key=lambda x: (-rank[x[2]], -rank[x[3]])):
    flag = "  <- drives the design" if imp == "H" and diff in "HM" else ""
    print(f"({imp},{diff}) {q:15} {s}{flag}")
```

```text
architecturally significant (high importance and medium/high difficulty) first:

(H,H) scalability     5x traffic during sales automatically  <- drives the design
(H,M) availability    Checkout available 99.9% monthly  <- drives the design
(H,M) performance     p95 checkout < 800 ms at 500 orders/min  <- drives the design
(H,M) data residency  Russian customers' personal data stored in Russia  <- drives the design
(H,L) security        No card data stored; MFA for staff
(M,M) modifiability   New payment method in < 2 weeks
(M,L) usability       Store staff trained in < 1 hour
(L,H) portability     Could move cloud provider within 6 months
```

The (H, H) and (H, M) scenarios are **architecturally significant requirements**: they decide the structure. Low-importance, high-difficulty ones (full cloud portability here) are candidates to drop or defer, because they're expensive and nobody really needs them.

## Constraints and assumptions

- **Constraints** are non-negotiable: budget, deadline, regulations (152-FZ localisation, PCI DSS), mandated platforms (company standard is Yandex Cloud or on-premises VMware), team skills, existing contracts.
- **Assumptions** are things believed true but unverified ("traffic will grow 20% a year", "the ERP has an order API"). Write them down, assign owners to validate them, and revisit; many project failures are broken assumptions.

## Common mistakes

- **Unmeasurable qualities** ("user-friendly", "scalable").
- **All qualities at maximum**, impossible and unaffordable.
- **Missing operational and support requirements.**
- **Hidden constraints** discovered late (a mandated platform, a regulator's rule).
- **Assumptions treated as facts.**

## Try it

Turn "the reporting system must be fast and always available" into measurable scenarios after asking the right questions.

Possible answer: ask who uses it, when, and what happens if it's slow or down. Example result: "Standard dashboards load within 3 seconds (p95) for up to 200 concurrent users during month-end; ad-hoc queries over 2 years of data return within 60 seconds; the system is available 99.5% during business hours (08:00–20:00, Monday–Friday); data is no more than 1 hour old; an outage outside month-end is acceptable for up to 4 hours." This shows a high-availability database cluster isn't needed, but caching and pre-aggregation are.

## Summary

- Functional requirements matter most where they shape architecture: volumes, integrations, shared data, regulated processes.
- Quality attributes drive structure; express them as measurable scenarios and prioritise by business importance and difficulty.
- Record constraints and assumptions explicitly, and validate assumptions early.

## Key terms

- **Functional requirement:** What the system must do.
- **Quality attribute (non-functional requirement):** How well it must do it.
- **Quality attribute scenario:** A measurable statement of stimulus, environment and response.
- **Architecturally significant requirement:** A requirement that shapes the structure.
- **Constraint:** A fixed limit on design choices.
- **Assumption:** A belief not yet verified.
