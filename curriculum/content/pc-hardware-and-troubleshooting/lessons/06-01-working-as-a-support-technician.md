---
title: Working as a support technician
module: 6
position: 1
minutes: 25
objectives:
  - Work with tickets, priorities and service level agreements
  - Communicate professionally with users in person and remotely
  - Use remote support tools and follow safety and privacy rules
skills: [desktop-support]
sources:
  - title: "Atlassian: IT service management (ITSM) guide"
    url: https://www.atlassian.com/itsm
  - title: "Microsoft Learn: Quick Assist"
    url: https://learn.microsoft.com/en-us/windows/client-management/client-tools/quick-assist
  - title: "CompTIA A+ certification"
    url: https://www.comptia.org/certifications/a
---

## Why this matters

Technical skill is half the job. Users remember whether you listened, kept them informed and respected their data. Help desks run on tickets and agreements; working with them well makes you trusted, and is the path to system administration and beyond.

## Tickets and ITSM

IT service management (ITSM) tools (ServiceNow, Jira Service Management, Freshservice, Zendesk) track work. Key ideas from **ITIL**:

- **Incident:** something broken ("I can't print"). Goal: restore service quickly.
- **Service request:** something wanted ("new laptop", "access to a folder").
- **Problem:** the root cause of repeated incidents.
- **Change:** a planned modification, with approval and rollback.
- **Priority = impact × urgency.** A CEO's broken mouse is low impact; the payroll system down on payday is critical.
- **SLA (service level agreement):** response and resolution targets per priority (for example P1: respond 15 min, resolve 4 h).
- **Tiers:** Tier 1 (help desk) → Tier 2 (desktop/specialist) → Tier 3 (engineering/vendors). Escalate with full notes.
- **Knowledge base:** write articles for repeated issues so users self-serve and colleagues fix faster.

A good ticket note: symptoms, what you checked, what you changed, result, next step. Not "fixed".

## Communication

- Introduce yourself, confirm the user's name and the issue, **listen actively** and summarise back.
- Use plain language, avoid blame, be honest about time estimates, and update users before they chase you.
- **Difficult users:** stay calm, don't argue, acknowledge frustration, focus on what you can do, escalate when needed.
- Confirm the issue is resolved with the user before closing.
- Be punctual, dress appropriately, avoid personal phone use and distractions at the user's desk.

## Remote support

Tools: **Quick Assist** (Windows), Remote Desktop, Intune remote help, TeamViewer, AnyDesk, ScreenConnect. Rules:

- Only connect with the user's **consent**, and tell them what you're doing.
- **Verify identity** of callers before resetting passwords; attackers pose as users (and fake "support" calls are a major scam targeting users, so teach users your real process).
- Use your organisation's approved tools only; attackers abuse remote tools too.

## Privacy, safety and policy

- Don't browse users' files, emails or photos; if you see confidential information, keep it confidential.
- Report illegal content per policy (don't investigate yourself; preserve evidence and inform the appropriate team).
- **Safety:** lift with your legs, use carts for heavy equipment, ESD precautions, cable management to prevent trips, safety data sheets for toner and batteries, fire extinguishers (Class C / CO₂ for electrical).
- **Licensing:** install only licensed software; track licences (EULA, per-seat, subscription).
- **Change management:** follow procedures for changes affecting others.

## Common mistakes

- **Closing tickets without confirming** with the user.
- **Resetting passwords** for unverified callers.
- **Jargon** that confuses users.
- **Accessing users' data** beyond what the fix requires.

## Try it

Rank these tickets by priority and explain: (a) one user's second monitor flickers; (b) the shop's card payment terminals all fail at 10:00 on Saturday; (c) a new starter needs a laptop next week.

Possible answer: (b) first, critical (high impact, high urgency, revenue stopped); (a) low-medium (one user, workaround exists); (c) a service request scheduled within its SLA, planned ahead.

## Summary

- Tickets distinguish incidents, requests, problems and changes; priority is impact × urgency; SLAs set targets.
- Communicate clearly, listen, keep users informed and confirm resolution.
- Use approved remote tools with consent, verify identity, respect privacy, and follow safety and licensing rules.

## Key terms

- **ITSM / ITIL:** IT service management and its best-practice framework.
- **SLA:** Agreed response and resolution times.
- **Incident vs service request:** Something broken vs something wanted.
- **Escalation tier:** Level of support handling a ticket.
- **Knowledge base:** Documentation of known issues and fixes.
