---
title: The incident response lifecycle
module: 4
position: 1
minutes: 30
objectives:
  - Apply the NIST incident response lifecycle
  - Classify incidents by severity
  - Build an incident response plan and team
skills: [incident-response-handling]
sources:
  - title: "NIST SP 800-61 Rev. 3"
    url: https://csrc.nist.gov/pubs/sp/800/61/r3/final
  - title: "NIST Cybersecurity Framework 2.0"
    url: https://www.nist.gov/cyberframework
  - title: "CISA: Incident response playbooks"
    url: https://www.cisa.gov/resources-tools/resources/federal-government-cybersecurity-incident-and-vulnerability-response-playbooks
---

## Why this matters

When a real incident hits, people panic, decisions get made in chat threads, evidence gets destroyed and the wrong systems get shut down. A defined incident response (IR) process, agreed in advance, turns chaos into a sequence of known steps with clear owners.

## Events, alerts and incidents

- **Event**: anything observable (a logon, a file write).
- **Alert**: an event or pattern a detection flags.
- **Incident**: a confirmed or likely violation of security policy that needs a coordinated response (malware on a server, a compromised account, data leaked).

Not every alert is an incident; declaring one starts the formal process.

## The lifecycle

NIST SP 800-61 (revision 2, widely used) describes four phases; revision 3 (2025) maps IR onto the **Cybersecurity Framework 2.0** functions (Govern, Identify, Protect, Detect, Respond, Recover), but the practical flow is the same:

```text
 Preparation ──► Detection & analysis ──► Containment, eradication & recovery ──► Post-incident activity
      ▲                                                                                   │
      └───────────────────────────── lessons learned feed back ───────────────────────────┘
```

1. **Preparation**: plan, team, contacts, tools, logging, backups, playbooks, exercises. Most IR success is decided here.
2. **Detection and analysis**: confirm the incident, determine scope (which hosts, accounts, data), severity and initial timeline.
3. **Containment, eradication and recovery**: stop the spread, remove the attacker, restore safely (next lesson).
4. **Post-incident activity**: lessons learned, report, improvements.

In practice, you loop: analysis during containment reveals more affected hosts, so you contain again.

## Severity

A simple severity matrix keeps decisions consistent:

| Severity | Example | Response |
|---|---|---|
| **Critical (SEV1)** | Ransomware spreading; domain admin compromised; customer data being exfiltrated | Immediate; incident commander; leadership and legal informed; 24/7 work |
| **High (SEV2)** | Confirmed malware on a server; one privileged account compromised | Within an hour; IR team engaged |
| **Medium (SEV3)** | Malware on one workstation, contained by EDR; phishing with a few clicks | Same day |
| **Low (SEV4)** | Policy violation; blocked attack attempt | Normal queue |

Severity depends on **impact** (data sensitivity, critical systems, number affected) and **urgency** (is it spreading?). Re-assess as you learn more.

## The IR plan and team

An **incident response plan** defines:

- **Scope and definitions**: what counts as an incident, severity levels.
- **Roles**: incident commander (coordinates and decides, doesn't do hands-on work), technical lead, scribe (keeps the timeline and decision log), communications lead, plus legal, HR, PR, IT operations and leadership contacts.
- **Communication**: channels (an out-of-band channel in case email or chat is compromised), update cadence, who may talk to customers, regulators and the press.
- **Authority**: who can disconnect systems, disable accounts or shut down services without further approval.
- **External help**: IR retainer with a specialist company, cyber insurance contacts, law enforcement.
- **Playbooks** for common incident types (phishing, ransomware, account compromise, data leak, DDoS).

Test the plan with **tabletop exercises**: walk through a scenario with the real people and find the gaps ("Who has the backup admin password?") before an attacker does.

## Common mistakes

- **No plan until the incident**, then improvising.
- **Everyone investigating, no one coordinating.**
- **No decision log**, making the report and legal follow-up hard.
- **Using compromised channels** (attackers reading the incident chat).
- **Never exercising the plan.**

## Try it

Classify and choose the first two actions: an EDR alert shows `vssadmin delete shadows /all` on three file servers within five minutes, followed by many file renames to `.locked`.

Possible answer: critical (SEV1): ransomware actively encrypting several servers. First actions: declare the incident and appoint an incident commander, and contain immediately by isolating the affected servers through EDR (and blocking the account or host spreading it), following the ransomware playbook.

## Summary

- Events become alerts; confirmed policy violations needing coordinated response are incidents.
- The lifecycle runs from preparation through detection and analysis, containment, eradication and recovery, to post-incident improvement.
- A plan defines severity, roles, communication, authority and playbooks, and is tested with tabletop exercises.

## Key terms

- **Incident:** A security event needing coordinated response.
- **Incident commander:** The person coordinating response and decisions.
- **Severity:** A rating of an incident's impact and urgency.
- **Playbook:** Step-by-step guidance for a type of incident.
- **Tabletop exercise:** A discussion-based rehearsal of an incident.
- **Out-of-band communication:** Channels independent of possibly compromised systems.
