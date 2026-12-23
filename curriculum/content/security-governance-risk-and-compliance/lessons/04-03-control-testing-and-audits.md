---
title: Control testing and audits
module: 4
position: 3
minutes: 40
objectives:
  - Design and test controls
  - Prepare evidence for audits
  - Handle findings and corrective actions
skills: [compliance-audit]
sources:
  - title: "ISO 19011:2018 Guidelines for auditing management systems"
    url: https://www.iso.org/standard/70017.html
  - title: "IIA: Global Internal Audit Standards"
    url: https://www.theiia.org/en/standards/
  - title: "NIST SP 800-53A Rev. 5: Assessing security and privacy controls"
    url: https://csrc.nist.gov/pubs/sp/800/53/a/r5/final
---

## Why this matters

A control that exists on paper but isn't followed is worse than none, because everyone believes they're protected. Testing checks that controls are **designed** properly and **operate** as intended; audits (internal and external) give independent assurance to leadership, customers and regulators. Preparing well turns audits from stressful events into routine confirmations, and findings into genuine improvements.

## Describing a control

A testable control states: **what** is done, **who** does it, **how often**, **what evidence** it leaves, and **which risk** it addresses. "Access is reviewed" is not testable; "Each quarter, system owners review all user accounts of in-scope applications against HR records and revoke unneeded access within 5 working days; reviews are recorded in the access review tool" is.

## Design and operating effectiveness

- **Design effectiveness**: if performed as described, would the control address the risk? (Walkthrough: follow one instance end to end.)
- **Operating effectiveness**: was it actually performed consistently over the period? (Sample instances and check the evidence.)

Testing methods, from weakest to strongest: **inquiry** (ask), **observation** (watch), **inspection** (examine records), **re-performance** (do it again and compare).

## Sampling

Auditors can't check every instance, so they sample. For a control operating many times, a sample of 25–60 with zero or one allowed exception is typical; the statistics behind it:

```python
from math import comb

def prob_pass(population_error_rate, sample, allowed=0):
    """Probability a sample shows at most `allowed` exceptions (large population, binomial)."""
    p = population_error_rate
    return sum(comb(sample, k) * p**k * (1 - p) ** (sample - k) for k in range(allowed + 1))

print("chance the control 'passes' testing although it fails in this share of cases:")
print(f"{'true failure rate':>18} " + " ".join(f"n={n:<3}" for n in (10, 25, 40, 60)))
for rate in (0.02, 0.05, 0.10, 0.20):
    print(f"{rate:>18.0%} " + " ".join(f"{prob_pass(rate, n):5.0%}" for n in (10, 25, 40, 60)))

# smallest sample giving 90% confidence the failure rate is below a tolerable rate, if no exceptions are found
for tolerable in (0.10, 0.05):
    n = next(n for n in range(1, 500) if prob_pass(tolerable, n) <= 0.10)
    print(f"to be 90% confident the failure rate is below {tolerable:.0%} with zero exceptions: sample at least {n}")
```

```text
chance the control 'passes' testing although it fails in this share of cases:
 true failure rate n=10  n=25  n=40  n=60 
                2%   82%   60%   45%   30%
                5%   60%   28%   13%    5%
               10%   35%    7%    1%    0%
               20%   11%    0%    0%    0%
to be 90% confident the failure rate is below 10% with zero exceptions: sample at least 22
to be 90% confident the failure rate is below 5% with zero exceptions: sample at least 45
```

A sample of 10 lets a control that fails 10% of the time pass about a third of the time; 22 instances with no exceptions are needed for 90% confidence that the failure rate is under 10% (a common sample of 25 gives about 93%), and 45 for under 5%. Select samples **randomly** across the whole period, not the examples the control owner picks.

## Evidence

Good evidence is **relevant** (shows the control), **reliable** (system-generated beats a screenshot from an interested party), **complete** (the population, not just samples) and **dated**. Examples: access review exports with reviewer and date, change tickets with approvals, backup restore test reports, training completion reports, vulnerability scan reports with remediation tickets. Automate collection where possible (lesson 6.1), and keep an **evidence library** organised by control so audits are a matter of retrieval.

## Audits

- **Internal audit**: planned programme covering the ISMS scope; auditors independent of the area they audit.
- **External**: certification (ISO 27001), attestation (SOC 2), regulatory inspections (Roskomnadzor, FSTEC, national NIS2 authorities), customer audits.
- Flow: planning and scope → document review → interviews and walkthroughs → testing samples → findings → report.

**Findings** are classified (major nonconformity, minor nonconformity, observation / opportunity for improvement in ISO terms). For each, run a **corrective action**: contain the immediate issue, find the **root cause** (why did access reviews stop? the owner left and nobody was reassigned), fix the cause (assign by role, add a reminder and monitoring), and verify it works. Track to closure with dates.

## Common mistakes

- **Untestable control descriptions.**
- **Evidence created the week before the audit.**
- **Control owners choosing the samples.**
- **Fixing the symptom** (doing the missed review) without the root cause.
- **Treating auditors as adversaries** instead of a source of independent insight.

## Try it

During testing of "quarterly privileged access reviews", you find that 2 of 4 quarters have no review records, and the other 2 were done by the same administrators whose access was being reviewed. What are the findings and corrective actions?

Possible answer: two findings: (1) operating effectiveness failure: reviews not performed in half the period (likely a nonconformity); (2) design weakness: lack of segregation of duties, as people reviewed their own privileged access. Corrective actions: perform an immediate review of all privileged accounts by an independent reviewer (manager or security), revoke unneeded access; root cause analysis (no assigned owner? no tooling or reminders?); redesign the control (reviews by managers or security with the PAM tool's reports, automatic reminders, evidence stored centrally); monitor completion monthly and retest next quarter.

## Summary

- Describe controls testably (what, who, when, evidence, risk) and test both design and operating effectiveness by inquiry, observation, inspection and re-performance.
- Sample randomly with sizes that give real confidence; small samples let failing controls pass.
- Keep reliable, dated, system-generated evidence; handle findings with containment, root cause analysis, corrective action and verification.

## Key terms

- **Design effectiveness:** Whether a control, as designed, addresses the risk.
- **Operating effectiveness:** Whether a control actually worked over a period.
- **Walkthrough:** Following one instance of a process end to end.
- **Sample:** A subset of control instances tested.
- **Nonconformity:** Failure to meet a requirement (major or minor).
- **Corrective action:** Steps eliminating the cause of a nonconformity.
