---
title: Assessing risk
module: 2
position: 1
minutes: 40
objectives:
  - Identify assets, threats and vulnerabilities
  - Score risks qualitatively
  - Estimate risk quantitatively with ranges
skills: [security-risk-management]
sources:
  - title: "NIST SP 800-30 Rev. 1: Guide for conducting risk assessments"
    url: https://csrc.nist.gov/pubs/sp/800/30/r1/final
  - title: "ISO/IEC 27005:2022 Guidance on managing information security risks"
    url: https://www.iso.org/standard/80585.html
  - title: "The FAIR Institute: Factor Analysis of Information Risk"
    url: https://www.fairinstitute.org/
---

## Why this matters

There's never enough money or time to fix everything, so you must decide what matters most. A **risk assessment** answers: what could go wrong, how likely is it, how bad would it be, and how sure are we? Done well, it gives leadership a defensible basis for spending and accepting risk. Done badly (endless spreadsheets of "medium" risks), it's paperwork that changes nothing.

## The building blocks

- **Assets**: what you need to protect: information (customer data, source code, financial records), services (the online shop, payroll), systems, people and reputation. Value them by impact on confidentiality, integrity and availability.
- **Threats**: who or what could cause harm: ransomware groups, insiders, fraudsters, competitors, nation-state actors, accidents, natural events, supplier failure. Threat intelligence (sector reports, national CERTs, MITRE ATT&CK) says what's actually happening.
- **Vulnerabilities**: weaknesses threats can exploit: unpatched systems, weak authentication, untrained staff, single points of failure.
- **Existing controls** reduce likelihood or impact.
- **Risk** = a threat exploiting a vulnerability to harm an asset, characterised by **likelihood** and **impact**.

Write risks as scenarios: "Ransomware encrypts production servers via a phishing email, stopping order processing for days" is assessable; "hackers" is not.

## Qualitative scoring

A 5×5 matrix with defined scales is the most common method:

```python
LIKELIHOOD = {1: "rare (< once in 10 years)", 2: "unlikely (once in 5-10 years)", 3: "possible (once in 1-5 years)", 4: "likely (yearly)", 5: "almost certain (several times a year)"}
IMPACT = {1: "negligible (< 0.5M RUB)", 2: "minor (0.5-5M)", 3: "moderate (5-50M)", 4: "major (50-500M or regulator action)", 5: "severe (> 500M, threat to the business)"}

def level(score):
    return "critical" if score >= 20 else "high" if score >= 12 else "medium" if score >= 6 else "low"

risks = [
    ("R-01", "Ransomware via phishing stops order processing", 4, 4),
    ("R-02", "Customer database leaked through vulnerable web app", 3, 5),
    ("R-03", "Key supplier (payment gateway) outage for a day", 3, 3),
    ("R-04", "Laptop with unencrypted client files stolen", 2, 3),
    ("R-05", "Data centre fire", 1, 5),
    ("R-06", "Insider exports sales leads before resigning", 3, 2),
]
print(f"{'id':5} {'L':>2} {'I':>2} {'score':>5}  {'level':8} scenario")
for rid, text, l, i in sorted(risks, key=lambda r: -r[2] * r[3]):
    print(f"{rid:5} {l:2} {i:2} {l * i:5}  {level(l * i):8} {text}")

print("\nheat map (rows: impact 5->1, columns: likelihood 1->5)")
for imp in range(5, 0, -1):
    row = []
    for lik in range(1, 6):
        ids = [r[0] for r in risks if r[2] == lik and r[3] == imp]
        row.append(",".join(ids) if ids else ".")
    print(f"I{imp} " + " ".join(f"{c:^11}" for c in row))
```

```text
id     L  I score  level    scenario
R-01   4  4    16  high     Ransomware via phishing stops order processing
R-02   3  5    15  high     Customer database leaked through vulnerable web app
R-03   3  3     9  medium   Key supplier (payment gateway) outage for a day
R-04   2  3     6  medium   Laptop with unencrypted client files stolen
R-06   3  2     6  medium   Insider exports sales leads before resigning
R-05   1  5     5  low      Data centre fire

heat map (rows: impact 5->1, columns: likelihood 1->5)
I5    R-05          .         R-02          .           .     
I4      .           .           .         R-01          .     
I3      .         R-04        R-03          .           .     
I2      .           .         R-06          .           .     
I1      .           .           .           .           .
```

Qualitative scoring is quick and good for communication, but has known weaknesses: scales mean different things to different people unless anchored with numbers (as above), multiplication of ordinal scores isn't mathematically meaningful, and very different risks get the same score (the stolen laptop R-04 and the insider R-06 both score 6), while a rare but potentially business-ending fire (R-05) ranks below both.

