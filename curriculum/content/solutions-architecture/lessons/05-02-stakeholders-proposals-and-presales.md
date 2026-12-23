---
title: Stakeholders, proposals and presales
module: 5
position: 2
minutes: 35
objectives:
  - Tailor messages to stakeholders
  - Respond to RFPs and write proposals
  - Estimate effort and risk honestly
skills: [solution-communication-governance]
sources:
  - title: "PMI: Stakeholder engagement (PMBOK guide overview)"
    url: https://www.pmi.org/pmbok-guide-standards
  - title: "Wikipedia: Three-point estimation (PERT)"
    url: https://en.wikipedia.org/wiki/Three-point_estimation
  - title: "Steve McConnell: Software Estimation: Demystifying the Black Art"
    url: https://www.construx.com/resources/software-estimation-demystifying-the-black-art/
---

## Why this matters

The best design is worthless if the sponsor doesn't fund it, the security team blocks it, or the delivery team doesn't believe in it. Architects spend much of their time communicating: listening to stakeholders, explaining trade-offs, and, in consulting and vendor roles, winning work through **proposals** that are both persuasive and honest about effort and risk.

## Stakeholders and what they care about

| Stakeholder | Cares about | Give them |
|---|---|---|
| Business sponsor / executive | Outcomes, cost, time, risk | One-page summary, options with cost and benefit, recommendation |
| Product owner / business users | Features, usability, process fit | Flows, demos, prototypes |
| Finance | TCO, cash flow, ROI | Cost model with assumptions (lesson 4.2) |
| Security and compliance | Risk, data protection, regulation | Threat model, data flows, control mapping |
| Operations / SRE | Supportability, monitoring, on-call load | Deployment view, runbooks, SLOs |
| Developers | Clarity, feasibility, autonomy | Container/component views, ADRs, interfaces |
| Procurement / legal | Contracts, vendors, terms | Vendor comparison, exit clauses |

Map stakeholders by influence and interest; engage the high-influence ones early and often. Listen first: understanding their concerns usually changes the design for the better.

## Proposals and RFP responses

When responding to a **request for proposal** (RFP), the winning response:

1. **Shows understanding** of the client's problem in their words, not a generic product pitch.
2. **Proposes a solution** with a clear context/container view, how requirements are met (a compliance matrix answering each requirement: fully, partially, by configuration, by custom work, not supported), and key decisions.
3. **Explains delivery**: phases, milestones, team, client responsibilities, assumptions.
4. **Prices honestly** with effort estimates and explicit assumptions and exclusions.
5. **Addresses risks** and how you'll manage them.
6. **Differentiates**: why this approach and team.

Answering "fully compliant" to everything wins deals and loses projects; credibility comes from honest partial answers with workarounds.

## Estimating effort

Single-number estimates hide uncertainty. **Three-point estimates** (optimistic, most likely, pessimistic) for each work package give a range:

```python
import numpy as np

work = {  # optimistic, most likely, pessimistic (person-days)
    "discovery and design": (15, 20, 35),
    "web shop front end": (40, 60, 110),
    "ordering API": (35, 50, 90),
    "ERP integration": (20, 35, 100),         # unknown legacy API: wide range
    "payment integration": (8, 12, 25),
    "data migration": (10, 15, 40),
    "testing and hardening": (25, 35, 60),
    "deployment and hypercare": (10, 15, 25),
}
pert_mean = {k: (o + 4 * m + p) / 6 for k, (o, m, p) in work.items()}
print(f"sum of 'most likely': {sum(m for _, m, _ in work.values()):.0f} person-days")
print(f"sum of PERT means:    {sum(pert_mean.values()):.0f} person-days")

rng = np.random.default_rng(1)
sims = sum(rng.triangular(o, m, p, 100_000) for o, m, p in work.values())
p50, p80, p90 = np.percentile(sims, [50, 80, 90])
print(f"simulated total: P50 {p50:.0f}, P80 {p80:.0f}, P90 {p90:.0f} person-days")
biggest = max(work, key=lambda k: work[k][2] - work[k][0])
print(f"largest uncertainty: {biggest} -> reduce it with an early technical spike")
```

```text
sum of 'most likely': 242 person-days
sum of PERT means:    269 person-days
simulated total: P50 295, P80 321, P90 334 person-days
largest uncertainty: ERP integration -> reduce it with an early technical spike
```

Adding up "most likely" values underestimates, because overruns are bigger than underruns. (The simulation uses triangular distributions, whose means sit a little higher than PERT's weighted averages, so it comes out higher still.) Quote a range or a confidence level (for example P80), state assumptions, and reduce the biggest uncertainties early (a two-week spike on the ERP integration). Add contingency explicitly rather than padding every line.

## Presenting a recommendation

Structure for decision-makers: the problem and goal in one sentence; two or three options with benefits, costs and risks; your recommendation and why; what you need from them (decision, budget, people) and by when. Use one clear diagram, not ten. Anticipate objections and prepare answers.

## Common mistakes

- **One message for every audience.**
- **Engaging security and operations at the end.**
- **"Fully compliant" answers** that aren't true.
- **Single-point estimates** presented as commitments.
- **Recommendations without options**, which look like a sales pitch.

## Try it

Your sponsor asks for "the cost and date" of a new customer portal, and the ERP integration is still unclear. How do you answer?

Possible answer: give a range with assumptions rather than one number: for example "P50 about 4 months and 10 million roubles, P80 about 5 months and 12 million, assuming the ERP exposes usable order and invoice APIs; the biggest uncertainty is the ERP integration." Propose a 2-week technical spike to confirm the ERP interfaces and a firm estimate afterwards, and offer an option to launch a first version without invoices if the ERP work is harder than expected.

## Summary

- Tailor messages to each stakeholder's concerns, engage influential ones early, and listen first.
- Strong proposals show understanding, a clear solution, an honest compliance matrix, a delivery plan, transparent pricing, risks and differentiation.
- Estimate with three-point ranges and simulations, quote confidence levels with assumptions, reduce big uncertainties early, and present options with a recommendation.

## Key terms

- **Stakeholder map:** Stakeholders arranged by influence and interest.
- **RFP:** Request for proposal.
- **Compliance matrix:** Requirement-by-requirement response to an RFP.
- **Three-point estimate:** Optimistic, most likely and pessimistic values.
- **P80:** The value not exceeded with 80% probability.
- **Technical spike:** A short investigation to reduce uncertainty.
