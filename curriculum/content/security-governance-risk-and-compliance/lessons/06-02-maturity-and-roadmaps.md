---
title: Maturity and roadmaps
module: 6
position: 2
minutes: 35
objectives:
  - Assess programme maturity
  - Prioritise improvements
  - Build a multi-year security roadmap
skills: [security-governance-policy, security-risk-management]
sources:
  - title: "NIST CSF 2.0: profiles and tiers"
    url: https://www.nist.gov/cyberframework
  - title: "C2M2: Cybersecurity Capability Maturity Model (US DOE)"
    url: https://www.energy.gov/ceser/cybersecurity-capability-maturity-model-c2m2
  - title: "OWASP SAMM: Software Assurance Maturity Model"
    url: https://owaspsamm.org/
---

## Why this matters

Leaders ask: where are we, where should we be, and what will it take to get there? A **maturity assessment** gives a structured answer; a **roadmap** turns it into a sequenced, funded plan. Without them, security spending follows the latest incident or vendor pitch, and progress is impossible to show.

## Measuring maturity

Maturity models rate capabilities on a scale, typically 0–5: 0 non-existent, 1 initial (ad hoc), 2 repeatable (done, but informally), 3 defined (documented, consistent), 4 managed (measured), 5 optimising (continuously improved). NIST CSF 2.0 uses **profiles** (current and target outcomes) and **tiers** (partial, risk-informed, repeatable, adaptive); C2M2, OWASP SAMM and CMMI offer similar scales for different domains. The target isn't 5 everywhere; it's what the risk appetite and obligations require.

## Prioritising the gaps

Combine the size of each gap with the risk it addresses and the effort it takes:

```python
areas = [  # function, current, target, risk weight (from risk register: 1-5), effort (person-months)
    ("Govern: policies, roles, risk appetite", 2, 3, 3, 3),
    ("Identify: asset inventory", 1, 3, 4, 4),
    ("Identify: supplier risk", 1, 3, 3, 3),
    ("Protect: identity and MFA", 2, 4, 5, 5),
    ("Protect: vulnerability management", 2, 3, 4, 4),
    ("Detect: logging and monitoring", 1, 3, 4, 8),
    ("Respond: incident response plan and exercises", 1, 3, 4, 2),
    ("Recover: immutable backups and restore tests", 1, 4, 5, 3),
    ("Protect: awareness and phishing reporting", 2, 3, 3, 2),
]
scored = []
for name, cur, tgt, risk, effort in areas:
    value = (tgt - cur) * risk
    scored.append((value / effort, value, name, cur, tgt, effort))
scored.sort(reverse=True)
print(f"{'priority':>8} {'value/effort':>12} {'gap':>7}  area")
for rank, (ratio, value, name, cur, tgt, effort) in enumerate(scored, 1):
    print(f"{rank:8} {ratio:12.2f} {cur}->{tgt:<4}  {name} ({effort} pm)")

budget, plan, used = 12, [], 0
for ratio, value, name, cur, tgt, effort in scored:
    if used + effort <= budget:
        plan.append(name); used += effort
print(f"\nyear-1 plan within {budget} person-months ({used} used):")
for p in plan: print("  -", p)
```

```text
priority value/effort     gap  area
       1         5.00 1->4     Recover: immutable backups and restore tests (3 pm)
       2         4.00 1->3     Respond: incident response plan and exercises (2 pm)
       3         2.00 2->4     Protect: identity and MFA (5 pm)
       4         2.00 1->3     Identify: asset inventory (4 pm)
       5         2.00 1->3     Identify: supplier risk (3 pm)
       6         1.50 2->3     Protect: awareness and phishing reporting (2 pm)
       7         1.00 1->3     Detect: logging and monitoring (8 pm)
       8         1.00 2->3     Protect: vulnerability management (4 pm)
       9         1.00 2->3     Govern: policies, roles, risk appetite (3 pm)

year-1 plan within 12 person-months (12 used):
  - Recover: immutable backups and restore tests
  - Respond: incident response plan and exercises
  - Protect: identity and MFA
  - Protect: awareness and phishing reporting
```

Quick wins with high risk reduction (backups, incident response) come first, MFA and awareness fit too, and large efforts like centralised monitoring need more budget or a managed service. The score also pushed governance to the bottom, which shows its limits: basic governance (risk appetite, roles) is cheap and enables everything else, so judgement should override the formula there. Real prioritisation also considers dependencies (an asset inventory before monitoring coverage), regulatory deadlines and leadership priorities.

## The roadmap

A security roadmap typically covers 2–3 years in phases:

- **Phase 1 (0–6 months): foundations and quick wins.** Risk appetite approved; MFA everywhere for remote and admin access; immutable backups tested; incident response plan and tabletop; asset inventory started; critical policy set.
- **Phase 2 (6–18 months): build.** ISMS operating with internal audit; vulnerability management with SLAs; logging and detection (in-house SOC or MDR service); supplier risk process; awareness programme; certification or SOC 2 if needed.
- **Phase 3 (18–36 months): optimise.** Quantitative risk reporting, continuous control monitoring, zero-trust architecture, red team exercises, automation.

For each initiative: objective tied to risks, owner, budget, milestones, success metrics (lesson 3.3), and dependencies. Review it quarterly against progress and changing threats, and re-assess maturity yearly to show movement.

## Selling the roadmap

Present it in business terms: which top risks it reduces and by how much (quantitative where possible), which obligations it meets (contracts, regulations), and what happens if not funded. Offer options (minimum, recommended, accelerated), and show progress in every quarterly report.

## Common mistakes

- **Targeting level 5 everywhere.**
- **Roadmaps driven by tools** rather than risks and capabilities.
- **No dependencies or capacity planning**, so everything is "phase 1".
- **No metrics** to show progress.
- **Static roadmaps** never revised.

## Try it

After a maturity assessment, a 500-person logistics company is at tier 1–2 everywhere, has a budget for about two security staff plus some services, and must meet NIS2 obligations as an important entity in the EU. Outline year-1 priorities.

Possible answer: governance first because NIS2 makes management accountable: appoint an accountable executive, approve risk appetite and core policies, train the management body; set up incident reporting capability for NIS2 deadlines (24 h/72 h/1 month) with a retainer; quick technical wins: MFA for remote and admin access, immutable tested backups, patching of internet-facing systems, EDR with a managed detection and response service (cheaper than building a SOC); start asset inventory and supplier risk tiering (NIS2 supply chain requirements); a first risk assessment and gap analysis against NIS2 Article 21 measures; report progress quarterly to the board.

## Summary

- Maturity models (CSF profiles and tiers, C2M2, SAMM) measure where you are; targets follow risk appetite and obligations, not a perfect score.
- Prioritise gaps by risk reduction, effort, dependencies and deadlines.
- Build a phased, owned, funded roadmap with metrics, present it in business terms, and revise it regularly.

## Key terms

- **Maturity model:** A scale describing how well capabilities are established.
- **Current / target profile:** Present and desired outcomes (NIST CSF).
- **Tier:** CSF's characterisation of risk management rigour.
- **Gap analysis:** Comparing current and target states.
- **Roadmap:** A sequenced plan of initiatives over time.
- **Quick win:** A high-value, low-effort improvement.
