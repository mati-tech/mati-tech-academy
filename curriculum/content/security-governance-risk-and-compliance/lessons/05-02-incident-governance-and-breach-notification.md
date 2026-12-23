---
title: Incident governance and breach notification
module: 5
position: 2
minutes: 35
objectives:
  - Define incident roles and escalation
  - Meet notification deadlines
  - Learn from incidents
skills: [compliance-audit, security-governance-policy]
sources:
  - title: "NIST SP 800-61 Rev. 3: Incident response recommendations and considerations"
    url: https://csrc.nist.gov/pubs/sp/800/61/r3/final
  - title: "EDPB Guidelines 9/2022 on personal data breach notification under GDPR"
    url: https://www.edpb.europa.eu/our-work-tools/our-documents/guidelines/guidelines-92022-personal-data-breach-notification-under_en
  - title: "NKTsKI (National Coordination Centre for Computer Incidents)"
    url: https://safe-surf.ru/
---

## Why this matters

Technical incident response (detecting, containing, eradicating) is covered in the security operations course. Governance is about everything around it: who decides to shut down a production system, who talks to customers and regulators, when the board is told, how legal deadlines are met, and how the organisation learns. Poor governance turns a contained incident into a crisis: missed notification deadlines, contradictory public statements, executives finding out from the news.

## Severity and escalation

Agree severity levels in advance with clear criteria and who must be involved:

```python
def classify(personal_data_records, systems_down_hours, customer_facing, regulated_data, public_attention):
    score = 0
    score += 3 if personal_data_records > 10_000 else 2 if personal_data_records > 100 else 1 if personal_data_records > 0 else 0
    score += 3 if systems_down_hours > 24 else 2 if systems_down_hours > 4 else 1 if systems_down_hours > 0 else 0
    score += 1 if customer_facing else 0
    score += 2 if regulated_data else 0                  # card data, health data, CII
    score += 2 if public_attention else 0
    sev = "SEV1 (crisis)" if score >= 6 else "SEV2 (major)" if score >= 2 else "SEV3 (minor)"
    escalate = {"SEV1 (crisis)": "CEO + crisis team + legal + DPO + comms; board informed same day",
                "SEV2 (major)": "CISO + business owner + legal/DPO assessment of notification",
                "SEV3 (minor)": "security team; reported in monthly metrics"}[sev]
    return score, sev, escalate

cases = {
    "phishing click, credentials reset, no access found": (0, 0, False, False, False),
    "lost unencrypted laptop with 300 customer records": (300, 0, False, False, False),
    "ransomware on order system, 30 h outage": (0, 30, True, False, True),
    "web app leak of 50,000 customer records incl. card data": (50_000, 0, True, True, True),
}
for name, args in cases.items():
    score, sev, esc = classify(*args)
    print(f"{name:56} score {score:2} -> {sev:13} | {esc}")
```

```text
phishing click, credentials reset, no access found       score  0 -> SEV3 (minor)  | security team; reported in monthly metrics
lost unencrypted laptop with 300 customer records        score  2 -> SEV2 (major)  | CISO + business owner + legal/DPO assessment of notification
ransomware on order system, 30 h outage                  score  6 -> SEV1 (crisis) | CEO + crisis team + legal + DPO + comms; board informed same day
web app leak of 50,000 customer records incl. card data  score  8 -> SEV1 (crisis) | CEO + crisis team + legal + DPO + comms; board informed same day
```

Real criteria come from the organisation's risk appetite and the regulations that apply; the point is that the decision is made in calm times, not at 3 a.m.

## Roles

- **Incident commander**: runs the response, decides priorities, keeps the timeline.
- **Technical leads**: investigate and contain.
- **Crisis team / executive sponsor**: business decisions (shutting systems, paying for outside help; ransom decisions involve legal advice and law enforcement, and payments may be illegal for sanctioned groups).
- **Legal and DPO**: notification duties, privilege, contracts, evidence preservation.
- **Communications**: staff, customers, partners, media, with one consistent message.
- **Scribe**: records decisions and times; regulators and courts will ask.

Pre-arrange outside help: incident response retainer, legal counsel, forensic firm, insurer's hotline (many policies require using approved providers and prompt notice).

## Notification duties

Map them in advance (lesson 4.1 for personal data; lesson 4.2 for NIS2, DORA, 187-FZ) into a **notification matrix**: event type → who must be told (regulator, CERT/GosSOPKA, customers, card brands via the acquiring bank, insurer, affected individuals, law enforcement) → deadline → owner → template. Notify on time with what you know, mark it preliminary, and update; late but complete is usually worse than timely and partial.

## Learning from incidents

Hold a **post-incident review** within a couple of weeks for significant incidents: timeline, what worked, what didn't, root causes and contributing factors (technical, process, people, governance), and actions with owners and dates. Feed results into the risk register (did a known risk materialise? was likelihood underestimated?), controls, training and the board report. Blameless reviews (lesson 3.2) surface the real causes.

## Common mistakes

- **No pre-agreed severity criteria**, so escalation depends on who's on call.
- **Lawyers involved too late** for notification and evidence decisions.
- **Multiple people talking to the press.**
- **Missing deadlines** while waiting for full facts.
- **Reviews that produce actions nobody tracks.**

## Try it

Draft the first hour of governance actions after the SOC reports at 22:00 that customer database records are being sold on a forum.

Possible answer: incident commander declared, severity assessed (likely SEV1: personal data, public exposure); crisis team called (CISO, CEO or delegate, legal, DPO, communications, product owner); scribe starts the decision log; technical team verifies the sample (is it genuine? which system? how many records?) while preserving evidence; legal/DPO start the notification clock (24 h to Roskomnadzor under 152-FZ, 72 h under GDPR if EU data, card brands via the acquirer if card data), prepare a preliminary notification; communications prepares holding statements for customers and media; insurer and incident response retainer contacted; next update set for 23:00.

## Summary

- Define severity criteria and escalation paths in advance, tied to risk appetite and regulations.
- Assign incident roles (commander, technical leads, crisis team, legal/DPO, communications, scribe) and pre-arrange outside help.
- Keep a notification matrix and notify on time with preliminary information; review incidents blamelessly and feed lessons into risks and controls.

## Key terms

- **Incident commander:** The person leading the response.
- **Severity level:** A classification driving escalation.
- **Crisis team:** Executives making business decisions in a major incident.
- **Notification matrix:** Who must be told what, by when, by whom.
- **Post-incident review:** A structured review of an incident and lessons.
