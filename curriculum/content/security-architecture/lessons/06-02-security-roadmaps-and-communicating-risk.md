---
title: Security roadmaps and communicating risk
module: 6
position: 2
minutes: 30
objectives:
  - Build a security architecture roadmap
  - Communicate risk to executives and engineers
  - Measure architecture progress
skills: [security-architecture-assurance]
sources:
  - title: "NIST CSF 2.0: Creating and using organizational profiles"
    url: https://www.nist.gov/cyberframework
  - title: "Douglas Hubbard and Richard Seiersen: How to Measure Anything in Cybersecurity Risk"
    url: https://www.howtomeasureanything.com/cybersecurity/
  - title: "UK NCSC: Cyber security toolkit for boards"
    url: https://www.ncsc.gov.uk/collection/board-toolkit
---

## Why this matters

A brilliant target architecture that nobody funds changes nothing. Security architects must turn designs into a roadmap that fits budgets and other priorities, explain risk so that leaders can make real decisions, and show progress over years. Executives don't need to know what mTLS is; they need to know which business outcomes are at risk, what it costs to reduce that risk, and what happens if they don't.

## Building a roadmap

1. **Current and target profiles**: where you are and where you need to be (NIST CSF profiles, maturity levels per capability).
2. **Gaps** turned into initiatives with outcomes, not tools ("all admin access phishing-resistant and just-in-time" rather than "buy a PAM product").
3. **Prioritise** by risk reduction per effort (lesson 6.1), dependencies (identity before zero trust, logging before detection), regulatory deadlines, and business plans (a new product launch, a cloud migration you can ride along with).
4. **Sequence in horizons**: now (0–6 months), next (6–18), later (18–36); quick wins early to build credibility.
5. **Resource and own**: each initiative with a sponsor, owner, budget and teams involved.
6. **Review** quarterly as threats, incidents and business change.

## Talking to executives

- **Business language**: "a ransomware attack could stop appointments for 5–10 days and expose 2 million patients' records" rather than "our AD tiering is immature".
- **Ranges and probabilities** where you can (GRC course lesson 2.1), with honest uncertainty.
- **Options**: what each funding level buys and what residual risk remains, so the decision is theirs.
- **Benchmarks and context**: incidents at peers, regulatory expectations, insurance requirements.
- **One page**: top risks, roadmap status, key metrics, decisions needed.

## Talking to engineers

- Explain **why** (attack paths, incidents), not only what.
- Provide **paved roads** and help, not mandates without support.
- Be specific about requirements and timelines; listen to constraints.
- Celebrate teams that adopt patterns; publish metrics transparently.

## Measuring progress

Prefer outcome and coverage metrics over activity counts:

| Area | Metric |
|---|---|
| Identity | % of accounts with phishing-resistant MFA; % of admin access just-in-time; number of standing privileged accounts |
| Data | % of restricted data stores with field-level encryption and dedicated keys |
| Cloud | Guardrail violations per month; % of workloads on landing zone; static keys remaining |
| Detection | % of priority ATT&CK techniques with tested detections; mean time to detect in exercises |
| Resilience | % of critical services with tested restore within RTO |
| Third parties | % of supplier access via ZTNA; critical suppliers assessed |
| Reviews | % of high-risk changes reviewed before launch; open exceptions past expiry |

Report trends and link them to the top risks: "patient-record theft risk reduced: MFA coverage of doctors 20% → 85%; bulk-access detection live".

## Common mistakes

- **Tool-based roadmaps** that don't say what improves.
- **Fear-based messaging** that loses credibility.
- **Too many priorities**, all labelled critical.
- **Metrics nobody acts on.**
- **Ignoring business timing**, missing the chance to fund security inside bigger projects.

## Try it

Write a three-sentence message to Zdorovo's CEO asking for funding for the first 90 days of the plan from lesson 6.1.

Possible answer: "Our biggest risks are a phished doctor account being used to download patient records, and a ransomware attack through our IT supplier that could also destroy our backups; either could stop consultations for days and bring regulatory penalties and lost trust. For about three months of a three-person team (plus licences for passkeys and an MDR service), we can make admin access phishing-resistant, start passkeys for doctors, protect backups so they can't be deleted, and restrict supplier access, cutting our estimated risk substantially. I'd like your approval this month, and I'll report progress with clear metrics every month."

## Summary

- Build roadmaps from current and target profiles, framed as outcomes, prioritised by risk, dependencies, regulation and business timing, and sequenced in horizons.
- Communicate in business terms with ranges and options to executives, and with reasons, paved roads and specifics to engineers.
- Measure outcomes and coverage (MFA, encryption, guardrails, detections, tested restores, supplier access, reviews) and link them to top risks.

## Key terms

- **Security roadmap:** A sequenced plan of security initiatives.
- **Current / target profile:** Present and desired security outcomes.
- **Horizon planning:** Grouping initiatives into now, next and later.
- **Outcome metric:** A measure of results rather than activity.
- **Residual risk:** Risk remaining after controls.
