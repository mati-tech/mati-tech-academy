---
title: Communication and lessons learned
module: 4
position: 3
minutes: 30
objectives:
  - Communicate during incidents
  - Meet legal and notification duties
  - Run blameless post-incident reviews
skills: [incident-response-handling]
sources:
  - title: "GDPR Article 33: Notification of a personal data breach"
    url: https://gdpr-info.eu/art-33-gdpr/
  - title: "Google SRE book: Postmortem culture"
    url: https://sre.google/sre-book/postmortem-culture/
  - title: "Federal Law 152-FZ on Personal Data (Russian)"
    url: https://www.consultant.ru/document/cons_doc_LAW_61801/
---

## Why this matters

Technical response is only half of an incident. Leaders need decisions, staff need instructions, customers and regulators may need to be told, and deadlines for legal notification start ticking the moment you know. Afterwards, the organisation either learns from the incident or repeats it.

## Communicating during an incident

- **Internal updates on a fixed cadence** (for example every hour for SEV1), even if nothing changed: "What we know, what we're doing, what we need, next update at…".
- **Separate audiences**: the technical channel (detail, fast), leadership (impact, decisions needed, risk), all staff (what to do: "don't open emails from…", "VPN is down until…").
- **Out-of-band and need-to-know**: if the attacker may be in email, use phones or a separate chat; limit who knows details to avoid leaks and tipping off insiders.
- **One voice externally**: only designated people talk to customers, partners, media and law enforcement, with legal review.
- **Facts, not speculation**: "We have confirmed unauthorised access to the file server" rather than "Russian hackers stole everything".

A leadership update template:

```text
SEV1 – Ransomware – Update 3 – 14:00 UTC
Status: Contained. Encryption stopped at 11:40; 3 file servers affected, ERP and email unaffected.
Impact: Finance and HR shared drives unavailable; no evidence yet of data exfiltration (analysis ongoing).
Actions: Servers isolated; restoring from 21 Dec backups (ETA 20:00); all admin passwords being reset.
Decisions needed: Approve weekend overtime for IT; confirm legal counsel engagement.
Next update: 16:00 UTC
```

## Legal and regulatory duties

Requirements depend on country, sector and data type; involve legal counsel early. Examples:

- **EU GDPR**: notify the supervisory authority of a personal data breach **within 72 hours** of becoming aware, unless it's unlikely to result in risk; inform affected people without undue delay when the risk is high.
- **Russia, 152-FZ**: operators must notify Roskomnadzor of incidents involving personal data **within 24 hours** (initial notice) and **72 hours** (results of the investigation); critical information infrastructure has separate reporting to GosSOPKA/NKTsKI.
- **Sector rules**: banking, healthcare and payment cards (PCI DSS) add their own requirements; contracts may require notifying customers.

Keep a precise timeline of when you became aware, because deadlines run from that moment. Preserve evidence in case of legal action, and record decisions and their reasons.

## Post-incident review

Within a couple of weeks, hold a **blameless** review: the goal is to fix systems and processes, not to punish individuals (people hide mistakes if they'll be blamed). Cover:

1. **Timeline**: what happened, from first attacker activity to recovery.
2. **What went well.**
3. **What went badly or was lucky.**
4. **Root and contributing causes**: technical (unpatched VPN), process (no MFA policy for contractors), human factors (unclear alert).
5. **Action items**: each with an **owner** and a **due date**, tracked to completion.

Useful metrics to record: time to detect, time to contain, time to recover, systems affected, cost.

## The incident report

A report typically has an executive summary (one page, no jargon), impact, timeline, technical analysis (entry point, ATT&CK techniques, scope), response actions, root causes, and recommendations. Write it for the readers: executives read the first page; engineers read the rest.

## Common mistakes

- **Silence**: no updates for hours, so leaders improvise their own.
- **Speculating in public** before facts are known.
- **Missing notification deadlines** because legal was told late.
- **Blame-focused reviews** that teach people to hide problems.
- **Action items without owners**, never completed.

## Try it

Write the first all-staff message after a phishing campaign led to one compromised mailbox that sent more phishing internally.

Possible answer: "Subject: Security alert: do not open 'Invoice Q4' emails. This morning some colleagues received emails titled 'Invoice Q4' from an internal address. They are fraudulent. Do not open the attachment or enter your password. If you already did, call the IT security line on 1234 now. You won't be blamed: reporting quickly helps us protect everyone. We'll send an update by 15:00."

## Summary

- Communicate on a fixed cadence, tailored to each audience, through safe channels, with one external voice and only facts.
- Know notification duties (such as GDPR's 72 hours and 152-FZ's 24/72 hours) and involve legal early, keeping a precise timeline.
- Run blameless reviews that produce owned, dated action items, and write reports for executives and engineers.

## Key terms

- **Status update cadence:** A fixed schedule for incident updates.
- **Breach notification:** Legally required reporting of a data breach.
- **Blameless post-mortem:** A review focused on systemic causes, not individuals.
- **Root cause:** The underlying reason an incident was possible.
- **Action item:** A tracked improvement with an owner and deadline.
