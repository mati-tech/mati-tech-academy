---
title: Procurement and vendors
module: 3
position: 3
minutes: 30
objectives:
  - Choose contract types
  - Run a vendor selection
  - Manage vendors and service levels
skills: [project-control-risk]
sources:
  - title: "Wikipedia: Request for proposal"
    url: https://en.wikipedia.org/wiki/Request_for_proposal
  - title: "Federal Law 44-FZ on public procurement (Russian)"
    url: https://www.consultant.ru/document/cons_doc_LAW_144624/
  - title: "Wikipedia: Service-level agreement"
    url: https://en.wikipedia.org/wiki/Service-level_agreement
---

## Why this matters

Few IT projects are done entirely in-house: there are SaaS subscriptions, cloud providers, development contractors, hardware suppliers and integrators. Choosing the wrong vendor or contract can sink a project, and a vendor that misses deadlines puts the PM in a difficult position. Procurement skills protect the project's time, money and quality.

## Make or buy

Before buying, decide whether to build in-house, buy a product (SaaS or licensed software), or outsource development. Consider: is this a differentiating capability (build) or a commodity (buy)? Do we have the skills? Total cost of ownership over several years, lock-in, data location requirements (for example Russian personal data localisation under 152-FZ), security and support.

## Contract types

| Type | How payment works | Risk sits with | Suits |
|---|---|---|---|
| **Fixed price** | Agreed price for defined scope | Vendor (but changes are expensive) | Well-defined scope |
| **Time and materials (T&M)** | Pay for hours and costs used | Buyer | Uncertain or evolving scope; agile development |
| **Cost-plus** | Costs plus a fee | Buyer | Research, very uncertain work |
| **Hybrid / capped T&M** | T&M with a ceiling, or fixed price per phase or sprint | Shared | Most IT development |
| **Subscription / licence** | Per user or usage, recurring | Buyer for fit, vendor for service | SaaS and cloud |

Fixed price with vague scope produces conflict: the vendor delivers the minimum, and every clarification becomes a paid change request.

## Selecting a vendor

1. Write requirements and evaluation criteria **before** talking to vendors.
2. Issue an **RFI** (request for information) to learn the market, then an **RFP** (request for proposal) or RFQ (request for quotation).
3. Evaluate with a **weighted scoring** matrix, plus references, demos and a pilot or proof of concept where possible.
4. Negotiate and sign the contract; in the public sector, follow procurement law (in Russia, 44-FZ and 223-FZ).

```python
criteria = {"functionality": 0.30, "total cost (3 years)": 0.25, "security and compliance": 0.20,
            "vendor stability and support": 0.15, "integration effort": 0.10}
scores = {   # 1-5 from the evaluation team
    "Vendor A": {"functionality": 4, "total cost (3 years)": 3, "security and compliance": 5, "vendor stability and support": 4, "integration effort": 3},
    "Vendor B": {"functionality": 5, "total cost (3 years)": 2, "security and compliance": 3, "vendor stability and support": 3, "integration effort": 4},
    "Vendor C": {"functionality": 3, "total cost (3 years)": 5, "security and compliance": 4, "vendor stability and support": 2, "integration effort": 4},
}
assert abs(sum(criteria.values()) - 1) < 1e-9
ranking = sorted(((sum(criteria[c] * s[c] for c in criteria), v) for v, s in scores.items()), reverse=True)
for total, vendor in ranking:
    print(f"{vendor}: {total:.2f} / 5")
```

```text
Vendor A: 3.85 / 5
Vendor C: 3.65 / 5
Vendor B: 3.45 / 5
```

Agree the weights before seeing the proposals, so the scoring isn't bent to justify a favourite.

## Contracts and managing vendors

A good IT contract specifies deliverables and acceptance criteria, milestones and payments tied to accepted deliverables, change procedures, **service-level agreements** (SLAs: availability, response and resolution times, with credits or penalties), data protection and security duties, intellectual property and source code ownership, exit terms (data return, transition help), and warranty.

During the project, treat vendors as part of the team: regular joint status meetings, shared plans and risk registers, early escalation of problems, and acceptance testing before sign-off and payment. Track SLA performance with data, not impressions.

## Common mistakes

- **Choosing on price alone.**
- **Fixed price with unclear scope.**
- **Paying for effort instead of accepted deliverables** in fixed-price work.
- **No exit plan**, causing vendor lock-in.
- **Ignoring legal requirements** (data localisation, public procurement rules, licensing).

## Try it

You need a partner to develop a mobile app whose features will change as you learn from users. Which contract type do you choose and how do you control cost?

Possible answer: time and materials with a cap per quarter or release, or fixed price per sprint with a defined team. Control cost through a prioritised backlog, regular demos of working software, the right to change priorities each sprint, monthly budget reviews against burn-up, and the option to end the contract with notice.

## Summary

- Decide make or buy on strategy, skills, total cost of ownership, lock-in and legal requirements.
- Match the contract type to scope certainty: fixed price for clear scope, T&M or hybrid for evolving work.
- Select vendors with pre-agreed weighted criteria, write contracts with acceptance, SLAs and exit terms, and manage vendors as part of the team.

## Key terms

- **Fixed-price contract:** A set price for defined scope.
- **Time and materials (T&M):** Paying for hours and costs used.
- **RFP:** Request for proposal.
- **Weighted scoring:** Evaluating options against weighted criteria.
- **SLA:** Service-level agreement.
- **Vendor lock-in:** Difficulty switching away from a supplier.