## Quantitative estimation

**Quantitative** methods such as **FAIR** express risk in money with ranges, which is what executives use for other decisions. Estimate the frequency of loss events per year and the loss per event as ranges (with experts' calibrated estimates and data), then simulate:

```python
import numpy as np

rng = np.random.default_rng(2026)
years = 100_000

def lognormal_from_range(low, high, size):
    """Lognormal with 90% of values between low and high (a common way to encode expert ranges)."""
    mu = (np.log(low) + np.log(high)) / 2
    sigma = (np.log(high) - np.log(low)) / (2 * 1.645)
    return rng.lognormal(mu, sigma, size)

def simulate(freq_per_year, loss_low, loss_high):
    events = rng.poisson(freq_per_year, years)
    losses = np.zeros(years)
    for k in range(1, events.max() + 1):
        has = events >= k
        losses[has] += lognormal_from_range(loss_low, loss_high, has.sum())
    return losses

scenarios = {
    "R-01 ransomware (current controls)": (0.30, 20e6, 300e6),
    "R-01 ransomware (with EDR + immutable backups)": (0.12, 5e6, 60e6),
    "R-02 database leak": (0.15, 30e6, 800e6),
}
print(f"{'scenario':48} {'expected loss/yr':>17} {'P(loss > 100M)':>15} {'1-in-20 year loss':>18}")
for name, (f, lo, hi) in scenarios.items():
    loss = simulate(f, lo, hi)
    print(f"{name:48} {loss.mean() / 1e6:14.1f} M  {np.mean(loss > 100e6):14.1%} {np.percentile(loss, 95) / 1e6:15.0f} M")
```

```text
scenario                                          expected loss/yr  P(loss > 100M)  1-in-20 year loss
R-01 ransomware (current controls)                         32.1 M           11.4%             186 M
R-01 ransomware (with EDR + immutable backups)              2.7 M            0.1%              20 M
R-02 database leak                                         37.9 M            9.6%             239 M
```

Now the question "is EDR plus immutable backups worth 15 million roubles a year?" has an answer: it reduces expected ransomware loss from about 32 to about 3 million a year, roughly twice its cost, and cuts the chance of a year with more than 100 million in losses from about 11% to almost nothing. The numbers are only as good as the estimates, so record assumptions and sources, use ranges rather than false precision, and revisit as data arrives (incident history, insurance data, industry loss reports).

## Running the assessment

- Involve business owners (they know impact) and technical staff (they know vulnerabilities).
- Use workshops with prepared scenarios, not blank sheets.
- Assess **inherent** risk (without controls) and **residual** risk (with current controls), or at least residual.
- Repeat at least yearly and after major changes (new product, acquisition, cloud migration, serious incident).
- In Russia, FSTEC methodology (the 2021 method for assessing security threats) is required for threat models of state and certain regulated systems; the principles are similar.

## Common mistakes

- **Vague risks** ("cyber attack") that can't be scored or treated.
- **Unanchored scales**, so "likely" means different things to different people.
- **Everything is medium**, with no prioritisation.
- **Precise-looking numbers** without stated assumptions.
- **Assessment as a one-off project** instead of a recurring process.

## Try it

Write two risk scenarios for a regional hospital's IT and score them on the 5×5 scale above, explaining your choices.

Possible answer: (1) "Ransomware via a compromised remote access account encrypts the hospital information system, forcing manual operation for 3–7 days": likelihood 4 (healthcare is heavily targeted; peers are hit regularly), impact 5 (patient safety risk, regulator action, large recovery costs) → 20, critical. (2) "Medical imaging archive unavailable for 4 hours due to storage failure": likelihood 3 (hardware failures every few years), impact 2 (delays, workarounds exist) → 6, medium. Anchors: sector incident data, the hospital's own outage history, and costs estimated with finance.

## Summary

- Risks combine assets, threats, vulnerabilities and existing controls; write them as concrete scenarios.
- Qualitative 5×5 scoring with anchored scales is quick for prioritisation and communication, with known limits.
- Quantitative methods (FAIR, Monte Carlo) express risk as loss ranges for cost–benefit decisions; record assumptions and repeat assessments regularly.

## Key terms

- **Asset:** Anything of value to protect.
- **Threat:** A potential cause of harm.
- **Vulnerability:** A weakness that can be exploited.
- **Likelihood / impact:** How probable / how harmful a risk event is.
- **Inherent / residual risk:** Risk before / after controls.
- **FAIR:** Factor Analysis of Information Risk, a quantitative model.
