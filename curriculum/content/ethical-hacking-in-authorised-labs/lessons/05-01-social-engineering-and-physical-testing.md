---
title: Social engineering and physical testing
module: 5
position: 1
minutes: 35
objectives:
  - Plan ethical phishing simulations
  - Describe physical testing safely
  - Measure and improve awareness
skills: [pentest-planning]
sources:
  - title: "NCSC: Phishing attacks, defending your organisation"
    url: https://www.ncsc.gov.uk/guidance/phishing
  - title: "NIST SP 800-50 Rev. 1: Building a cybersecurity and privacy learning program"
    url: https://csrc.nist.gov/pubs/sp/800/50/r1/final
  - title: "Social-Engineer.org framework"
    url: https://www.social-engineer.org/framework/general-discussion/
---

## Why this matters

Many breaches start with a person, not a server: a convincing email, a phone call to the help desk, a visitor who follows someone through a door. Social engineering and physical tests show how well people and processes resist manipulation. They're also the most sensitive kind of testing, because they involve real employees who haven't consented individually, so they need extra care to be **ethical, legal and useful**, improving processes rather than shaming people.

## Phishing simulations

A good simulation tests whether controls and people work together: does the email gateway catch it, do users report it, does the SOC respond?

- **Agree scope and guardrails** with leadership, HR and legal: who is targeted, what themes are off limits (bonuses, layoffs, health, personal tragedies), how data is handled.
- **Realistic but fair** pretexts based on actual threats (shared document notifications, delivery notices), using look-alike domains registered for the test.
- **Measure the right things**: report rate and time to first report matter more than click rate.
- **No individual blame**: results go to awareness training and process improvement; anyone who clicks gets immediate, friendly training.
- **Never collect real passwords**: landing pages should record that a submission happened, not what was typed.

## Analysing campaign results

The example summarises results from a simulation across departments, focusing on reporting as well as clicking:

```python
from statistics import median
results = {  # department: (targets, opened, clicked, submitted form, reported, minutes to first report)
    "Finance": (40, 31, 9, 4, 18, 6), "Sales": (60, 52, 21, 11, 9, 47),
    "IT": (25, 20, 2, 0, 19, 3), "Warehouse": (35, 14, 6, 3, 0, None),
}
print(f"{'dept':10} {'click %':>8} {'submit %':>9} {'report %':>9} {'first report':>13}")
for d, (n, opened, clicked, submitted, reported, first) in results.items():
    print(f"{d:10} {clicked / n:8.0%} {submitted / n:9.0%} {reported / n:9.0%} {('%d min' % first) if first else 'nobody':>13}")
tot = [sum(v[i] for v in results.values()) for i in range(5)]
print(f"{'overall':10} {tot[2] / tot[0]:8.0%} {tot[3] / tot[0]:9.0%} {tot[4] / tot[0]:9.0%} "
      f"{'median %d min' % median(v[5] for v in results.values() if v[5]):>13}")
```

```text
dept        click %  submit %  report %  first report
Finance         22%       10%       45%         6 min
Sales           35%       18%       15%        47 min
IT               8%        0%       76%         3 min
Warehouse       17%        9%        0%        nobody
overall         24%       11%       29%  median 6 min
```

IT and Finance reported quickly (a fast first report lets the SOC block a real campaign within minutes); Sales clicked most; nobody in the Warehouse reported, perhaps because they rarely use email or don't know how to report. The useful recommendations are about process: a one-click report button, training targeted at Sales, a reporting channel for shift workers, and faster blocking, not naming individuals.

## Physical and phone testing

- **Physical**: tailgating, badge cloning tests, unlocked rooms, unattended devices, dumpster diving for documents. Carry the signed authorisation letter and emergency contacts; never force locks or damage property unless explicitly agreed; stop if security staff or police intervene and show your letter.
- **Vishing** (phone): calls to the help desk to test identity verification for password resets, a technique used in several high-profile intrusions. Record only as legally permitted.
- **Safety first**: no actions that could cause panic, injury or legal trouble for employees.

## Common mistakes

- **Cruel or manipulative pretexts** that damage trust.
- **Publishing individual results** or punishing clickers.
- **Collecting real credentials** on landing pages.
- **Physical testing without a letter** or with unclear scope (wrong building).
- **Measuring only clicks**, ignoring reporting and response.

## Try it

Leadership wants a phishing test announcing "2027 salary increases: check your new salary" to see who clicks. How do you respond?

Possible answer: advise against it: salary and bonus themes cause real distress and resentment, damage trust in internal communications and are commonly excluded by HR policies. Propose a realistic alternative used by real attackers (a shared file notification or an MFA reset prompt), agreed with HR, measuring report rates and SOC response as well as clicks, with immediate supportive training for those who click.

## Summary

- Social engineering and physical tests examine how people and processes resist manipulation, with extra ethical care.
- Phishing simulations need agreed guardrails, fair pretexts, no credential capture, and metrics centred on reporting and response.
- Physical and phone tests require authorisation letters, clear scope and safety; results should improve processes, not blame people.

## Key terms

- **Social engineering:** Manipulating people into actions or disclosures.
- **Phishing simulation:** An authorised fake phishing campaign to measure and train.
- **Pretext:** The invented scenario used in social engineering.
- **Tailgating:** Following an authorised person through a secure door.
- **Vishing:** Voice phishing over the phone.
