---
title: Initiating a project
module: 1
position: 3
minutes: 30
objectives:
  - Write a business case
  - Create a project charter
  - Identify and analyse stakeholders
skills: [project-planning-scheduling, project-stakeholder-leadership]
sources:
  - title: "Wikipedia: Project charter"
    url: https://en.wikipedia.org/wiki/Project_charter
  - title: "Wikipedia: Stakeholder analysis"
    url: https://en.wikipedia.org/wiki/Stakeholder_analysis
---

## Why this matters

Many failed projects were doomed on day one: no one agreed why they existed, what success looked like or who could make decisions. Initiation is short but decisive: it produces the **business case**, the **charter** and a map of **stakeholders**, the documents everything else refers back to.

## The business case

The business case answers: **why should we invest in this?**

- **Problem or opportunity**: "Order processing by email causes 12% errors and 2-day delays."
- **Options**, including doing nothing: build in-house, buy SaaS, improve the current process.
- **Benefits**, measurable: fewer errors, faster orders, staff time saved.
- **Costs**: one-off (licences, development, migration, training) and running (subscriptions, support).
- **Risks** and key assumptions.
- **Recommendation.**

A simple comparison of options:

```python
options = {   # roubles; 3-year view
    "do nothing":     {"one_off": 0,         "yearly_cost": 0,       "yearly_benefit": 0},
    "buy SaaS":       {"one_off": 1_800_000, "yearly_cost": 900_000, "yearly_benefit": 3_100_000},
    "build in-house": {"one_off": 6_500_000, "yearly_cost": 700_000, "yearly_benefit": 3_400_000},
}
rate = 0.15                                              # discount rate (cost of capital)
for name, o in options.items():
    npv = -o["one_off"] + sum((o["yearly_benefit"] - o["yearly_cost"]) / (1 + rate) ** y for y in (1, 2, 3))
    yearly_net = o["yearly_benefit"] - o["yearly_cost"]
    payback = o["one_off"] / yearly_net if yearly_net > 0 else float("inf")
    print(f"{name:15} NPV over 3 years {npv:>12,.0f} | payback " + (f"{payback:.1f} years" if payback != float("inf") else "never"))
```

```text
do nothing      NPV over 3 years            0 | payback never
buy SaaS        NPV over 3 years    3,223,095 | payback 0.8 years
build in-house  NPV over 3 years     -335,292 | payback 2.4 years
```

**Net present value (NPV)** discounts future money (a rouble next year is worth less than one today); **payback period** says how long until the investment is recovered. Here SaaS wins on both, even though in-house brings slightly larger yearly benefits: in-house costs so much up front that its NPV is still negative after three years. Numbers like these support, not replace, judgement about risk and strategy.

## The project charter

The **charter** formally authorises the project and gives the PM authority. One or two pages, signed by the sponsor:

| Section | Example |
|---|---|
| Purpose and objectives | Launch online ordering in 40 stores; cut order errors from 12% to under 2% |
| Success criteria | Measurable, with dates |
| High-level scope | In: web ordering, payment, store dashboard. Out: delivery logistics |
| Milestones | Pilot in 3 stores by May; full rollout by September |
| Budget | 9.5 million roubles including 10% contingency |
| Key risks and assumptions | Payment provider integration available by March |
| Roles | Sponsor, PM, product owner, key stakeholders |
| Authority | PM may reallocate up to 5% of budget between work packages |

## Stakeholders

A **stakeholder** is anyone who affects or is affected by the project: sponsor, users, store managers, IT operations, security, finance, vendors, customers, regulators. Identify them early, then analyse each one's **interest** and **influence (power)** with a **power–interest grid**:

| | Low interest | High interest |
|---|---|---|
| **High power** | Keep satisfied (CFO) | Manage closely (sponsor, head of operations) |
| **Low power** | Monitor (other departments) | Keep informed (store staff, end users) |

Record each stakeholder's needs, concerns and preferred communication in a **stakeholder register**. Resistant high-power stakeholders need early, personal engagement.

## Common mistakes

- **No measurable success criteria** ("improve ordering").
- **Skipping "do nothing"** as an option.
- **A charter nobody signs**, so authority is unclear.
- **Forgetting stakeholders** such as security, legal or support, who later block the launch.
- **Counting benefits that won't be measured.**

## Try it

Write three measurable success criteria for a project "Introduce self-service password reset for 2 000 employees".

Possible answer: (1) by 30 June, 90% of employees enrolled in self-service reset; (2) password-related help-desk tickets reduced by at least 60% within three months of launch; (3) average time to regain access below 5 minutes, with no increase in account-takeover incidents.

## Summary

- The business case justifies the investment by comparing options, including doing nothing, with costs, benefits, NPV and payback.
- The charter authorises the project with objectives, measurable success criteria, scope, milestones, budget and authority.
- Identify stakeholders early, analyse power and interest, and engage them accordingly.

## Key terms

- **Business case:** The justification for investing in a project.
- **Net present value (NPV):** Discounted sum of future cash flows minus investment.
- **Payback period:** Time to recover the investment.
- **Project charter:** The document that authorises a project.
- **Stakeholder:** Anyone who affects or is affected by the project.
- **Power–interest grid:** A tool for prioritising stakeholders.
